from datetime import datetime


class DateTimeTool:
    """Fornece informações de data e hora atuais, em formato falado."""

    HOUR_WORDS = {
        1: "uma", 2: "duas", 3: "três", 4: "quatro",
        5: "cinco", 6: "seis", 7: "sete", 8: "oito",
        9: "nove", 10: "dez", 11: "onze", 12: "doze"
    }

    WEEKDAYS = {
        0: "segunda-feira", 1: "terça-feira", 2: "quarta-feira",
        3: "quinta-feira", 4: "sexta-feira", 5: "sábado", 6: "domingo"
    }

    # Converte a hora atual para o formato falado do dia a dia
    def get_spoken_time(self) -> str:
        now = datetime.now()
        hour = now.hour

        if hour == 0:
            return "meia-noite"
        elif hour == 12:
            return "meio-dia"
        elif hour < 12:
            return f"{self.HOUR_WORDS[hour]} da manhã"
        elif hour < 18:
            return f"{self.HOUR_WORDS[hour - 12]} da tarde"
        else:
            return f"{self.HOUR_WORDS[hour - 12]} da noite"

    # Retorna data e hora atuais, prontas para a IA usar na resposta
    def get_current_datetime(self) -> dict:
        now = datetime.now()

        return {
            "spoken_time": self.get_spoken_time(),
            "hour": now.hour,
            "minute": now.minute,
            "weekday": self.WEEKDAYS[now.weekday()],
            "date": now.strftime("%d/%m/%Y")
        }