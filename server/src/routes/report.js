const { Router } = require('express');
const authenticate = require('../middleware/auth');
const reportController = require('../controllers/reportController');

const router = Router();

router.use(authenticate);

router.get('/', reportController.list);
router.get('/:id/pdf', reportController.downloadPdf);

module.exports = router;
