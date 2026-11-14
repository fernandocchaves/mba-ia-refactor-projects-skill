from .database import get_db, hash_password, verify_password


USER_PUBLIC_QUERY = """
SELECT id, nome, email, tipo, criado_em
FROM usuarios
"""


def serialize_user(row):
    return {
        "id": row["id"],
        "nome": row["nome"],
        "email": row["email"],
        "tipo": row["tipo"],
        "criado_em": row["criado_em"],
    }


def list_users():
    rows = get_db().execute(USER_PUBLIC_QUERY + " ORDER BY id").fetchall()
    return [serialize_user(row) for row in rows]


def get_user_by_id(user_id):
    row = get_db().execute(USER_PUBLIC_QUERY + " WHERE id = ?", (user_id,)).fetchone()
    return serialize_user(row) if row else None


def get_user_record_by_email(email):
    return get_db().execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()


def create_user(nome, email, senha, tipo="cliente"):
    db = get_db()
    cursor = db.execute(
        "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
        (nome, email, hash_password(senha), tipo),
    )
    db.commit()
    return cursor.lastrowid


def authenticate_user(email, senha):
    row = get_user_record_by_email(email)
    if row and verify_password(row["senha"], senha):
        return serialize_user(row)
    return None


def user_exists(user_id):
    row = get_db().execute("SELECT 1 FROM usuarios WHERE id = ?", (user_id,)).fetchone()
    return row is not None
