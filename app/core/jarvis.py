from app.ai.groq_client import GroqClient
from app.memory.repositories.conversation_repository import ConversationRepository
from app.memory.repositories.user_fact_repository import UserFactRepository
from app.core.tools.datetime_tool import DateTimeTool
from app.core.weather import WeatherHandler


class Jarvis:

    def __init__(self, alarm_manager):
        self.ai = GroqClient()
        self.memory = ConversationRepository()
        self.facts = UserFactRepository()
        self.datetime_tool = DateTimeTool()
        self.weather_handler = WeatherHandler()
        self.alarm_manager = alarm_manager

        self.tool_executor = {
            "get_current_datetime": self._get_current_datetime,
            "get_current_weather": self._get_current_weather,
            "set_alarm": self._set_alarm,
            "remember_fact": self._remember_fact
        }

    def _get_current_datetime(self) -> dict:
        return self.datetime_tool.get_current_datetime()

    # Aceita **kwargs para ignorar argumentos que a IA possa enviar por engano
    # (esta ferramenta sempre retorna o clima fixo de Poá/SP)
    def _get_current_weather(self, **kwargs) -> dict:
        weather = self.weather_handler.get_current_weather()
        return weather if weather else {"error": "Não foi possível obter o clima."}

    def _set_alarm(self, hour: int, minute: int) -> dict:
        confirmation = self.alarm_manager.set_alarm(hour, minute)
        return {"confirmation": confirmation}

    # Armazena um fato permanente sobre o usuário
    def _remember_fact(self, key: str, value: str) -> dict:
        self.facts.save_fact(key, value)
        return {"confirmation": f"Fato '{key}' armazenado com sucesso."}

    def process(self, text: str) -> str:
        history = self.memory.get_recent_history(limit=10)
        known_facts = self.facts.get_all_facts()

        response = self.ai.ask(
            text,
            history=history,
            tool_executor=self.tool_executor,
            known_facts=known_facts
        )

        self.memory.save_message(text, response)

        return response