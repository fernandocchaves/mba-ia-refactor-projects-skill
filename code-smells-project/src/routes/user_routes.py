from flask import Blueprint, jsonify, request

from src.controllers import user_controller
from src.middlewares.auth import ADMIN, OWNER_OR_ADMIN, PUBLIC, access


user_bp = Blueprint("users", __name__)


@user_bp.get("/usuarios")
@access(ADMIN)
def list_users():
    return jsonify({"dados": user_controller.list_users(), "sucesso": True}), 200


@user_bp.get("/usuarios/<int:user_id>")
@access(OWNER_OR_ADMIN, owner_arg="user_id")
def get_user(user_id):
    return jsonify({"dados": user_controller.get_user(user_id), "sucesso": True}), 200


@user_bp.post("/usuarios")
@access(PUBLIC)
def create_user():
    result = user_controller.create_user(request.get_json(silent=True))
    return jsonify({"dados": result, "sucesso": True}), 201


@user_bp.post("/login")
@access(PUBLIC)
def login():
    result = user_controller.authenticate(request.get_json(silent=True))
    return jsonify(
        {
            "dados": result["usuario"],
            "token": result["token"],
            "tipo_token": "Bearer",
            "expira_em_segundos": result["expira_em_segundos"],
            "sucesso": True,
            "mensagem": "Login OK",
        }
    ), 200
