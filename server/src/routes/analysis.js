const { Router } = require('express');
const { body } = require('express-validator');
const validate = require('../middleware/validate');
const authenticate = require('../middleware/auth');
const upload = require('../middleware/upload');
const analysisController = require('../controllers/analysisController');

const router = Router();

router.use(authenticate);

router.post(
  '/analyze-image',
  upload.single('image'),
  analysisController.analyzeImage
);

router.post(
  '/',
  upload.single('image'),
  [
    body('skinScore').isInt({ min: 0, max: 100 }).withMessage('skinScore must be 0–100.'),
    body('acneScore').isInt({ min: 0, max: 100 }).withMessage('acneScore must be 0–100.'),
    body('darkcircleScore').isInt({ min: 0, max: 100 }).withMessage('darkcircleScore must be 0–100.'),
    body('skinTone').trim().notEmpty().withMessage('skinTone is required.')
  ],
  validate,
  analysisController.create
);

router.get('/history', analysisController.getHistory);
router.get('/progress', analysisController.getProgress);
router.get('/trends', analysisController.getTrends);
router.get('/improvement', analysisController.getImprovement);
router.get('/compare', analysisController.getComparison);
router.get('/latest-compare', analysisController.getLatestCompare);
router.get('/:id', analysisController.getById);
router.get('/:id/pdf', analysisController.generatePdf);
router.get('/:id/image', analysisController.getImage);
router.get('/adjacent-compare/:id', analysisController.getAdjacentCompare);

module.exports = router;
