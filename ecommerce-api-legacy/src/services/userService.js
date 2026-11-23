const { AppError } = require("../lib/errors");

function createUserService({ database, userModel }) {
  return {
    async deleteUser(id) {
      return database.withTransaction(async () => {
        const user = await userModel.findById(id);
        if (!user) {
          throw new AppError("Usuario nao encontrado", 404);
        }
        await userModel.deleteWithDependencies(id);
      });
    },
  };
}

module.exports = { createUserService };
