import cv2
import numpy as np

from face_mesh import FaceMesh
from utils import resize_if_needed, save_image


SEVERITY_LEVELS = [
    ('None', 0, 15),
    ('Slight', 15, 30),
    ('Moderate', 30, 50),
    ('Significant', 50, 70),
    ('Severe', 70, 101),
]


class DarkCircleDetector:
    def __init__(self, **kwargs):
        self.max_dim = kwargs.get('max_dimension', 640)
        self.face_mesh = FaceMesh(**kwargs)
        self.output_dir = kwargs.get('output_dir', 'output')
        self.save_outputs = kwargs.get('save_intermediates', False)

        self.under_eye_height = kwargs.get('under_eye_height', 0.5)
        self.under_eye_width = kwargs.get('under_eye_width', 1.6)
        self.cheek_offset = kwargs.get('cheek_offset', 0.4)

    def analyze(self, image, output_prefix=None):
        import os
        h, w = image.shape[:2]
        original = image.copy()
        image = resize_if_needed(image, self.max_dim)
        scale = original.shape[1] / image.shape[1]

        result = {'dark_circle_score': 0, 'severity': 'None', 'details': {}}

        mesh_result = self.face_mesh.detect(image)
        if not mesh_result['detected']:
            result['details']['error'] = 'No face detected'
            return result

        landmarks = mesh_result['landmarks']

        regions = self._extract_under_eye_regions(image, mesh_result)
        if not regions:
            result['details']['error'] = 'Could not extract under-eye regions'
            return result

        metrics = {}
        overall_score = 0.0
        count = 0

        for side in ['left', 'right']:
            s = regions[side]
            if s is None:
                metrics[side] = None
                continue

            ref = self._extract_cheek_reference(image, mesh_result, side)
            m = self._compute_darkness_metrics(
                s['image'], ref['image'] if ref else None
            )
            metrics[side] = m
            overall_score += m['score']
            count += 1

            if output_prefix and self.save_outputs:
                out_dir = os.path.join(self.output_dir, 'dark_circles')
                os.makedirs(out_dir, exist_ok=True)
                save_image(s['image'],
                           os.path.join(out_dir, f'{output_prefix}_{side}_under_eye.jpg'))
                if ref:
                    save_image(ref['image'],
                               os.path.join(out_dir, f'{output_prefix}_{side}_reference.jpg'))

        overall_score = overall_score / max(count, 1)
        severity = self._classify_severity(overall_score)

        result['dark_circle_score'] = int(round(overall_score))
        result['severity'] = severity
        result['details'] = {
            'left_eye': metrics.get('left'),
            'right_eye': metrics.get('right'),
            'average_score': round(overall_score, 1),
        }
        if scale != 1.0:
            result['details']['scale'] = round(scale, 2)

        return result

    def _extract_under_eye_regions(self, image, mesh_result):
        h, w = image.shape[:2]
        regions = {}

        for side, eye_key in [('left', 'left_eye'), ('right', 'right_eye')]:
            eye = mesh_result['groups'].get(eye_key)
            if not eye or len(eye['points']) < 4:
                regions[side] = None
                continue

            pts = np.array([(p[0], p[1]) for p in eye['points']])
            cx, cy = pts.mean(axis=0)

            lower = pts[pts[:, 1] >= cy]
            if len(lower) < 2:
                lower = pts

            left_idx = lower[:, 0].argmin()
            right_idx = lower[:, 0].argmax()
            inner = lower[left_idx]
            outer = lower[right_idx]

            eye_w = pts[:, 0].max() - pts[:, 0].min()
            eye_h = pts[:, 1].max() - pts[:, 1].min()

            uw = int(eye_w * self.under_eye_width)
            uh = int(eye_h * self.under_eye_height)

            mx = cx
            if side == 'left':
                x1 = int(mx - uw * 0.45)
            else:
                x1 = int(mx - uw * 0.35)
            y1 = int(cy)

            x2 = min(w, x1 + uw)
            y2 = min(h, y1 + uh)
            x1 = max(0, x1)

            if x2 <= x1 or y2 <= y1:
                regions[side] = None
                continue

            under_eye = image[y1:y2, x1:x2]
            regions[side] = {
                'image': under_eye,
                'bbox': {'x': x1, 'y': y1, 'width': x2 - x1, 'height': y2 - y1},
                'center': (float(cx), float(cy)),
            }

        return regions

    def _extract_cheek_reference(self, image, mesh_result, side):
        h, w = image.shape[:2]
        eye_key = f'{side}_eye'
        eye = mesh_result['groups'].get(eye_key)
        if not eye or len(eye['points']) < 2:
            return None

        eye_pts = np.array([(p[0], p[1]) for p in eye['points']])
        ex = eye_pts[:, 0].mean()
        ey = eye_pts[:, 1].max()
        eye_w = eye_pts[:, 0].max() - eye_pts[:, 0].min()
        eye_h = eye_pts[:, 1].max() - eye_pts[:, 1].min()

        face_oval = mesh_result['groups'].get('face_oval', {})
        oval_pts_array = np.array(
            [(p[0], p[1]) for p in face_oval.get('points', [])]
        ) if face_oval and face_oval.get('points') else None

        direction = -1 if side == 'left' else 1
        cw = int(eye_w * 0.7)
        ch = int(eye_h * self.cheek_offset)

        rx = int(ex + direction * eye_w * 0.9)
        ry = int(ey + eye_h * 0.5)

        rx = max(0, min(w - cw, rx))
        ry = max(0, min(h - ch, ry))

        if ry + ch > h or rx + cw > w:
            ry = int(ey + eye_h * 0.3)
            rx = int(ex - direction * eye_w * 1.5)

        rx = max(0, min(w - cw, rx))
        ry = max(0, min(h - ch, ry))

        if rx + cw <= rx or ry + ch <= ry:
            return None

        ref_region = image[ry:ry + ch, rx:rx + cw]
        return {
            'image': ref_region,
            'bbox': {'x': rx, 'y': ry, 'width': cw, 'height': ch},
        }

    def _compute_darkness_metrics(self, under_eye_img, ref_img):
        if under_eye_img is None or under_eye_img.size == 0:
            return {'score': 0, 'brightness_diff': 0}

        ue_lab = cv2.cvtColor(under_eye_img, cv2.COLOR_BGR2LAB)
        ue_l = ue_lab[:, :, 0].astype(np.float32).mean()
        ue_a = ue_lab[:, :, 1].astype(np.float32).mean()
        ue_b = ue_lab[:, :, 2].astype(np.float32).mean()

        if ref_img is not None and ref_img.size > 0:
            r_lab = cv2.cvtColor(ref_img, cv2.COLOR_BGR2LAB)
            r_l = r_lab[:, :, 0].astype(np.float32).mean()
            r_a = r_lab[:, :, 1].astype(np.float32).mean()
            r_b = r_lab[:, :, 2].astype(np.float32).mean()
        else:
            r_l, r_a, r_b = ue_l, ue_a, ue_b

        lum_ratio = max(0, 1.0 - ue_l / max(r_l, 1))
        lum_diff = max(0, (r_l - ue_l) / 255.0)

        a_shift = abs(ue_a - min(r_a + 5, 255)) / 255.0
        b_shift = (max(0, ue_b - max(r_b - 3, 0))) / 255.0

        darkness = lum_diff * 60
        purplish = a_shift * 20
        yellowish = b_shift * 20

        total = darkness + purplish + yellowish
        total = min(100, max(0, total))

        return {
            'score': total,
            'brightness_diff': round(lum_diff, 4),
            'lum_ratio': round(lum_ratio, 4),
            'ue_l': round(ue_l, 1),
            'ref_l': round(r_l, 1),
            'ue_a': round(ue_a, 1),
            'ref_a': round(r_a, 1),
        }

    def _classify_severity(self, score):
        for label, lo, hi in SEVERITY_LEVELS:
            if lo <= score < hi:
                return label
        return 'Severe'

    def process_file(self, input_path, output_prefix=None):
        from utils import load_image
        image = load_image(input_path)
        return self.analyze(image, output_prefix or self._name_from_path(input_path))

    def _name_from_path(self, path):
        import os
        return os.path.splitext(os.path.basename(path))[0]
