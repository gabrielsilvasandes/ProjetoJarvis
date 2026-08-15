from sqlalchemy import Column, Integer, Text, String, DateTime
from sqlalchemy.sql import func

from app.memory.database import Base


class Conversation(Base):
    """Representa uma troca de mensagem entre o usuário e o Jarvis."""

    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_message = Column(Text, nullable=False)
    ai_response = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class UserFact(Base):
    """Armazena fatos permanentes sobre o usuário (nome, data de nascimento, etc.)."""

    __tablename__ = "user_facts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    fact_key = Column(String(100), unique=True, nullable=False)
    fact_value = Column(String(255), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())