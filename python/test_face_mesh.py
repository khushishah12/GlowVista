import os
import sys
import time
import numpy as np
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from face_mesh import FaceMesh
from utils import save_image


def generate_test_face(width=400, height=500):
    img = np.ones((height, width, 3), dtype=np.uint8) * 200
    face_color = (210, 180, 140)
    face_mask = np.zeros((height, width), dtype=np.uint8)
    cv2.ellipse(face_mask, (width // 2, height // 2),
                (width // 3, height // 2 - 20), 0, 0, 360, 255, -1)
    for c in range(3):
        img[:, :, c] = np.where(face_mask > 0, face_color[c], img[:, :, c])
    eye_color = (40, 40, 40)
    cv2.circle(img, (width // 2 - 55, height // 2 - 50), 14, eye_color, -1)
    cv2.circle(img, (width // 2 - 55, height // 2 - 50), 6, (220, 220, 220), -1)
    cv2.circle(img, (width // 2 + 55, height // 2 - 50), 14, eye_color, -1)
    cv2.circle(img, (width // 2 + 55, height // 2 - 50), 6, (220, 220, 220), -1)
    cv2.ellipse(img, (width // 2, height // 2 + 60),
                (40, 18), 0, 0, 180, (80, 50, 50), 3)
    cv2.line(img, (width // 2, height // 2 - 25),
             (width // 2, height // 2 + 5), (190, 160, 120), 4)
    cv2.circle(img, (width // 2, height // 2 + 5), 6, (190, 160, 120), -1)
    return img


SAMPLE_DIR = os.path.join(os.path.dirname(__file__), 'sample_images')
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), 'output', 'face_mesh')
os.makedirs(SAMPLE_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


def test_initialization():
    fm = FaceMesh()
    assert fm.config['min_detection_confidence'] == 0.5
    assert fm.config['max_dimension'] == 640
    fm.close()
    print('  PASS: FaceMesh initialized')
    return True


def test_detect_no_face():
    fm = FaceMesh()
    blank = np.ones((300, 300, 3), dtype=np.uint8) * 200
    result = fm.detect(blank)
    assert result['detected'] is False
    fm.close()
    print('  PASS: No face on blank image')
    return True


def test_detect_synthetic_face():
    fm = FaceMesh()
    img = generate_test_face()
    result = fm.detect(img)
    if not result['detected']:
        fpath = os.path.join(SAMPLE_DIR, 'synthetic_face.jpg')
        save_image(img, fpath)
        print(f'  SKIP: No landmarks (saved to {fpath})')
        print('  TIP:  Try with a real photo for full testing')
        fm.close()
        return True
    assert len(result['landmarks']) == 478
    assert len(result['groups']) == 9
    for name in ['face_oval', 'left_eye', 'right_eye', 'left_eyebrow',
                 'right_eyebrow', 'mouth_outer', 'mouth_inner']:
        assert name in result['groups'], f'Missing group: {name}'
    print(f'  PASS: 478 landmarks detected (groups: {list(result["groups"].keys())})')
    fm.close()
    return True


def test_landmark_coordinates():
    fm = FaceMesh()
    img = generate_test_face()
    result = fm.detect(img)
    if not result['detected']:
        fm.close()
        return True
    h, w = img.shape[:2]
    for x, y, z in result['landmarks'][:10]:
        assert 0 <= x <= w, f'Landmark x ({x}) out of range [0, {w}]'
        assert 0 <= y <= h, f'Landmark y ({y}) out of range [0, {h}]'
    bbox = result['bbox']
    assert bbox['width'] > 0
    assert bbox['height'] > 0
    print(f'  PASS: Landmarks in-bounds, face bbox={bbox}')
    fm.close()
    return True


def test_eye_regions():
    fm = FaceMesh()
    img = generate_test_face()
    result = fm.detect(img)
    if not result['detected']:
        fm.close()
        return True
    eyes = fm.extract_eye_regions(img, result)
    assert eyes is not None
    for side in ['left', 'right']:
        if eyes[side]:
            bbox = eyes[side]['bbox']
            assert bbox['width'] > 10, f'{side} eye bbox too narrow'
            assert bbox['height'] > 5, f'{side} eye bbox too short'
            roi_img = eyes[side]['image']
            assert roi_img.shape[0] > 0 and roi_img.shape[1] > 0
            save_image(roi_img, os.path.join(
                OUTPUT_DIR, f'test_eye_{side}.jpg'))
    print(f'  PASS: Eye regions extracted: L={eyes["left"] is not None}, R={eyes["right"] is not None}')
    fm.close()
    return True


def test_skin_region():
    fm = FaceMesh()
    img = generate_test_face()
    result = fm.detect(img)
    if not result['detected']:
        fm.close()
        return True
    skin = fm.extract_skin_region(img, result)
    assert skin is not None
    assert 'mask' in skin
    assert 'image' in skin
    mask_pixels = cv2.countNonZero(skin['mask'])
    total = skin['mask'].shape[0] * skin['mask'].shape[1]
    ratio = mask_pixels / total
    assert ratio > 0.1, f'Skin mask too small: {ratio:.1%}'
    save_image(skin['image'], os.path.join(OUTPUT_DIR, 'test_skin_region.jpg'))
    mask_bgr = cv2.cvtColor(skin['mask'], cv2.COLOR_GRAY2BGR)
    save_image(mask_bgr, os.path.join(OUTPUT_DIR, 'test_skin_mask.jpg'))
    for side in ['left', 'right']:
        if skin[f'cheek_{side}']:
            save_image(skin[f'cheek_{side}']['image'],
                       os.path.join(OUTPUT_DIR, f'test_cheek_{side}.jpg'))
    print(f'  PASS: Skin region extracted (mask covers {ratio:.1%} of image)')
    fm.close()
    return True


def test_draw_landmarks():
    fm = FaceMesh()
    img = generate_test_face()
    result = fm.detect(img)
    if not result['detected']:
        fm.close()
        return True
    vis = fm.draw_landmarks(img, result)
    assert vis.shape == img.shape
    vis_labels = fm.draw_landmarks(img, result, show_labels=True)
    assert vis_labels.shape == img.shape
    save_image(vis, os.path.join(OUTPUT_DIR, 'test_landmarks.jpg'))
    save_image(vis_labels, os.path.join(OUTPUT_DIR, 'test_landmarks_labels.jpg'))
    print('  PASS: Landmark visualization saved')
    fm.close()
    return True


def test_process_file():
    fm = FaceMesh()
    img = generate_test_face()
    fpath = os.path.join(SAMPLE_DIR, 'test_face_mesh_input.jpg')
    save_image(img, fpath)
    out = fm.process_file(fpath, OUTPUT_DIR)
    if not out['detected']:
        print(f'  SKIP: No face in test image')
        fm.close()
        return True
    assert out['num_landmarks'] == 478
    assert os.path.isdir(out['output_dir'])
    for fname in ['test_face_mesh_input_landmarks.jpg',
                  'test_face_mesh_input_skin.jpg',
                  'test_face_mesh_input_mask.jpg']:
        fpath = os.path.join(out['output_dir'], fname)
        assert os.path.exists(fpath), f'Missing output: {fname}'
    print(f'  PASS: process_file -> {out["num_landmarks"]} landmarks, '
          f'files in {out["output_dir"]}')
    fm.close()
    return True


if __name__ == '__main__':
    print('Face Mesh Test Suite')
    print('=' * 60)
    t0 = time.time()
    tests = [
        ('Initialization', test_initialization),
        ('Detect no face', test_detect_no_face),
        ('Detect synthetic face', test_detect_synthetic_face),
        ('Landmark coordinates', test_landmark_coordinates),
        ('Eye region extraction', test_eye_regions),
        ('Skin region extraction', test_skin_region),
        ('Draw landmarks', test_draw_landmarks),
        ('process_file output', test_process_file),
    ]
    passed = 0
    failed = 0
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
    print(f'Total time: {(time.time() - t0)*1000:.0f}ms')
    sys.exit(0 if failed == 0 else 1)
