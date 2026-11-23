from flask import g

from controllers.pagination import paginate
from database import db
from middlewares.auth import generate_token
from middlewares.error_handler import AppError
from models.user import User
from utils.helpers import (
    MIN_PASSWORD_LENGTH,
    PRIVILEGED_ROLES,
    ROLE_ADMIN,
    ROLE_USER,
    VALID_ROLES,
    validate_email,
)


def _serialize_user(user, include_tasks=False):
    data = user.to_dict()
    data["task_count"] = len(user.tasks)
    if include_tasks:
        data["tasks"] = [task.to_dict() for task in user.tasks]
    return data


def _get_user_or_404(user_id):
    user = db.session.get(User, user_id)
    if not user:
        raise AppError("Usuário não encontrado", 404)
    return user


def _ensure_self_or_privileged(user_id):
    current_user = g.current_user
    if current_user.role in PRIVILEGED_ROLES or current_user.id == user_id:
        return
    raise AppError("Acesso negado", 403)


def _find_by_email(email):
    return db.session.scalars(db.select(User).where(User.email == email)).first()


def _validate_password(password):
    if not isinstance(password, str) or len(password) < MIN_PASSWORD_LENGTH:
        raise AppError(f"Senha deve ter no mínimo {MIN_PASSWORD_LENGTH} caracteres", 400)


def get_users(args):
    users, headers = paginate(db.select(User).order_by(User.id), args)
    return [_serialize_user(user) for user in users], 200, headers


def get_user(user_id):
    user = _get_user_or_404(user_id)
    _ensure_self_or_privileged(user_id)
    return _serialize_user(user, include_tasks=True), 200


def create_user(payload, requester=None):
    """Cadastro publico cria sempre `user`; so um admin autenticado define outro role."""
    if not payload:
        raise AppError("Dados inválidos", 400)

    name = payload.get("name")
    email = payload.get("email")
    password = payload.get("password") or ""
    role = payload.get("role", ROLE_USER)

    if not isinstance(name, str) or not name.strip():
        raise AppError("Nome é obrigatório", 400)
    if not email:
        raise AppError("Email é obrigatório", 400)
    if not password:
        raise AppError("Senha é obrigatória", 400)
    if not validate_email(email):
        raise AppError("Email inválido", 400)
    _validate_password(password)
    if role not in VALID_ROLES:
        raise AppError("Role inválido", 400)
    if role != ROLE_USER and (requester is None or requester.role != ROLE_ADMIN):
        raise AppError("Apenas administradores podem criar usuários com role privilegiado", 403)

    email = email.strip().lower()
    if _find_by_email(email):
        raise AppError("Email já cadastrado", 409)

    user = User(name=name.strip(), email=email, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return user.to_dict(), 201


def update_user(user_id, payload):
    user = _get_user_or_404(user_id)
    if not payload:
        raise AppError("Dados inválidos", 400)
    _ensure_self_or_privileged(user_id)
    current_user = g.current_user

    if "name" in payload:
        name = payload["name"]
        if not isinstance(name, str) or not name.strip():
            raise AppError("Nome é obrigatório", 400)
        user.name = name.strip()

    if "email" in payload:
        if not validate_email(payload["email"]):
            raise AppError("Email inválido", 400)
        email = payload["email"].strip().lower()
        existing = _find_by_email(email)
        if existing and existing.id != user_id:
            raise AppError("Email já cadastrado", 409)
        user.email = email

    if "password" in payload:
        _validate_password(payload["password"])
        user.set_password(payload["password"])

    if "role" in payload:
        if current_user.role != ROLE_ADMIN:
            raise AppError("Apenas admins podem alterar o role", 403)
        if payload["role"] not in VALID_ROLES:
            raise AppError("Role inválido", 400)
        user.role = payload["role"]

    if "active" in payload:
        if current_user.role != ROLE_ADMIN:
            raise AppError("Apenas admins podem alterar o status ativo", 403)
        user.active = bool(payload["active"])

    db.session.commit()
    return user.to_dict(), 200


def delete_user(user_id):
    user = _get_user_or_404(user_id)
    for task in list(user.tasks):
        db.session.delete(task)
    db.session.delete(user)
    db.session.commit()
    return {"message": "Usuário deletado com sucesso"}, 200


def get_user_tasks(user_id):
    user = _get_user_or_404(user_id)
    _ensure_self_or_privileged(user_id)
    return [task.to_dict() for task in user.tasks], 200


def login(payload):
    if not payload:
        raise AppError("Dados inválidos", 400)

    email = payload.get("email")
    password = payload.get("password")
    if not isinstance(email, str) or not isinstance(password, str) or not email or not password:
        raise AppError("Email e senha são obrigatórios", 400)

    user = _find_by_email(email.strip().lower())
    if not user or not user.check_password(password):
        raise AppError("Credenciais inválidas", 401)
    if not user.active:
        raise AppError("Usuário inativo", 403)
    db.session.commit()  # persiste migracao de hash legado, se houve

    return {
        "message": "Login realizado com sucesso",
        "user": user.to_dict(),
        "token": generate_token(user),
    }, 200
