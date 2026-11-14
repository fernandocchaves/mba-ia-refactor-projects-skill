from flask import Blueprint, jsonify, request

from src.controllers import admin_controller, order_controller, product_controller, system_controller, user_controller


api_bp = Blueprint("api_bp", __name__)


@api_bp.get("/")
def index():
    return jsonify(system_controller.index()), 200


@api_bp.get("/health")
def health():
    return jsonify(system_controller.health_check()), 200


@api_bp.get("/produtos")
def list_products():
    products = product_controller.list_products()
    return jsonify({"dados": products, "sucesso": True}), 200


@api_bp.get("/produtos/busca")
def search_products():
    preco_min = request.args.get("preco_min")
    preco_max = request.args.get("preco_max")
    preco_min = float(preco_min) if preco_min is not None else None
    preco_max = float(preco_max) if preco_max is not None else None

    result = product_controller.search_products(
        request.args.get("q", "").strip(),
        request.args.get("categoria"),
        preco_min,
        preco_max,
    )
    return jsonify({"dados": result, "total": len(result), "sucesso": True}), 200


@api_bp.get("/produtos/<int:product_id>")
def get_product(product_id):
    product = product_controller.get_product(product_id)
    return jsonify({"dados": product, "sucesso": True}), 200


@api_bp.post("/produtos")
def create_product():
    result = product_controller.create_product(request.get_json())
    return jsonify({"dados": result, "sucesso": True, "mensagem": "Produto criado"}), 201


@api_bp.put("/produtos/<int:product_id>")
def update_product(product_id):
    product_controller.update_product(product_id, request.get_json())
    return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200


@api_bp.delete("/produtos/<int:product_id>")
def delete_product(product_id):
    product_controller.delete_product(product_id)
    return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200


@api_bp.get("/usuarios")
def list_users():
    users = user_controller.list_users()
    return jsonify({"dados": users, "sucesso": True}), 200


@api_bp.get("/usuarios/<int:user_id>")
def get_user(user_id):
    user = user_controller.get_user(user_id)
    return jsonify({"dados": user, "sucesso": True}), 200


@api_bp.post("/usuarios")
def create_user():
    result = user_controller.create_user(request.get_json())
    return jsonify({"dados": result, "sucesso": True}), 201


@api_bp.post("/login")
def login():
    user = user_controller.authenticate(request.get_json())
    return jsonify({"dados": user, "sucesso": True, "mensagem": "Login OK"}), 200


@api_bp.post("/pedidos")
def create_order():
    result = order_controller.create_order(request.get_json())
    return jsonify({"dados": result, "sucesso": True, "mensagem": "Pedido criado com sucesso"}), 201


@api_bp.get("/pedidos")
def list_orders():
    orders = order_controller.list_orders()
    return jsonify({"dados": orders, "sucesso": True}), 200


@api_bp.get("/pedidos/usuario/<int:usuario_id>")
def list_user_orders(usuario_id):
    orders = order_controller.list_orders(usuario_id)
    return jsonify({"dados": orders, "sucesso": True}), 200


@api_bp.put("/pedidos/<int:pedido_id>/status")
def update_order_status(pedido_id):
    order_controller.update_status(pedido_id, request.get_json())
    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200


@api_bp.get("/relatorios/vendas")
def sales_report():
    report = order_controller.sales_report()
    return jsonify({"dados": report, "sucesso": True}), 200


@api_bp.post("/admin/reset-db")
def reset_database():
    result = admin_controller.reset_data()
    return jsonify(result), 200


@api_bp.post("/admin/query")
def run_query():
    result = admin_controller.run_admin_query(request.get_json())
    return jsonify(result), 200
