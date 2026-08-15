from datetime import datetime, timedelta

from PySide6.QtCore import QObject, Signal, QTimer

from app.memory.repositories.alarm_repository import AlarmRepository


class AlarmManager(QObject):
    """Agenda alarmes usando QTimer, persiste no banco e recarrega ao iniciar."""

    alarm_triggered = Signal(str)

    def __init__(self):
        super().__init__()
        self._active_timers = []
        self.repository = AlarmRepository()

        # Reagenda os alarmes pendentes salvos no banco (sobrevive a reinícios)
        self._reload_pending_alarms()

    # Agenda um novo alarme, salvando no banco
    def set_alarm(self, hour: int, minute: int) -> str:
        alarm_id = self.repository.save_alarm(hour, minute)
        self._schedule_timer(alarm_id, hour, minute)
        return f"Alarme programado para {hour:02d}:{minute:02d}."

    # Cria o QTimer real para um alarme específico
    def _schedule_timer(self, alarm_id: int, hour: int, minute: int):
        now = datetime.now()
        target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)

        if target <= now:
            target += timedelta(days=1)

        delay_ms = int((target - now).total_seconds() * 1000)

        timer = QTimer()
        timer.setSingleShot(True)
        timer.timeout.connect(lambda: self._on_alarm_triggered(alarm_id, hour, minute))
        timer.start(delay_ms)

        self._active_timers.append(timer)

    # Recarrega alarmes pendentes salvos no banco, ao iniciar o app
    def _reload_pending_alarms(self):
        pending = self.repository.get_pending_alarms()
        for alarm in pending:
            self._schedule_timer(alarm.id, alarm.hour, alarm.minute)

    def _on_alarm_triggered(self, alarm_id: int, hour: int, minute: int):
        self.repository.mark_triggered(alarm_id)

        message = (
            f"Senhor, são {hour:02d}:{minute:02d}. "
            f"O alarme solicitado foi acionado."
        )
        self.alarm_triggered.emit(message)