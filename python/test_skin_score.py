import os
import sys
import time
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from skin_score import (
    SkinScoreEngine,
    WEIGHTS,
    RATINGS,
    _score_to_rating,
    _score_to_severity_band,
    _calculate_score,
    _generate_recommendations,
    _generate_improvements,
)


def test_weights_sum_to_one():
    total = sum(WEIGHTS.values())
    assert abs(total - 1.0) < 0.001, f'Weights sum to {total}, expected 1.0'
    print(f'  PASS: weights sum to {total}')
    return True


def test_rating_thresholds():
    engine = SkinScoreEngine()
    cases = [
        (95, 'Excellent'),
        (90, 'Excellent'),
        (89, 'Good'),
        (75, 'Good'),
        (74, 'Fair'),
        (50, 'Fair'),
        (49, 'Poor'),
        (25, 'Poor'),
        (24, 'Very Poor'),
        (0, 'Very Poor'),
    ]
    for score, expected in cases:
        got = _score_to_rating(score)
        assert got == expected, f'{score} -> {got}, expected {expected}'
    print(f'  PASS: all {len(cases)} rating thresholds correct')
    return True


def test_severity_bands():
    cases = [
        (100, 'minimal'),
        (80, 'minimal'),
        (79, 'mild'),
        (60, 'mild'),
        (59, 'moderate'),
        (40, 'moderate'),
        (39, 'significant'),
        (20, 'significant'),
        (19, 'severe'),
        (0, 'severe'),
    ]
    for score, expected in cases:
        got = _score_to_severity_band(score)
        assert got == expected, f'{score} -> {got}, expected {expected}'
    print(f'  PASS: all {len(cases)} severity bands correct')
    return True


def test_calculate_score_perfect():
    engine = SkinScoreEngine()
    result = engine.calculate(acne_score=100, dark_circle_score=100,
                              skin_tone_uniformity=100)
    assert result['skin_score'] == 100
    assert result['rating'] == 'Excellent'
    print(f'  PASS: perfect scores -> {result["skin_score"]} / {result["rating"]}')
    return True


def test_calculate_score_zero():
    engine = SkinScoreEngine()
    result = engine.calculate(acne_score=0, dark_circle_score=0,
                              skin_tone_uniformity=0)
    assert result['skin_score'] == 0
    assert result['rating'] == 'Very Poor'
    print(f'  PASS: zero scores -> {result["skin_score"]} / {result["rating"]}')
    return True


def test_calculate_score_weighted():
    result = _calculate_score(100, 100, 0)
    expected = round(100 * 0.40 + 100 * 0.30 + 0 * 0.30)
    assert result == expected, f'Got {result}, expected {expected}'
    print(f'  PASS: weighted calculation correct -> {result}')
    return True


def test_calculate_score_realistic():
    engine = SkinScoreEngine()
    result = engine.calculate(acne_score=70, dark_circle_score=85,
                              skin_tone_uniformity=90)
    expected = round(70 * 0.40 + 85 * 0.30 + 90 * 0.30)
    assert result['skin_score'] == expected
    assert result['rating'] == 'Good'
    print(f'  PASS: realistic scores -> {result["skin_score"]} / {result["rating"]}')
    return True


def test_clamps_out_of_range():
    engine = SkinScoreEngine()
    result = engine.calculate(acne_score=150, dark_circle_score=-10,
                              skin_tone_uniformity=50)
    assert 0 <= result['inputs']['acne_score'] <= 100
    assert 0 <= result['inputs']['dark_circle_score'] <= 100
    assert result['skin_score'] >= 0
    print(f'  PASS: out-of-range clamped -> acne={result["inputs"]["acne_score"]}, '
          f'dark={result["inputs"]["dark_circle_score"]}')
    return True


def test_recommendations_all_good():
    recs = _generate_recommendations(85, 90, 95)
    assert len(recs) == 1
    assert recs[0]['area'] == 'general'
    assert recs[0]['priority'] == 'low'
    print(f'  PASS: all good -> {len(recs)} recommendation (general maintenance)')
    return True


def test_recommendations_low_acne():
    recs = _generate_recommendations(30, 80, 85)
    areas = [r['area'] for r in recs]
    assert 'acne' in areas
    assert 'dark_circles' not in areas
    assert 'tone_uniformity' not in areas
    acne_rec = [r for r in recs if r['area'] == 'acne'][0]
    assert acne_rec['priority'] == 'high'
    print(f'  PASS: low acne -> high priority recommendation generated')
    return True


def test_recommendations_multiple():
    recs = _generate_recommendations(40, 55, 70)
    areas = [r['area'] for r in recs]
    assert 'acne' in areas
    assert 'dark_circles' in areas
    assert 'tone_uniformity' not in areas
    print(f'  PASS: multiple recommendations -> {areas}')
    return True


