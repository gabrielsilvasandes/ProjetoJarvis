from app.memory.database import SessionLocal
from app.memory.models import UserFact


class UserFactRepository:
    """Gerencia fatos permanentes sobre o usuário (nome, data de nascimento, etc.)."""

    # Salva ou atualiza um fato permanente
    def save_fact(self, key: str, value: str):
        session = SessionLocal()
        try:
            fact = session.query(UserFact).filter_by(fact_key=key).first()

            if fact:
                fact.fact_value = value
            else:
                fact = UserFact(fact_key=key, fact_value=value)
                session.add(fact)

            session.commit()
        finally:
            session.close()

    # Retorna todos os fatos conhecidos, como dicionário
    def get_all_facts(self) -> dict:
        session = SessionLocal()
        try:
            facts = session.query(UserFact).all()
            return {fact.fact_key: fact.fact_value for fact in facts}
        finally:
            session.close()

    # Remove um fato específico
    def delete_fact(self, key: str):
        session = SessionLocal()
        try:
            session.query(UserFact).filter_by(fact_key=key).delete()
            session.commit()
        finally:
            session.close()