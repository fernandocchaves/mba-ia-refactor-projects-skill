import sqlite3

from flask import current_app

from src.middlewares.error_handler import ValidationError
from src.models.database import reset_database, run_select_query


# Autorizacao (papel admin) e feita pelo middleware central em src/middlewares/auth.py.


def reset_data():
    reset_database()
    current_app.logger.warning("Banco de dados resetado por administrador")
    return {"mensagem": "Banco de dados resetado", "sucesso": True}


def run_admin_query(data):
    if not data:
        raise ValidationError("Dados invalidos")

    query = str(data.get("sql", "")).strip()
    if not query:
        raise ValidationError("Query nao informada")
    if not query.upper().startswith("SELECT"):
        raise ValidationError("Somente queries SELECT sao permitidas")

    try:
        result = run_select_query(query)
    except sqlite3.Error as error:
        raise ValidationError(f"Query invalida: {error}")
    return {"dados": result, "sucesso": True}
