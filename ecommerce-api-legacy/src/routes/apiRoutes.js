const express = require("express");

const { ACCESS_POLICY } = require("../config/constants");
const { access, assertAllRoutesHavePolicy } = require("../middlewares/auth");

function createApiRoutes(controller, settings) {
  const router = express.Router();
  const publicRoute = access(ACCESS_POLICY.PUBLIC, settings);
  const adminOnly = access(ACCESS_POLICY.ADMIN, settings);

  router.get("/", publicRoute, controller.index);
  router.get("/health", publicRoute, controller.health);
  // Publica: compra anonima; conta existente exige senha (validada no service).
  router.post("/api/checkout", publicRoute, controller.checkout);
  router.get("/api/admin/financial-report", adminOnly, controller.financialReport);
  router.delete("/api/users/:id", adminOnly, controller.deleteUser);

  assertAllRoutesHavePolicy(router);
  return router;
}

module.exports = { createApiRoutes };
