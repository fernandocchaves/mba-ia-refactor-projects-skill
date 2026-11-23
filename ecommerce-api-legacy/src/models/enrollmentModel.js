const { PAYMENT_STATUS } = require("../config/constants");

function createEnrollmentModel(database) {
  return {
    async create({ userId, courseId }) {
      const result = await database.run(
        "INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)",
        [userId, courseId]
      );
      return result.lastID;
    },

    createPayment({ enrollmentId, amount, status }) {
      return database.run(
        "INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)",
        [enrollmentId, amount, status]
      );
    },

    addAuditLog(action) {
      return database.run(
        "INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))",
        [action]
      );
    },

    async buildFinancialReport() {
      const courses = await database.all(
        "SELECT id, title FROM courses ORDER BY id"
      );
      const rows = await database.all(
        `SELECT
           c.id AS course_id,
           c.title AS course_title,
           u.name AS user_name,
           p.amount AS amount,
           p.status AS payment_status
         FROM courses c
         LEFT JOIN enrollments e ON e.course_id = c.id
         LEFT JOIN users u ON u.id = e.user_id
         LEFT JOIN payments p ON p.enrollment_id = e.id
         ORDER BY c.id, e.id`
      );

      return courses.map((course) => {
        const courseRows = rows.filter(
          (row) => row.course_id === course.id && row.user_name
        );
        return {
          course: course.title,
          revenue: courseRows.reduce(
            (total, row) =>
              total + (row.payment_status === PAYMENT_STATUS.PAID ? row.amount : 0),
            0
          ),
          students: courseRows.map((row) => ({
            student: row.user_name,
            paid: row.payment_status === PAYMENT_STATUS.PAID ? row.amount : 0,
          })),
        };
      });
    },
  };
}

module.exports = { createEnrollmentModel };
