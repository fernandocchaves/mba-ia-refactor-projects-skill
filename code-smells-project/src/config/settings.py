from pathlib import Path
import os
import secrets


BASE_DIR = Path(__file__).resolve().parents[2]


class Settings:
    # Sem SECRET_KEY no ambiente, gera uma chave aleatoria por processo:
    # tokens emitidos deixam de valer ao reiniciar, mas nada fica hardcoded.
    SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    HOST = os.getenv("FLASK_HOST", "127.0.0.1")
    PORT = int(os.getenv("FLASK_PORT", "5000"))
    DB_PATH = os.getenv("DB_PATH", str(BASE_DIR / "loja.db"))
    TOKEN_MAX_AGE_SECONDS = int(os.getenv("TOKEN_MAX_AGE_SECONDS", "3600"))
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*")
