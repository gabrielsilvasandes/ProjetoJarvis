from datetime import datetime, timedelta

from PySide6.QtCore import QObject, Signal, QTimer


class AlarmManager(QObject):
    """Agenda alarmes usando QTimer e avisa a interface quando dispara."""

    alarm_triggered = Signal(str)  # mensagem falada quando o alarme toca

    def __init__(self):
        super().__init__()
        self._active_timers = []

    # Agenda um alarme para o próximo horário hour:minute (hoje ou amanhã)
    def set_alarm(self, hour: int, minute: int) -> str:
        now = datetime.now()
        target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)

        if target <= now:
            target += timedelta(days=1)

        delay_ms = int((target - now).total_seconds() * 1000)

        timer = QTimer()
        timer.setSingleShot(True)
        timer.timeout.connect(lambda: self._on_alarm_triggered(hour, minute))
        timer.start(delay_ms)

        self._active_timers.append(timer)

        return f"Alarme programado para {hour:02d}:{minute:02d}."

    # Chamado quando o horário do alarme chega
    def _on_alarm_triggered(self, hour: int, minute: int):
        message = (
            f"Senhor, são {hour:02d}:{minute:02d}. "
            f"O alarme solicitado foi acionado."
        )
        self.alarm_triggered.emit(message)