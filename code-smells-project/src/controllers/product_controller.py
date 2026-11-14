from src.middlewares.error_handler import NotFoundError, ValidationError
from src.models import product_model


VALID_CATEGORIES = {"informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"}


def _validate_product_payload(data):
    if not data:
        raise ValidationError("Dados invalidos")

    nome = str(data.get("nome", "")).strip()
    descricao = str(data.get("descricao", "")).strip()
    categoria = str(data.get("categoria", "geral")).strip().lower()

    if not nome:
        raise ValidationError("Nome e obrigatorio")
    if len(nome) < 2 or len(nome) > 200:
        raise ValidationError("Nome deve ter entre 2 e 200 caracteres")

    try:
        preco = float(data.get("preco"))
    except (TypeError, ValueError):
        raise ValidationError("Preco invalido")

    try:
        estoque = int(data.get("estoque"))
    except (TypeError, ValueError):
        raise ValidationError("Estoque invalido")

    if preco < 0:
        raise ValidationError("Preco nao pode ser negativo")
    if estoque < 0:
        raise ValidationError("Estoque nao pode ser negativo")
    if categoria not in VALID_CATEGORIES:
        raise ValidationError("Categoria invalida")

    return nome, descricao, preco, estoque, categoria


def list_products():
    return product_model.list_products()


def get_product(product_id):
    product = product_model.get_product_by_id(product_id)
    if not product:
        raise NotFoundError("Produto nao encontrado")
    return product


def create_product(data):
    nome, descricao, preco, estoque, categoria = _validate_product_payload(data)
    product_id = product_model.create_product(nome, descricao, preco, estoque, categoria)
    return {"id": product_id}


def update_product(product_id, data):
    if not product_model.get_product_by_id(product_id):
        raise NotFoundError("Produto nao encontrado")
    nome, descricao, preco, estoque, categoria = _validate_product_payload(data)
    product_model.update_product(product_id, nome, descricao, preco, estoque, categoria)


def delete_product(product_id):
    if not product_model.get_product_by_id(product_id):
        raise NotFoundError("Produto nao encontrado")
    product_model.delete_product(product_id)


def search_products(term, categoria, preco_min, preco_max):
    return product_model.search_products(term, categoria, preco_min, preco_max)
