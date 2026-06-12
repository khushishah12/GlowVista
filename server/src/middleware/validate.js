const { validationResult } = require('express-validator');

function validate(req, res, next) {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    const msgs = errors.array().map(e => e.msg);
    return res.status(400).json({ error: 'Validation failed.', details: msgs });
  }
  next();
}

module.exports = validate;
