from src.models.database import get_db


API_VERSION = "2.0.0"


def index():
    return {
        "mensagem": "Bem-vindo a API da Loja",
        "versao": API_VERSION,
        "endpoints": {
            "produtos": "/produtos",
            "usuarios": "/usuarios",
            "pedidos": "/pedidos",
            "login": "/login",
            "relatorios": "/relatorios/vendas",
            "health": "/health",
        },
        "autenticacao": "POST /login e envie Authorization: Bearer <token>",
    }


def health_check():
    # Sem segredos, caminhos ou contagens de negocio: apenas disponibilidade.
    get_db().execute("SELECT 1").fetchone()
    return {"status": "ok", "database": "connected", "versao": API_VERSION}
