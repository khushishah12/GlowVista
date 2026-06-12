const pool = require('../config/db');

const Analysis = {
  async create(data) {
    const { userId, analysisDate, skinScore, acneScore, darkcircleScore, skinTone, imagePath, notes } = data;
    const [existing] = await pool.query(
      'SELECT id FROM analysis_history WHERE user_id = ? AND analysis_date = ?',
      [userId, analysisDate]
    );
    if (existing.length > 0) {
      await pool.query(
        `UPDATE analysis_history
         SET skin_score = ?, acne_score = ?, darkcircle_score = ?, skin_tone = ?, image_path = ?, notes = ?
         WHERE user_id = ? AND analysis_date = ?`,
        [skinScore, acneScore, darkcircleScore, skinTone, imagePath, notes || '', userId, analysisDate]
      );
      return existing[0].id;
    }
    const [result] = await pool.query(
      `INSERT INTO analysis_history
        (user_id, analysis_date, skin_score, acne_score, darkcircle_score, skin_tone, image_path, notes)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?)`,
      [userId, analysisDate, skinScore, acneScore, darkcircleScore, skinTone, imagePath, notes || '']
    );
    return result.insertId;
  },

  async findById(id) {
    const [rows] = await pool.query(
      'SELECT * FROM analysis_history WHERE id = ?',
      [id]
    );
    return rows[0] || null;
  },

  async findByUserId(userId, page = 1, limit = 10) {
    const offset = (page - 1) * limit;
    const [rows] = await pool.query(
      'SELECT * FROM analysis_history WHERE user_id = ? ORDER BY analysis_date DESC LIMIT ? OFFSET ?',
      [userId, limit, offset]
    );
    const [[{ total }]] = await pool.query(
      'SELECT COUNT(*) AS total FROM analysis_history WHERE user_id = ?',
      [userId]
    );
    return { rows, total };
  },

  async getProgress(userId, days = 30) {
    const [rows] = await pool.query(
      `SELECT analysis_date, skin_score, acne_score, darkcircle_score
       FROM analysis_history
       WHERE user_id = ? AND analysis_date >= DATE_SUB(CURDATE(), INTERVAL ? DAY)
       ORDER BY analysis_date ASC`,
      [userId, days]
    );
    return rows;
  },

  async getTrends(userId, days = 30) {
    const [rows] = await pool.query(
      `SELECT
         YEARWEEK(analysis_date) AS week_key,
         MIN(analysis_date) AS week_start,
         ROUND(AVG(skin_score)) AS avg_skin_score,
         ROUND(AVG(acne_score)) AS avg_acne_score,
         ROUND(AVG(darkcircle_score)) AS avg_darkcircle_score
       FROM analysis_history
       WHERE user_id = ? AND analysis_date >= DATE_SUB(CURDATE(), INTERVAL ? DAY)
       GROUP BY week_key
       ORDER BY week_start ASC`,
      [userId, days]
    );
    const count = rows.length;
    return { weeks: rows, count };
  },

  async getImprovement(userId, days = 30) {
    const [rows] = await pool.query(
      `SELECT
         analysis_date, skin_score, acne_score, darkcircle_score
       FROM analysis_history
       WHERE user_id = ? AND analysis_date >= DATE_SUB(CURDATE(), INTERVAL ? DAY)
       ORDER BY analysis_date ASC`,
      [userId, days]
    );
    if (rows.length < 2) {
      return {
        skin_score: 0, acne_score: 0, darkcircle_score: 0,
        enough_data: false, record_count: rows.length,
      };
    }
    const mid = Math.floor(rows.length / 2);
    const first = rows.slice(0, mid);
    const second = rows.slice(mid);
    const avg = (arr, key) => arr.reduce((s, r) => s + r[key], 0) / arr.length;
    const pct = (prev, curr) => {
      if (prev === 0) return curr > 0 ? 100 : 0;
      return Math.round(((curr - prev) / prev) * 100);
    };
    return {
      skin_score: pct(avg(first, 'skin_score'), avg(second, 'skin_score')),
      acne_score: pct(avg(first, 'acne_score'), avg(second, 'acne_score')),
      darkcircle_score: pct(avg(first, 'darkcircle_score'), avg(second, 'darkcircle_score')),
      enough_data: true,
      record_count: rows.length,
      first_period: {
        label: `${rows[0].analysis_date} — ${rows[mid - 1].analysis_date}`,
        avg_skin: Math.round(avg(first, 'skin_score')),
        avg_acne: Math.round(avg(first, 'acne_score')),
        avg_dark: Math.round(avg(first, 'darkcircle_score')),
      },
      second_period: {
        label: `${rows[mid].analysis_date} — ${rows[rows.length - 1].analysis_date}`,
        avg_skin: Math.round(avg(second, 'skin_score')),
        avg_acne: Math.round(avg(second, 'acne_score')),
        avg_dark: Math.round(avg(second, 'darkcircle_score')),
      },
    };
  },

  async getAdjacentCompare(userId, analysisId) {
    const [target] = await pool.query(
      `SELECT id, analysis_date, skin_score, acne_score, darkcircle_score, skin_tone
       FROM analysis_history
       WHERE user_id = ? AND id = ?`,
      [userId, analysisId]
    );
    if (target.length === 0) {
      return { comparable: false, count: 0 };
    }
    const current = target[0];
    const [prev] = await pool.query(
      `SELECT id, analysis_date, skin_score, acne_score, darkcircle_score, skin_tone
       FROM analysis_history
       WHERE user_id = ? AND (analysis_date < ? OR (analysis_date = ? AND id < ?))
       ORDER BY analysis_date DESC, id DESC
       LIMIT 1`,
      [userId, current.analysis_date, current.analysis_date, current.id]
    );
    if (prev.length === 0) {
      return { comparable: false, count: 1, current };
    }
    const earlier = prev[0];
    const diff = (a, b) => Math.round(a - b);
    const pct = (a, b) => {
      if (b === 0) return a > 0 ? 100 : 0;
      return Math.round(((a - b) / b) * 100);
    };
    return {
      comparable: true,
      count: 2,
      latest: {
        id: current.id,
        date: current.analysis_date,
        skin_score: current.skin_score,
        acne_score: current.acne_score,
        darkcircle_score: current.darkcircle_score,
        skin_tone: current.skin_tone,
      },
      previous: {
        id: earlier.id,
        date: earlier.analysis_date,
        skin_score: earlier.skin_score,
        acne_score: earlier.acne_score,
        darkcircle_score: earlier.darkcircle_score,
        skin_tone: earlier.skin_tone,
      },
      change: {
        skin_score: diff(current.skin_score, earlier.skin_score),
        acne_score: diff(current.acne_score, earlier.acne_score),
        darkcircle_score: diff(current.darkcircle_score, earlier.darkcircle_score),
      },
      pct_change: {
        skin_score: pct(current.skin_score, earlier.skin_score),
        acne_score: pct(current.acne_score, earlier.acne_score),
        darkcircle_score: pct(current.darkcircle_score, earlier.darkcircle_score),
      },
    };
  },

  async getLatestCompare(userId) {
    const [rows] = await pool.query(
      `SELECT id, analysis_date, skin_score, acne_score, darkcircle_score, skin_tone
       FROM analysis_history
       WHERE user_id = ?
       ORDER BY analysis_date DESC
       LIMIT 2`,
      [userId]
    );
    if (rows.length < 2) {
      return { comparable: false, count: rows.length };
    }
    const [latest, previous] = rows;
    const diff = (a, b) => Math.round(a - b);
    const pct = (a, b) => {
      if (b === 0) return a > 0 ? 100 : 0;
      return Math.round(((a - b) / b) * 100);
    };
    return {
      comparable: true,
      count: 2,
      latest: {
        id: latest.id,
        date: latest.analysis_date,
        skin_score: latest.skin_score,
        acne_score: latest.acne_score,
        darkcircle_score: latest.darkcircle_score,
        skin_tone: latest.skin_tone,
      },
      previous: {
        id: previous.id,
        date: previous.analysis_date,
        skin_score: previous.skin_score,
        acne_score: previous.acne_score,
        darkcircle_score: previous.darkcircle_score,
        skin_tone: previous.skin_tone,
      },
      change: {
        skin_score: diff(latest.skin_score, previous.skin_score),
        acne_score: diff(latest.acne_score, previous.acne_score),
        darkcircle_score: diff(latest.darkcircle_score, previous.darkcircle_score),
      },
      pct_change: {
        skin_score: pct(latest.skin_score, previous.skin_score),
        acne_score: pct(latest.acne_score, previous.acne_score),
        darkcircle_score: pct(latest.darkcircle_score, previous.darkcircle_score),
      },
    };
  },

  async getComparison(userId, period1Days = 7, period2Days = 7) {
    const [rows] = await pool.query(
      `SELECT
         analysis_date, skin_score, acne_score, darkcircle_score,
         CASE
           WHEN analysis_date >= DATE_SUB(CURDATE(), INTERVAL ? DAY) THEN 'recent'
           WHEN analysis_date >= DATE_SUB(CURDATE(), INTERVAL ? DAY) THEN 'previous'
         END AS period
       FROM analysis_history
       WHERE user_id = ?
         AND analysis_date >= DATE_SUB(CURDATE(), INTERVAL ? DAY)
       ORDER BY analysis_date ASC`,
      [period1Days, period1Days + period2Days, userId, period1Days + period2Days]
    );
    const recent = rows.filter(r => r.period === 'recent');
    const previous = rows.filter(r => r.period === 'previous');
    const avg = (arr, key) =>
      arr.length ? Math.round(arr.reduce((s, r) => s + r[key], 0) / arr.length) : 0;
    const diff = (recent, previous) => recent - previous;
    return {
      recent: {
        days: period1Days,
        records: recent.length,
        avg_skin: avg(recent, 'skin_score'),
        avg_acne: avg(recent, 'acne_score'),
        avg_dark: avg(recent, 'darkcircle_score'),
      },
      previous: {
        days: period2Days,
        records: previous.length,
        avg_skin: avg(previous, 'skin_score'),
        avg_acne: avg(previous, 'acne_score'),
        avg_dark: avg(previous, 'darkcircle_score'),
      },
      change: {
        skin_score: diff(avg(recent, 'skin_score'), avg(previous, 'skin_score')),
        acne_score: diff(avg(recent, 'acne_score'), avg(previous, 'acne_score')),
        darkcircle_score: diff(avg(recent, 'darkcircle_score'), avg(previous, 'darkcircle_score')),
      },
    };
  },
};

module.exports = Analysis;
