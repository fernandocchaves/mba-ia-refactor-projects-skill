from .database import get_db


BASE_PRODUCT_QUERY = """
SELECT id, nome, descricao, preco, estoque, categoria, ativo, criado_em
FROM produtos
"""


def serialize_product(row):
    return {
        "id": row["id"],
        "nome": row["nome"],
        "descricao": row["descricao"],
        "preco": row["preco"],
        "estoque": row["estoque"],
        "categoria": row["categoria"],
        "ativo": row["ativo"],
        "criado_em": row["criado_em"],
    }


def list_products():
    rows = get_db().execute(BASE_PRODUCT_QUERY + " ORDER BY id").fetchall()
    return [serialize_product(row) for row in rows]


def get_product_by_id(product_id):
    row = get_db().execute(BASE_PRODUCT_QUERY + " WHERE id = ?", (product_id,)).fetchone()
    return serialize_product(row) if row else None


def create_product(nome, descricao, preco, estoque, categoria):
    db = get_db()
    cursor = db.execute(
        "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
        (nome, descricao, preco, estoque, categoria),
    )
    db.commit()
    return cursor.lastrowid


def update_product(product_id, nome, descricao, preco, estoque, categoria):
    db = get_db()
    db.execute(
        """
        UPDATE produtos
        SET nome = ?, descricao = ?, preco = ?, estoque = ?, categoria = ?
        WHERE id = ?
        """,
        (nome, descricao, preco, estoque, categoria, product_id),
    )
    db.commit()


def delete_product(product_id):
    db = get_db()
    db.execute("DELETE FROM produtos WHERE id = ?", (product_id,))
    db.commit()


def search_products(term=None, categoria=None, preco_min=None, preco_max=None):
    clauses = []
    params = []

    if term:
        clauses.append("(nome LIKE ? OR descricao LIKE ?)")
        wildcard = f"%{term}%"
        params.extend([wildcard, wildcard])
    if categoria:
        clauses.append("categoria = ?")
        params.append(categoria)
    if preco_min is not None:
        clauses.append("preco >= ?")
        params.append(preco_min)
    if preco_max is not None:
        clauses.append("preco <= ?")
        params.append(preco_max)

    query = BASE_PRODUCT_QUERY
    if clauses:
        query += " WHERE " + " AND ".join(clauses)
    query += " ORDER BY id"

    rows = get_db().execute(query, tuple(params)).fetchall()
    return [serialize_product(row) for row in rows]


def get_products_by_ids(product_ids):
    if not product_ids:
        return {}
    placeholders = ",".join(["?" for _ in product_ids])
    rows = get_db().execute(
        BASE_PRODUCT_QUERY + f" WHERE id IN ({placeholders})",
        tuple(product_ids),
    ).fetchall()
    return {row["id"]: serialize_product(row) for row in rows}
