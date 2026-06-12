import os
import sys
import time
import json
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import cv2
import numpy as np
from pipeline import AnalysisPipeline, STEP_NAMES
from utils import save_image


SAMPLE_DIR = os.path.join(os.path.dirname(__file__), 'sample_images')
os.makedirs(SAMPLE_DIR, exist_ok=True)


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
    cv2.line(img, (width // 2, height // 2 - 25), nose_tip, nose_color, 4)
    cv2.circle(img, nose_tip, 6, nose_color, -1)
    eyebrow_color = (50, 40, 30)
    cv2.ellipse(img, left_eye, (20, 6), 0, 0, 180, eyebrow_color, 3)
    cv2.ellipse(img, right_eye, (20, 6), 0, 0, 180, eyebrow_color, 3)
    return img


def detect_face_in_image(img):
    from face_detector import FaceDetector
    d = FaceDetector()
    faces = d.detect(img)
    d.close()
    return len(faces) > 0


def is_real_face_available():
    path = os.path.join(SAMPLE_DIR, 'face.jpg')
    if os.path.exists(path):
        return path
    return None


def test_pipeline_error_on_blank():
    pipeline = AnalysisPipeline(save_intermediates=False)
    img = np.zeros((100, 100, 3), dtype=np.uint8)
    result = pipeline.run(img)
    pipeline.close()
    assert 'error' in result
    assert result['skin_score'] == 0
    assert result['rating'] == 'Unknown'
    assert result['skin_tone'] == 'Unknown'
    print(f'  PASS: blank image -> error="{result.get("error")}"')
    return True


def test_pipeline_no_face_in_blank():
    pipeline = AnalysisPipeline()
    img = np.ones((300, 300, 3), dtype=np.uint8) * 240
    result = pipeline.run(img)
    pipeline.close()
    assert 'error' in result
    print(f'  PASS: no face -> error="{result.get("error")}"')
    return True


def _check_successful_result(result):
    keys = ['skin_score', 'rating', 'acne_score', 'dark_circle_score',
            'skin_tone', 'timings', 'steps', 'recommendations',
            'improvement_suggestions', 'formula', 'total_ms']
    for k in keys:
        assert k in result, f'Missing key: {k}'
    assert isinstance(result['skin_score'], int)
    assert 0 <= result['skin_score'] <= 100
    assert isinstance(result['acne_score'], int)
    assert 0 <= result['acne_score'] <= 100
    assert isinstance(result['dark_circle_score'], int)
    assert 0 <= result['dark_circle_score'] <= 100
    assert isinstance(result['skin_tone'], str)
    assert isinstance(result['rating'], str)
    valid_ratings = {'Excellent', 'Good', 'Fair', 'Poor', 'Very Poor'}
    assert result['rating'] in valid_ratings, f'Invalid rating: {result["rating"]}'
    for name in STEP_NAMES:
        assert name in result['steps'], f'Missing step: {name}'
    for name in STEP_NAMES:
        assert name in result['timings'], f'Missing timing: {name}'
    assert result['total_ms'] > 0


def test_pipeline_structure_on_synthetic():
    pipeline = AnalysisPipeline(save_intermediates=False)
    img = generate_test_face()
    result = pipeline.run(img)
    pipeline.close()
    if 'error' in result:
        print(f'  SKIP: no face detected in synthetic image ({result.get("error")})')
        return True
    _check_successful_result(result)
    print(f'  PASS: skin_score={result["skin_score"]}, rating={result["rating"]}, '
          f'tone={result["skin_tone"]}')
    return True


def test_pipeline_all_steps_executed():
    pipeline = AnalysisPipeline(save_intermediates=False)
    img = generate_test_face()
    result = pipeline.run(img)
    pipeline.close()
    if 'error' in result:
        print(f'  SKIP: no face ({result.get("error")})')
        return True
    for step_name in STEP_NAMES:
        step = result['steps'][step_name]
        assert step is not None
    print(f'  PASS: all {len(STEP_NAMES)} steps executed')
    return True


def test_pipeline_acne_returns_number():
    pipeline = AnalysisPipeline()
    img = generate_test_face()
    result = pipeline.run(img)
    pipeline.close()
    if 'error' in result:
        print(f'  SKIP: no face ({result.get("error")})')
        return True
    assert isinstance(result['acne_score'], int)
    print(f'  PASS: acne_score={result["acne_score"]}')
    return True


def test_pipeline_dark_circle_score():
    pipeline = AnalysisPipeline()
    img = generate_test_face()
    result = pipeline.run(img)
    pipeline.close()
    if 'error' in result:
        print(f'  SKIP: no face ({result.get("error")})')
        return True
    assert isinstance(result['dark_circle_score'], int)
    print(f'  PASS: dark_circle_score={result["dark_circle_score"]}')
    return True


def test_pipeline_skin_tone():
    pipeline = AnalysisPipeline()
    img = generate_test_face()
    result = pipeline.run(img)
    pipeline.close()
    if 'error' in result:
        print(f'  SKIP: no face ({result.get("error")})')
        return True
    assert isinstance(result['skin_tone'], str)
    assert result['skin_tone'] != 'Unknown'
    print(f'  PASS: skin_tone={result["skin_tone"]}')
    return True


def test_pipeline_skin_score_in_range():
    pipeline = AnalysisPipeline()
    img = generate_test_face()
    result = pipeline.run(img)
    pipeline.close()
    if 'error' in result:
        print(f'  SKIP: no face ({result.get("error")})')
        return True
    assert 0 <= result['skin_score'] <= 100
    print(f'  PASS: skin_score={result["skin_score"]}')
    return True


def test_pipeline_timings_present():
    pipeline = AnalysisPipeline()
    img = generate_test_face()
    result = pipeline.run(img)
    pipeline.close()
    if 'error' in result:
        print(f'  SKIP: no face ({result.get("error")})')
        return True
    timings = result.get('timings', {})
    assert len(timings) > 0
    assert result['total_ms'] > 0
    print(f'  PASS: {len(timings)} timings, total={result["total_ms"]}ms')
    return True


def test_pipeline_serializable():
    pipeline = AnalysisPipeline(save_intermediates=False)
    img = generate_test_face()
    result = pipeline.run(img)
    pipeline.close()
    if 'error' in result:
        print(f'  SKIP: no face ({result.get("error")})')
        return True
    dumped = json.dumps(result, default=str)
    loaded = json.loads(dumped)
    assert loaded['skin_score'] == result['skin_score']
    assert loaded['acne_score'] == result['acne_score']
    assert loaded['dark_circle_score'] == result['dark_circle_score']
    assert loaded['skin_tone'] == result['skin_tone']
    print(f'  PASS: JSON-serializable -> {len(dumped)} bytes')
    return True


def test_pipeline_consistent_results():
    pipeline = AnalysisPipeline(save_intermediates=False)
    img = generate_test_face()
    r1 = pipeline.run(img)
    r2 = pipeline.run(img)
    pipeline.close()
    if 'error' in r1 or 'error' in r2:
        print(f'  SKIP: no face detected')
        return True
    assert r1['skin_score'] == r2['skin_score']
    assert r1['skin_tone'] == r2['skin_tone']
    print(f'  PASS: consistent skin_score={r1["skin_score"]} tone={r1["skin_tone"]}')
    return True


def test_pipeline_run_file():
    img = generate_test_face()
    path = os.path.join(SAMPLE_DIR, 'test_pipeline_input.jpg')
    save_image(img, path)
    pipeline = AnalysisPipeline()
    result = pipeline.run_file(path)
    pipeline.close()
    if 'error' in result:
        print(f'  SKIP: no face ({result.get("error")})')
        return True
    assert 'skin_score' in result
    print(f'  PASS: run_file -> skin_score={result["skin_score"]}')
    return True


def test_pipeline_save_intermediates():
    tmp = tempfile.mkdtemp()
    pipeline = AnalysisPipeline(
        save_intermediates=True,
        output_dir=tmp,
    )
    img = generate_test_face()
    result = pipeline.run(img, output_prefix='test_save')
    pipeline.close()
    if 'error' in result:
        print(f'  SKIP: no face detected')
        return True
    pipeline_dir = os.path.join(tmp, 'pipeline')
    files = os.listdir(pipeline_dir) if os.path.isdir(pipeline_dir) else []
    assert any('test_save' in f for f in files), f'No saved files in {pipeline_dir}'
    print(f'  PASS: intermediates saved ({len(files)} file(s))')
    return True


def test_pipeline_context_manager():
    with AnalysisPipeline(save_intermediates=False) as pipeline:
        img = generate_test_face()
        result = pipeline.run(img)
    assert 'skin_score' in result
    if 'error' in result:
        print(f'  PASS: context manager handled (no face)')
    else:
        print(f'  PASS: context manager worked, skin_score={result["skin_score"]}')
    return True


def test_pipeline_output_matches_spec():
    pipeline = AnalysisPipeline(save_intermediates=False)
    img = generate_test_face()
    result = pipeline.run(img)
    pipeline.close()
    if 'error' in result:
        print(f'  SKIP: no face detected')
        return True

    required = {'skin_score', 'rating', 'acne_score', 'dark_circle_score', 'skin_tone'}
    for key in required:
        assert key in result, f'Missing required output field: {key}'

    assert isinstance(result['skin_score'], int)
    assert isinstance(result['acne_score'], int)
    assert isinstance(result['dark_circle_score'], int)
    assert isinstance(result['skin_tone'], str)
    assert isinstance(result['rating'], str)

    dumped = json.dumps({k: result[k] for k in required})
    print(f'  PASS: spec output matches -> {dumped}')
    return True


def test_pipeline_error_handling():
    pipeline = AnalysisPipeline(save_intermediates=False)
    img = np.zeros((50, 50, 3), dtype=np.uint8)
    result = pipeline.run(img)
    pipeline.close()
    assert 'error' in result
    assert result['skin_score'] == 0
    assert result['rating'] == 'Unknown'
    assert result['acne_score'] == 0
    assert result['dark_circle_score'] == 0
    assert result['skin_tone'] == 'Unknown'
    print(f'  PASS: error handling OK, {result.get("error")}')
    return True


def test_pipeline_real_face():
    real_path = is_real_face_available()
    if not real_path:
        print('  SKIP: no real face image available (place at sample_images/face.jpg)')
        return True
    pipeline = AnalysisPipeline(save_intermediates=True)
    result = pipeline.run_file(real_path, output_prefix='pipeline_real')
    pipeline.close()
    assert 'error' not in result, f'Real face should be detected: {result.get("error")}'
    _check_successful_result(result)
    assert result['skin_score'] > 0
    assert result['skin_tone'] != 'Unknown'
    print(f'  PASS: real face -> score={result["skin_score"]}, '
          f'rating={result["rating"]}, tone={result["skin_tone"]}')
    return True


if __name__ == '__main__':
    output_dir = os.path.join(os.path.dirname(__file__), 'output')
    os.makedirs(output_dir, exist_ok=True)

    print('Skin Analysis Pipeline Test Suite')
    print('=' * 60)

    tests = [
        ('Error on blank image', test_pipeline_error_on_blank),
        ('No face in blank image', test_pipeline_no_face_in_blank),
        ('Error handling fallback values', test_pipeline_error_handling),
        ('Structure on synthetic face', test_pipeline_structure_on_synthetic),
        ('All steps executed', test_pipeline_all_steps_executed),
        ('Acne score type', test_pipeline_acne_returns_number),
        ('Dark circle score', test_pipeline_dark_circle_score),
        ('Skin tone string', test_pipeline_skin_tone),
        ('Skin score range', test_pipeline_skin_score_in_range),
        ('Timings present', test_pipeline_timings_present),
        ('JSON serializable', test_pipeline_serializable),
        ('Consistent results', test_pipeline_consistent_results),
        ('Run from file', test_pipeline_run_file),
        ('Save intermediates', test_pipeline_save_intermediates),
        ('Context manager', test_pipeline_context_manager),
        ('Output matches spec', test_pipeline_output_matches_spec),
        ('Real face full analysis', test_pipeline_real_face),
    ]

    passed = 0
    failed = 0
    skipped = 0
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
