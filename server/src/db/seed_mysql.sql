USE skin_analysis;

-- Users
INSERT INTO users (username, password_hash) VALUES
  ('alice', '$2b$10$ABC123...'),
  ('bob',   '$2b$10$DEF456...');

-- Analysis History
INSERT INTO analysis_history
  (user_id, analysis_date, skin_score, acne_score, darkcircle_score, skin_tone, image_path, notes)
VALUES
  (1, '2026-05-12', 58, 42, 51, 'fair',  'captures/1/20260512_090000.jpg', 'Starting baseline'),
  (1, '2026-05-19', 63, 50, 55, 'fair',  'captures/1/20260519_091500.jpg', 'Skincare routine week 1'),
  (1, '2026-05-26', 71, 61, 60, 'fair',  'captures/1/20260526_090030.jpg', 'Improvement visible'),
  (1, '2026-06-02', 78, 70, 66, 'fair',  'captures/1/20260602_090100.jpg', 'Consistent progress'),
  (2, '2026-05-20', 45, 30, 38, 'olive', 'captures/2/20260520_140000.jpg', 'First analysis'),
  (2, '2026-06-03', 52, 38, 44, 'olive', 'captures/2/20260603_141200.jpg', 'After starting treatment');

-- Reports
INSERT INTO reports (user_id, analysis_id, pdf_path) VALUES
  (1, 2, 'reports/1/report_2.pdf'),
  (2, 5, 'reports/2/report_5.pdf');
