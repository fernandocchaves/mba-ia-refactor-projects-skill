from flask import Blueprint, jsonify

from controllers import report_controller
from middlewares.auth import require_auth
from utils.helpers import PRIVILEGED_ROLES

report_bp = Blueprint('reports', __name__)


@report_bp.route('/reports/summary', methods=['GET'])
@require_auth(PRIVILEGED_ROLES)
def summary_report():
    payload, status = report_controller.summary_report()
    return jsonify(payload), status


@report_bp.route('/reports/user/<int:user_id>', methods=['GET'])
@require_auth(PRIVILEGED_ROLES)
def user_report(user_id):
    payload, status = report_controller.user_report(user_id)
    return jsonify(payload), status
