from flask import current_app

from src.middlewares.error_handler import NotFoundError, ValidationError
from src.models import order_model, user_model


VALID_STATUSES = {"pendente", "aprovado", "enviado", "entregue", "cancelado"}


def create_order(data):
    if not data:
        raise ValidationError("Dados invalidos")

    usuario_id = data.get("usuario_id")
    itens = data.get("itens", [])

    try:
        usuario_id = int(usuario_id)
    except (TypeError, ValueError):
        raise ValidationError("Usuario ID e obrigatorio")

    if not user_model.user_exists(usuario_id):
        raise ValidationError("Usuario nao encontrado")
    if not isinstance(itens, list) or not itens:
        raise ValidationError("Pedido deve ter pelo menos 1 item")

    normalized_items = []
    for item in itens:
        try:
            produto_id = int(item.get("produto_id"))
            quantidade = int(item.get("quantidade"))
        except (TypeError, ValueError, AttributeError):
            raise ValidationError("Itens do pedido sao invalidos")
        normalized_items.append({"produto_id": produto_id, "quantidade": quantidade})

    try:
        result = order_model.create_order(usuario_id, normalized_items)
    except ValueError as error:
        raise ValidationError(str(error))

    current_app.logger.info("Pedido %s criado para usuario %s", result["pedido_id"], usuario_id)
    return result


def list_orders(usuario_id=None):
    if usuario_id is not None and not user_model.user_exists(usuario_id):
        raise NotFoundError("Usuario nao encontrado")
    return order_model.list_orders(usuario_id)


def update_status(pedido_id, data):
    if not data:
        raise ValidationError("Dados invalidos")
    novo_status = str(data.get("status", "")).strip().lower()
    if novo_status not in VALID_STATUSES:
        raise ValidationError("Status invalido")
    if not order_model.order_exists(pedido_id):
        raise NotFoundError("Pedido nao encontrado")

    order_model.update_order_status(pedido_id, novo_status)
    current_app.logger.info("Pedido %s atualizado para %s", pedido_id, novo_status)


def sales_report():
    return order_model.sales_report()
