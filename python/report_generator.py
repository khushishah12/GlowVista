import sys
import json
from io import BytesIO

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle,
    HRFlowable,
)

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

RATING_LABELS = ['Excellent', 'Good', 'Fair', 'Poor', 'Very Poor']


def score_to_rating(score):
    thresholds = [90, 75, 50, 25, 0]
    for i, th in enumerate(thresholds):
        if score >= th:
            return RATING_LABELS[i]
    return 'Very Poor'


def score_to_severity(score):
    for threshold, band in SEVERITY_BANDS:
        if score >= threshold:
            return band
    return 'severe'


def generate_recommendations(acne, dark_circles, tone):
    recs = []
    area_labels = {'acne': 'Acne Management', 'dark_circles': 'Under-Eye Care', 'tone_uniformity': 'Skin Tone'}
    tips_map = {'acne': ACNE_TIPS, 'dark_circles': DARK_CIRCLE_TIPS, 'tone_uniformity': TONE_TIPS}
    scores_map = {'acne': acne, 'dark_circles': dark_circles, 'tone_uniformity': tone}

    for area in ['acne', 'dark_circles', 'tone_uniformity']:
        s = scores_map[area]
        sv = score_to_severity(s)
        prio = 'high' if s < 40 else ('medium' if s < 60 else 'low')
        if prio != 'low':
            recs.append({
                'area': area_labels[area],
                'priority': prio,
                'severity': sv,
                'tip': tips_map[area][sv],
            })

    if not recs:
        recs.append({
            'area': 'General',
            'priority': 'low',
            'severity': 'minimal',
            'tip': 'Your skin is in great condition. Maintain your current routine with sunscreen and hydration.',
        })
    return recs


