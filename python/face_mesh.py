import os
import cv2
import numpy as np
import mediapipe as mp

from config import DEFAULTS
from utils import load_image, resize_if_needed, save_image

MODEL_URL = (
    'https://storage.googleapis.com/mediapipe-models/'
    'face_landmarker/face_landmarker/float16/latest/'
    'face_landmarker.task'
)
MODEL_FILENAME = 'face_landmarker.task'

FACE_OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361,
             288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149,
             150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103,
             67, 109, 10]

LEFT_EYE = [33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154,
            153, 145, 144, 163, 7]

RIGHT_EYE = [362, 398, 384, 385, 386, 387, 388, 466, 263, 249, 390,
             373, 374, 380, 381, 382]

LEFT_EYEBROW = [46, 53, 52, 65, 66, 70, 63, 105, 107]

RIGHT_EYEBROW = [276, 283, 282, 295, 296, 300, 293, 334, 336]

LEFT_IRIS = [468, 469, 470, 471, 472]

RIGHT_IRIS = [473, 474, 475, 476, 477]

MOUTH_OUTER = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291,
               409, 270, 269, 267, 0, 37, 39, 40, 185]

MOUTH_INNER = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308,
               324, 318, 402, 317, 14, 87, 178, 88, 95]

ALL_MOUTH = list(set(MOUTH_OUTER + MOUTH_INNER))

ALL_EYES = list(set(LEFT_EYE + RIGHT_EYE + LEFT_IRIS + RIGHT_IRIS))
ALL_EYEBROWS = list(set(LEFT_EYEBROW + RIGHT_EYEBROW))

EXCLUDED_FOR_SKIN = list(set(ALL_EYES + ALL_EYEBROWS + ALL_MOUTH))


