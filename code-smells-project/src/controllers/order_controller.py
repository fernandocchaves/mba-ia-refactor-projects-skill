from flask import current_app

from src.middlewares.error_handler import ForbiddenError, NotFoundError, ValidationError
from src.models import order_model, user_model
from src.services import notification_service


def _resolve_order_owner(requester, requested_user_id):
    """Cliente so cria pedido para si; admin pode criar em nome de outro usuario."""
    if requested_user_id in (None, ""):
        return requester["id"]
    try:
        usuario_id = int(requested_user_id)
    except (TypeError, ValueError):
        raise ValidationError("Usuario ID invalido")
    if usuario_id != requester["id"] and requester["tipo"] != "admin":
        raise ForbiddenError("Nao e permitido criar pedido para outro usuario")
    return usuario_id


def _normalize_items(itens):
    if not isinstance(itens, list) or not itens:
        raise ValidationError("Pedido deve ter pelo menos 1 item")

    normalized = []
    for item in itens:
        try:
            produto_id = int(item.get("produto_id"))
            quantidade = int(item.get("quantidade"))
        except (TypeError, ValueError, AttributeError):
            raise ValidationError("Itens do pedido sao invalidos")
        if quantidade <= 0:
            raise ValidationError("Quantidade deve ser maior que zero")
        normalized.append({"produto_id": produto_id, "quantidade": quantidade})
    return normalized


def create_order(requester, data):
    if not data:
        raise ValidationError("Dados invalidos")

    usuario_id = _resolve_order_owner(requester, data.get("usuario_id"))
    if not user_model.user_exists(usuario_id):
        raise ValidationError("Usuario nao encontrado")
    itens = _normalize_items(data.get("itens"))

    try:
        result = order_model.create_order(usuario_id, itens)
    except ValueError as error:
        raise ValidationError(str(error))

    notification_service.order_created(result["pedido_id"], usuario_id)
    return result


def list_orders(usuario_id=None):
    if usuario_id is not None and not user_model.user_exists(usuario_id):
        raise NotFoundError("Usuario nao encontrado")
    return order_model.list_orders(usuario_id)


def update_status(pedido_id, data):
    if not data:
        raise ValidationError("Dados invalidos")
    novo_status = str(data.get("status", "")).strip().lower()
    if novo_status not in order_model.VALID_STATUSES:
        raise ValidationError("Status invalido")
    if not order_model.order_exists(pedido_id):
        raise NotFoundError("Pedido nao encontrado")

    order_model.update_order_status(pedido_id, novo_status)
    current_app.logger.info("Pedido %s atualizado para %s", pedido_id, novo_status)
    notification_service.order_status_changed(pedido_id, novo_status)


def sales_report():
    return order_model.sales_report()
