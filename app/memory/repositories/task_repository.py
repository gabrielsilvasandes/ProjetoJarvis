from datetime import datetime

from app.memory.database import SessionLocal
from app.memory.models import TaskReminder


class TaskRepository:
    """Gerencia lembretes e tarefas pendentes do usuário."""

    # Adiciona uma nova tarefa/lembrete
    def add_task(self, description: str) -> dict:
        session = SessionLocal()
        try:
            task = TaskReminder(description=description, done=False)
            session.add(task)
            session.commit()
            return {"id": task.id, "description": task.description}
        finally:
            session.close()

    # Retorna as tarefas pendentes (não concluídas)
    def get_pending_tasks(self) -> list[dict]:
        session = SessionLocal()
        try:
            tasks = session.query(TaskReminder).filter_by(done=False).all()
            return [{"id": t.id, "description": t.description} for t in tasks]
        finally:
            session.close()

    # Marca uma tarefa como concluída, buscando por descrição aproximada
    def complete_task(self, description: str) -> bool:
        session = SessionLocal()
        try:
            task = (
                session.query(TaskReminder)
                .filter(TaskReminder.done == False)
                .filter(TaskReminder.description.ilike(f"%{description}%"))
                .first()
            )
            if task:
                task.done = True
                task.completed_at = datetime.now()
                session.commit()
                return True
            return False
        finally:
            session.close()