function createCourseModel(database) {
  return {
    findActiveById(id) {
      return database.get(
        "SELECT id, title, price, active FROM courses WHERE id = ? AND active = 1",
        [id]
      );
    },

    listAll() {
      return database.all(
        "SELECT id, title, price, active FROM courses ORDER BY id"
      );
    },
  };
}

module.exports = { createCourseModel };
