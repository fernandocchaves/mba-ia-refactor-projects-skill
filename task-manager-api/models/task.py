from database import db
from utils.helpers import (
    DEFAULT_PRIORITY,
    DEFAULT_STATUS,
    OVERDUE_EXCLUDED_STATUSES,
    isoformat,
    utcnow,
)


class Task(db.Model):
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default=DEFAULT_STATUS)
    priority = db.Column(db.Integer, default=DEFAULT_PRIORITY)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow)
    due_date = db.Column(db.DateTime, nullable=True)
    tags = db.Column(db.String(500), nullable=True)

    user = db.relationship('User', backref=db.backref('tasks', lazy='selectin'))
    category = db.relationship('Category', backref=db.backref('tasks', lazy='selectin'))

    @staticmethod
    def overdue_clause(now=None):
        """Mesma regra de `is_overdue`, como filtro SQL (fonte unica da regra)."""
        return db.and_(
            Task.due_date.isnot(None),
            Task.due_date < (now or utcnow()),
            Task.status.notin_(OVERDUE_EXCLUDED_STATUSES),
        )

    def is_overdue(self, now=None):
        return bool(
            self.due_date
            and self.due_date < (now or utcnow())
            and self.status not in OVERDUE_EXCLUDED_STATUSES
        )

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'user_id': self.user_id,
            'category_id': self.category_id,
            'created_at': isoformat(self.created_at),
            'updated_at': isoformat(self.updated_at),
            'due_date': isoformat(self.due_date),
            'tags': self.tags.split(',') if self.tags else [],
            'overdue': self.is_overdue(),
        }
