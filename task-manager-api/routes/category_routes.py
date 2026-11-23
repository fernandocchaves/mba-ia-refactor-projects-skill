from flask import Blueprint, jsonify, request

from controllers import category_controller
from middlewares.auth import require_auth
from utils.helpers import PRIVILEGED_ROLES

category_bp = Blueprint('categories', __name__)


@category_bp.route('/categories', methods=['GET'])
@require_auth(PRIVILEGED_ROLES)
def get_categories():
    payload, status = category_controller.get_categories()
    return jsonify(payload), status


@category_bp.route('/categories', methods=['POST'])
@require_auth(PRIVILEGED_ROLES)
def create_category():
    payload, status = category_controller.create_category(request.get_json(silent=True))
    return jsonify(payload), status


@category_bp.route('/categories/<int:cat_id>', methods=['PUT'])
@require_auth(PRIVILEGED_ROLES)
def update_category(cat_id):
    payload, status = category_controller.update_category(cat_id, request.get_json(silent=True))
    return jsonify(payload), status


@category_bp.route('/categories/<int:cat_id>', methods=['DELETE'])
@require_auth(PRIVILEGED_ROLES)
def delete_category(cat_id):
    payload, status = category_controller.delete_category(cat_id)
    return jsonify(payload), status
