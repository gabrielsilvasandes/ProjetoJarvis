from sqlalchemy import Column, Integer, Text, DateTime
from sqlalchemy.sql import func

from app.memory.database import Base


class Conversation(Base):
    """Representa uma troca de mensagem entre o usuário e o Jarvis."""

    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_message = Column(Text, nullable=False)
    ai_response = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())