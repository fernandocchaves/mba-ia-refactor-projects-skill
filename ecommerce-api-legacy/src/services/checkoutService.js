const crypto = require("crypto");

const { AppError } = require("../lib/errors");

function hashPassword(password) {
  const salt = crypto.randomBytes(16).toString("hex");
  const hash = crypto.scryptSync(password, salt, 64).toString("hex");
  return `${salt}:${hash}`;
}

function createCheckoutService({
  database,
  userModel,
  courseModel,
  enrollmentModel,
  cache,
}) {
  function validatePayload(payload) {
    const name = String(payload.usr || "").trim();
    const email = String(payload.eml || "").trim().toLowerCase();
    const password = String(payload.pwd || "").trim();
    const courseId = Number.parseInt(payload.c_id, 10);
    const cardNumber = String(payload.card || "").trim();

    if (!name || !email || Number.isNaN(courseId) || !cardNumber) {
      throw new AppError("Bad Request", 400);
    }
    if (!email.includes("@")) {
      throw new AppError("Email invalido", 400);
    }
    if (password && password.length < 6) {
      throw new AppError("Senha deve ter no minimo 6 caracteres", 400);
    }

    return {
      name,
      email,
      password: password || "change-me-now",
      courseId,
      cardNumber,
    };
  }

  return {
    async execute(payload) {
      const { name, email, password, courseId, cardNumber } =
        validatePayload(payload);

      const course = await courseModel.findActiveById(courseId);
      if (!course) {
        throw new AppError("Curso nao encontrado", 404);
      }

      const status = cardNumber.startsWith("4") ? "PAID" : "DENIED";
      if (status === "DENIED") {
        throw new AppError("Pagamento recusado", 400);
      }

      await database.exec("BEGIN TRANSACTION");
      try {
        let user = await userModel.findByEmail(email);
        let userId = user ? user.id : null;

        if (!userId) {
          userId = await userModel.create({
            name,
            email,
            passwordHash: hashPassword(password),
          });
        }

        const enrollmentId = await enrollmentModel.create({ userId, courseId });
        await enrollmentModel.createPayment({
          enrollmentId,
          amount: course.price,
          status,
        });
        await enrollmentModel.addAuditLog(`Checkout curso ${courseId} por ${userId}`);
        cache.set(`last_checkout_${userId}`, course.title);

        await database.exec("COMMIT");
        return { msg: "Sucesso", enrollment_id: enrollmentId };
      } catch (error) {
        await database.exec("ROLLBACK");
        if (error && error.message && error.message.includes("SQLITE_CONSTRAINT")) {
          throw new AppError("Email ja cadastrado ou dados invalidos", 400);
        }
        throw error;
      }
    },
  };
}

module.exports = { createCheckoutService };
