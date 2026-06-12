const Database = require('better-sqlite3');
const path = require('path');

const db = new Database(path.resolve(__dirname, '..', '..', 'data', 'skin_analysis.db'));

console.log('=== TABLES ===');
const tables = db.prepare("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").all();
tables.forEach(r => console.log('  ' + r.name));

console.log('\n=== INDEXES ===');
const indexes = db.prepare("SELECT name FROM sqlite_master WHERE type='index' AND name NOT LIKE 'sqlite_%' ORDER BY name").all();
indexes.forEach(r => console.log('  ' + r.name));

console.log('\n=== USERS ===');
const users = db.prepare('SELECT id, username, created_at FROM users').all();
console.table(users);

console.log('\n=== ANALYSIS HISTORY ===');
const analyses = db.prepare('SELECT id, user_id, analysis_date, skin_score, acne_score, darkcircle_score, skin_tone FROM analysis_history').all();
console.table(analyses);

console.log('\n=== REPORTS ===');
const reports = db.prepare('SELECT id, user_id, analysis_id, pdf_path, created_at FROM reports').all();
console.table(reports);

console.log('\n=== SCHEMA SQL ===');
const ddl = db.prepare("SELECT sql FROM sqlite_master WHERE type='table' AND sql IS NOT NULL").all();
ddl.forEach(r => console.log(r.sql + '\n'));

db.close();
