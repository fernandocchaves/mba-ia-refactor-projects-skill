from flask import Flask
from flask_cors import CORS

from src.config.settings import Settings
from src.middlewares.auth import assert_all_routes_have_policy, enforce_access
from src.middlewares.error_handler import register_error_handlers
from src.models.database import close_db, init_db
from src.routes import register_routes


def create_app(config_object=Settings):
    app = Flask(__name__, static_folder=None)
    app.config.from_object(config_object)

    CORS(app, origins=app.config["CORS_ORIGINS"])
    app.before_request(enforce_access)
    register_routes(app)
    register_error_handlers(app)
    app.teardown_appcontext(close_db)

    assert_all_routes_have_policy(app)

    with app.app_context():
        init_db()

    return app
