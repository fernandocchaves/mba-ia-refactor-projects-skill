const express = require("express");

const { settings } = require("./config/settings");
const { createApiController } = require("./controllers/apiController");
const { DatabaseClient, initializeDatabase } = require("./lib/database");
const { errorHandler } = require("./lib/errors");
const { createCourseModel } = require("./models/courseModel");
const { createEnrollmentModel } = require("./models/enrollmentModel");
const { createUserModel } = require("./models/userModel");
const { createApiRoutes } = require("./routes/apiRoutes");
const { createCheckoutService } = require("./services/checkoutService");

async function createApp() {
  const app = express();
  const database = new DatabaseClient(settings.dbPath);
  const cache = new Map();

  await initializeDatabase(database);

  const userModel = createUserModel(database);
  const courseModel = createCourseModel(database);
  const enrollmentModel = createEnrollmentModel(database);
  const checkoutService = createCheckoutService({
    database,
    userModel,
    courseModel,
    enrollmentModel,
    cache,
  });
  const controller = createApiController({
    settings,
    database,
    userModel,
    enrollmentModel,
    checkoutService,
    cache,
  });

  app.use(express.json());
  app.use(createApiRoutes(controller));
  app.use(errorHandler);
  app.locals.database = database;

  return app;
}

module.exports = { createApp };
