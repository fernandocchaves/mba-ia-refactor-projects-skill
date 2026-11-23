from flask import Blueprint, jsonify, request

from src.controllers import product_controller
from src.middlewares.auth import ADMIN, PUBLIC, access


product_bp = Blueprint("products", __name__)


@product_bp.get("/produtos")
@access(PUBLIC)
def list_products():
    return jsonify({"dados": product_controller.list_products(), "sucesso": True}), 200


@product_bp.get("/produtos/busca")
@access(PUBLIC)
def search_products():
    result = product_controller.search_products(request.args)
    return jsonify({"dados": result, "total": len(result), "sucesso": True}), 200


@product_bp.get("/produtos/<int:product_id>")
@access(PUBLIC)
def get_product(product_id):
    return jsonify({"dados": product_controller.get_product(product_id), "sucesso": True}), 200


@product_bp.post("/produtos")
@access(ADMIN)
def create_product():
    result = product_controller.create_product(request.get_json(silent=True))
    return jsonify({"dados": result, "sucesso": True, "mensagem": "Produto criado"}), 201


@product_bp.put("/produtos/<int:product_id>")
@access(ADMIN)
def update_product(product_id):
    product_controller.update_product(product_id, request.get_json(silent=True))
    return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200


@product_bp.delete("/produtos/<int:product_id>")
@access(ADMIN)
def delete_product(product_id):
    product_controller.delete_product(product_id)
    return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200
