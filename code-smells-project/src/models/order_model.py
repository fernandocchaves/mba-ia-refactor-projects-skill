from collections import OrderedDict

from .database import get_db
from .product_model import get_products_by_ids


STATUS_PENDENTE = "pendente"
STATUS_APROVADO = "aprovado"
STATUS_ENVIADO = "enviado"
STATUS_ENTREGUE = "entregue"
STATUS_CANCELADO = "cancelado"
VALID_STATUSES = frozenset(
    {STATUS_PENDENTE, STATUS_APROVADO, STATUS_ENVIADO, STATUS_ENTREGUE, STATUS_CANCELADO}
)

# Faixas de desconto do relatorio de vendas: (faturamento acima de, taxa), da maior para a menor.
SALES_DISCOUNT_TIERS = ((10000, 0.10), (5000, 0.05), (1000, 0.02))


def _build_order_map(rows):
    orders = OrderedDict()
    for row in rows:
        order_id = row["pedido_id"]
        if order_id not in orders:
            orders[order_id] = {
                "id": order_id,
                "usuario_id": row["usuario_id"],
                "status": row["status"],
                "total": row["total"],
                "criado_em": row["criado_em"],
                "itens": [],
            }

        if row["item_id"] is not None:
            orders[order_id]["itens"].append(
                {
                    "produto_id": row["produto_id"],
                    "produto_nome": row["produto_nome"],
                    "quantidade": row["quantidade"],
                    "preco_unitario": row["preco_unitario"],
                }
            )

    return list(orders.values())


def create_order(usuario_id, itens):
    db = get_db()
    product_ids = [item["produto_id"] for item in itens]
    products = get_products_by_ids(product_ids)

    requested = OrderedDict()
    for item in itens:
        if item["quantidade"] <= 0:
            raise ValueError("Quantidade deve ser maior que zero")
        requested[item["produto_id"]] = requested.get(item["produto_id"], 0) + item["quantidade"]

    total = 0
    normalized_items = []
    for produto_id, quantidade in requested.items():
        product = products.get(produto_id)
        if product is None:
            raise ValueError(f"Produto {produto_id} nao encontrado")
        if product["estoque"] < quantidade:
            raise ValueError(f"Estoque insuficiente para {product['nome']}")

        total += product["preco"] * quantidade
        normalized_items.append((produto_id, quantidade, product["preco"]))

    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
        (usuario_id, STATUS_PENDENTE, total),
    )
    pedido_id = cursor.lastrowid

    for produto_id, quantidade, preco_unitario in normalized_items:
        cursor.execute(
            "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
            (pedido_id, produto_id, quantidade, preco_unitario),
        )
        cursor.execute(
            "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
            (quantidade, produto_id),
        )

    db.commit()
    return {"pedido_id": pedido_id, "total": round(total, 2)}


def list_orders(usuario_id=None):
    query = """
    SELECT
        p.id AS pedido_id,
        p.usuario_id,
        p.status,
        p.total,
        p.criado_em,
        i.id AS item_id,
        i.produto_id,
        i.quantidade,
        i.preco_unitario,
        pr.nome AS produto_nome
    FROM pedidos p
    LEFT JOIN itens_pedido i ON i.pedido_id = p.id
    LEFT JOIN produtos pr ON pr.id = i.produto_id
    """
    params = []
    if usuario_id is not None:
        query += " WHERE p.usuario_id = ?"
        params.append(usuario_id)
    query += " ORDER BY p.id, i.id"

    rows = get_db().execute(query, tuple(params)).fetchall()
    return _build_order_map(rows)


def update_order_status(pedido_id, novo_status):
    db = get_db()
    cursor = db.execute("UPDATE pedidos SET status = ? WHERE id = ?", (novo_status, pedido_id))
    db.commit()
    return cursor.rowcount > 0


def _discount_rate(faturamento):
    for threshold, rate in SALES_DISCOUNT_TIERS:
        if faturamento > threshold:
            return rate
    return 0


def sales_report():
    db = get_db()
    total_pedidos = db.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0]
    faturamento = db.execute("SELECT COALESCE(SUM(total), 0) FROM pedidos").fetchone()[0]
    por_status = dict(
        db.execute("SELECT status, COUNT(*) FROM pedidos GROUP BY status").fetchall()
    )

    desconto = faturamento * _discount_rate(faturamento)

    return {
        "total_pedidos": total_pedidos,
        "faturamento_bruto": round(faturamento, 2),
        "desconto_aplicavel": round(desconto, 2),
        "faturamento_liquido": round(faturamento - desconto, 2),
        "pedidos_pendentes": por_status.get(STATUS_PENDENTE, 0),
        "pedidos_aprovados": por_status.get(STATUS_APROVADO, 0),
        "pedidos_cancelados": por_status.get(STATUS_CANCELADO, 0),
        "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos else 0,
    }


def order_exists(pedido_id):
    row = get_db().execute("SELECT 1 FROM pedidos WHERE id = ?", (pedido_id,)).fetchone()
    return row is not None