class FaceMesh:
    def __init__(self, **kwargs):
        self.config = {**DEFAULTS, **kwargs}
        self._detector = None

    def _get_model_path(self):
        models_dir = os.path.join(os.path.dirname(__file__), 'models')
        path = os.path.join(models_dir, MODEL_FILENAME)
        if not os.path.exists(path):
            import urllib.request
            os.makedirs(models_dir, exist_ok=True)
            print('Downloading face landmarker model...')
            urllib.request.urlretrieve(MODEL_URL, path)
        return path

    def _get_detector(self):
        if self._detector is None:
            options = mp.tasks.vision.FaceLandmarkerOptions(
                base_options=mp.tasks.BaseOptions(
                    model_asset_path=self._get_model_path()
                ),
                running_mode=mp.tasks.vision.RunningMode.IMAGE,
                num_faces=1,
                min_face_detection_confidence=self.config['min_detection_confidence'],
                min_tracking_confidence=0.5,
            )
            self._detector = mp.tasks.vision.FaceLandmarker.create_from_options(options)
        return self._detector

    def _denormalize(self, landmarks, width, height):
        return [(int(lm.x * width), int(lm.y * height), lm.z) for lm in landmarks]

    def detect(self, image):
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        results = self._get_detector().detect(mp_image)
        if not results.face_landmarks:
            return {'detected': False, 'error': 'No face detected'}
        h, w = image.shape[:2]
        raw = results.face_landmarks[0]
        landmarks = self._denormalize(raw, w, h)
        norm_landmarks = [(lm.x, lm.y, lm.z) for lm in raw]
        groups = {}
        for name, indices in [
            ('face_oval', FACE_OVAL),
            ('left_eye', LEFT_EYE),
            ('right_eye', RIGHT_EYE),
            ('left_eyebrow', LEFT_EYEBROW),
            ('right_eyebrow', RIGHT_EYEBROW),
            ('left_iris', LEFT_IRIS),
            ('right_iris', RIGHT_IRIS),
            ('mouth_outer', MOUTH_OUTER),
            ('mouth_inner', MOUTH_INNER),
        ]:
            valid = [i for i in indices if i < len(landmarks)]
            groups[name] = {'indices': valid, 'points': [landmarks[i] for i in valid]}
        bbox = self._face_bbox(landmarks)
        return {
            'detected': True,
            'raw_landmarks': raw,
            'landmarks': landmarks,
            'norm_landmarks': norm_landmarks,
            'groups': groups,
            'image_size': (w, h),
            'bbox': bbox,
        }

    def extract_eye_regions(self, image, result, padding=0.5):
        if not result['detected']:
            return None
        h, w = image.shape[:2]
        regions = {}
        for side, group_key in [('left', 'left_eye'), ('right', 'right_eye')]:
            eye = result['groups'].get(group_key)
            if not eye or len(eye['points']) < 2:
                regions[side] = None
                continue
            pts = np.array([(p[0], p[1]) for p in eye['points']])
            xs, ys = pts[:, 0], pts[:, 1]
            ex, ey, ew, eh = xs.min(), ys.min(), xs.max() - xs.min(), ys.max() - ys.min()
            pad_x, pad_y = int(ew * padding), int(eh * padding)
            x1 = max(0, ex - pad_x)
            y1 = max(0, ey - pad_y)
            x2 = min(w, ex + ew + pad_x)
            y2 = min(h, ey + eh + pad_y)
            cropped = image[y1:y2, x1:x2]
            local_pts = pts - np.array([x1, y1])
            regions[side] = {
                'bbox': {'x': x1, 'y': y1, 'width': x2 - x1, 'height': y2 - y1},
                'image': cropped,
                'landmarks': [{'x': float(p[0]), 'y': float(p[1])} for p in pts],
            }
        return regions

    def extract_skin_region(self, image, result, padding=0.05):
        if not result['detected']:
            return None
        h, w = image.shape[:2]
        landmarks = result['landmarks']
        face_oval = result['groups']['face_oval']['points']
        face_pts = np.array([(p[0], p[1]) for p in face_oval], dtype=np.int32)
        skin_mask = np.zeros((h, w), dtype=np.uint8)
        cv2.fillPoly(skin_mask, [face_pts], 255)
        for pts in self._exclusion_polygons(result, h, w):
            cv2.fillPoly(skin_mask, [pts], 0)
        skin = cv2.bitwise_and(image, image, mask=skin_mask)
        cheeks = self._extract_cheeks(image, result, h, w)
        return {
            'mask': skin_mask,
            'image': skin,
            'cheek_left': cheeks['left'],
            'cheek_right': cheeks['right'],
            'excluded_indices': EXCLUDED_FOR_SKIN,
        }

    def draw_landmarks(self, image, result, show_labels=False):
        if not result['detected']:
            return image.copy()
        vis = image.copy()
        h, w = image.shape[:2]
        colors = {
            'face_oval': (200, 200, 200),
            'left_eye': (0, 255, 0),
            'right_eye': (0, 255, 0),
            'left_eyebrow': (255, 200, 0),
            'right_eyebrow': (255, 200, 0),
            'left_iris': (0, 200, 255),
            'right_iris': (0, 200, 255),
            'mouth_outer': (0, 0, 255),
            'mouth_inner': (255, 0, 150),
        }
        for name, group in result['groups'].items():
            c = colors.get(name, (100, 100, 100))
            pts = np.array([(p[0], p[1]) for p in group['points']], dtype=np.int32)
            for p in pts:
                cv2.circle(vis, tuple(p), 2, c, -1)
            if show_labels and name == 'left_eye':
                for i, idx in enumerate(group['indices']):
                    pos = pts[i]
                    cv2.putText(vis, str(idx), tuple(pos + [5, -5]),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.3, (255, 255, 255), 1)
        return vis

    def _face_bbox(self, landmarks):
        face = FACE_OVAL + ALL_EYES + ALL_EYEBROWS + ALL_MOUTH
        valid = [i for i in face if i < len(landmarks)]
        pts = np.array([(landmarks[i][0], landmarks[i][1]) for i in valid])
        xs, ys = pts[:, 0], pts[:, 1]
        return {
            'x': int(xs.min()), 'y': int(ys.min()),
            'width': int(xs.max() - xs.min()),
            'height': int(ys.max() - ys.min()),
        }

    def _exclusion_polygons(self, result, h, w):
        polygons = []
        for group_key in ['left_eye', 'right_eye', 'left_eyebrow',
                          'right_eyebrow', 'mouth_outer']:
            g = result['groups'].get(group_key)
            if g and len(g['points']) >= 3:
                pts = np.array([(p[0], p[1]) for p in g['points']], dtype=np.int32)
                polygons.append(pts)
        return polygons

    def _extract_cheeks(self, image, result, h, w):
        face_oval = result['groups']['face_oval']['points']
        left_eye = result['groups']['left_eye']['points']
        right_eye = result['groups']['right_eye']['points']
        oval_pts = np.array([(p[0], p[1]) for p in face_oval])
        oval_y_max = oval_pts[:, 1].max()
        if left_eye:
            le = np.array([(p[0], p[1]) for p in left_eye])
            le_center_x = le[:, 0].mean()
            le_bottom = le[:, 1].max()
        else:
            le_center_x, le_bottom = w * 0.3, h * 0.35
        if right_eye:
            re = np.array([(p[0], p[1]) for p in right_eye])
            re_center_x = re[:, 0].mean()
        else:
            re_center_x = w * 0.7
        cx = w // 2
        top = int(le_bottom)
        bottom = int(oval_y_max * 0.85)
        left_roi = {
            'x': int(le_center_x * 0.85),
            'y': top,
            'width': int(cx - le_center_x * 0.85),
            'height': bottom - top,
        }
        right_roi = {
            'x': int(cx),
            'y': top,
            'width': int(re_center_x * 1.15 - cx),
            'height': bottom - top,
        }
        cheeks = {}
        for side, roi in [('left', left_roi), ('right', right_roi)]:
            if roi['width'] > 0 and roi['height'] > 0:
                x1, y1 = roi['x'], roi['y']
                x2 = min(w, x1 + roi['width'])
                y2 = min(h, y1 + roi['height'])
                cropped = image[y1:y2, x1:x2]
                cheeks[side] = {
                    'bbox': {'x': x1, 'y': y1, 'width': x2 - x1, 'height': y2 - y1},
                    'image': cropped,
                }
            else:
                cheeks[side] = None
        return cheeks

    def process_file(self, input_path, output_dir=None, prefix='face'):
        image = load_image(input_path)
        image = resize_if_needed(image, self.config['max_dimension'])
        result = self.detect(image)
        if not result['detected']:
            return result
        out_dir = output_dir or self.config['output_dir']
        out_dir = os.path.join(out_dir, 'face_mesh')
        os.makedirs(out_dir, exist_ok=True)
        vis = self.draw_landmarks(image, result)
        save_image(vis, os.path.join(out_dir, f'{prefix}_landmarks.jpg'))
        eyes = self.extract_eye_regions(image, result)
        if eyes:
            for side in ['left', 'right']:
                if eyes[side]:
                    save_image(eyes[side]['image'],
                               os.path.join(out_dir, f'{prefix}_eye_{side}.jpg'))
        skin = self.extract_skin_region(image, result)
        if skin:
            save_image(skin['image'], os.path.join(out_dir, f'{prefix}_skin.jpg'))
            mask_bgr = cv2.cvtColor(skin['mask'], cv2.COLOR_GRAY2BGR)
            save_image(mask_bgr, os.path.join(out_dir, f'{prefix}_mask.jpg'))
            for side in ['left', 'right']:
                if skin[f'cheek_{side}']:
                    save_image(skin[f'cheek_{side}']['image'],
                               os.path.join(out_dir, f'{prefix}_cheek_{side}.jpg'))
        return {
            'detected': True,
            'bbox': result['bbox'],
            'num_landmarks': len(result['landmarks']),
            'output_dir': os.path.abspath(out_dir),
            'eye_regions': {
                k: (v['bbox'] if v else None) for k, v in (eyes or {}).items()
            },
            'cheek_regions': {
                k: (v['bbox'] if v else None) for k, v in (skin or {}).items()
                if k.startswith('cheek_')
            },
        }

    def close(self):
        if self._detector is not None:
            self._detector.close()
            self._detector = None

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
