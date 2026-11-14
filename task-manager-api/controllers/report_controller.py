from datetime import datetime, timedelta

from database import db
from middlewares.error_handler import AppError
from models.category import Category
from models.task import Task
from models.user import User
from utils.helpers import DEFAULT_COLOR, calculate_percentage, is_valid_color


def summary_report():
    total_tasks = Task.query.count()
    total_users = User.query.count()
    total_categories = Category.query.count()

    pending = Task.query.filter_by(status="pending").count()
    in_progress = Task.query.filter_by(status="in_progress").count()
    done = Task.query.filter_by(status="done").count()
    cancelled = Task.query.filter_by(status="cancelled").count()

    priorities = {
        "critical": Task.query.filter_by(priority=1).count(),
        "high": Task.query.filter_by(priority=2).count(),
        "medium": Task.query.filter_by(priority=3).count(),
        "low": Task.query.filter_by(priority=4).count(),
        "minimal": Task.query.filter_by(priority=5).count(),
    }

    overdue_tasks = [
        {
            "id": task.id,
            "title": task.title,
            "due_date": str(task.due_date),
            "days_overdue": (datetime.utcnow() - task.due_date).days,
        }
        for task in Task.query.all()
        if task.is_overdue()
    ]

    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    recent_tasks = Task.query.filter(Task.created_at >= seven_days_ago).count()
    recent_done = Task.query.filter(
        Task.status == "done",
        Task.updated_at >= seven_days_ago,
    ).count()

    user_stats = []
    for user in User.query.order_by(User.id).all():
        total = len(user.tasks)
        completed = sum(1 for task in user.tasks if task.status == "done")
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
        "generated_at": str(datetime.utcnow()),
        "overview": {
            "total_tasks": total_tasks,
            "total_users": total_users,
            "total_categories": total_categories,
        },
        "tasks_by_status": {
            "pending": pending,
            "in_progress": in_progress,
            "done": done,
            "cancelled": cancelled,
        },
        "tasks_by_priority": priorities,
        "overdue": {"count": len(overdue_tasks), "tasks": overdue_tasks},
        "recent_activity": {
            "tasks_created_last_7_days": recent_tasks,
            "tasks_completed_last_7_days": recent_done,
        },
        "user_productivity": user_stats,
    }, 200


def user_report(user_id):
    user = db.session.get(User, user_id)
    if not user:
        raise AppError("Usuário não encontrado", 404)

    tasks = user.tasks
    total = len(tasks)
    done = sum(1 for task in tasks if task.status == "done")
    pending = sum(1 for task in tasks if task.status == "pending")
    in_progress = sum(1 for task in tasks if task.status == "in_progress")
    cancelled = sum(1 for task in tasks if task.status == "cancelled")
    overdue = sum(1 for task in tasks if task.is_overdue())
    high_priority = sum(1 for task in tasks if task.priority <= 2)

    return {
        "user": {"id": user.id, "name": user.name, "email": user.email},
        "statistics": {
            "total_tasks": total,
            "done": done,
            "pending": pending,
            "in_progress": in_progress,
            "cancelled": cancelled,
            "overdue": overdue,
            "high_priority": high_priority,
            "completion_rate": calculate_percentage(done, total),
        },
    }, 200


def get_categories():
    categories = Category.query.order_by(Category.id).all()
    return [
        {
            **category.to_dict(),
            "task_count": len(category.tasks),
        }
        for category in categories
    ], 200


def create_category(payload):
    if not payload:
        raise AppError("Dados inválidos", 400)
    name = (payload.get("name") or "").strip()
    if not name:
        raise AppError("Nome é obrigatório", 400)

    color = payload.get("color", DEFAULT_COLOR)
    if color and not is_valid_color(color):
        raise AppError("Cor inválida", 400)

    category = Category(
        name=name,
        description=payload.get("description", ""),
        color=color or DEFAULT_COLOR,
    )
    db.session.add(category)
    db.session.commit()
    return category.to_dict(), 201


def update_category(cat_id, payload):
    category = db.session.get(Category, cat_id)
    if not category:
        raise AppError("Categoria não encontrada", 404)
    if not payload:
        raise AppError("Dados inválidos", 400)

    if "name" in payload and not payload["name"]:
        raise AppError("Nome é obrigatório", 400)

    if "name" in payload:
        category.name = payload["name"]
    if "description" in payload:
        category.description = payload["description"]
    if "color" in payload:
        if payload["color"] and not is_valid_color(payload["color"]):
            raise AppError("Cor inválida", 400)
        category.color = payload["color"] or DEFAULT_COLOR

    db.session.commit()
    return category.to_dict(), 200


def delete_category(cat_id):
    category = db.session.get(Category, cat_id)
    if not category:
        raise AppError("Categoria não encontrada", 404)
    db.session.delete(category)
    db.session.commit()
    return {"message": "Categoria deletada"}, 200
