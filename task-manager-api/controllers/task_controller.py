from datetime import datetime

from sqlalchemy.orm import joinedload

from database import db
from middlewares.error_handler import AppError
from models.category import Category
from models.task import Task
from models.user import User
from services.notification_service import NotificationService
from utils.helpers import process_task_data


notification_service = NotificationService()


def _serialize_task(task):
    data = task.to_dict()
    data["user_name"] = task.user.name if task.user else None
    data["category_name"] = task.category.name if task.category else None
    return data


def get_tasks():
    tasks = (
        Task.query.options(joinedload(Task.user), joinedload(Task.category))
        .order_by(Task.id)
        .all()
    )
    return [_serialize_task(task) for task in tasks], 200


def get_task(task_id):
    task = (
        Task.query.options(joinedload(Task.user), joinedload(Task.category))
        .filter_by(id=task_id)
        .first()
    )
    if not task:
        raise AppError("Task não encontrada", 404)
    return _serialize_task(task), 200


def create_task(payload):
    if not payload:
        raise AppError("Dados inválidos", 400)

    normalized, error = process_task_data(payload)
    if error:
        raise AppError(error, 400)
    if "title" not in normalized:
        raise AppError("Título é obrigatório", 400)

    user = None
    if payload.get("user_id"):
        user = db.session.get(User, payload["user_id"])
        if not user:
            raise AppError("Usuário não encontrado", 404)

    category = None
    if payload.get("category_id"):
        category = db.session.get(Category, payload["category_id"])
        if not category:
            raise AppError("Categoria não encontrada", 404)

    task = Task(
        title=normalized["title"],
        description=normalized.get("description", ""),
        status=normalized.get("status", "pending"),
        priority=normalized.get("priority", 3),
        user_id=user.id if user else None,
        category_id=category.id if category else None,
        due_date=normalized.get("due_date"),
        tags=normalized.get("tags"),
    )

    db.session.add(task)
    db.session.commit()

    if user:
        notification_service.notify_task_assigned(user, task)

    task = (
        Task.query.options(joinedload(Task.user), joinedload(Task.category))
        .filter_by(id=task.id)
        .first()
    )
    return _serialize_task(task), 201


def update_task(task_id, payload):
    task = db.session.get(Task, task_id)
    if not task:
        raise AppError("Task não encontrada", 404)
    if not payload:
        raise AppError("Dados inválidos", 400)

    normalized, error = process_task_data(payload)
    if error:
        raise AppError(error, 400)

    if "user_id" in payload:
        if payload["user_id"]:
            user = db.session.get(User, payload["user_id"])
            if not user:
                raise AppError("Usuário não encontrado", 404)
            task.user_id = user.id
        else:
            task.user_id = None

    if "category_id" in payload:
        if payload["category_id"]:
            category = db.session.get(Category, payload["category_id"])
            if not category:
                raise AppError("Categoria não encontrada", 404)
            task.category_id = category.id
        else:
            task.category_id = None

    for field, value in normalized.items():
        setattr(task, field, value)

    task.updated_at = datetime.utcnow()
    db.session.commit()

    task = (
        Task.query.options(joinedload(Task.user), joinedload(Task.category))
        .filter_by(id=task.id)
        .first()
    )
    return _serialize_task(task), 200


def delete_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        raise AppError("Task não encontrada", 404)

    db.session.delete(task)
    db.session.commit()
    return {"message": "Task deletada com sucesso"}, 200


def search_tasks(filters):
    query = Task.query.options(joinedload(Task.user), joinedload(Task.category))

    text = filters.get("q", "").strip()
    if text:
        query = query.filter(
            db.or_(Task.title.like(f"%{text}%"), Task.description.like(f"%{text}%"))
        )

    if filters.get("status"):
        query = query.filter(Task.status == filters["status"])

    if filters.get("priority"):
        query = query.filter(Task.priority == int(filters["priority"]))

    if filters.get("user_id"):
        query = query.filter(Task.user_id == int(filters["user_id"]))

    tasks = query.order_by(Task.id).all()
    return [_serialize_task(task) for task in tasks], 200


def task_stats():
    total = Task.query.count()
    pending = Task.query.filter_by(status="pending").count()
    in_progress = Task.query.filter_by(status="in_progress").count()
    done = Task.query.filter_by(status="done").count()
    cancelled = Task.query.filter_by(status="cancelled").count()

    overdue = (
        Task.query.filter(Task.due_date.isnot(None))
        .filter(Task.due_date < datetime.utcnow())
        .filter(Task.status.notin_(["done", "cancelled"]))
        .count()
    )

    return {
        "total": total,
        "pending": pending,
        "in_progress": in_progress,
        "done": done,
        "cancelled": cancelled,
        "overdue": overdue,
        "completion_rate": round((done / total) * 100, 2) if total else 0,
    }, 200
