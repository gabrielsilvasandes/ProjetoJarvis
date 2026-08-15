from app.memory.database import SessionLocal
from app.memory.models import ActionLog


class ActionLogRepository:
    """Registra ações executadas pelo Jarvis no sistema, para auditoria."""

    def log(self, action: str, details: str = ""):
        session = SessionLocal()
        try:
            entry = ActionLog(action=action, details=details)
            session.add(entry)
            session.commit()
        finally:
            session.close()