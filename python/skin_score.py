WEIGHTS = {
    'acne': 0.40,
    'dark_circles': 0.30,
    'tone_uniformity': 0.30,
}

RATINGS = [
    (90, 'Excellent'),
    (75, 'Good'),
    (50, 'Fair'),
    (25, 'Poor'),
    (0, 'Very Poor'),
]


SEVERITY_BANDS = [
    (80, 'minimal'),
    (60, 'mild'),
    (40, 'moderate'),
    (20, 'significant'),
    (0, 'severe'),
]


ACNE_TIPS = {
    'minimal': 'Your skin shows minimal blemishes. Maintain your current routine with gentle cleansing and non-comedogenic moisturizer.',
    'mild': 'Occasional breakouts detected. Consider using salicylic acid cleanser 2-3 times per week and avoid touching your face.',
    'moderate': 'Moderate acne activity. Add a benzoyl peroxide spot treatment and replace pillowcases twice weekly. Consult a dermatologist if persistent.',
    'significant': 'Significant acne detected. Consider a consistent routine with benzoyl peroxide wash, oil-free moisturizer, and professional consultation.',
    'severe': 'Severe acne detected. Professional dermatological consultation strongly recommended. Avoid picking or squeezing lesions.',
}

DARK_CIRCLE_TIPS = {
    'minimal': 'Minimal dark circles. Maintain sleep hygiene and stay hydrated to keep under-eyes bright.',
    'mild': 'Mild dark circles detected. Improve sleep duration, apply caffeine-based eye cream, and stay hydrated.',
    'moderate': 'Moderate dark circles. Use vitamin C or retinol eye cream at night, get 7-8 hours of sleep, and apply cold compresses in the morning.',
    'significant': 'Significant dark circles. Try a consistent routine with hyaluronic acid eye cream, adequate sleep, and reduced screen time before bed.',
    'severe': 'Severe dark circles. Consider using a dedicated eye cream with peptides or vitamin K, prioritize sleep, and consult a dermatologist.',
}

TONE_TIPS = {
    'minimal': 'Excellent skin tone uniformity. Continue regular sunscreen use (SPF 30+) to maintain even tone.',
    'mild': 'Slight unevenness detected. Apply vitamin C serum in the morning and use SPF 50 sunscreen daily.',
    'moderate': 'Moderate unevenness. Add a gentle AHA or niacinamide serum to your routine and always wear broad-spectrum sunscreen.',
    'significant': 'Significant unevenness. Try a consistent routine with niacinamide, vitamin C, and daily SPF 50. Consider professional consultation for persistent discoloration.',
    'severe': 'Severe unevenness. Use a targeted brightening routine with azelaic acid or kojic acid, daily SPF 50, and consult a dermatologist.',
}


def _score_to_rating(score):
    for threshold, label in RATINGS:
        if score >= threshold:
            return label
    return 'Very Poor'


def _score_to_severity_band(score):
    for threshold, band in SEVERITY_BANDS:
        if score >= threshold:
            return band
    return 'severe'


def _calculate_score(acne, dark_circles, tone):
    return round(
        acne * WEIGHTS['acne']
        + dark_circles * WEIGHTS['dark_circles']
        + tone * WEIGHTS['tone_uniformity']
    )


def _generate_recommendations(acne, dark_circles, tone):
    recs = []
    if acne < 60:
        recs.append({
            'area': 'acne',
            'priority': 'high' if acne < 40 else 'medium',
            'message': 'Focus on acne management to improve overall skin health.',
        })
    if dark_circles < 60:
        recs.append({
            'area': 'dark_circles',
            'priority': 'high' if dark_circles < 40 else 'medium',
            'message': 'Address under-eye concerns with targeted eye care.',
        })
    if tone < 60:
        recs.append({
            'area': 'tone_uniformity',
            'priority': 'high' if tone < 40 else 'medium',
            'message': 'Work on evening skin tone with brightening ingredients.',
        })
    if len(recs) == 0:
        recs.append({
            'area': 'general',
            'priority': 'low',
            'message': 'Your skin is in great condition. Maintain your current routine.',
        })
    return recs


def _generate_improvements(acne, dark_circles, tone):
    return {
        'acne': {
            'score': acne,
            'severity': _score_to_severity_band(acne),
            'suggestion': ACNE_TIPS[_score_to_severity_band(acne)],
        },
        'dark_circles': {
            'score': dark_circles,
            'severity': _score_to_severity_band(dark_circles),
            'suggestion': DARK_CIRCLE_TIPS[_score_to_severity_band(dark_circles)],
        },
        'skin_tone_uniformity': {
            'score': tone,
            'severity': _score_to_severity_band(tone),
            'suggestion': TONE_TIPS[_score_to_severity_band(tone)],
        },
    }


class SkinScoreEngine:
    def calculate(self, acne_score=None, dark_circle_score=None,
                  skin_tone_uniformity=None):
        if acne_score is None or dark_circle_score is None or skin_tone_uniformity is None:
            raise ValueError(
                'acne_score, dark_circle_score, and skin_tone_uniformity are required'
            )

        acne = max(0, min(100, int(round(acne_score))))
        dark = max(0, min(100, int(round(dark_circle_score))))
        tone = max(0, min(100, int(round(skin_tone_uniformity))))

        score = _calculate_score(acne, dark, tone)
        rating = _score_to_rating(score)

        return {
            'skin_score': score,
            'rating': rating,
            'inputs': {
                'acne_score': acne,
                'dark_circle_score': dark,
                'tone_uniformity': tone,
            },
            'weights': dict(WEIGHTS),
            'formula': 'score = acne\u00d70.40 + dark_circles\u00d70.30 + tone_uniformity\u00d70.30',
            'recommendations': _generate_recommendations(acne, dark, tone),
            'improvement_suggestions': _generate_improvements(acne, dark, tone),
        }

    def calculate_from_analysis(self, analysis_result):
        acne = analysis_result.get('acne_score')
        dark = analysis_result.get('dark_circle_score')
        tone = analysis_result.get('skin_tone_uniformity')
        return self.calculate(
            acne_score=acne,
            dark_circle_score=dark,
            skin_tone_uniformity=tone,
        )

    def process_file(self, input_data):
        return self.calculate(
            acne_score=input_data.get('acne_score'),
            dark_circle_score=input_data.get('dark_circle_score'),
            skin_tone_uniformity=input_data.get('skin_tone_uniformity'),
        )