def generate_report(data):
    buf = BytesIO()

    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        topMargin=20*mm, bottomMargin=20*mm,
        leftMargin=20*mm, rightMargin=20*mm,
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle('BrandTitle', parent=styles['Title'],
        fontSize=22, textColor=colors.HexColor('#4f46e5'), spaceAfter=4*mm,
        alignment=TA_CENTER))
    styles.add(ParagraphStyle('SubBrand', parent=styles['Normal'],
        fontSize=10, textColor=colors.grey, alignment=TA_CENTER, spaceAfter=10*mm))
    styles.add(ParagraphStyle('SectionHeader', parent=styles['Heading2'],
        fontSize=14, textColor=colors.HexColor('#1e293b'), spaceBefore=6*mm, spaceAfter=4*mm))
    styles.add(ParagraphStyle('FieldLabel', parent=styles['Normal'],
        fontSize=10, textColor=colors.HexColor('#64748b')))
    styles.add(ParagraphStyle('FieldValue', parent=styles['Normal'],
        fontSize=11, textColor=colors.HexColor('#0f172a')))
    styles.add(ParagraphStyle('RecTitle', parent=styles['Normal'],
        fontSize=11, textColor=colors.HexColor('#1e293b'), spaceBefore=3*mm))
    styles.add(ParagraphStyle('RecBody', parent=styles['Normal'],
        fontSize=10, textColor=colors.HexColor('#334155'), spaceAfter=3*mm,
        leftIndent=8*mm))
    styles.add(ParagraphStyle('Footer', parent=styles['Normal'],
        fontSize=8, textColor=colors.HexColor('#94a3b8'), alignment=TA_CENTER))

    story = []

    story.append(Paragraph('GlowVista', styles['BrandTitle']))
    story.append(Paragraph('Skin Analysis Report', styles['SubBrand']))
    story.append(HRFlowable(width='100%', thickness=0.5, color=colors.HexColor('#e2e8f0')))
    story.append(Spacer(1, 4*mm))

    user_info_data = [
        [Paragraph('<b>User</b>', styles['FieldLabel']),
         Paragraph(data.get('user_name', '—'), styles['FieldValue'])],
        [Paragraph('<b>Date</b>', styles['FieldLabel']),
         Paragraph(data.get('analysis_date', '—'), styles['FieldValue'])],
    ]
    t = Table(user_info_data, colWidths=[40*mm, 120*mm])
    t.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
    ]))
    story.append(t)
    story.append(Spacer(1, 4*mm))

    photo_path = data.get('image_path')
    if photo_path:
        try:
            img = Image(photo_path, width=140*mm, height=105*mm)
            story.append(img)
        except Exception:
            story.append(Paragraph('<i>Photo unavailable</i>', styles['FieldLabel']))
    else:
        story.append(Paragraph('<i>No photo captured</i>', styles['FieldLabel']))
    story.append(Spacer(1, 6*mm))

    story.append(Paragraph('Analysis Scores', styles['SectionHeader']))
    story.append(HRFlowable(width='100%', thickness=0.5, color=colors.HexColor('#e2e8f0')))
    story.append(Spacer(1, 3*mm))

    score_map = {
        'Skin Score': (data.get('skin_score'), '#4f46e5'),
        'Acne Score': (data.get('acne_score'), '#16a34a'),
        'Dark Circle Score': (data.get('darkcircle_score'), '#d97706'),
    }

    score_rows = [
        [Paragraph('<b>Metric</b>', styles['FieldLabel']),
         Paragraph('<b>Score</b>', styles['FieldLabel']),
         Paragraph('<b>Rating</b>', styles['FieldLabel'])],
    ]
    color_map = {'Excellent': '#16a34a', 'Good': '#2563eb', 'Fair': '#ca8a04', 'Poor': '#ea580c', 'Very Poor': '#dc2626'}
    for label, (val, _) in score_map.items():
        if val is None:
            continue
        rating = score_to_rating(val)
        rc = color_map.get(rating, '#64748b')
        score_rows.append([
            Paragraph(label, styles['FieldValue']),
            Paragraph(f'{val}/100', styles['FieldValue']),
            Paragraph(f'<font color="{rc}"><b>{rating}</b></font>', styles['FieldValue']),
        ])

    score_rows.append([
        Paragraph('Skin Tone', styles['FieldValue']),
        Paragraph(data.get('skin_tone', '—'), styles['FieldValue']),
        Paragraph('', styles['FieldValue']),
    ])

    score_table = Table(score_rows, colWidths=[60*mm, 45*mm, 55*mm])
    score_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('ALIGN', (1, 0), (2, -1), 'CENTER'),
    ]))
    story.append(score_table)
    story.append(Spacer(1, 6*mm))

    story.append(Paragraph('Recommendations', styles['SectionHeader']))
    story.append(HRFlowable(width='100%', thickness=0.5, color=colors.HexColor('#e2e8f0')))
    story.append(Spacer(1, 3*mm))

    acne = data.get('acne_score', 100)
    dark = data.get('darkcircle_score', 100)
    tone = data.get('tone_uniformity', 100)
    recs = generate_recommendations(acne, dark, tone)

    if recs:
        for rec in recs:
            prio_map = {
                'high': '<font color="#dc2626"><b>!</b></font>',
                'medium': '<font color="#d97706"><b>!</b></font>',
                'low': '<font color="#16a34a"><b>!</b></font>',
            }
            symbol = prio_map.get(rec['priority'], '')
            title = f'{symbol} <b>{rec["area"]}</b>  <i>({rec["severity"]})</i>'
            story.append(Paragraph(title, styles['RecTitle']))
            story.append(Paragraph(rec['tip'], styles['RecBody']))
    else:
        story.append(Paragraph('No specific recommendations at this time.', styles['RecBody']))

    story.append(Spacer(1, 10*mm))
    story.append(HRFlowable(width='100%', thickness=0.5, color=colors.HexColor('#e2e8f0')))
    story.append(Spacer(1, 3*mm))
    story.append(Paragraph(
        'Report generated by GlowVista \u2014 Your personal skin analysis companion',
        styles['Footer']
    ))

    doc.build(story)
    pdf_bytes = buf.getvalue()
    buf.close()
    return pdf_bytes


if __name__ == '__main__':
    input_data = json.loads(sys.stdin.read())
    pdf = generate_report(input_data)
    sys.stdout.buffer.write(pdf)
