from collections import OrderedDict

from .database import get_db
from .product_model import get_products_by_ids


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

    total = 0
    normalized_items = []
    for item in itens:
        product = products.get(item["produto_id"])
        if product is None:
            raise ValueError(f"Produto {item['produto_id']} nao encontrado")

        quantidade = item["quantidade"]
        if quantidade <= 0:
            raise ValueError("Quantidade deve ser maior que zero")
        if product["estoque"] < quantidade:
            raise ValueError(f"Estoque insuficiente para {product['nome']}")

        total += product["preco"] * quantidade
        normalized_items.append((item["produto_id"], quantidade, product["preco"]))

    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, 'pendente', ?)",
        (usuario_id, total),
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


def sales_report():
    db = get_db()
    total_pedidos = db.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0]
    faturamento = db.execute("SELECT COALESCE(SUM(total), 0) FROM pedidos").fetchone()[0]
    pendentes = db.execute("SELECT COUNT(*) FROM pedidos WHERE status = 'pendente'").fetchone()[0]
    aprovados = db.execute("SELECT COUNT(*) FROM pedidos WHERE status = 'aprovado'").fetchone()[0]
    cancelados = db.execute("SELECT COUNT(*) FROM pedidos WHERE status = 'cancelado'").fetchone()[0]

    desconto = 0
    if faturamento > 10000:
        desconto = faturamento * 0.1
    elif faturamento > 5000:
        desconto = faturamento * 0.05
    elif faturamento > 1000:
        desconto = faturamento * 0.02

    return {
        "total_pedidos": total_pedidos,
        "faturamento_bruto": round(faturamento, 2),
        "desconto_aplicavel": round(desconto, 2),
        "faturamento_liquido": round(faturamento - desconto, 2),
        "pedidos_pendentes": pendentes,
        "pedidos_aprovados": aprovados,
        "pedidos_cancelados": cancelados,
        "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos else 0,
    }


def order_exists(pedido_id):
    row = get_db().execute("SELECT 1 FROM pedidos WHERE id = ?", (pedido_id,)).fetchone()
    return row is not None
