const PAYMENT_STATUS = Object.freeze({
  PAID: "PAID",
  DENIED: "DENIED",
});

// Regra simulada do gateway: cartoes iniciados com este prefixo sao aprovados.
const APPROVED_CARD_PREFIX = "4";
const MIN_PASSWORD_LENGTH = 6;

const ACCESS_POLICY = Object.freeze({
  PUBLIC: "public",
  ADMIN: "admin",
});

module.exports = {
  PAYMENT_STATUS,
  APPROVED_CARD_PREFIX,
  MIN_PASSWORD_LENGTH,
  ACCESS_POLICY,
};
