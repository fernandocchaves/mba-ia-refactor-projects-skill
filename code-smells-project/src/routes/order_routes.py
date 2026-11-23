from flask import Blueprint, jsonify, request

from src.controllers import order_controller
from src.middlewares.auth import ADMIN, AUTHENTICATED, OWNER_OR_ADMIN, access, current_user


order_bp = Blueprint("orders", __name__)


@order_bp.post("/pedidos")
@access(AUTHENTICATED)
def create_order():
    result = order_controller.create_order(current_user(), request.get_json(silent=True))
    return jsonify({"dados": result, "sucesso": True, "mensagem": "Pedido criado com sucesso"}), 201


@order_bp.get("/pedidos")
@access(ADMIN)
def list_orders():
    return jsonify({"dados": order_controller.list_orders(), "sucesso": True}), 200


@order_bp.get("/pedidos/usuario/<int:usuario_id>")
@access(OWNER_OR_ADMIN, owner_arg="usuario_id")
def list_user_orders(usuario_id):
    return jsonify({"dados": order_controller.list_orders(usuario_id), "sucesso": True}), 200


@order_bp.put("/pedidos/<int:pedido_id>/status")
@access(ADMIN)
def update_order_status(pedido_id):
    order_controller.update_status(pedido_id, request.get_json(silent=True))
    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200


@order_bp.get("/relatorios/vendas")
@access(ADMIN)
def sales_report():
    return jsonify({"dados": order_controller.sales_report(), "sucesso": True}), 200
