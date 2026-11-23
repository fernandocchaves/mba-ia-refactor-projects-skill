from flask import g
from sqlalchemy.orm import joinedload

from controllers.pagination import paginate
from database import db
from middlewares.error_handler import AppError
from models.category import Category
from models.task import Task
from models.user import User
from services import notification_service
from utils.helpers import (
    DEFAULT_PRIORITY,
    DEFAULT_STATUS,
    PRIVILEGED_ROLES,
    STATUS_CANCELLED,
    STATUS_DONE,
    STATUS_IN_PROGRESS,
    STATUS_PENDING,
    calculate_percentage,
    parse_int,
    process_task_data,
    utcnow,
)


def _task_select():
    return db.select(Task).options(joinedload(Task.user), joinedload(Task.category)).order_by(Task.id)


def _load_task(task_id):
    task = db.session.scalars(_task_select().where(Task.id == task_id)).unique().first()
    if not task:
        raise AppError("Task não encontrada", 404)
    return task


def _serialize_task(task):
    data = task.to_dict()
    data["user_name"] = task.user.name if task.user else None
    data["category_name"] = task.category.name if task.category else None
    return data


def _is_privileged(user):
    return user.role in PRIVILEGED_ROLES


def _ensure_can_modify(task):
    """Usuario comum so altera/remove tasks atribuidas a ele."""
    current_user = g.current_user
    if not _is_privileged(current_user) and task.user_id != current_user.id:
        raise AppError("Acesso negado: task de outro usuário", 403)


def _resolve_assignee(user_id):
    if not user_id:
        return None
    current_user = g.current_user
    if not _is_privileged(current_user) and user_id != current_user.id:
        raise AppError("Apenas admin/manager atribuem tasks a outros usuários", 403)
    user = db.session.get(User, user_id)
    if not user:
        raise AppError("Usuário não encontrado", 404)
    return user


def _resolve_category(category_id):
    if not category_id:
        return None
    category = db.session.get(Category, category_id)
    if not category:
        raise AppError("Categoria não encontrada", 404)
    return category


def get_tasks(args):
    tasks, headers = paginate(_task_select(), args)
    return [_serialize_task(task) for task in tasks], 200, headers


def get_task(task_id):
    return _serialize_task(_load_task(task_id)), 200


def create_task(payload):
    if not payload:
        raise AppError("Dados inválidos", 400)

    normalized, error = process_task_data(payload)
    if error:
        raise AppError(error, 400)
    if "title" not in normalized:
        raise AppError("Título é obrigatório", 400)

    user = _resolve_assignee(payload.get("user_id"))
    category = _resolve_category(payload.get("category_id"))

    task = Task(
        title=normalized["title"],
        description=normalized.get("description", ""),
        status=normalized.get("status", DEFAULT_STATUS),
        priority=normalized.get("priority", DEFAULT_PRIORITY),
        user_id=user.id if user else None,
        category_id=category.id if category else None,
        due_date=normalized.get("due_date"),
        tags=normalized.get("tags"),
    )
    db.session.add(task)
    db.session.commit()

    if user:
        notification_service.notify_task_assigned(user, task)

    return _serialize_task(_load_task(task.id)), 201


def update_task(task_id, payload):
    task = _load_task(task_id)
    _ensure_can_modify(task)
    if not payload:
        raise AppError("Dados inválidos", 400)

    normalized, error = process_task_data(payload)
    if error:
        raise AppError(error, 400)

    if "user_id" in payload:
        user = _resolve_assignee(payload["user_id"])
        task.user_id = user.id if user else None

    if "category_id" in payload:
        category = _resolve_category(payload["category_id"])
        task.category_id = category.id if category else None

    for field, value in normalized.items():
        setattr(task, field, value)

    task.updated_at = utcnow()
    db.session.commit()
    return _serialize_task(_load_task(task.id)), 200


def delete_task(task_id):
    task = _load_task(task_id)
    _ensure_can_modify(task)
    db.session.delete(task)
    db.session.commit()
    return {"message": "Task deletada com sucesso"}, 200


def search_tasks(filters):
    stmt = _task_select()

    text = (filters.get("q") or "").strip()
    if text:
        stmt = stmt.where(db.or_(Task.title.like(f"%{text}%"), Task.description.like(f"%{text}%")))

    if filters.get("status"):
        stmt = stmt.where(Task.status == filters["status"])

    for field, column in (("priority", Task.priority), ("user_id", Task.user_id)):
        if filters.get(field):
            value, error = parse_int(filters[field], field)
            if error:
                raise AppError(f"Filtro {field} inválido", 400)
            stmt = stmt.where(column == value)

    tasks = db.session.scalars(stmt).unique().all()
    return [_serialize_task(task) for task in tasks], 200


def count_tasks(*criteria):
    return db.session.scalar(db.select(db.func.count(Task.id)).where(*criteria))


def count_by_status():
    rows = db.session.execute(db.select(Task.status, db.func.count(Task.id)).group_by(Task.status))
    return dict(rows.all())


def task_stats():
    total = count_tasks()
    by_status = count_by_status()
    done = by_status.get(STATUS_DONE, 0)

    return {
        "total": total,
        "pending": by_status.get(STATUS_PENDING, 0),
        "in_progress": by_status.get(STATUS_IN_PROGRESS, 0),
        "done": done,
        "cancelled": by_status.get(STATUS_CANCELLED, 0),
        "overdue": count_tasks(Task.overdue_clause()),
        "completion_rate": calculate_percentage(done, total),
    }, 200
