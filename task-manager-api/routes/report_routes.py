from flask import Blueprint, jsonify, request

from controllers import report_controller
from middlewares.auth import require_auth

report_bp = Blueprint('reports', __name__)

@report_bp.route('/reports/summary', methods=['GET'])
@require_auth(['admin', 'manager'])
def summary_report():
    payload, status = report_controller.summary_report()
    return jsonify(payload), status

@report_bp.route('/reports/user/<int:user_id>', methods=['GET'])
@require_auth(['admin', 'manager'])
def user_report(user_id):
    payload, status = report_controller.user_report(user_id)
    return jsonify(payload), status

@report_bp.route('/categories', methods=['GET'])
@require_auth(['admin', 'manager'])
def get_categories():
    payload, status = report_controller.get_categories()
    return jsonify(payload), status

@report_bp.route('/categories', methods=['POST'])
@require_auth(['admin', 'manager'])
def create_category():
    payload, status = report_controller.create_category(request.get_json())
    return jsonify(payload), status

@report_bp.route('/categories/<int:cat_id>', methods=['PUT'])
@require_auth(['admin', 'manager'])
def update_category(cat_id):
    payload, status = report_controller.update_category(cat_id, request.get_json())
    return jsonify(payload), status

@report_bp.route('/categories/<int:cat_id>', methods=['DELETE'])
@require_auth(['admin', 'manager'])
def delete_category(cat_id):
    payload, status = report_controller.delete_category(cat_id)
    return jsonify(payload), status
