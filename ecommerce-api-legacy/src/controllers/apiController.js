const { AppError } = require("../lib/errors");

function createApiController({
  settings,
  database,
  userModel,
  enrollmentModel,
  checkoutService,
  cache,
}) {
  function ensureAdmin(req) {
    const token = req.header("X-Admin-Token");
    if (!settings.adminToken || token !== settings.adminToken) {
      throw new AppError("Acesso administrativo negado", 403);
    }
  }

  return {
    index(_req, res) {
      res.status(200).json({
        service: "frankenstein-lms",
        version: "2.0.0",
        endpoints: {
          checkout: "/api/checkout",
          financialReport: "/api/admin/financial-report",
          deleteUser: "/api/users/:id",
          health: "/health",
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
        const result = await checkoutService.execute(req.body || {});
        res.status(200).json(result);
      } catch (error) {
        next(error);
      }
    },

    async financialReport(req, res, next) {
      try {
        ensureAdmin(req);
        const report = await enrollmentModel.buildFinancialReport();
        res.status(200).json(report);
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
        ensureAdmin(req);
        const user = await userModel.findById(id);
        if (!user) {
          throw new AppError("Usuario nao encontrado", 404);
        }

        await database.exec("BEGIN TRANSACTION");
        await userModel.deleteWithDependencies(id);
        await database.exec("COMMIT");

        res.status(200).json({
          success: true,
          message: "Usuario e dependencias removidos com sucesso.",
        });
      } catch (error) {
        try {
          await database.exec("ROLLBACK");
        } catch (_rollbackError) {
          // no-op
        }
        next(error);
      }
    },
  };
}

module.exports = { createApiController };
