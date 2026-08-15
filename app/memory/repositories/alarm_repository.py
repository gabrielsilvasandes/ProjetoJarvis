from app.memory.database import SessionLocal
from app.memory.models import Alarm


class AlarmRepository:
    """Gerencia alarmes persistidos no banco."""

    # Salva um novo alarme e retorna seu id
    def save_alarm(self, hour: int, minute: int) -> int:
        session = SessionLocal()
        try:
            alarm = Alarm(hour=hour, minute=minute, triggered=False)
            session.add(alarm)
            session.commit()
            return alarm.id
        finally:
            session.close()

    # Retorna todos os alarmes ainda não disparados
    def get_pending_alarms(self) -> list[Alarm]:
        session = SessionLocal()
        try:
            return session.query(Alarm).filter_by(triggered=False).all()
        finally:
            session.close()

    # Marca um alarme como disparado
    def mark_triggered(self, alarm_id: int):
        session = SessionLocal()
        try:
            alarm = session.query(Alarm).filter_by(id=alarm_id).first()
            if alarm:
                alarm.triggered = True
                session.commit()
        finally:
            session.close()