const path = require('path');
const Analysis = require('../models/Analysis');
const Report = require('../models/Report');

const reportController = {
  async list(req, res, next) {
    try {
      const reports = await Report.findByUserId(req.user.id);
      res.json(reports);
    } catch (err) {
      next(err);
    }
  },

  async downloadPdf(req, res, next) {
    try {
      const report = await Report.findById(req.params.id);
      if (!report) {
        return res.status(404).json({ error: 'Report not found.' });
      }
      if (report.user_id !== req.user.id) {
        return res.status(403).json({ error: 'Access denied.' });
      }
      res.sendFile(path.resolve(report.pdf_path));
    } catch (err) {
      next(err);
    }
  }
};

module.exports = reportController;
