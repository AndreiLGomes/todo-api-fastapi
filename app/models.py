from typing import Optional

from sqlmodel import Field, SQLModel


class TaskBase(SQLModel):
    # Classe base com o campo compartilhado por todas as variações de Task.
    # SQLModel usa herança para evitar repetir a definição de "title" em
    # cada classe — TaskBase não vira uma tabela por si só (não tem table=True).
    # min_length=1 faz o Pydantic rejeitar título vazio ("") automaticamente,
    # respondendo 422 antes mesmo de este código ser executado.
    title: str = Field(min_length=1)


class Task(TaskBase, table=True):
    # Esta é a classe que representa a TABELA no banco de dados (table=True).
    # Ela herda "title" de TaskBase e adiciona os campos que só existem
    # no banco: o id (gerado automaticamente) e o status de conclusão.
    id: Optional[int] = Field(default=None, primary_key=True)
    completed: bool = Field(default=False)


class TaskCreate(TaskBase):
    # Schema usado no corpo (body) do POST /tasks.
    # Só tem "title" (herdado de TaskBase) — o cliente não pode enviar
    # "id" (quem gera é o banco) nem "completed" (toda tarefa nova
    # começa como não concluída, por regra do negócio).
    pass


class TaskUpdate(SQLModel):
    # Schema usado no corpo (body) do PUT /tasks/{id}.
    # Os dois campos são opcionais (Optional, com default None) porque o
    # cliente pode querer atualizar só o título, só o status, ou os dois.
    title: Optional[str] = None
    completed: Optional[bool] = None
