from app.ai.groq_client import GroqClient
from app.memory.repositories.conversation_repository import ConversationRepository
from app.memory.repositories.user_fact_repository import UserFactRepository
from app.memory.repositories.task_repository import TaskRepository
from app.core.tools.datetime_tool import DateTimeTool
from app.core.tools.currency_tool import CurrencyTool
from app.core.weather import WeatherHandler


class Jarvis:

    def __init__(self, alarm_manager):
        self.ai = GroqClient()
        self.memory = ConversationRepository()
        self.facts = UserFactRepository()
        self.tasks = TaskRepository()
        self.datetime_tool = DateTimeTool()
        self.weather_handler = WeatherHandler()
        self.currency_tool = CurrencyTool()
        self.alarm_manager = alarm_manager

        self.tool_executor = {
            "get_current_datetime": self._get_current_datetime,
            "get_current_weather": self._get_current_weather,
            "get_exchange_rates": self._get_exchange_rates,
            "set_alarm": self._set_alarm,
            "remember_fact": self._remember_fact,
            "add_task": self._add_task,
            "list_tasks": self._list_tasks,
            "complete_task": self._complete_task
        }

    def _get_current_datetime(self, **kwargs) -> dict:
        return self.datetime_tool.get_current_datetime()

    def _get_current_weather(self, **kwargs) -> dict:
        weather = self.weather_handler.get_current_weather()
        return weather if weather else {"error": "Não foi possível obter o clima."}

    def _get_exchange_rates(self, **kwargs) -> dict:
        rates = self.currency_tool.get_exchange_rates()
        return rates if rates else {"error": "Não foi possível obter as cotações."}

    def _set_alarm(self, hour: int, minute: int) -> dict:
        confirmation = self.alarm_manager.set_alarm(hour, minute)
        return {"confirmation": confirmation}

    def _remember_fact(self, key: str, value: str) -> dict:
        self.facts.save_fact(key, value)
        return {"confirmation": f"Fato '{key}' armazenado com sucesso."}

    # Adiciona uma nova tarefa/lembrete pendente
    def _add_task(self, description: str, **kwargs) -> dict:
        task = self.tasks.add_task(description)
        return {"confirmation": f"Tarefa adicionada: {task['description']}."}

    # Lista as tarefas pendentes
    def _list_tasks(self, **kwargs) -> dict:
        pending = self.tasks.get_pending_tasks()
        if not pending:
            return {"tasks": [], "message": "Não há tarefas pendentes."}
        return {"tasks": [t["description"] for t in pending]}

    # Marca uma tarefa como concluída
    def _complete_task(self, description: str, **kwargs) -> dict:
        success = self.tasks.complete_task(description)
        if success:
            return {"confirmation": f"Tarefa concluída: {description}."}
        return {"error": f"Não encontrei uma tarefa pendente parecida com '{description}'."}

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