from flask import Blueprint, jsonify

from src.controllers import system_controller
from src.middlewares.auth import PUBLIC, access


system_bp = Blueprint("system", __name__)


@system_bp.get("/")
@access(PUBLIC)
def index():
    return jsonify(system_controller.index()), 200


@system_bp.get("/health")
@access(PUBLIC)
def health():
    return jsonify(system_controller.health_check()), 200
