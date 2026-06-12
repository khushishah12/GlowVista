const Database = require('better-sqlite3');
const path = require('path');
const fs = require('fs');

const DB_DIR = path.resolve(__dirname, '..', '..', 'data');
const DB_PATH = path.join(DB_DIR, 'skin_analysis.db');

// ensure data directory exists
if (!fs.existsSync(DB_DIR)) {
  fs.mkdirSync(DB_DIR, { recursive: true });
}

// remove existing db for clean init
if (fs.existsSync(DB_PATH)) {
  fs.unlinkSync(DB_PATH);
  console.log('Removed existing database.');
}

const db = new Database(DB_PATH);

// enable WAL and foreign keys
db.pragma('journal_mode = WAL');
db.pragma('foreign_keys = ON');

// read and execute schema
const schema = fs.readFileSync(path.resolve(__dirname, 'schema.sql'), 'utf8');
db.exec(schema);

console.log('Tables created successfully.');

// ─── Seed Data ────────────────────────────────────────────────

const insertUser = db.prepare(
  `INSERT INTO users (username, password_hash) VALUES (?, ?)`
);

const insertAnalysis = db.prepare(
  `INSERT INTO analysis_history
     (user_id, analysis_date, skin_score, acne_score, darkcircle_score, skin_tone, image_path, notes)
   VALUES (?, ?, ?, ?, ?, ?, ?, ?)`
);

const insertReport = db.prepare(
  `INSERT INTO reports (user_id, analysis_id, pdf_path) VALUES (?, ?, ?)`
);

const seed = db.transaction(() => {
  // Users
  insertUser.run('alice', '$2b$10$ABC123...');
  insertUser.run('bob', '$2b$10$DEF456...');
  console.log('Seeded 2 users.');

  // Alice's analyses (4 weeks)
  insertAnalysis.run(1, '2026-05-12', 58, 42, 51, 'fair',  'captures/1/20260512_090000.jpg', 'Starting baseline');
  insertAnalysis.run(1, '2026-05-19', 63, 50, 55, 'fair',  'captures/1/20260519_091500.jpg', 'Skincare routine week 1');
  insertAnalysis.run(1, '2026-05-26', 71, 61, 60, 'fair',  'captures/1/20260526_090030.jpg', 'Improvement visible');
  insertAnalysis.run(1, '2026-06-02', 78, 70, 66, 'fair',  'captures/1/20260602_090100.jpg', 'Consistent progress');

  // Bob's analyses (2 entries)
  insertAnalysis.run(2, '2026-05-20', 45, 30, 38, 'olive', 'captures/2/20260520_140000.jpg', 'First analysis');
  insertAnalysis.run(2, '2026-06-03', 52, 38, 44, 'olive', 'captures/2/20260603_141200.jpg', 'After starting treatment');

  console.log('Seeded 6 analysis records.');

  // Reports
  insertReport.run(1, 2, 'reports/1/report_2.pdf');
  insertReport.run(2, 5, 'reports/2/report_5.pdf');
  console.log('Seeded 2 reports.');
});

seed();

console.log(`\nDatabase created at: ${DB_PATH}`);

// verify
const userCount = db.prepare('SELECT COUNT(*) AS cnt FROM users').get();
const analysisCount = db.prepare('SELECT COUNT(*) AS cnt FROM analysis_history').get();
const reportCount = db.prepare('SELECT COUNT(*) AS cnt FROM reports').get();

console.log(`Verification: ${userCount.cnt} users, ${analysisCount.cnt} analyses, ${reportCount.cnt} reports.`);

db.close();
