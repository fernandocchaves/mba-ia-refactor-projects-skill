"""Autenticacao/autorizacao (playbook, padrao 13).

Toda rota declara a politica com `@public` ou `@require_auth(roles)`. O boot
chama `assert_all_routes_have_policy` e falha se alguma rota nao declarar
politica, entao uma rota nova nunca nasce aberta por esquecimento.
"""

from functools import wraps

from flask import current_app, g, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from database import db
from middlewares.error_handler import AppError


def _serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"])


def generate_token(user):
    return _serializer().dumps({"user_id": user.id, "role": user.role})


def decode_token(token):
    max_age = current_app.config["TOKEN_MAX_AGE_SECONDS"]
    return _serializer().loads(token, max_age=max_age)


def _bearer_token():
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return None
    return auth_header.split(" ", 1)[1].strip() or None


def _authenticate():
    token = _bearer_token()
    if not token:
        raise AppError("Token de autenticacao ausente", 401)
    try:
        payload = decode_token(token)
    except SignatureExpired as exc:
        raise AppError("Token expirado", 401) from exc
    except BadSignature as exc:
        raise AppError("Token invalido", 401) from exc

    from models.user import User

    user = db.session.get(User, payload.get("user_id"))
    if not user or not user.active:
        raise AppError("Usuario inativo ou nao encontrado", 401)
    return user


def optional_current_user():
    """Usuario do token, se houver um valido; None para chamadas anonimas."""
    if not _bearer_token():
        return None
    return _authenticate()


def require_auth(allowed_roles=None):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            user = _authenticate()
            if allowed_roles and user.role not in allowed_roles:
                raise AppError("Acesso negado", 403)
            g.current_user = user
            return func(*args, **kwargs)

        wrapper.access_policy = {"roles": list(allowed_roles or []) or "authenticated"}
        return wrapper

    return decorator


def public(func):
    func.access_policy = {"roles": "public"}
    return func


def assert_all_routes_have_policy(app):
    missing = sorted(
        rule.rule
        for rule in app.url_map.iter_rules()
        if getattr(app.view_functions.get(rule.endpoint), "access_policy", None) is None
    )
    if missing:
        raise RuntimeError(f"Rotas sem politica de acesso: {', '.join(missing)}")
