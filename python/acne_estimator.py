import cv2
import numpy as np

from utils import resize_if_needed, save_image


RED_KERNEL = np.ones((3, 3), np.uint8)
GRAD_KERNEL = np.ones((5, 5), np.uint8)
LARGE_KERNEL = np.ones((7, 7), np.uint8)
ELLIPSE_KERNEL = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))


SEVERITY_LEVELS = [
    ('Clear', 0, 10),
    ('Minor', 10, 25),
    ('Moderate', 25, 45),
    ('Significant', 45, 70),
    ('Severe', 70, 101),
]


def _skin_hsv_mask(hsv):
    lower = np.array([0, 0, 30], dtype=np.uint8)
    upper = np.array([25, 255, 255], dtype=np.uint8)
    mask = cv2.inRange(hsv, lower, upper)
    lower2 = np.array([170, 0, 30], dtype=np.uint8)
    upper2 = np.array([180, 255, 255], dtype=np.uint8)
    mask2 = cv2.inRange(hsv, lower2, upper2)
    mask = cv2.bitwise_or(mask, mask2)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, ELLIPSE_KERNEL, iterations=2)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, ELLIPSE_KERNEL, iterations=1)
    return mask


class AcneEstimator:
    def __init__(self, **kwargs):
        self.max_dim = kwargs.get('max_dimension', 640)
        self.red_threshold = kwargs.get('red_threshold', 1.2)
        self.dark_threshold = kwargs.get('dark_threshold', 1.2)
        self.min_spot_px = kwargs.get('min_spot_pixels', 8)
        self.max_spot_px = kwargs.get('max_spot_pixels', 5000)
        self.weights = {
            'red_lesion': kwargs.get('weight_red', 0.50),
            'dark_spot': kwargs.get('weight_dark', 0.30),
            'texture': kwargs.get('weight_texture', 0.20),
        }
        self.output_dir = kwargs.get('output_dir', 'output')
        self.save_intermediates = kwargs.get('save_intermediates', False)

    def analyze(self, image, output_prefix=None):
        h, w = image.shape[:2]
        original = image.copy()
        image = resize_if_needed(image, self.max_dim)
        scale = original.shape[1] / image.shape[1]

        results = {'acne_score': 0, 'severity': 'Clear', 'details': {}}

        skin_mask = _skin_hsv_mask(cv2.cvtColor(image, cv2.COLOR_BGR2HSV))
        total_skin = cv2.countNonZero(skin_mask)
        if total_skin < 500:
            results['details']['error'] = 'Insufficient skin area detected'
            return results

        red = self._detect_red_lesions(image, skin_mask, total_skin)
        dark = self._detect_dark_spots(image, skin_mask, total_skin)
        texture = self._detect_texture_irregularities(image, skin_mask, total_skin)

        combined_vis = image.copy()
        if red['count'] > 0:
            combined_vis = cv2.drawContours(
                combined_vis, red['contours'], -1, (0, 0, 255), 1)
        if dark['count'] > 0:
            combined_vis = cv2.drawContours(
                combined_vis, dark['contours'], -1, (255, 0, 0), 1)

        if output_prefix and self.save_intermediates:
            import os
            out_dir = self.output_dir
            os.makedirs(out_dir, exist_ok=True)
            save_image(skin_mask * 255,
                       os.path.join(out_dir, f'{output_prefix}_skin_mask.jpg'))
            save_image(combined_vis,
                       os.path.join(out_dir, f'{output_prefix}_detections.jpg'))

        score = self._compute_score(red, dark, texture)
        severity = self._classify_severity(score)
        results['acne_score'] = int(round(score))
        results['severity'] = severity
        results['details'] = {
            'red_lesions': {
                'count': red['count'],
                'area_pct': round(red['area_pct'], 1),
                'mean_size_px': round(red.get('mean_size', 0), 1),
            },
            'dark_spots': {
                'count': dark['count'],
                'area_pct': round(dark['area_pct'], 1),
                'mean_size_px': round(dark.get('mean_size', 0), 1),
            },
            'texture_score': round(texture['score'], 1),
        }
        if scale != 1.0:
            results['details']['scale'] = round(scale, 2)
            results['details']['image_size'] = f'{image.shape[1]}x{image.shape[0]}'

        return results

    def _detect_red_lesions(self, image, skin_mask, total_skin):
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        a_channel = lab[:, :, 1].astype(np.float32)
        skin_a = a_channel[skin_mask > 0]
        if len(skin_a) == 0:
            return {'count': 0, 'area_pct': 0, 'contours': [], 'mean_size': 0}
        mean_a, std_a = skin_a.mean(), skin_a.std() + 1e-6
        threshold = mean_a + self.red_threshold * std_a
        red_mask = np.zeros_like(skin_mask)
        red_mask[(a_channel > threshold) & (skin_mask > 0)] = 255
        red_mask = red_mask.astype(np.uint8)
        red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_OPEN, ELLIPSE_KERNEL, iterations=1)
        red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_CLOSE, ELLIPSE_KERNEL, iterations=1)
        contours, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        filtered = []
        sizes = []
        for c in contours:
            a = cv2.contourArea(c)
            if self.min_spot_px < a < self.max_spot_px:
                filtered.append(c)
                sizes.append(a)
        total_area = sum(sizes)
        return {
            'count': len(filtered),
            'area_pct': (total_area / total_skin) * 100 if total_skin else 0,
            'contours': filtered,
            'mean_size': np.mean(sizes) if sizes else 0,
        }

    def _detect_dark_spots(self, image, skin_mask, total_skin):
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l_channel = lab[:, :, 0].astype(np.float32)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l_eq = clahe.apply(l_channel.astype(np.uint8)).astype(np.float32)
        diff = l_eq - l_channel
        skin_diff = diff[skin_mask > 0]
        if len(skin_diff) == 0:
            return {'count': 0, 'area_pct': 0, 'contours': [], 'mean_size': 0}
        mean_d, std_d = skin_diff.mean(), skin_diff.std() + 1e-6
        threshold = mean_d + self.dark_threshold * std_d
        dark_mask = np.zeros_like(skin_mask)
        dark_mask[(diff > threshold) & (skin_mask > 0)] = 255
        dark_mask = dark_mask.astype(np.uint8)
        dark_mask = cv2.morphologyEx(dark_mask, cv2.MORPH_OPEN, ELLIPSE_KERNEL)
        dark_mask = cv2.morphologyEx(dark_mask, cv2.MORPH_CLOSE, ELLIPSE_KERNEL)
        contours, _ = cv2.findContours(dark_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        filtered = []
        sizes = []
        for c in contours:
            a = cv2.contourArea(c)
            if self.min_spot_px < a < self.max_spot_px:
                sizes.append(a)
                filtered.append(c)
        total_area = sum(sizes)
        return {
            'count': len(filtered),
            'area_pct': (total_area / total_skin) * 100 if total_skin else 0,
            'contours': filtered,
            'mean_size': np.mean(sizes) if sizes else 0,
        }

    def _detect_texture_irregularities(self, image, skin_mask, total_skin):
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (9, 9), 1.5)
        lo_g = cv2.Laplacian(blurred, cv2.CV_32F, ksize=5)
        surface = np.abs(lo_g)
        skin_surface = surface[skin_mask > 0]
        if len(skin_surface) == 0:
            return {'score': 0, 'contours': []}
        mean_s, std_s = skin_surface.mean(), skin_surface.std() + 1e-6
        threshold = mean_s + 2.0 * std_s
        tex_mask = np.zeros_like(skin_mask)
        tex_mask[(surface > threshold) & (skin_mask > 0)] = 255
        tex_mask = tex_mask.astype(np.uint8)
        tex_mask = cv2.morphologyEx(tex_mask, cv2.MORPH_OPEN, RED_KERNEL, iterations=1)
        tex_pct = (cv2.countNonZero(tex_mask) / total_skin) * 100 if total_skin else 0
        score = min(100, tex_pct * 3)
        return {'score': score, 'contours': []}

    def _compute_score(self, red, dark, texture):
        red_raw = min(100, red['area_pct'] * 6 + red['count'] * 4)
        dark_raw = min(100, dark['area_pct'] * 4 + dark['count'] * 2)
        tex_raw = texture['score']
        score = (
            red_raw * self.weights['red_lesion']
            + dark_raw * self.weights['dark_spot']
            + tex_raw * self.weights['texture']
        )
        return min(100, max(0, score))

    def _classify_severity(self, score):
        for label, lo, hi in SEVERITY_LEVELS:
            if lo <= score < hi:
                return label
        return 'Severe'
