import os
import time
import cv2
import numpy as np

from config import DEFAULTS
from utils import load_image, resize_if_needed, save_image
from face_detector import FaceDetector
from face_mesh import FaceMesh
from acne_estimator import AcneEstimator
from dark_circle_detector import DarkCircleDetector
from skin_tone import SkinToneAnalyzer
from skin_score import SkinScoreEngine


STEP_NAMES = [
    'face_detection',
    'face_mesh',
    'acne_analysis',
    'dark_circle_detection',
    'skin_tone_analysis',
    'skin_score',
]


class AnalysisPipeline:
    def __init__(self, **kwargs):
        self.config = {**DEFAULTS, **kwargs}
        self.save_intermediates = kwargs.get('save_intermediates', False)
        self.output_dir = kwargs.get('output_dir', 'output')

        self.face_detector = FaceDetector(**kwargs)
        shared = {
            'min_detection_confidence': self.config['min_detection_confidence'],
            'max_dimension': self.config['max_dimension'],
            'output_dir': self.output_dir,
            'save_intermediates': self.save_intermediates,
        }
        self.face_mesh = FaceMesh(**kwargs)
        self.acne = AcneEstimator(**shared)
        self.dark_circles = DarkCircleDetector(**shared)
        self.skin_tone = SkinToneAnalyzer(**shared)
        self.score_engine = SkinScoreEngine()

    def run(self, image, output_prefix=None):
        import uuid
        prefix = output_prefix or f'analysis_{uuid.uuid4().hex[:8]}'
        timings = {}

        h, w = image.shape[:2]
        original = image.copy()
        image = resize_if_needed(image, self.config['max_dimension'])
        scale = original.shape[1] / image.shape[1]

        result = {
            'skin_score': 0,
            'rating': 'Unknown',
            'acne_score': 0,
            'dark_circle_score': 0,
            'skin_tone': 'Unknown',
            'timings': timings,
            'steps': {},
        }

        t0 = time.time()

        faces = self.face_detector.detect(image)
        timings['face_detection'] = round((time.time() - t0) * 1000, 1)
        if not faces:
            result['error'] = 'No face detected'
            result['steps']['face_detection'] = {'detected': False, 'error': 'No face detected'}
            return result

        primary_face = faces[0]
        face_roi = self.face_detector.crop(image, primary_face['bounding_box'])
        result['steps']['face_detection'] = {
            'detected': True,
            'bbox': primary_face['bounding_box'],
            'confidence': primary_face['score'],
            'face_count': len(faces),
        }

        t1 = time.time()
        mesh_result = self.face_mesh.detect(face_roi)
        timings['face_mesh'] = round((time.time() - t1) * 1000, 1)
        if not mesh_result['detected']:
            result['error'] = 'Face mesh detection failed'
            result['steps']['face_mesh'] = {'detected': False, 'error': mesh_result.get('error')}
            return result

        result['steps']['face_mesh'] = {
            'detected': True,
            'num_landmarks': len(mesh_result['landmarks']),
            'bbox': mesh_result['bbox'],
        }

        t2 = time.time()
        acne_result = self.acne.analyze(face_roi, prefix)
        timings['acne_analysis'] = round((time.time() - t2) * 1000, 1)
        acne_score = acne_result.get('acne_score', 0)
        result['acne_score'] = acne_score
        result['steps']['acne_analysis'] = {
            'severity': acne_result.get('severity', 'Clear'),
            'details': acne_result.get('details', {}),
        }

        t3 = time.time()
        dark_result = self.dark_circles.analyze(face_roi, prefix)
        timings['dark_circle_detection'] = round((time.time() - t3) * 1000, 1)
        dark_score = dark_result.get('dark_circle_score', 0)
        result['dark_circle_score'] = dark_score
        result['steps']['dark_circle_detection'] = {
            'severity': dark_result.get('severity', 'None'),
            'details': dark_result.get('details', {}),
        }

        t4 = time.time()
        tone_result = self.skin_tone.analyze(face_roi, prefix)
        timings['skin_tone_analysis'] = round((time.time() - t4) * 1000, 1)
        skin_tone = tone_result.get('skin_tone', 'Unknown')
        result['skin_tone'] = skin_tone
        result['steps']['skin_tone_analysis'] = {
            'category': skin_tone,
            'details': tone_result.get('details', {}),
        }

        tone_uniformity = self._compute_tone_uniformity(face_roi, mesh_result)
        result['steps']['skin_tone_analysis']['uniformity'] = tone_uniformity

        t5 = time.time()
        score_result = self.score_engine.calculate(
            acne_score=max(0, 100 - acne_score),
            dark_circle_score=max(0, 100 - dark_score),
            skin_tone_uniformity=tone_uniformity,
        )
        timings['skin_score'] = round((time.time() - t5) * 1000, 1)

        result['skin_score'] = score_result['skin_score']
        result['rating'] = score_result['rating']
        result['recommendations'] = score_result['recommendations']
        result['improvement_suggestions'] = score_result['improvement_suggestions']
        result['formula'] = score_result['formula']
        result['steps']['skin_score'] = {
            'weights': score_result['weights'],
            'inputs': score_result['inputs'],
        }

        total_ms = sum(v for v in timings.values())
        result['timings'] = {k: v for k, v in sorted(timings.items(), key=lambda x: x[1], reverse=True)}
        result['total_ms'] = round(total_ms, 1)

        if scale != 1.0:
            result['scale'] = round(scale, 2)
            result['input_size'] = f'{original.shape[1]}x{original.shape[0]}'
            result['analyzed_size'] = f'{image.shape[1]}x{image.shape[0]}'

        if self.save_intermediates:
            self._save_intermediates(image, face_roi, prefix)

        return result

    def _compute_tone_uniformity(self, image, mesh_result, max_pixels=50000):
        skin = self.face_mesh.extract_skin_region(image, mesh_result)
        if skin is None:
            return 50
        mask = skin['mask']
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l = lab[:, :, 0].astype(np.float32)
        skin_l = l[mask > 0]
        if len(skin_l) < 100:
            return 50
        if len(skin_l) > max_pixels:
            idx = np.random.choice(len(skin_l), max_pixels, replace=False)
            skin_l = skin_l[idx]
        std_l = float(skin_l.std())
        uniformity = max(0.0, min(100.0, 100.0 - (std_l / 40.0) * 100.0))
        return round(uniformity, 1)

    def _save_intermediates(self, image, face_roi, prefix):
        out_dir = os.path.join(self.output_dir, 'pipeline')
        os.makedirs(out_dir, exist_ok=True)
        save_image(face_roi, os.path.join(out_dir, f'{prefix}_face_roi.jpg'))

    def run_file(self, input_path, output_prefix=None):
        import uuid
        image = load_image(input_path)
        prefix = output_prefix or os.path.splitext(os.path.basename(input_path))[0]
        return self.run(image, prefix)

    def run_base64(self, b64_string, output_prefix=None):
        from utils import base64_to_image
        image = base64_to_image(b64_string)
        prefix = output_prefix or 'base64'
        return self.run(image, prefix)

    def close(self):
        self.face_detector.close()
        self.face_mesh.close()
        self.acne = None
        self.dark_circles = None
        self.skin_tone = None

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
