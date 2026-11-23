from flask import Blueprint, jsonify, request

from controllers import task_controller
from middlewares.auth import require_auth

task_bp = Blueprint('tasks', __name__)

@task_bp.route('/tasks', methods=['GET'])
@require_auth()
def get_tasks():
    payload, status, headers = task_controller.get_tasks(request.args)
    return jsonify(payload), status, headers

@task_bp.route('/tasks/<int:task_id>', methods=['GET'])
@require_auth()
def get_task(task_id):
    payload, status = task_controller.get_task(task_id)
    return jsonify(payload), status

@task_bp.route('/tasks', methods=['POST'])
@require_auth()
def create_task():
    payload, status = task_controller.create_task(request.get_json(silent=True))
    return jsonify(payload), status

@task_bp.route('/tasks/<int:task_id>', methods=['PUT'])
@require_auth()
def update_task(task_id):
    payload, status = task_controller.update_task(task_id, request.get_json(silent=True))
    return jsonify(payload), status

@task_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
@require_auth()
def delete_task(task_id):
    payload, status = task_controller.delete_task(task_id)
    return jsonify(payload), status

@task_bp.route('/tasks/search', methods=['GET'])
@require_auth()
def search_tasks():
    payload, status = task_controller.search_tasks(request.args)
    return jsonify(payload), status

@task_bp.route('/tasks/stats', methods=['GET'])
@require_auth()
def task_stats():
    payload, status = task_controller.task_stats()
    return jsonify(payload), status
