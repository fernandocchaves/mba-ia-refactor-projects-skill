from functools import wraps

from flask import current_app, g, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from middlewares.error_handler import AppError


def _serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"])


def generate_token(user):
    return _serializer().dumps({"user_id": user.id, "role": user.role})


def decode_token(token):
    max_age = current_app.config["TOKEN_MAX_AGE_SECONDS"]
    return _serializer().loads(token, max_age=max_age)


def require_auth(allowed_roles=None):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            auth_header = request.headers.get("Authorization", "")
            if not auth_header.startswith("Bearer "):
                raise AppError("Token de autenticacao ausente", 401)

            token = auth_header.split(" ", 1)[1].strip()
            try:
                payload = decode_token(token)
            except SignatureExpired as exc:
                raise AppError("Token expirado", 401) from exc
            except BadSignature as exc:
                raise AppError("Token invalido", 401) from exc

            from models.user import User

            user = g.db_session.get(User, payload["user_id"])
            if not user or not user.active:
                raise AppError("Usuario inativo ou nao encontrado", 401)

            if allowed_roles and user.role not in allowed_roles:
                raise AppError("Acesso negado", 403)

            g.current_user = user
            return func(*args, **kwargs)

        return wrapper

    return decorator
