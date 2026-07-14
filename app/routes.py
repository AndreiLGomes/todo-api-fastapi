from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.database import get_session
from app.models import Task, TaskCreate, TaskUpdate

# APIRouter agrupa rotas relacionadas (aqui, tudo relacionado a "tasks")
# para depois serem incluídas na aplicação principal em app/main.py.
# prefix="/tasks" evita repetir "/tasks" em cada rota abaixo.
router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(task_data: TaskCreate, session: Session = Depends(get_session)):
    """Cria uma nova tarefa. Toda tarefa nova começa como completed=False."""
    # task_data já chega validado: o FastAPI usa o schema TaskCreate para
    # checar que "title" veio no corpo da requisição e é uma string.
    # Se não vier, o FastAPI responde 422 automaticamente, sem executar
    # este código.
    task = Task(title=task_data.title)
    session.add(task)
    session.commit()
    # refresh busca de volta os campos gerados pelo banco (o "id"), para
    # que a resposta da API ja venha com o id definitivo da tarefa.
    session.refresh(task)
    return task


@router.get("", response_model=list[Task])
def list_tasks(
    completed: Optional[bool] = None, session: Session = Depends(get_session)
):
    """Lista todas as tarefas. Filtro opcional: /tasks?completed=true"""
    query = select(Task)
    if completed is not None:
        # Se o cliente passou ?completed=true ou ?completed=false na URL,
        # o FastAPI já converte esse texto para um bool aqui no parâmetro.
        query = query.where(Task.completed == completed)
    return session.exec(query).all()


@router.get("/{task_id}", response_model=Task)
def get_task(task_id: int, session: Session = Depends(get_session)):
    """Busca uma tarefa específica pelo id."""
    task = session.get(Task, task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tarefa com id {task_id} não encontrada",
        )
    return task


@router.put("/{task_id}", response_model=Task)
def update_task(
    task_id: int, task_data: TaskUpdate, session: Session = Depends(get_session)
):
    """Atualiza o título e/ou o status de conclusão de uma tarefa."""
    task = session.get(Task, task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tarefa com id {task_id} não encontrada",
        )
    # Só atualiza os campos que o cliente realmente enviou (não-None).
    # Isso permite, por exemplo, mandar só {"completed": true} sem precisar
    # reenviar o title.
    if task_data.title is not None:
        task.title = task_data.title
    if task_data.completed is not None:
        task.completed = task_data.completed
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, session: Session = Depends(get_session)):
    """Remove uma tarefa pelo id."""
    task = session.get(Task, task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tarefa com id {task_id} não encontrada",
        )
    session.delete(task)
    session.commit()
    # HTTP 204 (No Content) não tem corpo de resposta, então a função
    # não precisa retornar nada.
