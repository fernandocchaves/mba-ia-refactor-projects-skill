from datetime import datetime


def index():
    return {"message": "Task Manager API", "version": "2.0"}, 200


def health():
    return {"status": "ok", "timestamp": str(datetime.utcnow())}, 200
