const express = require("express");

function createApiRoutes(controller) {
  const router = express.Router();

  router.get("/", controller.index);
  router.get("/health", controller.health);
  router.post("/api/checkout", controller.checkout);
  router.get("/api/admin/financial-report", controller.financialReport);
  router.delete("/api/users/:id", controller.deleteUser);

  return router;
}

module.exports = { createApiRoutes };
