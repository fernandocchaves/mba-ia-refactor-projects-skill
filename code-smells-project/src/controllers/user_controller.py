from flask import current_app

from src.middlewares.auth import generate_token
from src.middlewares.error_handler import NotFoundError, UnauthorizedError, ValidationError
from src.models import user_model


def list_users():
    return user_model.list_users()


def get_user(user_id):
    user = user_model.get_user_by_id(user_id)
    if not user:
        raise NotFoundError("Usuario nao encontrado")
    return user


def create_user(data):
    """Cadastro publico: sempre cria `cliente`; papel nao vem do corpo."""
    if not data:
        raise ValidationError("Dados invalidos")

    nome = str(data.get("nome", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    senha = str(data.get("senha", ""))

    if not nome or not email or not senha:
        raise ValidationError("Nome, email e senha sao obrigatorios")
    if "@" not in email:
        raise ValidationError("Email invalido")
    if len(senha) < 6:
        raise ValidationError("Senha deve ter no minimo 6 caracteres")
    if user_model.get_user_record_by_email(email):
        raise ValidationError("Email ja cadastrado")

    user_id = user_model.create_user(nome, email, senha, "cliente")
    current_app.logger.info("Usuario %s cadastrado", user_id)
    return {"id": user_id}


def authenticate(data):
    if not data:
        raise ValidationError("Dados invalidos")

    email = str(data.get("email", "")).strip().lower()
    senha = str(data.get("senha", ""))
    if not email or not senha:
        raise ValidationError("Email e senha sao obrigatorios")

    user = user_model.authenticate_user(email, senha)
    if not user:
        current_app.logger.info("Falha de login")
        raise UnauthorizedError("Email ou senha invalidos")

    return {
        "usuario": user,
        "token": generate_token(user),
        "expira_em_segundos": current_app.config["TOKEN_MAX_AGE_SECONDS"],
    }
