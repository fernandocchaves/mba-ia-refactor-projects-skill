from datetime import timedelta

from controllers.task_controller import count_by_status, count_tasks
from database import db
from middlewares.error_handler import AppError
from models.category import Category
from models.task import Task
from models.user import User
from utils.helpers import (
    HIGH_PRIORITY_MAX,
    PRIORITY_LABELS,
    RECENT_ACTIVITY_DAYS,
    STATUS_CANCELLED,
    STATUS_DONE,
    STATUS_IN_PROGRESS,
    STATUS_PENDING,
    calculate_percentage,
    isoformat,
    utcnow,
)


def _count(model):
    return db.session.scalar(db.select(db.func.count(model.id)))


def summary_report():
    now = utcnow()
    by_status = count_by_status()
    by_priority = dict(
        db.session.execute(db.select(Task.priority, db.func.count(Task.id)).group_by(Task.priority)).all()
    )

    overdue = db.session.scalars(db.select(Task).where(Task.overdue_clause(now)).order_by(Task.id)).all()
    overdue_tasks = [
        {
            "id": task.id,
            "title": task.title,
            "due_date": isoformat(task.due_date),
            "days_overdue": (now - task.due_date).days,
        }
        for task in overdue
    ]

    since = now - timedelta(days=RECENT_ACTIVITY_DAYS)
    user_stats = []
    for user in db.session.scalars(db.select(User).order_by(User.id)):
        total = len(user.tasks)
        completed = sum(1 for task in user.tasks if task.status == STATUS_DONE)
        user_stats.append(
            {
                "user_id": user.id,
                "user_name": user.name,
                "total_tasks": total,
                "completed_tasks": completed,
                "completion_rate": calculate_percentage(completed, total),
            }
        )

    return {
        "generated_at": isoformat(now),
        "overview": {
            "total_tasks": _count(Task),
            "total_users": _count(User),
            "total_categories": _count(Category),
        },
        "tasks_by_status": {
            status: by_status.get(status, 0)
            for status in (STATUS_PENDING, STATUS_IN_PROGRESS, STATUS_DONE, STATUS_CANCELLED)
        },
        "tasks_by_priority": {label: by_priority.get(level, 0) for level, label in PRIORITY_LABELS.items()},
        "overdue": {"count": len(overdue_tasks), "tasks": overdue_tasks},
        "recent_activity": {
            f"tasks_created_last_{RECENT_ACTIVITY_DAYS}_days": count_tasks(Task.created_at >= since),
            f"tasks_completed_last_{RECENT_ACTIVITY_DAYS}_days": count_tasks(
                Task.status == STATUS_DONE, Task.updated_at >= since
            ),
        },
        "user_productivity": user_stats,
    }, 200


def user_report(user_id):
    user = db.session.get(User, user_id)
    if not user:
        raise AppError("Usuário não encontrado", 404)

    tasks = user.tasks
    now = utcnow()

    def with_status(status):
        return sum(1 for task in tasks if task.status == status)

    done = with_status(STATUS_DONE)
    return {
        "user": {"id": user.id, "name": user.name, "email": user.email},
        "statistics": {
            "total_tasks": len(tasks),
            "done": done,
            "pending": with_status(STATUS_PENDING),
            "in_progress": with_status(STATUS_IN_PROGRESS),
            "cancelled": with_status(STATUS_CANCELLED),
            "overdue": sum(1 for task in tasks if task.is_overdue(now)),
            "high_priority": sum(1 for task in tasks if task.priority <= HIGH_PRIORITY_MAX),
            "completion_rate": calculate_percentage(done, len(tasks)),
        },
    }, 200
