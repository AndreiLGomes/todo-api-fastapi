from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.database import get_session
from app.models import Task, TaskCreate, TaskUpdate

# APIRouter agrupa rotas relacionadas (aqui, tudo relacionado a "tasks")
# para depois serem incluidas na aplicacao principal em app/main.py.
# prefix="/tasks" evita repetir "/tasks" em cada rota abaixo.
router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(task_data: TaskCreate, session: Session = Depends(get_session)):
    """Cria uma nova tarefa. Toda tarefa nova comeca como completed=False."""
    # task_data ja chega validado: o FastAPI usa o schema TaskCreate para
    # checar que "title" veio no corpo da requisicao e é uma string.
    # Se nao vier, o FastAPI responde 422 automaticamente, sem executar
    # este codigo.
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
        # o FastAPI ja converte esse texto para um bool aqui no parametro.
        query = query.where(Task.completed == completed)
    return session.exec(query).all()


@router.get("/{task_id}", response_model=Task)
def get_task(task_id: int, session: Session = Depends(get_session)):
    """Busca uma tarefa especifica pelo id."""
    task = session.get(Task, task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tarefa com id {task_id} nao encontrada",
        )
    return task


@router.put("/{task_id}", response_model=Task)
def update_task(
    task_id: int, task_data: TaskUpdate, session: Session = Depends(get_session)
):
    """Atualiza o titulo e/ou o status de conclusao de uma tarefa."""
    task = session.get(Task, task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tarefa com id {task_id} nao encontrada",
        )
    # So atualiza os campos que o cliente realmente enviou (nao-None).
    # Isso permite, por exemplo, mandar so {"completed": true} sem precisar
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
            detail=f"Tarefa com id {task_id} nao encontrada",
        )
    session.delete(task)
    session.commit()
    # HTTP 204 (No Content) nao tem corpo de resposta, entao a funcao
    # nao precisa retornar nada.
