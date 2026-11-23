from datetime import datetime, timezone
import re


# --- Dominio: status, prioridade e papeis -----------------------------------
STATUS_PENDING = "pending"
STATUS_IN_PROGRESS = "in_progress"
STATUS_DONE = "done"
STATUS_CANCELLED = "cancelled"
VALID_STATUSES = [STATUS_PENDING, STATUS_IN_PROGRESS, STATUS_DONE, STATUS_CANCELLED]
# Tasks nesses status nunca contam como atrasadas.
OVERDUE_EXCLUDED_STATUSES = (STATUS_DONE, STATUS_CANCELLED)
DEFAULT_STATUS = STATUS_PENDING

MIN_PRIORITY = 1
MAX_PRIORITY = 5
DEFAULT_PRIORITY = 3
HIGH_PRIORITY_MAX = 2  # prioridades 1 e 2 contam como "alta" nos relatorios
PRIORITY_LABELS = {1: "critical", 2: "high", 3: "medium", 4: "low", 5: "minimal"}

ROLE_USER = "user"
ROLE_MANAGER = "manager"
ROLE_ADMIN = "admin"
VALID_ROLES = [ROLE_USER, ROLE_ADMIN, ROLE_MANAGER]
PRIVILEGED_ROLES = (ROLE_ADMIN, ROLE_MANAGER)

# --- Validacao ----------------------------------------------------------------
MIN_TITLE_LENGTH = 3
MAX_TITLE_LENGTH = 200
MIN_PASSWORD_LENGTH = 8
DEFAULT_COLOR = "#000000"
RECENT_ACTIVITY_DAYS = 7
MAX_PAGE_SIZE = 100


def utcnow():
    """Agora em UTC, sem tzinfo (o SQLite guarda datetimes naive).

    Substitui `datetime.utcnow()`, deprecated desde o Python 3.12.
    """
    return datetime.now(timezone.utc).replace(tzinfo=None)


def isoformat(value):
    return value.isoformat() if value else None


def calculate_percentage(part, total):
    return round((part / total) * 100, 2) if total else 0


def validate_email(email):
    return isinstance(email, str) and bool(re.match(r"^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$", email))


def sanitize_string(value):
    return value.strip() if isinstance(value, str) else value


def parse_int(value, field):
    """Converte parametro de entrada; devolve (valor, erro)."""
    try:
        return int(value), None
    except (TypeError, ValueError):
        return None, f"{field} invalido"


def parse_date(date_string):
    if not date_string or not isinstance(date_string, str):
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(date_string, fmt)
        except ValueError:
            continue
    return None


def is_valid_color(color):
    return bool(isinstance(color, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", color))


def normalize_tags(tags):
    if not tags:
        return None
    if isinstance(tags, list):
        return ",".join(str(tag).strip() for tag in tags if str(tag).strip())
    return str(tags)


def process_task_data(data):
    result = {}

    if "title" in data:
        title = sanitize_string(data["title"])
        if not title or not isinstance(title, str):
            return None, "Título não pode ser vazio"
        if not MIN_TITLE_LENGTH <= len(title) <= MAX_TITLE_LENGTH:
            return None, f"Título deve ter entre {MIN_TITLE_LENGTH} e {MAX_TITLE_LENGTH} caracteres"
        result["title"] = title

    if "description" in data:
        result["description"] = data["description"]

    if "status" in data:
        if data["status"] not in VALID_STATUSES:
            return None, "Status inválido"
        result["status"] = data["status"]

    if "priority" in data:
        priority, error = parse_int(data["priority"], "Prioridade")
        if error:
            return None, "Prioridade inválida"
        if not MIN_PRIORITY <= priority <= MAX_PRIORITY:
            return None, f"Prioridade deve ser entre {MIN_PRIORITY} e {MAX_PRIORITY}"
        result["priority"] = priority

    if "due_date" in data:
        if data["due_date"]:
            parsed = parse_date(data["due_date"])
            if not parsed:
                return None, "Data inválida"
            result["due_date"] = parsed
        else:
            result["due_date"] = None

    if "tags" in data:
        result["tags"] = normalize_tags(data["tags"])

    return result, None
