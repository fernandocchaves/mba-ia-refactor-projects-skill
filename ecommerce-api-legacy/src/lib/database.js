const sqlite3 = require("sqlite3");

const { PAYMENT_STATUS } = require("../config/constants");

class DatabaseClient {
  constructor(filename) {
    this.db = new sqlite3.Database(filename);
    this.db.run("PRAGMA foreign_keys = ON");
    this.transactionQueue = Promise.resolve();
  }

  // A conexao SQLite e unica: transacoes concorrentes colidiriam
  // ("cannot start a transaction within a transaction"). A fila serializa
  // cada unidade de trabalho e garante COMMIT/ROLLBACK.
  withTransaction(work) {
    const run = async () => {
      await this.exec("BEGIN IMMEDIATE TRANSACTION");
      try {
        const result = await work();
        await this.exec("COMMIT");
        return result;
      } catch (error) {
        await this.exec("ROLLBACK").catch(() => {});
        throw error;
      }
    };

    const result = this.transactionQueue.then(run, run);
    this.transactionQueue = result.catch(() => {});
    return result;
  }

  run(sql, params = []) {
    return new Promise((resolve, reject) => {
      this.db.run(sql, params, function onRun(err) {
        if (err) {
          reject(err);
          return;
        }
        resolve({ lastID: this.lastID, changes: this.changes });
      });
    });
  }

  get(sql, params = []) {
    return new Promise((resolve, reject) => {
      this.db.get(sql, params, (err, row) => {
        if (err) {
          reject(err);
          return;
        }
        resolve(row || null);
      });
    });
  }

  all(sql, params = []) {
    return new Promise((resolve, reject) => {
      this.db.all(sql, params, (err, rows) => {
        if (err) {
          reject(err);
          return;
        }
        resolve(rows || []);
      });
    });
  }

  exec(sql) {
    return new Promise((resolve, reject) => {
      this.db.exec(sql, (err) => {
        if (err) {
          reject(err);
          return;
        }
        resolve();
      });
    });
  }

  close() {
    return new Promise((resolve, reject) => {
      this.db.close((err) => {
        if (err) {
          reject(err);
          return;
        }
        resolve();
      });
    });
  }
}

async function initializeDatabase(database) {
  await database.exec(`
    CREATE TABLE IF NOT EXISTS users (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL,
      email TEXT NOT NULL UNIQUE,
      pass TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS courses (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      title TEXT NOT NULL,
      price REAL NOT NULL,
      active INTEGER NOT NULL DEFAULT 1
    );

    CREATE TABLE IF NOT EXISTS enrollments (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL,
      course_id INTEGER NOT NULL,
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
      FOREIGN KEY (course_id) REFERENCES courses (id)
    );

    CREATE TABLE IF NOT EXISTS payments (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      enrollment_id INTEGER NOT NULL,
      amount REAL NOT NULL,
      status TEXT NOT NULL,
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY (enrollment_id) REFERENCES enrollments (id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS audit_logs (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      action TEXT NOT NULL,
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );
  `);

  const userCount = await database.get("SELECT COUNT(*) AS count FROM users");
  if (userCount.count === 0) {
    await database.run(
      "INSERT INTO users (name, email, pass) VALUES (?, ?, ?)",
      ["Leonan", "leonan@fullcycle.com.br", "seed-user-reset-required"]
    );
  }

  const courseCount = await database.get("SELECT COUNT(*) AS count FROM courses");
  if (courseCount.count === 0) {
    await database.run(
      "INSERT INTO courses (title, price, active) VALUES (?, ?, ?)",
      ["Clean Architecture", 997.0, 1]
    );
    await database.run(
      "INSERT INTO courses (title, price, active) VALUES (?, ?, ?)",
      ["Docker", 497.0, 1]
    );
  }

  const enrollmentCount = await database.get(
    "SELECT COUNT(*) AS count FROM enrollments"
  );
  if (enrollmentCount.count === 0) {
    const enrollment = await database.run(
      "INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)",
      [1, 1]
    );
    await database.run(
      "INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)",
      [enrollment.lastID, 997.0, PAYMENT_STATUS.PAID]
    );
  }
}

module.exports = { DatabaseClient, initializeDatabase };
