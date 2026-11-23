from flask import Blueprint, jsonify, request

from controllers import user_controller
from middlewares.auth import optional_current_user, public, require_auth

user_bp = Blueprint('users', __name__)

@user_bp.route('/users', methods=['GET'])
@require_auth(['admin', 'manager'])
def get_users():
    payload, status, headers = user_controller.get_users(request.args)
    return jsonify(payload), status, headers

@user_bp.route('/users/<int:user_id>', methods=['GET'])
@require_auth()
def get_user(user_id):
    payload, status = user_controller.get_user(user_id)
    return jsonify(payload), status

@user_bp.route('/users', methods=['POST'])
@public  # cadastro aberto cria apenas role `user`; role privilegiado exige token de admin
def create_user():
    payload, status = user_controller.create_user(request.get_json(silent=True), optional_current_user())
    return jsonify(payload), status

@user_bp.route('/users/<int:user_id>', methods=['PUT'])
@require_auth()
def update_user(user_id):
    payload, status = user_controller.update_user(user_id, request.get_json(silent=True))
    return jsonify(payload), status

@user_bp.route('/users/<int:user_id>', methods=['DELETE'])
@require_auth(['admin'])
def delete_user(user_id):
    payload, status = user_controller.delete_user(user_id)
    return jsonify(payload), status

@user_bp.route('/users/<int:user_id>/tasks', methods=['GET'])
@require_auth()
def get_user_tasks(user_id):
    payload, status = user_controller.get_user_tasks(user_id)
    return jsonify(payload), status

@user_bp.route('/login', methods=['POST'])
@public
def login():
    payload, status = user_controller.login(request.get_json(silent=True))
    return jsonify(payload), status
