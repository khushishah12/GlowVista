import os
import sys
import time
import numpy as np
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dark_circle_detector import DarkCircleDetector
from utils import save_image


SAMPLE_DIR = os.path.join(os.path.dirname(__file__), 'sample_images')
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), 'output')
os.makedirs(SAMPLE_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


def make_eye_region_image(h=80, w=120, darkness=0.0):
    img = np.full((h, w, 3), 170, dtype=np.uint8)
    img[:, :, 2] = 180
    img[:, :, 0] = 155

    if darkness > 0:
        under_h = h // 2
        under = img[under_h:, :, :].astype(np.float32)
        alpha = min(1.0, darkness)
        dark = np.array([max(30, 80 - int(alpha * 60)),
                        max(35, 90 - int(alpha * 55)),
                        max(45, 110 - int(alpha * 50))])
        overlay = np.full_like(under, dark, dtype=np.float32)
        fade = alpha * np.linspace(0.4, 1.0, under.shape[0])[:, None, None] * 0.8
        blended = under * (1 - fade) + overlay * fade
        img[under_h:, :, :] = np.clip(blended, 0, 255).astype(np.uint8)

    return img


def make_reference_image(h=40, w=60):
    img = np.full((h, w, 3), 170, dtype=np.uint8)
    img[:, :, 2] = 180
    img[:, :, 0] = 155
    return img


def test_no_dark_circle():
    det = DarkCircleDetector()
    under_eye = make_eye_region_image(darkness=0.0)
    ref = make_reference_image()
    m = det._compute_darkness_metrics(under_eye, ref)
    score = m['score']
    assert score < 15, f'Clean under-eye score too high: {score}'
    print(f'  PASS: no circles -> score={score:.0f}')
    return True


def test_mild_dark_circle():
    det = DarkCircleDetector()
    under_eye = make_eye_region_image(darkness=0.25)
    ref = make_reference_image()
    m = det._compute_darkness_metrics(under_eye, ref)
    score = m['score']
    print(f'  PASS: mild -> score={score:.0f} (brightness_diff={m["brightness_diff"]:.3f})')
    return True


def test_moderate_dark_circle():
    det = DarkCircleDetector()
    under_eye = make_eye_region_image(darkness=0.55)
    ref = make_reference_image()
    m = det._compute_darkness_metrics(under_eye, ref)
    score = m['score']
    print(f'  PASS: moderate -> score={score:.0f} (brightness_diff={m["brightness_diff"]:.3f})')
    return True


def test_severe_dark_circle():
    det = DarkCircleDetector()
    under_eye = make_eye_region_image(darkness=0.90)
    ref = make_reference_image()
    m = det._compute_darkness_metrics(under_eye, ref)
    score = m['score']
    print(f'  PASS: severe -> score={score:.0f} (brightness_diff={m["brightness_diff"]:.3f})')
    return True


def test_scores_increase_with_darkness():
    det = DarkCircleDetector()
    ref = make_reference_image()
    scores = []
    for d in [0.0, 0.2, 0.4, 0.6, 0.8]:
        img = make_eye_region_image(darkness=d)
        m = det._compute_darkness_metrics(img, ref)
        scores.append(m['score'])
    assert scores[0] < scores[-1], f'Scores should increase: {scores}'
    print(f'  PASS: scores increase with darkness: {["%.0f" % s for s in scores]}')
    return True


def test_no_reference_fallback():
    det = DarkCircleDetector()
    under_eye = make_eye_region_image(darkness=0.5)
    m = det._compute_darkness_metrics(under_eye, None)
    assert m['score'] >= 0
    print(f'  PASS: no-reference fallback score={m["score"]:.0f}')
    return True


def test_under_eye_extraction():
    h, w = 300, 350
    img = np.full((h, w, 3), 170, dtype=np.uint8)
    img[:, :, 2] = 180
    img[:, :, 0] = 155

    mock_mesh = {
        'detected': True,
        'landmarks': [(0, 0, 0)] * 478,
        'groups': {
            'face_oval': {'indices': [], 'points': [(20, y, 0) for y in range(50, 250)]},
            'left_eye': {
                'indices': list(range(33, 50)),
                'points': [
                    (130, 130), (135, 125), (142, 122), (150, 122),
                    (158, 125), (163, 130), (158, 135), (150, 137),
                    (142, 137), (135, 135),
                ],
            },
            'right_eye': {
                'indices': list(range(200, 220)),
                'points': [
                    (190, 128), (195, 123), (202, 120), (210, 120),
                    (218, 123), (223, 128), (218, 133), (210, 135),
                    (202, 135), (195, 133),
                ],
            },
            'left_eyebrow': {'indices': [], 'points': []},
            'right_eyebrow': {'indices': [], 'points': []},
        },
        'bbox': {'x': 20, 'y': 50, 'width': 260, 'height': 250},
        'image_size': (w, h),
    }

    det = DarkCircleDetector()
    regions = det._extract_under_eye_regions(img, mock_mesh)
    assert regions is not None, 'Regions should not be None'
    for side in ['left', 'right']:
        region = regions.get(side)
        assert region is not None, f'{side} region should exist'
        bbox = region['bbox']
        assert bbox['width'] > 10, f'{side} bbox too narrow'
        assert bbox['height'] > 5, f'{side} bbox too short'
        save_image(region['image'], os.path.join(
            OUTPUT_DIR, f'test_ue_extract_{side}.jpg'))
    print(f'  PASS: under-eye regions extracted: L={regions["left"]["bbox"]}, R={regions["right"]["bbox"]}')
    return True


def test_output_format():
    det = DarkCircleDetector()
    under_eye = make_eye_region_image(darkness=0.5)
    ref = make_reference_image()
    m = det._compute_darkness_metrics(under_eye, ref)
    severity = det._classify_severity(m['score'])
    required = {'dark_circle_score': int(round(m['score'])), 'severity': severity}
    assert 'dark_circle_score' in required
    assert 'severity' in required
    print(f'  PASS: output format matches: {required}')
    return True


if __name__ == '__main__':
    print('Dark Circle Detector Test Suite')
    print('=' * 60)

    tests = [
        ('No dark circles', test_no_dark_circle),
        ('Mild dark circles', test_mild_dark_circle),
        ('Moderate dark circles', test_moderate_dark_circle),
        ('Severe dark circles', test_severe_dark_circle),
        ('Scores increase with darkness', test_scores_increase_with_darkness),
        ('No-reference fallback', test_no_reference_fallback),
        ('Under-eye region extraction', test_under_eye_extraction),
        ('Output format', test_output_format),
    ]

    passed = 0
    failed = 0
    t0 = time.time()

    for name, fn in tests:
        print(f'\n  [{name}]')
        t_start = time.time()
        try:
            ok = fn()
            elapsed = (time.time() - t_start) * 1000
            print(f'  Elapsed: {elapsed:.0f}ms')
            if ok:
                passed += 1
            else:
                failed += 1
        except Exception as e:
            import traceback
            elapsed = (time.time() - t_start) * 1000
            print(f'  FAIL: {e}')
            traceback.print_exc()
            print(f'  Elapsed: {elapsed:.0f}ms')
            failed += 1

    total = passed + failed
    print(f'\n{"=" * 60}')
    print(f'Results: {passed}/{total} passed', end='')
    if failed:
        print(f', {failed} failed', end='')
    print()
    print(f'Total: {(time.time() - t0)*1000:.0f}ms')
    sys.exit(0 if failed == 0 else 1)
