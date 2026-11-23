"""Autenticacao e autorizacao centralizadas (playbook, padrao 13).

Cada rota declara sua politica com ``@access(...)``. ``enforce_access`` roda em
``before_request`` para TODA requisicao e nega por padrao: rota sem politica
declarada responde 403, e ``assert_all_routes_have_policy`` impede o boot se
alguma rota registrada ficar sem politica.
"""

from flask import current_app, g, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from src.middlewares.error_handler import ForbiddenError, UnauthorizedError


PUBLIC = "public"
AUTHENTICATED = "authenticated"
OWNER_OR_ADMIN = "owner_or_admin"
ADMIN = "admin"

_POLICIES = {PUBLIC, AUTHENTICATED, OWNER_OR_ADMIN, ADMIN}
_TOKEN_SALT = "auth-token"


def access(policy, owner_arg=None):
    """Declara a politica de acesso da view; lida por ``enforce_access``."""
    if policy not in _POLICIES:
        raise ValueError(f"Politica de acesso desconhecida: {policy}")
    if policy == OWNER_OR_ADMIN and not owner_arg:
        raise ValueError("owner_or_admin exige owner_arg")

    def decorator(view):
        view.access_policy = {"policy": policy, "owner_arg": owner_arg}
        return view

    return decorator


def _serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt=_TOKEN_SALT)


def generate_token(user):
    return _serializer().dumps({"sub": user["id"], "role": user["tipo"]})


def _authenticate_bearer():
    header = request.headers.get("Authorization", "")
    scheme, _, token = header.partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        raise UnauthorizedError("Token de autenticacao ausente")

    try:
        payload = _serializer().loads(
            token.strip(), max_age=current_app.config["TOKEN_MAX_AGE_SECONDS"]
        )
    except SignatureExpired as error:
        raise UnauthorizedError("Token expirado") from error
    except BadSignature as error:
        raise UnauthorizedError("Token invalido") from error

    # Papel e existencia vem do banco: usuario removido ou rebaixado perde acesso.
    from src.models import user_model

    user = user_model.get_user_by_id(payload.get("sub"))
    if not user:
        raise UnauthorizedError("Usuario do token nao encontrado")
    return user


def enforce_access():
    """Registrado em ``app.before_request``: cobre todas as rotas da aplicacao."""
    if request.method == "OPTIONS":  # preflight CORS nao carrega credencial
        return None

    view = current_app.view_functions.get(request.endpoint)
    if view is None:  # 404/405: o Flask responde normalmente
        return None

    rule = getattr(view, "access_policy", None)
    if rule is None:
        raise ForbiddenError("Rota sem politica de acesso")

    if rule["policy"] == PUBLIC:
        g.current_user = None
        return None

    user = _authenticate_bearer()
    g.current_user = user

    if rule["policy"] == ADMIN and user["tipo"] != "admin":
        raise ForbiddenError("Acesso restrito a administradores")

    if rule["policy"] == OWNER_OR_ADMIN and user["tipo"] != "admin":
        owner_id = (request.view_args or {}).get(rule["owner_arg"])
        if owner_id != user["id"]:
            raise ForbiddenError("Acesso negado a recurso de outro usuario")

    return None


def assert_all_routes_have_policy(app):
    """Falha no boot se alguma rota registrada nao declarar politica."""
    missing = sorted(
        rule.rule
        for rule in app.url_map.iter_rules()
        if getattr(app.view_functions.get(rule.endpoint), "access_policy", None) is None
    )
    if missing:
        raise RuntimeError(f"Rotas sem politica de acesso: {', '.join(missing)}")


def current_user():
    return g.get("current_user")
