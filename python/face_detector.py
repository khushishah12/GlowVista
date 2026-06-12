import os
import cv2
import mediapipe as mp

from config import DEFAULTS
from utils import load_image, save_image, resize_if_needed


MODEL_URL = (
    'https://storage.googleapis.com/mediapipe-models/'
    'face_detector/blaze_face_short_range/float16/latest/'
    'blaze_face_short_range.tflite'
)
MODEL_FILENAME = 'blaze_face_short_range.tflite'


class FaceDetector:
    def __init__(self, **kwargs):
        self.config = {**DEFAULTS, **kwargs}
        self._detector = None
        if self.config.get('min_detection_confidence') is not None:
            self.config['min_detection_confidence'] = max(
                0.0, min(1.0, self.config['min_detection_confidence'])
            )

    def _get_model_path(self):
        models_dir = os.path.join(os.path.dirname(__file__), 'models')
        path = os.path.join(models_dir, MODEL_FILENAME)
        if not os.path.exists(path):
            os.makedirs(models_dir, exist_ok=True)
            self._download_model(MODEL_URL, path)
        return path

    def _download_model(self, url, path):
        import urllib.request
        print(f'Downloading face detection model...')
        urllib.request.urlretrieve(url, path)

    def _get_detector(self):
        if self._detector is None:
            options = mp.tasks.vision.FaceDetectorOptions(
                base_options=mp.tasks.BaseOptions(
                    model_asset_path=self._get_model_path()
                ),
                running_mode=mp.tasks.vision.RunningMode.IMAGE,
                min_detection_confidence=self.config['min_detection_confidence'],
            )
            self._detector = mp.tasks.vision.FaceDetector.create_from_options(options)
        return self._detector

    def detect(self, image):
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        results = self._get_detector().detect(mp_image)
        h, w = image.shape[:2]
        faces = []
        for det in results.detections:
            bbox = det.bounding_box
            keypoints = []
            for kp in det.keypoints:
                keypoints.append({
                    'x': round(kp.x * w, 1),
                    'y': round(kp.y * h, 1),
                })
            faces.append({
                'bounding_box': {
                    'x': int(bbox.origin_x),
                    'y': int(bbox.origin_y),
                    'width': int(bbox.width),
                    'height': int(bbox.height),
                },
                'keypoints': keypoints,
                'score': round(det.categories[0].score, 3),
            })
        return faces

    def crop(self, image, bbox, padding=None):
        x, y, w, h = bbox['x'], bbox['y'], bbox['width'], bbox['height']
        pad = padding if padding is not None else self.config['crop_padding']
        pad_x = int(w * pad)
        pad_y = int(h * pad)
        img_h, img_w = image.shape[:2]
        x1 = max(0, x - pad_x)
        y1 = max(0, y - pad_y)
        x2 = min(img_w, x + w + pad_x)
        y2 = min(img_h, y + h + pad_y)
        return image[y1:y2, x1:x2]

    def detect_and_crop(self, image, output_dir=None, prefix='face'):
        faces = self.detect(image)
        if not faces:
            return {'detected': False, 'error': 'No face detected', 'faces': []}
        results = []
        out_dir = output_dir or self.config['output_dir']
        for i, face in enumerate(faces):
            cropped = self.crop(image, face['bounding_box'])
            suffix = f'_{i}' if len(faces) > 1 else ''
            filename = f'{prefix}{suffix}.{self.config["output_format"]}'
            output_path = os.path.join(out_dir, filename)
            saved_path = save_image(cropped, output_path, self.config['jpeg_quality'])
            results.append({
                **face,
                'cropped_path': os.path.abspath(saved_path),
            })
        return {'detected': True, 'faces': results}

    def process_file(self, input_path, output_dir=None, prefix='face'):
        image = load_image(input_path)
        image = resize_if_needed(image, self.config['max_dimension'])
        return self.detect_and_crop(image, output_dir, prefix)

    def process_base64(self, b64_string, output_dir=None, prefix='face'):
        image = load_image(b64_string)
        image = resize_if_needed(image, self.config['max_dimension'])
        return self.detect_and_crop(image, output_dir, prefix)

    def close(self):
        if self._detector is not None:
            self._detector.close()
            self._detector = None

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
