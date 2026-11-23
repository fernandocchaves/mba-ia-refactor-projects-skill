from flask import Blueprint, jsonify

from controllers import system_controller
from middlewares.auth import public

system_bp = Blueprint('system', __name__)


@system_bp.route('/')
@public
def index():
    payload, status = system_controller.index()
    return jsonify(payload), status


@system_bp.route('/health')
@public
def health():
    payload, status = system_controller.health()
    return jsonify(payload), status
