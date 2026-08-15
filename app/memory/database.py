from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config.settings import (
    DB_HOST,
    DB_PORT,
    DB_NAME,
    DB_USER,
    DB_PASSWORD
)

# Monta a URL de conexão com o MySQL
DATABASE_URL = (
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# Engine principal de conexão com o banco
engine = create_engine(DATABASE_URL, echo=False)

# Fábrica de sessões, usada pelos repositories
SessionLocal = sessionmaker(bind=engine)

# Base para os modelos declarativos (tabelas)
Base = declarative_base()


# Cria as tabelas no banco, caso ainda não existam
def init_db():
    from app.memory.models import Conversation, UserFact, Alarm, TaskReminder, ActionLog
    Base.metadata.create_all(bind=engine)