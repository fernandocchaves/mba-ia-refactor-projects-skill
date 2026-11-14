from flask import Flask
from flask_cors import CORS

from src.config.settings import Settings
from src.middlewares.error_handler import register_error_handlers
from src.models.database import close_db, init_db
from src.routes.api_routes import api_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Settings)

    CORS(app)
    app.register_blueprint(api_bp)
    register_error_handlers(app)
    app.teardown_appcontext(close_db)

    with app.app_context():
        init_db()

    return app
