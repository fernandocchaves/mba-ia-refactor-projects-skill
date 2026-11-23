from flask import Flask
from flask_cors import CORS

from config.settings import Settings
from database import db
from middlewares.auth import assert_all_routes_have_policy
from middlewares.error_handler import register_error_handlers
from routes import register_blueprints


def create_app(config_object=Settings):
    app = Flask(__name__, static_folder=None)
    app.config.from_object(config_object)

    CORS(app, origins=app.config["CORS_ORIGINS"])
    db.init_app(app)
    register_blueprints(app)
    register_error_handlers(app)
    assert_all_routes_have_policy(app)

    return app


app = create_app()

if __name__ == '__main__':
    app.run(
        debug=app.config['DEBUG'],
        host=app.config['HOST'],
        port=app.config['PORT'],
    )
