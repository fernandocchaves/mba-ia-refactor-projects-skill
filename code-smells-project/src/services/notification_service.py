"""Notificacoes simuladas, isoladas do fluxo HTTP.

O legado fazia `print("ENVIANDO EMAIL/SMS/PUSH ...")` dentro do controller.
Aqui ficam como log estruturado, prontas para trocar por um provedor real.
"""

from flask import current_app

from src.models.order_model import STATUS_APROVADO, STATUS_CANCELADO


def order_created(pedido_id, usuario_id):
    current_app.logger.info(
        "Notificacao: pedido %s criado para usuario %s (email/sms/push)", pedido_id, usuario_id
    )


def order_status_changed(pedido_id, novo_status):
    if novo_status == STATUS_APROVADO:
        current_app.logger.info("Notificacao: pedido %s aprovado, preparar envio", pedido_id)
    elif novo_status == STATUS_CANCELADO:
        current_app.logger.info("Notificacao: pedido %s cancelado, devolver estoque", pedido_id)
