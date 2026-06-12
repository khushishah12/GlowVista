function errorHandler(err, req, res, _next) {
  console.error(`[ERROR] ${err.message}`);
  if (process.env.NODE_ENV === 'development') {
    console.error(err.stack);
  }

  const status = err.status || 500;
  const message = err.expose || status < 500
    ? err.message
    : 'Internal server error.';

  res.status(status).json({ error: message });
}

module.exports = errorHandler;
