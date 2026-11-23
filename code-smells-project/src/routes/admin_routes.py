from flask import Blueprint, jsonify, request

from src.controllers import admin_controller
from src.middlewares.auth import ADMIN, access


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.post("/reset-db")
@access(ADMIN)
def reset_database():
    return jsonify(admin_controller.reset_data()), 200


@admin_bp.post("/query")
@access(ADMIN)
def run_query():
    return jsonify(admin_controller.run_admin_query(request.get_json(silent=True))), 200
