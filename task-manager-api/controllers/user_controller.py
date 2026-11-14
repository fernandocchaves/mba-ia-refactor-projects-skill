from flask import g

from database import db
from middlewares.auth import generate_token
from middlewares.error_handler import AppError
from models.task import Task
from models.user import User
from utils.helpers import MIN_PASSWORD_LENGTH, VALID_ROLES, validate_email


def _serialize_user(user, include_tasks=False):
    data = user.to_dict()
    data["task_count"] = len(user.tasks)
    if include_tasks:
        data["tasks"] = [task.to_dict() for task in user.tasks]
    return data


def _ensure_self_or_privileged(user_id):
    current_user = g.current_user
    if current_user.role in ("admin", "manager") or current_user.id == user_id:
        return
    raise AppError("Acesso negado", 403)


def get_users():
    users = User.query.order_by(User.id).all()
    return [_serialize_user(user) for user in users], 200


def get_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        raise AppError("Usuário não encontrado", 404)
    _ensure_self_or_privileged(user_id)
    return _serialize_user(user, include_tasks=True), 200


def create_user(payload):
    if not payload:
        raise AppError("Dados inválidos", 400)

    name = (payload.get("name") or "").strip()
    email = (payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""
    role = payload.get("role", "user")

    if not name:
        raise AppError("Nome é obrigatório", 400)
    if not email:
        raise AppError("Email é obrigatório", 400)
    if not password:
        raise AppError("Senha é obrigatória", 400)
    if not validate_email(email):
        raise AppError("Email inválido", 400)
    if len(password) < MIN_PASSWORD_LENGTH:
        raise AppError("Senha deve ter no mínimo 4 caracteres", 400)
    if role not in VALID_ROLES:
        raise AppError("Role inválido", 400)

    existing = User.query.filter_by(email=email).first()
    if existing:
        raise AppError("Email já cadastrado", 409)

    user = User(name=name, email=email, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return user.to_dict(), 201


def update_user(user_id, payload):
    user = db.session.get(User, user_id)
    if not user:
        raise AppError("Usuário não encontrado", 404)
    if not payload:
        raise AppError("Dados inválidos", 400)

    current_user = g.current_user
    if current_user.role not in ("admin", "manager") and current_user.id != user_id:
        raise AppError("Acesso negado", 403)

    if "name" in payload:
        user.name = payload["name"]

    if "email" in payload:
        email = payload["email"].strip().lower()
        if not validate_email(email):
            raise AppError("Email inválido", 400)
        existing = User.query.filter_by(email=email).first()
        if existing and existing.id != user_id:
            raise AppError("Email já cadastrado", 409)
        user.email = email

    if "password" in payload:
        if len(payload["password"]) < MIN_PASSWORD_LENGTH:
            raise AppError("Senha muito curta", 400)
        user.set_password(payload["password"])

    if "role" in payload:
        if current_user.role != "admin":
            raise AppError("Apenas admins podem alterar o role", 403)
        if payload["role"] not in VALID_ROLES:
            raise AppError("Role inválido", 400)
        user.role = payload["role"]

    if "active" in payload:
        if current_user.role != "admin":
            raise AppError("Apenas admins podem alterar o status ativo", 403)
        user.active = bool(payload["active"])

    db.session.commit()
    return user.to_dict(), 200


def delete_user(user_id):
    current_user = g.current_user
    if current_user.role != "admin":
        raise AppError("Apenas admins podem deletar usuários", 403)

    user = db.session.get(User, user_id)
    if not user:
        raise AppError("Usuário não encontrado", 404)

    for task in Task.query.filter_by(user_id=user_id).all():
        db.session.delete(task)

    db.session.delete(user)
    db.session.commit()
    return {"message": "Usuário deletado com sucesso"}, 200


def get_user_tasks(user_id):
    user = db.session.get(User, user_id)
    if not user:
        raise AppError("Usuário não encontrado", 404)
    _ensure_self_or_privileged(user_id)
    return [task.to_dict() for task in user.tasks], 200


def login(payload):
    if not payload:
        raise AppError("Dados inválidos", 400)

    email = (payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""
    if not email or not password:
        raise AppError("Email e senha são obrigatórios", 400)

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        raise AppError("Credenciais inválidas", 401)
    if not user.active:
        raise AppError("Usuário inativo", 403)

    return {
        "message": "Login realizado com sucesso",
        "user": user.to_dict(),
        "token": generate_token(user),
    }, 200
