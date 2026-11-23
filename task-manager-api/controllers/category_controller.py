from database import db
from middlewares.error_handler import AppError
from models.category import Category
from utils.helpers import DEFAULT_COLOR, is_valid_color


def _get_or_404(cat_id):
    category = db.session.get(Category, cat_id)
    if not category:
        raise AppError("Categoria não encontrada", 404)
    return category


def _validate_color(color):
    if color and not is_valid_color(color):
        raise AppError("Cor inválida", 400)
    return color or DEFAULT_COLOR


def get_categories():
    categories = db.session.scalars(db.select(Category).order_by(Category.id))
    return [{**category.to_dict(), "task_count": len(category.tasks)} for category in categories], 200


def create_category(payload):
    if not payload:
        raise AppError("Dados inválidos", 400)
    name = payload.get("name")
    if not isinstance(name, str) or not name.strip():
        raise AppError("Nome é obrigatório", 400)

    category = Category(
        name=name.strip(),
        description=payload.get("description", ""),
        color=_validate_color(payload.get("color", DEFAULT_COLOR)),
    )
    db.session.add(category)
    db.session.commit()
    return category.to_dict(), 201


def update_category(cat_id, payload):
    category = _get_or_404(cat_id)
    if not payload:
        raise AppError("Dados inválidos", 400)

    if "name" in payload:
        name = payload["name"]
        if not isinstance(name, str) or not name.strip():
            raise AppError("Nome é obrigatório", 400)
        category.name = name.strip()
    if "description" in payload:
        category.description = payload["description"]
    if "color" in payload:
        category.color = _validate_color(payload["color"])

    db.session.commit()
    return category.to_dict(), 200


def delete_category(cat_id):
    category = _get_or_404(cat_id)
    db.session.delete(category)
    db.session.commit()
    return {"message": "Categoria deletada"}, 200
