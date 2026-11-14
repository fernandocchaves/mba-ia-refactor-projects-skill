function createUserModel(database) {
  return {
    findByEmail(email) {
      return database.get(
        "SELECT id, name, email, pass FROM users WHERE email = ?",
        [email]
      );
    },

    findById(id) {
      return database.get("SELECT id, name, email FROM users WHERE id = ?", [id]);
    },

    async create({ name, email, passwordHash }) {
      const result = await database.run(
        "INSERT INTO users (name, email, pass) VALUES (?, ?, ?)",
        [name, email, passwordHash]
      );
      return result.lastID;
    },

    async deleteWithDependencies(id) {
      await database.run(
        `DELETE FROM payments
         WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)`,
        [id]
      );
      await database.run("DELETE FROM enrollments WHERE user_id = ?", [id]);
      return database.run("DELETE FROM users WHERE id = ?", [id]);
    },
  };
}

module.exports = { createUserModel };
