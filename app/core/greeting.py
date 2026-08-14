from datetime import datetime

from app.core.weather import WeatherHandler


class GreetingHandler:
    """Monta a saudação com base no horário e no clima atual."""

    # Números por extenso das horas (já na forma feminina, como se fala)
    HOUR_WORDS = {
        1: "uma", 2: "duas", 3: "três", 4: "quatro",
        5: "cinco", 6: "seis", 7: "sete", 8: "oito",
        9: "nove", 10: "dez", 11: "onze", 12: "doze"
    }

    def __init__(self):
        self.weather_handler = WeatherHandler()

    # Converte a hora atual para o formato falado do dia a dia
    def _get_spoken_time(self) -> str:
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

    # Descreve a sensação da temperatura (frio, ameno ou quente)
    def _get_temperature_feeling(self, temperature: float) -> str:
        if temperature < 15:
            return "o tempo está frio hoje"
        elif temperature < 26:
            return "o tempo está agradável hoje"
        else:
            return "o tempo está quente hoje"

    def get_greeting_text(self) -> str:
        hour = datetime.now().hour

        if 5 <= hour < 12:
            period = "Bom dia"
        elif 12 <= hour < 18:
            period = "Boa tarde"
        else:
            period = "Boa noite"

        spoken_time = self._get_spoken_time()
        greeting = f"{period}, Senhor. Agora são {spoken_time}."

        weather = self.weather_handler.get_current_weather()

        if weather:
            temperature = round(weather["temperature"])
            feeling = self._get_temperature_feeling(temperature)

            greeting += (
                f" Em Poá, estão {temperature} graus Celsius, "
                f"{weather['description']}. {feeling.capitalize()}."
            )
        else:
            greeting += " Não consegui obter as condições climáticas no momento."

        return greeting