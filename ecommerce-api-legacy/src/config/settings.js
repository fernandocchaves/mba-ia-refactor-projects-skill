function parsePort(value, fallback) {
  const parsed = Number.parseInt(value, 10);
  return Number.isNaN(parsed) ? fallback : parsed;
}

const settings = {
  env: process.env.NODE_ENV || "development",
  port: parsePort(process.env.PORT, 3000),
  dbPath: process.env.DB_PATH || ":memory:",
  adminToken: process.env.ADMIN_TOKEN || null,
  smtpUser: process.env.SMTP_USER || "no-reply@example.local",
  paymentGatewayPublicKey:
    process.env.PAYMENT_GATEWAY_PUBLIC_KEY || "sandbox_public_key",
};

module.exports = { settings };
