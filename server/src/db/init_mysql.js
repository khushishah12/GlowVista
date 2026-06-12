const mysql = require('mysql2/promise');
const fs = require('fs');
const path = require('path');

async function init() {
  const connection = await mysql.createConnection({
    host: 'localhost',
    user: 'root',
    password: 'Khushi@01',
    multipleStatements: true
  });

  console.log('Connected to MySQL.');

  // Drop and recreate
  await connection.query('DROP DATABASE IF EXISTS skin_analysis');
  console.log('Dropped existing database.');

  const schema = fs.readFileSync(path.resolve(__dirname, 'schema_mysql.sql'), 'utf8');
  await connection.query(schema);
  console.log('Created database and tables.');

  const seed = fs.readFileSync(path.resolve(__dirname, 'seed_mysql.sql'), 'utf8');
  await connection.query(seed);
  console.log('Seeded data.');

  // Verify
  const [users] = await connection.query('SELECT COUNT(*) AS cnt FROM skin_analysis.users');
  const [analyses] = await connection.query('SELECT COUNT(*) AS cnt FROM skin_analysis.analysis_history');
  const [reports] = await connection.query('SELECT COUNT(*) AS cnt FROM skin_analysis.reports');
  console.log(`Verification: ${users[0].cnt} users, ${analyses[0].cnt} analyses, ${reports[0].cnt} reports.`);

  await connection.end();
}

init().catch(err => {
  console.error('Error:', err.message);
  process.exit(1);
});
