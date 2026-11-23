from database import db
from middlewares.error_handler import AppError
from utils.helpers import MAX_PAGE_SIZE, parse_int


def paginate(stmt, args):
    """Aplica `?page=&per_page=` opcionais a um select.

    Sem `page`, devolve a lista completa (contrato original). Com `page`, limita
    o resultado e informa o total no header `X-Total-Count`.
    """
    if "page" not in args:
        return db.session.scalars(stmt).unique().all(), {}

    page, error = parse_int(args.get("page"), "page")
    per_page, per_page_error = parse_int(args.get("per_page", 20), "per_page")
    if error or per_page_error or page < 1 or not 1 <= per_page <= MAX_PAGE_SIZE:
        raise AppError(f"Paginacao invalida (page >= 1, 1 <= per_page <= {MAX_PAGE_SIZE})", 400)

    total = db.session.scalar(db.select(db.func.count()).select_from(stmt.order_by(None).subquery()))
    items = db.session.scalars(stmt.limit(per_page).offset((page - 1) * per_page)).unique().all()
    headers = {"X-Total-Count": str(total), "X-Page": str(page), "X-Per-Page": str(per_page)}
    return items, headers
