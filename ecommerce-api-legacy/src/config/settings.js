function parsePort(value, fallback) {
  const parsed = Number.parseInt(value, 10);
  return Number.isNaN(parsed) ? fallback : parsed;
}

const settings = {
  env: process.env.NODE_ENV || "development",
  port: parsePort(process.env.PORT, 3000),
  dbPath: process.env.DB_PATH || ":memory:",
  // Credencial do papel admin. Sem valor configurado, rotas admin ficam bloqueadas.
  adminToken: process.env.ADMIN_TOKEN || null,
};

module.exports = { settings };