def test_improvements_structure():
    imp = _generate_improvements(50, 60, 70)
    assert 'acne' in imp
    assert 'dark_circles' in imp
    assert 'skin_tone_uniformity' in imp
    for key in ['acne', 'dark_circles', 'skin_tone_uniformity']:
        entry = imp[key]
        assert 'score' in entry
        assert 'severity' in entry
        assert 'suggestion' in entry
        assert isinstance(entry['suggestion'], str)
        assert len(entry['suggestion']) > 0
    print(f'  PASS: all 3 improvement entries have score/severity/suggestion')
    return True


def test_improvements_severity_matches():
    imp = _generate_improvements(15, 50, 90)
    assert imp['acne']['severity'] == 'severe'
    assert imp['dark_circles']['severity'] == 'moderate'
    assert imp['skin_tone_uniformity']['severity'] == 'minimal'
    print(f'  PASS: severity bands match scores -> '
          f'{imp["acne"]["severity"]}, {imp["dark_circles"]["severity"]}, '
          f'{imp["skin_tone_uniformity"]["severity"]}')
    return True


def test_improvements_suggestions_vary_by_severity():
    imp_low = _generate_improvements(10, 10, 10)
    imp_high = _generate_improvements(90, 90, 90)
    assert imp_low['acne']['suggestion'] != imp_high['acne']['suggestion']
    assert 'dermatological' in imp_low['acne']['suggestion'].lower()
    assert 'maintain' in imp_high['acne']['suggestion'].lower()
    print(f'  PASS: low-severity suggests dermatological consult ({imp_low["acne"]["severity"]}), '
          f'high-severity suggests maintenance ({imp_high["acne"]["severity"]})')
    return True


def test_missing_inputs_raise():
    engine = SkinScoreEngine()
    try:
        engine.calculate(acne_score=50, dark_circle_score=50)
        assert False, 'Should have raised ValueError'
    except ValueError:
        pass
    try:
        engine.calculate()
        assert False, 'Should have raised ValueError'
    except ValueError:
        pass
    print(f'  PASS: missing inputs raise ValueError')
    return True


def test_calculate_from_analysis():
    engine = SkinScoreEngine()
    analysis = {
        'acne_score': 75,
        'dark_circle_score': 80,
        'skin_tone_uniformity': 85,
    }
    result = engine.calculate_from_analysis(analysis)
    expected = round(75 * 0.40 + 80 * 0.30 + 85 * 0.30)
    assert result['skin_score'] == expected
    assert 'recommendations' in result
    assert 'improvement_suggestions' in result
    print(f'  PASS: from analysis dict -> score={result["skin_score"]}')
    return True


def test_rating_distribution():
    engine = SkinScoreEngine()
    cases = [
        (95, 95, 95, 'Excellent'),
        (80, 80, 80, 'Good'),
        (60, 60, 60, 'Fair'),
        (35, 35, 35, 'Poor'),
        (10, 10, 10, 'Very Poor'),
    ]
    for a, d, t, expected_rating in cases:
        result = engine.calculate(acne_score=a, dark_circle_score=d,
                                  skin_tone_uniformity=t)
        assert result['rating'] == expected_rating, \
            f'({a},{d},{t}) -> {result["rating"]}, expected {expected_rating}'
    print(f'  PASS: all {len(cases)} rating tiers correct')
    return True


def test_output_serializable():
    engine = SkinScoreEngine()
    result = engine.calculate(acne_score=72, dark_circle_score=68,
                              skin_tone_uniformity=90)
    dumped = json.dumps(result)
    loaded = json.loads(dumped)
    assert loaded['skin_score'] == result['skin_score']
    assert loaded['rating'] == result['rating']
    assert len(loaded['recommendations']) == len(result['recommendations'])
    print(f'  PASS: output is JSON-serializable -> {len(dumped)} bytes')
    return True


if __name__ == '__main__':
    print('Skin Score Engine Test Suite')
    print('=' * 60)

    tests = [
        ('Weights sum to 1', test_weights_sum_to_one),
        ('Rating thresholds', test_rating_thresholds),
        ('Severity bands', test_severity_bands),
        ('Perfect scores', test_calculate_score_perfect),
        ('Zero scores', test_calculate_score_zero),
        ('Weighted calculation', test_calculate_score_weighted),
        ('Realistic scores', test_calculate_score_realistic),
        ('Clamps out-of-range inputs', test_clamps_out_of_range),
        ('Recommendations all good', test_recommendations_all_good),
        ('Recommendations low acne', test_recommendations_low_acne),
        ('Recommendations multiple areas', test_recommendations_multiple),
        ('Improvements structure', test_improvements_structure),
        ('Improvements severity matches', test_improvements_severity_matches),
        ('Improvements vary by severity', test_improvements_suggestions_vary_by_severity),
        ('Missing inputs raise error', test_missing_inputs_raise),
        ('Calculate from analysis dict', test_calculate_from_analysis),
        ('Rating distribution', test_rating_distribution),
        ('JSON serializable', test_output_serializable),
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
