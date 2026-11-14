class AppError extends Error {
  constructor(message, statusCode = 400, details = null) {
    super(message);
    this.statusCode = statusCode;
    this.details = details;
  }
}

function errorHandler(error, _req, res, _next) {
  const statusCode = error.statusCode || 500;
  const payload = {
    success: false,
    message: statusCode >= 500 ? "Erro interno do servidor" : error.message,
  };

  if (statusCode < 500 && error.details) {
    payload.details = error.details;
  }

  if (statusCode >= 500) {
    console.error("[error]", error.message);
  }

  res.status(statusCode).json(payload);
}

module.exports = { AppError, errorHandler };
