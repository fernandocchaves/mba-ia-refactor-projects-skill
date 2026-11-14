from pathlib import Path
import os
import secrets


BASE_DIR = Path(__file__).resolve().parents[2]


class Settings:
    SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    HOST = os.getenv("FLASK_HOST", "127.0.0.1")
    PORT = int(os.getenv("FLASK_PORT", "5000"))
    DB_PATH = os.getenv("DB_PATH", str(BASE_DIR / "loja.db"))
    ADMIN_TOKEN = os.getenv("ADMIN_TOKEN")
