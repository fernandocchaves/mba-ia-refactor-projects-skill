from flask import current_app, request

from src.middlewares.error_handler import ForbiddenError, ValidationError
from src.models.database import reset_database, run_select_query


def ensure_admin_access():
    configured_token = current_app.config.get("ADMIN_TOKEN")
    request_token = request.headers.get("X-Admin-Token")
    if not configured_token or request_token != configured_token:
        raise ForbiddenError("Acesso administrativo negado")


def reset_data():
    ensure_admin_access()
    reset_database()
    return {"mensagem": "Banco de dados resetado", "sucesso": True}


def run_admin_query(data):
    ensure_admin_access()
    if not data:
        raise ValidationError("Dados invalidos")

    query = str(data.get("sql", "")).strip()
    if not query:
        raise ValidationError("Query nao informada")
    if not query.upper().startswith("SELECT"):
        raise ValidationError("Somente queries SELECT sao permitidas")

    result = run_select_query(query)
    return {"dados": result, "sucesso": True}
