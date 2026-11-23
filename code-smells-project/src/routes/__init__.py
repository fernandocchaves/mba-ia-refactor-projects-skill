from src.routes.admin_routes import admin_bp
from src.routes.order_routes import order_bp
from src.routes.product_routes import product_bp
from src.routes.system_routes import system_bp
from src.routes.user_routes import user_bp


def register_routes(app):
    for blueprint in (system_bp, product_bp, user_bp, order_bp, admin_bp):
        app.register_blueprint(blueprint)
