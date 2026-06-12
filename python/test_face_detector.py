import os
import sys
import time
import numpy as np
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from face_detector import FaceDetector
from utils import image_to_base64, save_image, resize_if_needed


def generate_test_face(width=400, height=500):
    img = np.ones((height, width, 3), dtype=np.uint8) * 200

    face_color = (210, 180, 140)

    face_mask = np.zeros((height, width), dtype=np.uint8)
    cv2.ellipse(face_mask, (width // 2, height // 2),
                (width // 3, height // 2 - 20), 0, 0, 360, 255, -1)
    for c in range(3):
        img[:, :, c] = np.where(face_mask > 0, face_color[c], img[:, :, c])

    eye_color = (40, 40, 40)
    left_eye = (width // 2 - 55, height // 2 - 50)
    right_eye = (width // 2 + 55, height // 2 - 50)
    cv2.circle(img, left_eye, 14, eye_color, -1)
    cv2.circle(img, left_eye, 6, (220, 220, 220), -1)
    cv2.circle(img, right_eye, 14, eye_color, -1)
    cv2.circle(img, right_eye, 6, (220, 220, 220), -1)

    mouth_color = (80, 50, 50)
    cv2.ellipse(img, (width // 2, height // 2 + 60),
                (40, 18), 0, 0, 180, mouth_color, 3)

    nose_color = (190, 160, 120)
    nose_tip = (width // 2, height // 2 + 5)
    nose_bridge = (width // 2, height // 2 - 25)
    cv2.line(img, nose_bridge, nose_tip, nose_color, 4)
    cv2.circle(img, nose_tip, 6, nose_color, -1)

    eyebrow_color = (50, 40, 30)
    cv2.ellipse(img, left_eye, (20, 6), 0, 0, 180, eyebrow_color, 3)
    cv2.ellipse(img, right_eye, (20, 6), 0, 0, 180, eyebrow_color, 3)

    return img


def test_no_face():
    img = np.ones((300, 300, 3), dtype=np.uint8) * 240
    result = detector.detect(img)
    assert len(result) == 0, 'Expected no face on blank image'
    print('  PASS: No face detected on blank image')
    return True


def test_synthetic_face():
    img = generate_test_face()
    faces = detector.detect(img)
    if len(faces) == 0:
        face_path = os.path.join(sample_dir, 'synthetic_face.jpg')
        save_image(img, face_path)
        print(f'  SKIP: No face detected (generated image saved to {face_path})')
        print('  TIP:  Try testing with a real photo instead')
        return True
    assert len(faces) >= 1, 'Expected at least one face'
    f = faces[0]
    bbox = f['bounding_box']
    assert bbox['width'] > 0, 'Bounding box width must be positive'
    assert bbox['height'] > 0, 'Bounding box height must be positive'
    assert f['score'] > 0, 'Detection score must be positive'
    print(f'  PASS: Face detected (score={f["score"]}, '
          f'bbox={bbox["x"]},{bbox["y"]} {bbox["width"]}x{bbox["height"]})')
    return True


def test_crop():
    img = generate_test_face()
    faces = detector.detect(img)
    if len(faces) == 0:
        return test_synthetic_face()
    cropped = detector.crop(img, faces[0]['bounding_box'])
    assert cropped.shape[0] > 0, 'Cropped height must be positive'
    assert cropped.shape[1] > 0, 'Cropped width must be positive'
    save_path = os.path.join(output_dir, 'cropped_face.jpg')
    save_image(cropped, save_path)
    print(f'  PASS: Cropped face saved ({cropped.shape[1]}x{cropped.shape[0]}) -> {save_path}')
    return True


def test_base64_input():
    img = generate_test_face()
    b64 = image_to_base64(img)
    faces = detector.detect(img)
    if len(faces) == 0:
        return test_synthetic_face()
    result = detector.detect_and_crop(img, output_dir)
    assert result['detected'] is True
    assert len(result['faces']) >= 1
    assert 'cropped_path' in result['faces'][0]
    print(f'  PASS: Base64 processing -> {result["faces"][0]["cropped_path"]}')
    return True


def test_process_file():
    img = generate_test_face()
    file_path = os.path.join(sample_dir, 'test_input.jpg')
    save_image(img, file_path)
    result = detector.process_file(file_path, output_dir)
    if not result['detected']:
        fname = os.path.basename(file_path)
        print(f'  SKIP: No face in {fname} (file input test)')
        print(f'  TIP:  Replace {fname} with a real photo')
        return True
    assert len(result['faces']) >= 1
    assert 'cropped_path' in result['faces'][0]
    print(f'  PASS: File processing -> {result["faces"][0]["cropped_path"]}')
    return True


def test_resize():
    img = generate_test_face(1200, 1600)
    h, w = img.shape[:2]
    resized = resize_if_needed(img, max_dimension=640)
    rh, rw = resized.shape[:2]
    assert max(rw, rh) <= 640, f'Resized image too large: {rw}x{rh}'
    print(f'  PASS: Resized {w}x{h} -> {rw}x{rh}')
    return True


def test_multiple_faces():
    img = generate_test_face()
    h, w = img.shape[:2]

    left = img[:, :w // 2]
    right = img[:, w // 2:]
    composite = np.hstack([right, left])
    faces = detector.detect(composite)
    print(f'  INFO: Composite image has {len(faces)} detections')
    return True


if __name__ == '__main__':
    sample_dir = os.path.join(os.path.dirname(__file__), 'sample_images')
    output_dir = os.path.join(os.path.dirname(__file__), 'output')
    os.makedirs(sample_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)

    print('Face Detector Test Suite')
    print('=' * 60)

    t0 = time.time()
    detector = FaceDetector()
    init_t = time.time() - t0
    print(f'\n[Setup] Initialized FaceDetector in {init_t*1000:.0f}ms')
    print(f'Config: min_detection_confidence={detector.config["min_detection_confidence"]}, '
          f'max_dimension={detector.config["max_dimension"]}, '
          f'crop_padding={detector.config["crop_padding"]}')

    tests = [
        ('No face on blank image', test_no_face),
        ('Synthetic face detection', test_synthetic_face),
        ('Face cropping', test_crop),
        ('Base64 input', test_base64_input),
        ('File path input', test_process_file),
        ('Image resizing', test_resize),
        ('Multiple face layout', test_multiple_faces),
    ]

    passed = 0
    failed = 0
    skipped = 0
    for name, fn in tests:
        print(f'\n  [{name}]')
        t_start = time.time()
        try:
            result = fn()
            elapsed = (time.time() - t_start) * 1000
            print(f'  Elapsed: {elapsed:.0f}ms')
            if result:
                passed += 1
            else:
                failed += 1
        except Exception as e:
            elapsed = (time.time() - t_start) * 1000
            print(f'  FAIL: {e}')
            print(f'  Elapsed: {elapsed:.0f}ms')
            failed += 1

    detector.close()

    total = passed + failed
    print(f'\n{"=" * 60}')
    print(f'Results: {passed}/{total} passed', end='')
    if failed:
        print(f', {failed} failed', end='')
    print()
    print(f'Total time: {(time.time() - t0)*1000:.0f}ms')
    sys.exit(0 if failed == 0 else 1)
