const { AppError } = require("../lib/errors");

// Autorizacao fica no middleware central (src/middlewares/auth.js);
// o controller apenas faz binding HTTP e delega para services/models.
function createApiController({ settings, enrollmentModel, checkoutService, userService, cache }) {
  return {
    index(_req, res) {
      res.status(200).json({
        service: "frankenstein-lms",
        version: "2.1.0",
        endpoints: {
          checkout: "POST /api/checkout",
          financialReport: "GET /api/admin/financial-report (admin)",
          deleteUser: "DELETE /api/users/:id (admin)",
          health: "GET /health",
        },
      });
    },

    health(_req, res) {
      res.status(200).json({
        status: "ok",
        service: "frankenstein-lms",
        env: settings.env,
        cacheKeys: cache.size,
      });
    },

    async checkout(req, res, next) {
      try {
        const data = await checkoutService.execute(req.body || {});
        res.status(200).json({ success: true, message: "Checkout realizado com sucesso", data });
      } catch (error) {
        next(error);
      }
    },

    async financialReport(_req, res, next) {
      try {
        const data = await enrollmentModel.buildFinancialReport();
        res.status(200).json({ success: true, data });
      } catch (error) {
        next(error);
      }
    },

    async deleteUser(req, res, next) {
      const id = Number.parseInt(req.params.id, 10);
      if (Number.isNaN(id)) {
        next(new AppError("ID de usuario invalido", 400));
        return;
      }

      try {
        await userService.deleteUser(id);
        res.status(200).json({
          success: true,
          message: "Usuario e dependencias removidos com sucesso.",
        });
      } catch (error) {
        next(error);
      }
    },
  };
}

module.exports = { createApiController };
