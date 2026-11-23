import sqlite3

from src.middlewares.error_handler import NotFoundError, ValidationError
from src.models import product_model


VALID_CATEGORIES = {"informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"}


def _validate_product_payload(data):
    """Regra unica para create e update (antes duplicada e divergente)."""
    if not data:
        raise ValidationError("Dados invalidos")

    nome = str(data.get("nome", "")).strip()
    descricao = str(data.get("descricao", "") or "").strip()
    categoria = str(data.get("categoria", "geral")).strip().lower()

    if not nome:
        raise ValidationError("Nome e obrigatorio")
    if not 2 <= len(nome) <= 200:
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
        raise ValidationError("Categoria invalida. Validas: " + ", ".join(sorted(VALID_CATEGORIES)))

    return nome, descricao, preco, estoque, categoria


def _parse_price(value, field):
    if value in (None, ""):
        return None
    try:
        return float(value)
    except ValueError:
        raise ValidationError(f"{field} invalido")


def list_products():
    return product_model.list_products()


def get_product(product_id):
    product = product_model.get_product_by_id(product_id)
    if not product:
        raise NotFoundError("Produto nao encontrado")
    return product


def search_products(args):
    return product_model.search_products(
        str(args.get("q", "")).strip(),
        args.get("categoria") or None,
        _parse_price(args.get("preco_min"), "preco_min"),
        _parse_price(args.get("preco_max"), "preco_max"),
    )


def create_product(data):
    product_id = product_model.create_product(*_validate_product_payload(data))
    return {"id": product_id}


def update_product(product_id, data):
    get_product(product_id)
    product_model.update_product(product_id, *_validate_product_payload(data))


def delete_product(product_id):
    get_product(product_id)
    try:
        product_model.delete_product(product_id)
    except sqlite3.IntegrityError:
        raise ValidationError("Produto possui pedidos vinculados e nao pode ser removido", 409)
