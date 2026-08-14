from app.memory.database import SessionLocal
from app.memory.models import Conversation


class ConversationRepository:
    """Gerencia a leitura e escrita do histórico de conversas no banco."""

    # Salva uma nova troca de mensagem no banco
    def save_message(self, user_message: str, ai_response: str):
        session = SessionLocal()
        try:
            conversation = Conversation(
                user_message=user_message,
                ai_response=ai_response
            )
            session.add(conversation)
            session.commit()
        finally:
            session.close()

    # Retorna as últimas N trocas de mensagens, da mais antiga pra mais recente
    def get_recent_history(self, limit: int = 10) -> list[Conversation]:
        session = SessionLocal()
        try:
            results = (
                session.query(Conversation)
                .order_by(Conversation.id.desc())
                .limit(limit)
                .all()
            )
            return list(reversed(results))
        finally:
            session.close()

    # Apaga todo o histórico de conversas
    def clear_history(self):
        session = SessionLocal()
        try:
            session.query(Conversation).delete()
            session.commit()
        finally:
            session.close()