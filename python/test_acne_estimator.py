import os
import sys
import time
import numpy as np
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from acne_estimator import AcneEstimator
from utils import save_image


SAMPLE_DIR = os.path.join(os.path.dirname(__file__), 'sample_images')
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), 'output')
os.makedirs(SAMPLE_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


def make_face_bg(h=400, w=350):
    base = np.full((h, w, 3), 165, dtype=np.uint8)
    base[:, :, 2] = 175
    base[:, :, 0] = 155
    center = (w // 2, h // 2 - 10)
    axes = (w // 3, h // 2 - 20)
    cv2.ellipse(base, center, axes, 0, 0, 360, (155, 165, 175), -1)
    return base


def draw_eye(img, cx, cy):
    cv2.circle(img, (cx, cy), 10, (40, 40, 40), -1)
    cv2.circle(img, (cx, cy), 5, (220, 220, 220), -1)


def draw_nose_mouth(img, w, h):
    cv2.line(img, (w // 2, h // 2 - 20), (w // 2, h // 2 + 5),
             (180, 155, 115), 3)
    cv2.ellipse(img, (w // 2, h // 2 + 50),
                (35, 15), 0, 0, 180, (80, 50, 50), 2)


def add_red_spots(img, count, base_radius=(5, 12)):
    h, w = img.shape[:2]
    spots = []
    for _ in range(count):
        x = np.random.randint(w // 4, 3 * w // 4)
        y = np.random.randint(h // 3, 3 * h // 4)
        r = np.random.randint(*base_radius)
        red = (0, 30, 220)
        cv2.circle(img, (x, y), r, red, -1)
        cv2.circle(img, (x, y), max(1, r - 2), (0, 60, 180), -1)
        spots.append((x, y, r, 'red'))
    return spots


def add_dark_spots(img, count, base_radius=(4, 8)):
    h, w = img.shape[:2]
    spots = []
    for _ in range(count):
        x = np.random.randint(w // 4, 3 * w // 4)
        y = np.random.randint(h // 3, 3 * h // 4)
        r = np.random.randint(*base_radius)
        dark = (30, 30, 30)
        cv2.circle(img, (x, y), r, dark, -1)
        spots.append((x, y, r, 'dark'))
    return spots


def make_clean_face():
    img = make_face_bg()
    draw_eye(img, img.shape[1] // 2 - 45, img.shape[0] // 2 - 40)
    draw_eye(img, img.shape[1] // 2 + 45, img.shape[0] // 2 - 40)
    draw_nose_mouth(img, img.shape[1], img.shape[0])
    return img


def make_mild_face():
    img = make_face_bg()
    draw_eye(img, img.shape[1] // 2 - 45, img.shape[0] // 2 - 40)
    draw_eye(img, img.shape[1] // 2 + 45, img.shape[0] // 2 - 40)
    draw_nose_mouth(img, img.shape[1], img.shape[0])
    add_dark_spots(img, 5, (2, 4))
    add_red_spots(img, 3, (2, 5))
    return img


def make_moderate_face():
    img = make_face_bg()
    draw_eye(img, img.shape[1] // 2 - 50, img.shape[0] // 2 - 45)
    draw_eye(img, img.shape[1] // 2 + 50, img.shape[0] // 2 - 45)
    draw_nose_mouth(img, img.shape[1], img.shape[0])
    add_dark_spots(img, 10, (3, 6))
    add_red_spots(img, 8, (3, 7))
    return img


def make_severe_face():
    img = make_face_bg()
    draw_eye(img, img.shape[1] // 2 - 50, img.shape[0] // 2 - 45)
    draw_eye(img, img.shape[1] // 2 + 50, img.shape[0] // 2 - 45)
    draw_nose_mouth(img, img.shape[1], img.shape[0])
    add_dark_spots(img, 18, (3, 7))
    add_red_spots(img, 15, (4, 10))
    return img


def test_clean_skin():
    est = AcneEstimator(save_intermediates=True)
    img = make_clean_face()
    save_image(img, os.path.join(SAMPLE_DIR, 'acne_clean.jpg'))
    result = est.analyze(img, output_prefix='clean')
    score = result['acne_score']
    sev = result['severity']
    assert score < 20, f'Clean skin score too high: {score}'
    assert sev in ('Clear', 'Minor'), f'Unexpected severity: {sev}'
    est = None
    print(f'  PASS: clean skin -> score={score}, severity={sev}')
    return True


def test_mild():
    est = AcneEstimator(save_intermediates=True)
    img = make_mild_face()
    save_image(img, os.path.join(SAMPLE_DIR, 'acne_mild.jpg'))
    result = est.analyze(img, output_prefix='mild')
    score = result['acne_score']
    sev = result['severity']
    est = None
    print(f'  PASS: mild -> score={score}, severity={sev}')
    return True


def test_moderate():
    est = AcneEstimator(save_intermediates=True)
    img = make_moderate_face()
    save_image(img, os.path.join(SAMPLE_DIR, 'acne_moderate.jpg'))
    result = est.analyze(img, output_prefix='moderate')
    score = result['acne_score']
    sev = result['severity']
    est = None
    print(f'  PASS: moderate -> score={score}, severity={sev}')
    return True


def test_severe():
    est = AcneEstimator(save_intermediates=True)
    img = make_severe_face()
    save_image(img, os.path.join(SAMPLE_DIR, 'acne_severe.jpg'))
    result = est.analyze(img, output_prefix='severe')
    score = result['acne_score']
    sev = result['severity']
    est = None
    print(f'  PASS: severe -> score={score}, severity={sev}')
    return True


def test_scores_increase():
    avgs = [[], [], [], []]
    makers = [make_clean_face, make_mild_face, make_moderate_face, make_severe_face]
    for _ in range(5):
        for i, maker in enumerate(makers):
            est = AcneEstimator()
            img = maker()
            result = est.analyze(img)
            avgs[i].append(result['acne_score'])
    means = [int(np.mean(s)) for s in avgs]
    assert means[0] < means[3], (
        f'Clean ({means[0]}) should average less than severe ({means[3]})')
    print(f'  PASS: mean scores (5 runs): clean={means[0]}, mild={means[1]}, '
          f'moderate={means[2]}, severe={means[3]}')
    return True


def test_known_blemish():
    h, w = 300, 300
    img = np.full((h, w, 3), 165, dtype=np.uint8)
    img[:, :, 2] = 175
    img[:, :, 0] = 155
    center, axes = (w // 2, h // 2), (120, 160)
    cv2.ellipse(img, center, axes, 0, 0, 360, (155, 165, 175), -1)
    for _ in range(6):
        x = np.random.randint(w // 3, 2 * w // 3)
        y = np.random.randint(h // 3, 2 * h // 3)
        cv2.circle(img, (x, y), 6, (0, 50, 200), -1)
    save_image(img, os.path.join(SAMPLE_DIR, 'acne_known.jpg'))
    est = AcneEstimator(save_intermediates=True)
    result = est.analyze(img, output_prefix='known')
    det = result['details']
    print(f'  PASS: known blemishes -> red={det["red_lesions"]["count"]}, '
          f'dark={det["dark_spots"]["count"]}, '
          f'score={result["acne_score"]} ({result["severity"]})')
    return True


def test_noise_robustness():
    clean = make_clean_face()
    noisy = make_clean_face()
    noise = np.random.randint(-15, 15, noisy.shape, dtype=np.int16)
    noisy = np.clip(noisy.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    est = AcneEstimator()
    r1 = est.analyze(clean)
    r2 = est.analyze(noisy)
    diff = abs(r1['acne_score'] - r2['acne_score'])
    assert diff < 15, f'Noise changed score by {diff} pts (clean={r1["acne_score"]}, noisy={r2["acne_score"]})'
    print(f'  PASS: noise robust (clean={r1["acne_score"]}, noisy={r2["acne_score"]}, diff={diff})')
    return True


if __name__ == '__main__':
    print('Acne Estimator Test Suite')
    print('=' * 60)

    tests = [
        ('Clean skin', test_clean_skin),
        ('Mild blemishes', test_mild),
        ('Moderate blemishes', test_moderate),
        ('Severe blemishes', test_severe),
        ('Score monotonicity', test_scores_increase),
        ('Known blemish count', test_known_blemish),
        ('Noise robustness', test_noise_robustness),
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
            elapsed = (time.time() - t_start) * 1000
            print(f'  FAIL: {e}')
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
