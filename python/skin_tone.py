import cv2
import numpy as np
from sklearn.cluster import KMeans

from face_mesh import FaceMesh
from utils import resize_if_needed


SKIN_TONE_CATEGORIES = [
    ('Very Fair', 200, 256),
    ('Fair', 175, 200),
    ('Medium', 150, 175),
    ('Olive', 125, 150),
    ('Brown', 95, 125),
    ('Dark', 0, 95),
]

OLIVE_A_UPPER = 132
OLIVE_B_LOWER = 138
BROWN_A_LOWER = 125


class SkinToneAnalyzer:
    def __init__(self, **kwargs):
        self.max_dim = kwargs.get('max_dimension', 640)
        self.k_clusters = kwargs.get('k_clusters', 3)
        self.face_mesh = FaceMesh(**kwargs)
        self.output_dir = kwargs.get('output_dir', 'output')
        self.save_outputs = kwargs.get('save_intermediates', False)

    def analyze(self, image, output_prefix=None):
        import os
        h, w = image.shape[:2]
        original = image.copy()
        image = resize_if_needed(image, self.max_dim)
        scale = original.shape[1] / image.shape[1]

        result = {'skin_tone': 'Unknown', 'details': {}}

        mesh_result = self.face_mesh.detect(image)
        if not mesh_result['detected']:
            result['details']['error'] = 'No face detected'
            return result

        skin_data = self._extract_skin_pixels(image, mesh_result)
        if skin_data is None or len(skin_data['pixels']) < 100:
            result['details']['error'] = 'Insufficient skin pixels extracted'
            return result

        dominant = self._find_dominant_color(skin_data['pixels'])
        if dominant is None:
            result['details']['error'] = 'Could not determine dominant color'
            return result

        tone, confidence = self._classify_skin_tone(dominant['lab'])
        result['skin_tone'] = tone
        result['details'] = {
            'dominant_color': dominant['bgr_uint'],
            'dominant_hex': dominant['hex'],
            'lab': dominant['lab'],
            'confidence': round(confidence, 3),
            'cluster_proportion': round(dominant['proportion'], 3),
            'pixel_count': len(skin_data['pixels']),
        }
        if scale != 1.0:
            result['details']['scale'] = round(scale, 2)

        if output_prefix and self.save_outputs:
            out_dir = os.path.join(self.output_dir, 'skin_tone')
            os.makedirs(out_dir, exist_ok=True)
            vis = self._visualize(image, skin_data, dominant)
            from utils import save_image
            save_image(vis, os.path.join(out_dir, f'{output_prefix}_skin_tone.jpg'))

        return result

    def _extract_skin_pixels(self, image, mesh_result):
        skin = self.face_mesh.extract_skin_region(image, mesh_result)
        if skin is None:
            return None

        mask = skin['mask']
        pixels = image[mask > 0]

        if len(pixels) > 10000:
            idx = np.random.choice(len(pixels), 10000, replace=False)
            pixels = pixels[idx]

        return {'pixels': pixels, 'mask': mask}

    def _find_dominant_color(self, pixels):
        if len(pixels) < 10:
            return None

        pixels_float = pixels.astype(np.float32)

        k = min(self.k_clusters, len(pixels))
        kmeans = KMeans(n_clusters=k, n_init=3, random_state=0, max_iter=100)
        labels = kmeans.fit_predict(pixels_float)
        centers = kmeans.cluster_centers_.astype(np.uint8)

        counts = np.bincount(labels, minlength=k)
        dominant_idx = counts.argmax()
        dominant_bgr = centers[dominant_idx]
        proportion = counts[dominant_idx] / counts.sum()

        lab = cv2.cvtColor(
            dominant_bgr.reshape(1, 1, 3), cv2.COLOR_BGR2LAB
        )[0, 0].tolist()

        hex_str = '#{:02x}{:02x}{:02x}'.format(
            int(dominant_bgr[2]), int(dominant_bgr[1]), int(dominant_bgr[0])
        )

        return {
            'bgr': dominant_bgr.astype(np.float64),
            'bgr_uint': {
                'b': int(dominant_bgr[0]),
                'g': int(dominant_bgr[1]),
                'r': int(dominant_bgr[2]),
            },
            'hex': hex_str,
            'lab': {'l': int(lab[0]), 'a': int(lab[1]), 'b': int(lab[2])},
            'proportion': float(proportion),
            'cluster_centers': centers.tolist(),
            'cluster_counts': counts.tolist(),
        }

    def _classify_skin_tone(self, lab):
        l, a, b = lab['l'], lab['a'], lab['b']

        base_category = 'Dark'
        for name, lo, hi in SKIN_TONE_CATEGORIES:
            if lo <= l < hi:
                base_category = name
                break

        if base_category == 'Medium' and a < OLIVE_A_UPPER and b > OLIVE_B_LOWER:
            base_category = 'Olive'

        if base_category == 'Olive' and a >= OLIVE_A_UPPER:
            base_category = 'Medium'

        if base_category == 'Brown' and a < BROWN_A_LOWER:
            pass

        category_lookup = {c[0]: i for i, c in enumerate(SKIN_TONE_CATEGORIES)}
        idx = category_lookup.get(base_category, 0)

        category_l = SKIN_TONE_CATEGORIES[idx]
        mid = (category_l[1] + category_l[2]) / 2
        dist = abs(l - mid) / (category_l[2] - category_l[1])
        confidence = max(0.3, 1.0 - dist)

        return base_category, confidence

    def _visualize(self, image, skin_data, dominant):
        vis = image.copy()
        mask = skin_data['mask']
        mask_bgr = np.zeros_like(image)
        mask_bgr[:, :, 1] = mask
        vis = cv2.addWeighted(vis, 0.7, mask_bgr, 0.3, 0)

        h, w = image.shape[:2]
        swatch_size = 60
        swatch = np.full((swatch_size, swatch_size, 3),
                         list(dominant['bgr']), dtype=np.uint8)
        x, y = w - swatch_size - 10, 10
        vis[y:y + swatch_size, x:x + swatch_size] = swatch

        return vis

    def process_file(self, input_path, output_prefix=None):
        from utils import load_image
        image = load_image(input_path)
        prefix = output_prefix or os.path.splitext(
            os.path.basename(input_path))[0]
        return self.analyze(image, prefix)

    def close(self):
        self.face_mesh.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
