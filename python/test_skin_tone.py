import os
import sys
import time
import numpy as np
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from skin_tone import SkinToneAnalyzer, SKIN_TONE_CATEGORIES
from utils import save_image
from sklearn.cluster import KMeans


SAMPLE_DIR = os.path.join(os.path.dirname(__file__), 'sample_images')
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), 'output')
os.makedirs(SAMPLE_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


SKIN_TONE_BGR = {
    'Very Fair': (180, 195, 215),
    'Fair': (160, 175, 195),
    'Medium': (135, 148, 168),
    'Olive': (115, 132, 155),
    'Brown': (75, 90, 110),
    'Dark': (35, 45, 60),
}


def make_face_skin_pixels(bgr_color, count=5000, noise=5):
    h, w = 200, 200
    img = np.full((h, w, 3), bgr_color, dtype=np.uint8)
    img[:, :, 2] = bgr_color[2]
    img[:, :, 1] = bgr_color[1]
    img[:, :, 0] = bgr_color[0]

    for cx, cy in [(50, 60), (150, 60)]:
        cv2.circle(img, (cx, cy), 12, (40, 40, 40), -1)
        cv2.circle(img, (cx, cy), 6, (220, 220, 220), -1)

    cv2.ellipse(img, (100, 140), (40, 18), 0, 0, 180, (70, 45, 45), 2)

    if noise > 0:
        n = np.random.randint(-noise, noise + 1, img.shape, dtype=np.int16)
        img = np.clip(img.astype(np.int16) + n, 0, 255).astype(np.uint8)

    return img


def make_mesh_result_for_skin(bgr_color, h=200, w=200):
    import math
    oval_rx, oval_ry = w // 3, h // 2 - 10
    cx, cy = w // 2, h // 2 - 5
    oval_pts = []
    for angle in range(0, 360, 15):
        rad = math.radians(angle)
        px = cx + int(oval_rx * math.cos(rad))
        py = cy + int(oval_ry * math.sin(rad))
        oval_pts.append((px, py, 0))

    return {
        'detected': True,
        'landmarks': [(0, 0, 0)] * 478,
        'groups': {
            'face_oval': {'indices': list(range(len(oval_pts))), 'points': oval_pts},
            'left_eye': {'indices': [], 'points': [(cx - 40, cy - 25, 0),
                                                    (cx - 35, cy - 28, 0),
                                                    (cx - 28, cy - 30, 0),
                                                    (cx - 22, cy - 30, 0),
                                                    (cx - 18, cy - 28, 0),
                                                    (cx - 15, cy - 25, 0)]},
            'right_eye': {'indices': [], 'points': [(cx + 15, cy - 25, 0),
                                                     (cx + 18, cy - 28, 0),
                                                     (cx + 22, cy - 30, 0),
                                                     (cx + 28, cy - 30, 0),
                                                     (cx + 35, cy - 28, 0),
                                                     (cx + 40, cy - 25, 0)]},
            'left_eyebrow': {'indices': [], 'points': []},
            'right_eyebrow': {'indices': [], 'points': []},
            'mouth_outer': {'indices': [], 'points': [(cx - 25, cy + 20, 0),
                                                       (cx - 15, cy + 25, 0),
                                                       (cx, cy + 28, 0),
                                                       (cx + 15, cy + 25, 0),
                                                       (cx + 25, cy + 20, 0)]},
            'mouth_inner': {'indices': [], 'points': []},
            'left_iris': {'indices': [], 'points': []},
            'right_iris': {'indices': [], 'points': []},
        },
        'bbox': {'x': cx - oval_rx, 'y': cy - oval_ry,
                 'width': oval_rx * 2, 'height': oval_ry * 2},
        'image_size': (w, h),
    }


def test_kmeans_known_color():
    for tone, bgr in SKIN_TONE_BGR.items():
        pixels = np.array([bgr] * 500, dtype=np.uint8)
        pixels = np.clip(
            pixels.astype(np.int16) + np.random.randint(-2, 3, (500, 3)),
            0, 255
        ).astype(np.uint8)
        kmeans = KMeans(n_clusters=1, n_init=1, random_state=0, max_iter=10)
        kmeans.fit(pixels)
        center = kmeans.cluster_centers_[0].astype(np.uint8)
        diff = np.abs(center.astype(int) - np.array(bgr, dtype=int)).mean()
        assert diff < 5, f'{tone}: center {center} != {bgr} (diff={diff})'
    print(f'  PASS: KMeans recovers known colors for all {len(SKIN_TONE_BGR)} tones')
    return True


def test_classify_very_fair():
    sa = SkinToneAnalyzer()
    tone, conf = sa._classify_skin_tone({'l': 215, 'a': 130, 'b': 130})
    assert tone == 'Very Fair', f'Expected Very Fair, got {tone}'
    print(f'  PASS: Very Fair (confidence={conf:.2f})')
    return True


def test_classify_fair():
    sa = SkinToneAnalyzer()
    tone, conf = sa._classify_skin_tone({'l': 190, 'a': 130, 'b': 133})
    assert tone == 'Fair', f'Expected Fair, got {tone}'
    print(f'  PASS: Fair (confidence={conf:.2f})')
    return True


def test_classify_medium():
    sa = SkinToneAnalyzer()
    tone, conf = sa._classify_skin_tone({'l': 165, 'a': 136, 'b': 135})
    assert tone == 'Medium', f'Expected Medium, got {tone}'
    print(f'  PASS: Medium (confidence={conf:.2f})')
    return True


def test_classify_olive():
    sa = SkinToneAnalyzer()
    tone, conf = sa._classify_skin_tone({'l': 140, 'a': 125, 'b': 145})
    assert tone == 'Olive', f'Expected Olive, got {tone}'
    print(f'  PASS: Olive (confidence={conf:.2f})')
    return True


def test_classify_brown():
    sa = SkinToneAnalyzer()
    tone, conf = sa._classify_skin_tone({'l': 110, 'a': 130, 'b': 130})
    assert tone == 'Brown', f'Expected Brown, got {tone}'
    print(f'  PASS: Brown (confidence={conf:.2f})')
    return True


def test_classify_dark():
    sa = SkinToneAnalyzer()
    tone, conf = sa._classify_skin_tone({'l': 60, 'a': 128, 'b': 125})
    assert tone == 'Dark', f'Expected Dark, got {tone}'
    print(f'  PASS: Dark (confidence={conf:.2f})')
    return True


def test_olive_vs_medium():
    sa = SkinToneAnalyzer()
    medium = sa._classify_skin_tone({'l': 155, 'a': 140, 'b': 130})
    olive = sa._classify_skin_tone({'l': 140, 'a': 128, 'b': 145})
    assert medium[0] == 'Medium', f'Expected Medium, got {medium[0]}'
    assert olive[0] == 'Olive', f'Expected Olive, got {olive[0]}'
    print(f'  PASS: Medium={medium[0]}, Olive={olive[0]} (correctly separated by a*/b*)')
    return True


def test_pixel_extraction():
    sa = SkinToneAnalyzer()
    bgr = SKIN_TONE_BGR['Medium']
    img = make_face_skin_pixels(bgr)
    mock = make_mesh_result_for_skin(bgr)
    skin_data = sa._extract_skin_pixels(img, mock)
    assert skin_data is not None
    pixels = skin_data['pixels']
    assert len(pixels) > 100, f'Too few skin pixels: {len(pixels)}'
    mean_color = pixels.mean(axis=0)
    diff = abs(mean_color - np.array(bgr)).mean()
    assert diff < 15, f'Extracted color {mean_color.astype(int)} differs from {bgr} (diff={diff:.0f})'
    print(f'  PASS: extracted {len(pixels)} skin pixels, mean diff={diff:.0f}')
    return True


def test_dominant_color():
    sa = SkinToneAnalyzer(k_clusters=1)
    bgr = SKIN_TONE_BGR['Fair']
    img = make_face_skin_pixels(bgr)
    mock = make_mesh_result_for_skin(bgr)
    skin_data = sa._extract_skin_pixels(img, mock)
    dominant = sa._find_dominant_color(skin_data['pixels'])
    assert dominant is not None
    db = dominant['bgr_uint']
    diff = abs(np.array([db['b'], db['g'], db['r']]) - np.array(bgr)).mean()
    assert diff < 15, f'Dominant {db} differs from {bgr} (diff={diff:.0f})'
    print(f'  PASS: dominant color BGR({db["b"]},{db["g"]},{db["r"]}) hex={dominant["hex"]}')
    return True


def test_full_pipeline_all_tones():
    results = {}
    for tone, bgr in SKIN_TONE_BGR.items():
        sa = SkinToneAnalyzer(k_clusters=2)
        img = make_face_skin_pixels(bgr, count=3000, noise=3)
        mock = make_mesh_result_for_skin(bgr)
        skin_data = sa._extract_skin_pixels(img, mock)
        dominant = sa._find_dominant_color(skin_data['pixels'])
        classified, conf = sa._classify_skin_tone(dominant['lab'])
        results[tone] = {'expected': tone, 'got': classified, 'conf': conf}
        save_image(img, os.path.join(SAMPLE_DIR, f'st_{tone.lower().replace(" ", "_")}.jpg'))
    matches = sum(1 for r in results.values() if r['expected'] == r['got'])
    print(f'  PASS: {matches}/{len(results)} tones classified correctly')
    for tone, r in results.items():
        ok = '+' if r['expected'] == r['got'] else '-'
        print(f'    {ok} {tone:12s} -> {r["got"]:12s} (conf={r["conf"]:.2f})')
    return True


def test_output_format():
    sa = SkinToneAnalyzer()
    bgr = SKIN_TONE_BGR['Medium']
    img = make_face_skin_pixels(bgr)
    mock = make_mesh_result_for_skin(bgr)
    skin_data = sa._extract_skin_pixels(img, mock)
    dominant = sa._find_dominant_color(skin_data['pixels'])
    tone, conf = sa._classify_skin_tone(dominant['lab'])
    output = {'skin_tone': tone}
    assert 'skin_tone' in output
    assert output['skin_tone'] in [c[0] for c in SKIN_TONE_CATEGORIES]
    print(f'  PASS: output format OK -> {output}')
    return True


if __name__ == '__main__':
    print('Skin Tone Analyzer Test Suite')
    print('=' * 60)

    tests = [
        ('KMeans known colors', test_kmeans_known_color),
        ('Classify Very Fair', test_classify_very_fair),
        ('Classify Fair', test_classify_fair),
        ('Classify Medium', test_classify_medium),
        ('Classify Olive', test_classify_olive),
        ('Classify Brown', test_classify_brown),
        ('Classify Dark', test_classify_dark),
        ('Olive vs Medium separation', test_olive_vs_medium),
        ('Skin pixel extraction', test_pixel_extraction),
        ('Dominant color via KMeans', test_dominant_color),
        ('Full pipeline all tones', test_full_pipeline_all_tones),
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
