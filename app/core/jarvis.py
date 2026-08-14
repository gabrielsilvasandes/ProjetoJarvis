from app.ai.groq_client import GroqClient
from app.memory.repositories.conversation_repository import ConversationRepository


class Jarvis:

    def __init__(self):
        self.ai = GroqClient()
        self.memory = ConversationRepository()

    def process(self, text: str) -> str:
        # Busca o histórico recente para dar contexto à IA
        history = self.memory.get_recent_history(limit=10)

        response = self.ai.ask(text, history=history)

        # Salva a nova troca de mensagem no banco
        self.memory.save_message(text, response)

        return response