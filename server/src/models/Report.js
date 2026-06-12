const pool = require('../config/db');

const Report = {
  async create(userId, analysisId, pdfPath) {
    const [result] = await pool.query(
      'INSERT INTO reports (user_id, analysis_id, pdf_path) VALUES (?, ?, ?)',
      [userId, analysisId, pdfPath]
    );
    return result.insertId;
  },

  async findById(id) {
    const [rows] = await pool.query(
      'SELECT * FROM reports WHERE id = ?',
      [id]
    );
    return rows[0] || null;
  },

  async findByUserId(userId) {
    const [rows] = await pool.query(
      'SELECT * FROM reports WHERE user_id = ? ORDER BY created_at DESC',
      [userId]
    );
    return rows;
  },

  async findByAnalysisId(analysisId) {
    const [rows] = await pool.query(
      'SELECT * FROM reports WHERE analysis_id = ?',
      [analysisId]
    );
    return rows[0] || null;
  }
};

module.exports = Report;
