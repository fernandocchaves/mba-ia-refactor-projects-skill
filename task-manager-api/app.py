from flask import Flask, g
from flask_cors import CORS

from config.settings import Settings
from controllers import system_controller
from database import db
from middlewares.error_handler import register_error_handlers
from routes import register_blueprints


def create_app():
    app = Flask(__name__)
    app.config.from_object(Settings)

    CORS(app)
    db.init_app(app)
    register_blueprints(app)
    register_error_handlers(app)

    @app.before_request
    def bind_session():
        g.db_session = db.session

    @app.route('/health')
    def health():
        payload, status = system_controller.health()
        return payload, status

    @app.route('/')
    def index():
        payload, status = system_controller.index()
        return payload, status

    return app


app = create_app()

if __name__ == '__main__':
    app.run(
        debug=app.config['DEBUG'],
        host=app.config['HOST'],
        port=app.config['PORT'],
    )
