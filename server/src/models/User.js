const pool = require('../config/db');

const User = {
  async findByUsername(username) {
    const [rows] = await pool.query(
      'SELECT id, username, password_hash, created_at, updated_at FROM users WHERE username = ?',
      [username]
    );
    return rows[0] || null;
  },

  async findById(id) {
    const [rows] = await pool.query(
      'SELECT id, username, created_at, updated_at FROM users WHERE id = ?',
      [id]
    );
    return rows[0] || null;
  },

  async create(username, passwordHash) {
    const [result] = await pool.query(
      'INSERT INTO users (username, password_hash) VALUES (?, ?)',
      [username, passwordHash]
    );
    return result.insertId;
  },

  async count() {
    const [rows] = await pool.query('SELECT COUNT(*) AS cnt FROM users');
    return rows[0].cnt;
  }
};

module.exports = User;
