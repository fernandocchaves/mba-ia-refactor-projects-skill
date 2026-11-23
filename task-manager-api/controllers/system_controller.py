from utils.helpers import isoformat, utcnow


def index():
    return {"message": "Task Manager API", "version": "2.1"}, 200


def health():
    return {"status": "ok", "timestamp": isoformat(utcnow())}, 200
