from app.ai.groq_client import GroqClient
from app.memory.repositories.conversation_repository import ConversationRepository
from app.memory.repositories.user_fact_repository import UserFactRepository
from app.memory.repositories.task_repository import TaskRepository
from app.memory.repositories.action_log_repository import ActionLogRepository
from app.core.tools.datetime_tool import DateTimeTool
from app.core.tools.currency_tool import CurrencyTool
from app.core.tools.web_search_tool import WebSearchTool
from app.core.tools.tech_news_tool import TechNewsTool
from app.core.tools.calculator_tool import CalculatorTool
from app.core.tools.system_control_tool import SystemControlTool
from app.core.weather import WeatherHandler

# Ações que exigem confirmação explícita do usuário antes de executar
SENSITIVE_ACTIONS = {"shutdown_computer", "restart_computer"}
CONFIRMATION_WORDS = {"sim", "confirmo", "confirmar", "pode", "isso", "correto"}
CANCEL_WORDS = {"não", "nao", "cancela", "cancelar", "esquece"}


class Jarvis:

    def __init__(self, alarm_manager):
        self.ai = GroqClient()
        self.memory = ConversationRepository()
        self.facts = UserFactRepository()
        self.tasks = TaskRepository()
        self.action_log = ActionLogRepository()
        self.datetime_tool = DateTimeTool()
        self.weather_handler = WeatherHandler()
        self.currency_tool = CurrencyTool()
        self.web_search_tool = WebSearchTool()
        self.tech_news_tool = TechNewsTool()
        self.calculator_tool = CalculatorTool()
        self.system_control = SystemControlTool()
        self.alarm_manager = alarm_manager

        # Guarda uma ação sensível aguardando confirmação (fora do controle da IA)
        self._pending_action = None

        self.tool_executor = {
            "get_current_datetime": self._get_current_datetime,
            "get_current_weather": self._get_current_weather,
            "get_exchange_rates": self._get_exchange_rates,
            "set_alarm": self._set_alarm,
            "remember_fact": self._remember_fact,
            "add_task": self._add_task,
            "list_tasks": self._list_tasks,
            "complete_task": self._complete_task,
            "search_web": self._search_web,
            "get_tech_headlines": self._get_tech_headlines,
            "calculate": self._calculate,
            "convert_unit": self._convert_unit,
            "open_application": self._open_application,
            "set_volume": self._set_volume,
            "take_screenshot": self._take_screenshot,
            "lock_computer": self._lock_computer,
            "open_website": self._open_website,
            "request_shutdown": self._request_shutdown,
            "request_restart": self._request_restart,
            "cancel_shutdown": self._cancel_shutdown,
        }

    def _get_current_datetime(self, **kwargs) -> dict:
        return self.datetime_tool.get_current_datetime()

    def _get_current_weather(self, **kwargs) -> dict:
        weather = self.weather_handler.get_current_weather()
        return weather if weather else {"error": "Não foi possível obter o clima."}

    def _get_exchange_rates(self, **kwargs) -> dict:
        rates = self.currency_tool.get_exchange_rates()
        return rates if rates else {"error": "Não foi possível obter as cotações."}

    def _set_alarm(self, hour: int, minute: int, **kwargs) -> dict:
        confirmation = self.alarm_manager.set_alarm(hour, minute)
        return {"confirmation": confirmation}

    def _remember_fact(self, key: str, value: str, **kwargs) -> dict:
        self.facts.save_fact(key, value)
        return {"confirmation": f"Fato '{key}' armazenado com sucesso."}

    def _add_task(self, description: str, **kwargs) -> dict:
        task = self.tasks.add_task(description)
        return {"confirmation": f"Tarefa adicionada: {task['description']}."}

    def _list_tasks(self, **kwargs) -> dict:
        pending = self.tasks.get_pending_tasks()
        if not pending:
            return {"tasks": [], "message": "Não há tarefas pendentes."}
        return {"tasks": [t["description"] for t in pending]}

    def _complete_task(self, description: str, **kwargs) -> dict:
        success = self.tasks.complete_task(description)
        if success:
            return {"confirmation": f"Tarefa concluída: {description}."}
        return {"error": f"Não encontrei uma tarefa pendente parecida com '{description}'."}

    def _search_web(self, query: str, **kwargs) -> dict:
        return self.web_search_tool.search(query)

    def _get_tech_headlines(self, **kwargs) -> dict:
        return self.tech_news_tool.get_tech_headlines()

    def _calculate(self, expression: str, **kwargs) -> dict:
        return self.calculator_tool.calculate(expression)

    def _convert_unit(self, value: float, from_unit: str, to_unit: str, **kwargs) -> dict:
        return self.calculator_tool.convert(value, from_unit, to_unit)

    # --- Controle do sistema (ações imediatas e seguras) ---
    def _open_application(self, app_name: str, **kwargs) -> dict:
        result = self.system_control.open_application(app_name)
        self.action_log.log("open_application", app_name)
        return result

    def _set_volume(self, level: int, **kwargs) -> dict:
        result = self.system_control.set_volume(level)
        self.action_log.log("set_volume", str(level))
        return result

    def _take_screenshot(self, **kwargs) -> dict:
        result = self.system_control.take_screenshot()
        self.action_log.log("take_screenshot")
        return result

    def _lock_computer(self, **kwargs) -> dict:
        result = self.system_control.lock_computer()
        self.action_log.log("lock_computer")
        return result

    def _open_website(self, url: str, **kwargs) -> dict:
        result = self.system_control.open_website(url)
        self.action_log.log("open_website", url)
        return result

    def _cancel_shutdown(self, **kwargs) -> dict:
        result = self.system_control.cancel_shutdown()
        self.action_log.log("cancel_shutdown")
        return result

    # --- Ações sensíveis: NUNCA executam direto, só marcam como pendentes ---
    def _request_shutdown(self, **kwargs) -> dict:
        self._pending_action = "shutdown_computer"
        return {"needs_confirmation": True, "message": "Confirmação necessária para desligar o computador."}

    def _request_restart(self, **kwargs) -> dict:
        self._pending_action = "restart_computer"
        return {"needs_confirmation": True, "message": "Confirmação necessária para reiniciar o computador."}

    # Verifica se a mensagem crua do usuário é resposta a uma ação pendente.
    # Roda ANTES de mandar qualquer coisa para a IA — a confirmação nunca
    # passa pela "decisão" do modelo, é checada diretamente aqui.
    def _check_pending_confirmation(self, text: str) -> str | None:
        if not self._pending_action:
            return None

        normalized = text.lower().strip()
        action = self._pending_action
        self._pending_action = None  # limpa, seja qual for a resposta

        if any(word in normalized for word in CONFIRMATION_WORDS):
            if action == "shutdown_computer":
                result = self.system_control.shutdown_computer()
            else:
                result = self.system_control.restart_computer()

            self.action_log.log(action, "confirmado pelo usuário")
            return result.get("confirmation", "Ação executada, senhor.")

        return "Ação cancelada, senhor."

    def process(self, text: str) -> str:
        # Checa confirmação pendente antes de tudo — não passa pela IA
        pending_response = self._check_pending_confirmation(text)
        if pending_response:
            self.memory.save_message(text, pending_response)
            return pending_response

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