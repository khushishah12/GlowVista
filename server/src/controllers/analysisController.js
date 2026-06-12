const path = require('path');
const { spawn } = require('child_process');
const Analysis = require('../models/Analysis');
const Report = require('../models/Report');
const User = require('../models/User');

const analysisController = {
  async analyzeImage(req, res, next) {
    try {
      if (!req.file) {
        return res.status(400).json({ error: 'Image file is required.' });
      }

      const imagePath = path.resolve(req.file.path);
      const scriptPath = path.resolve(__dirname, '..', '..', '..', 'python', 'analyze_cli.py');
      const pythonPath = process.env.PYTHON_PATH || 'python';

      const payload = JSON.stringify({ image_path: imagePath });
      const py = spawn(pythonPath, [scriptPath], { stdio: ['pipe', 'pipe', 'pipe'] });
      const chunks = [];

      py.stdout.on('data', (chunk) => chunks.push(chunk));

      py.stderr.on('data', (data) => {
        console.error('analyze stderr:', data.toString());
      });

      py.on('close', (code) => {
        if (code !== 0) {
          return res.status(500).json({ error: 'Image analysis failed.' });
        }
        try {
          const raw = Buffer.concat(chunks).toString();
          const result = JSON.parse(raw);
          res.json(result);
        } catch (parseErr) {
          console.error('Failed to parse analysis result:', parseErr);
          res.status(500).json({ error: 'Failed to parse analysis result.' });
        }
      });

      py.on('error', (err) => {
        console.error('Failed to spawn Python for analysis:', err);
        res.status(500).json({ error: 'Analysis engine unavailable.' });
      });

      py.stdin.write(payload);
      py.stdin.end();
    } catch (err) {
      next(err);
    }
  },

  async create(req, res, next) {
    try {
      if (!req.file) {
        return res.status(400).json({ error: 'Image file is required.' });
      }

      const { skinScore, acneScore, darkcircleScore, skinTone, notes } = req.body;

      if (!skinScore || !acneScore || !darkcircleScore || !skinTone) {
        return res.status(400).json({ error: 'skinScore, acneScore, darkcircleScore, and skinTone are required.' });
      }

      const analysisId = await Analysis.create({
        userId: req.user.id,
        analysisDate: new Date().toISOString().slice(0, 10),
        skinScore: parseInt(skinScore),
        acneScore: parseInt(acneScore),
        darkcircleScore: parseInt(darkcircleScore),
        skinTone,
        imagePath: req.file.path,
        notes
      });

      const analysis = await Analysis.findById(analysisId);
      res.status(201).json(analysis);
    } catch (err) {
      next(err);
    }
  },

  async getById(req, res, next) {
    try {
      const analysis = await Analysis.findById(req.params.id);
      if (!analysis) {
        return res.status(404).json({ error: 'Analysis not found.' });
      }
      if (analysis.user_id !== req.user.id) {
        return res.status(403).json({ error: 'Access denied.' });
      }
      res.json(analysis);
    } catch (err) {
      next(err);
    }
  },

  async getHistory(req, res, next) {
    try {
      const page = parseInt(req.query.page) || 1;
      const limit = parseInt(req.query.limit) || 10;
      const result = await Analysis.findByUserId(req.user.id, page, limit);
      res.json(result);
    } catch (err) {
      next(err);
    }
  },

  async getProgress(req, res, next) {
    try {
      const days = parseInt(req.query.days) || 30;
      const data = await Analysis.getProgress(req.user.id, days);
      res.json(data);
    } catch (err) {
      next(err);
    }
  },

  async getTrends(req, res, next) {
    try {
      const days = parseInt(req.query.days) || 30;
      const data = await Analysis.getTrends(req.user.id, days);
      res.json(data);
    } catch (err) {
      next(err);
    }
  },

  async getImprovement(req, res, next) {
    try {
      const days = parseInt(req.query.days) || 30;
      const data = await Analysis.getImprovement(req.user.id, days);
      res.json(data);
    } catch (err) {
      next(err);
    }
  },

  async getAdjacentCompare(req, res, next) {
    try {
      const data = await Analysis.getAdjacentCompare(req.user.id, req.params.id);
      res.json(data);
    } catch (err) {
      next(err);
    }
  },

  async getLatestCompare(req, res, next) {
    try {
      const data = await Analysis.getLatestCompare(req.user.id);
      res.json(data);
    } catch (err) {
      next(err);
    }
  },

  async getComparison(req, res, next) {
    try {
      const period1 = parseInt(req.query.period1) || 7;
      const period2 = parseInt(req.query.period2) || 7;
      const data = await Analysis.getComparison(req.user.id, period1, period2);
      res.json(data);
    } catch (err) {
      next(err);
    }
  },

  async generatePdf(req, res, next) {
    try {
      const analysis = await Analysis.findById(req.params.id);
      if (!analysis) {
        return res.status(404).json({ error: 'Analysis not found.' });
      }
      if (analysis.user_id !== req.user.id) {
        return res.status(403).json({ error: 'Access denied.' });
      }

      const user = await User.findById(req.user.id);
      const scriptPath = path.resolve(__dirname, '..', '..', '..', 'python', 'report_generator.py');
      const pythonPath = process.env.PYTHON_PATH || 'python';

      const payload = JSON.stringify({
        user_name: user?.username || 'User',
        analysis_date: analysis.analysis_date,
        image_path: analysis.image_path || '',
        skin_score: analysis.skin_score,
        acne_score: analysis.acne_score,
        darkcircle_score: analysis.darkcircle_score,
        skin_tone: analysis.skin_tone || '—',
        tone_uniformity: analysis.tone_uniformity || analysis.skin_score,
      });

      const py = spawn(pythonPath, [scriptPath], { stdio: ['pipe', 'pipe', 'pipe'] });
      const chunks = [];

      py.stdout.on('data', (chunk) => chunks.push(chunk));

      py.stderr.on('data', (data) => {
        console.error('PDF generator stderr:', data.toString());
      });

      py.on('close', (code) => {
        if (code !== 0) {
          return res.status(500).json({ error: 'PDF generation failed.' });
        }
        const pdf = Buffer.concat(chunks);
        res.set({
          'Content-Type': 'application/pdf',
          'Content-Disposition': `attachment; filename="glowvista_report_${analysis.id}.pdf"`,
          'Content-Length': pdf.length,
        });
        res.send(pdf);
      });

      py.on('error', (err) => {
        console.error('Failed to spawn Python:', err);
        res.status(500).json({ error: 'PDF generator unavailable.' });
      });

      py.stdin.write(payload);
      py.stdin.end();
    } catch (err) {
      next(err);
    }
  },

  async getImage(req, res, next) {
    try {
      const analysis = await Analysis.findById(req.params.id);
      if (!analysis) {
        return res.status(404).json({ error: 'Analysis not found.' });
      }
      if (analysis.user_id !== req.user.id) {
        return res.status(403).json({ error: 'Access denied.' });
      }
      res.sendFile(path.resolve(analysis.image_path));
    } catch (err) {
      next(err);
    }
  }
};

module.exports = analysisController;
