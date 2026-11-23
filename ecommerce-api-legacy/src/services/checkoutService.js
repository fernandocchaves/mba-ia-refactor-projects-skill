const {
  APPROVED_CARD_PREFIX,
  MIN_PASSWORD_LENGTH,
  PAYMENT_STATUS,
} = require("../config/constants");
const { AppError } = require("../lib/errors");
const { hashPassword, verifyPassword } = require("../lib/password");

// Nomes descritivos sao o contrato atual; os abreviados do legado seguem aceitos como alias.
function pick(payload, name, legacyAlias) {
  return payload[name] !== undefined ? payload[name] : payload[legacyAlias];
}

function validatePayload(payload) {
  const name = String(pick(payload, "name", "usr") || "").trim();
  const email = String(pick(payload, "email", "eml") || "").trim().toLowerCase();
  const password = String(pick(payload, "password", "pwd") || "");
  const courseId = Number.parseInt(pick(payload, "courseId", "c_id"), 10);
  const cardNumber = String(pick(payload, "cardNumber", "card") || "").replace(/\s+/g, "");

  const missing = [];
  if (!name) missing.push("name");
  if (!email) missing.push("email");
  if (!password) missing.push("password");
  if (Number.isNaN(courseId)) missing.push("courseId");
  if (!cardNumber) missing.push("cardNumber");
  if (missing.length > 0) {
    throw new AppError("Campos obrigatorios ausentes ou invalidos", 400, { fields: missing });
  }
  if (!email.includes("@")) {
    throw new AppError("Email invalido", 400);
  }
  if (password.length < MIN_PASSWORD_LENGTH) {
    throw new AppError(`Senha deve ter no minimo ${MIN_PASSWORD_LENGTH} caracteres`, 400);
  }

  return { name, email, password, courseId, cardNumber };
}

function decidePayment(cardNumber) {
  return cardNumber.startsWith(APPROVED_CARD_PREFIX)
    ? PAYMENT_STATUS.PAID
    : PAYMENT_STATUS.DENIED;
}

function createCheckoutService({ database, userModel, courseModel, enrollmentModel, cache }) {
  async function resolveBuyer({ name, email, password }) {
    const existing = await userModel.findByEmail(email);
    if (!existing) {
      return userModel.create({ name, email, passwordHash: hashPassword(password) });
    }
    // Conta existente: so compra em nome dela quem prova a senha.
    if (!verifyPassword(password, existing.pass)) {
      throw new AppError("Email ja cadastrado: senha invalida para esta conta", 401);
    }
    return existing.id;
  }

  return {
    async execute(payload) {
      const input = validatePayload(payload);

      const course = await courseModel.findActiveById(input.courseId);
      if (!course) {
        throw new AppError("Curso nao encontrado", 404);
      }

      const status = decidePayment(input.cardNumber);
      if (status === PAYMENT_STATUS.DENIED) {
        throw new AppError("Pagamento recusado", 400);
      }

      const { userId, enrollmentId } = await database.withTransaction(async () => {
        const buyerId = await resolveBuyer(input);
        const newEnrollmentId = await enrollmentModel.create({
          userId: buyerId,
          courseId: input.courseId,
        });
        await enrollmentModel.createPayment({
          enrollmentId: newEnrollmentId,
          amount: course.price,
          status,
        });
        await enrollmentModel.addAuditLog(`Checkout curso ${input.courseId} por ${buyerId}`);
        return { userId: buyerId, enrollmentId: newEnrollmentId };
      });

      cache.set(`last_checkout_${userId}`, course.title);
      return { enrollment_id: enrollmentId };
    },
  };
}

module.exports = { createCheckoutService };
