# API de Tarefas (FastAPI + SQLModel) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Construir uma API REST de gerenciamento de tarefas (To-Do) com CRUD completo, usando FastAPI + SQLModel + SQLite, para compor um portfólio de back-end.

**Architecture:** Pacote `app/` com quatro módulos de responsabilidade única — `models.py` (schemas/tabela via SQLModel), `database.py` (engine SQLite e sessão), `routes.py` (5 endpoints do CRUD via `APIRouter`) e `main.py` (instância do FastAPI + lifespan). Persistência em arquivo SQLite (`tasks.db`), sobrevivendo a reinícios do servidor.

**Tech Stack:** Python, FastAPI, Uvicorn, SQLModel, SQLite.

## Global Constraints

- Todo comentário de código, mensagem de erro, README e texto de documentação deve estar em português do Brasil. Nomes de variáveis/funções/arquivos ficam em inglês (padrão de programação).
- Código comentado nos pontos importantes, explicando conceitos de FastAPI/Pydantic/SQLModel para quem está aprendendo (o usuário pediu explicações detalhadas).
- Sem autenticação, sem múltiplos usuários, sem testes automatizados (verificação é manual via `/docs` ou `curl`), sem deploy — conforme spec em `docs/superpowers/specs/2026-07-14-todo-api-fastapi-design.md`.
- Erros 404 devem usar `HTTPException` com mensagem clara em português (ex: `"Tarefa com id 5 não encontrada"`), nunca só o código HTTP cru.
- Toda tarefa nova começa com `completed: false`.

---

### Task 1: Estrutura do projeto e servidor mínimo

**Files:**
- Create: `requirements.txt`
- Create: `.gitignore`
- Create: `app/__init__.py`
- Create: `app/main.py`

**Interfaces:**
- Produces: `app.main:app` — instância do FastAPI que os testes manuais das próximas tasks vão acionar rodando `uvicorn app.main:app --reload`.

- [ ] **Step 1: Criar `requirements.txt`**

```
fastapi
uvicorn[standard]
sqlmodel
```

- [ ] **Step 2: Criar `.gitignore`**

```
__pycache__/
*.pyc
venv/
.venv/
tasks.db
.env
```

- [ ] **Step 3: Criar ambiente virtual e instalar dependências**

Run: `python -m venv venv`

Depois, ative o ambiente virtual:
- Windows (PowerShell): `venv\Scripts\Activate.ps1`
- Windows (Git Bash): `source venv/Scripts/activate`

Em seguida instale as dependências:

Run: `pip install -r requirements.txt`

Expected: os pacotes `fastapi`, `uvicorn` e `sqlmodel` (e suas dependências) são instalados sem erro.

- [ ] **Step 4: Criar `app/__init__.py` vazio**

```python
```

Esse arquivo vazio existe só para o Python reconhecer a pasta `app/` como um pacote importável (`import app.main`, por exemplo).

- [ ] **Step 5: Criar `app/main.py` mínimo, só para validar que o servidor sobe**

```python
from fastapi import FastAPI

# Instância principal da aplicação FastAPI. É esse objeto "app" que o
# Uvicorn (o servidor) usa para saber quais rotas existem e como respondê-las.
app = FastAPI(
    title="API de Tarefas",
    description="API REST para gerenciamento de tarefas (To-Do), feita com FastAPI e SQLModel.",
    version="1.0.0",
)


@app.get("/")
def read_root():
    # Rota simples só para confirmar que o servidor está de pé.
    # As rotas de verdade do CRUD de tarefas entram na Task 4.
    return {"message": "API de Tarefas no ar"}
```

- [ ] **Step 6: Rodar o servidor e verificar que sobe**

Run: `uvicorn app.main:app --reload`

Expected: log mostrando `Uvicorn running on http://127.0.0.1:8000`.

Em outro terminal (deixe o servidor rodando):

Run: `curl http://127.0.0.1:8000/`

Expected: `{"message":"API de Tarefas no ar"}`

Run: `curl http://127.0.0.1:8000/docs -o /dev/null -s -w "%{http_code}\n"`

Expected: `200` (confirma que a documentação automática do Swagger está acessível)

Pare o servidor com Ctrl+C antes de continuar.

- [ ] **Step 7: Commit**

```bash
git add requirements.txt .gitignore app/__init__.py app/main.py
git commit -m "Configura estrutura inicial do projeto e servidor FastAPI minimo"
```

---

### Task 2: Modelo de dados (`app/models.py`)

**Files:**
- Create: `app/models.py`

**Interfaces:**
- Produces: `Task` (tabela SQLModel com `id`, `title`, `completed`), `TaskCreate` (só `title`), `TaskUpdate` (`title` e `completed` opcionais). Usados por `app/database.py` (Task 3) e `app/routes.py` (Task 4).

- [ ] **Step 1: Criar `app/models.py`**

```python
from typing import Optional

from sqlmodel import Field, SQLModel


class TaskBase(SQLModel):
    # Classe base com o campo compartilhado por todas as variações de Task.
    # SQLModel usa herança para evitar repetir a definição de "title" em
    # cada classe — TaskBase não vira uma tabela por si só (não tem table=True).
    title: str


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
```

- [ ] **Step 2: Verificar que o módulo importa sem erro**

Run: `python -c "from app.models import Task, TaskCreate, TaskUpdate; print('ok')"`

Expected: `ok`

- [ ] **Step 3: Commit**

```bash
git add app/models.py
git commit -m "Adiciona modelos de dados Task, TaskCreate e TaskUpdate com SQLModel"
```

---

### Task 3: Conexão com o banco de dados (`app/database.py`)

**Files:**
- Create: `app/database.py`

**Interfaces:**
- Consumes: `Task` de `app/models.py` (indiretamente, via `SQLModel.metadata`, que já sabe da tabela porque `models.py` foi importado antes).
- Produces: `engine` (SQLAlchemy engine apontando pro SQLite), `create_db_and_tables()` (cria o arquivo `tasks.db` e as tabelas), `get_session()` (generator usado como dependency do FastAPI, produz um `Session` do SQLModel). Usados por `app/main.py` (Task 4) e `app/routes.py` (Task 4).

- [ ] **Step 1: Criar `app/database.py`**

```python
from sqlmodel import Session, SQLModel, create_engine

# URL de conexão do SQLite: "sqlite:///tasks.db" cria (ou reaproveita) um
# arquivo chamado tasks.db na raiz do projeto. Como é um arquivo em disco,
# os dados sobrevivem a reinicios do servidor.
DATABASE_URL = "sqlite:///tasks.db"

# echo=False evita que o SQLAlchemy imprima cada comando SQL no terminal.
# Mude para True temporariamente se quiser debugar as queries geradas.
# connect_args é necessário só para SQLite: por padrao ele bloqueia o uso
# da mesma conexao em threads diferentes, e o FastAPI pode atender
# requisicoes em threads diferentes.
engine = create_engine(
    DATABASE_URL, echo=False, connect_args={"check_same_thread": False}
)


def create_db_and_tables() -> None:
    # Olha todas as classes SQLModel com table=True (hoje, só Task) e cria
    # as tabelas correspondentes no banco, caso ainda não existam.
    # É chamada uma vez, na inicialização da aplicacao (ver app/main.py).
    SQLModel.metadata.create_all(engine)


def get_session():
    # Dependency do FastAPI (usada via Depends(get_session) nas rotas).
    # Abre uma sessão (conexão de trabalho com o banco), entrega essa
    # sessão pra rota usar (yield) e garante que ela é fechada depois,
    # mesmo se a rota lançar um erro.
    with Session(engine) as session:
        yield session
```

- [ ] **Step 2: Verificar que o banco e a tabela são criados corretamente**

Run:
```bash
python -c "
from app.database import create_db_and_tables, engine
create_db_and_tables()
from sqlalchemy import inspect
print(inspect(engine).get_table_names())
"
```

Expected: `['task']` (o nome da tabela gerado pelo SQLModel a partir da classe `Task`), e um arquivo `tasks.db` aparece na raiz do projeto.

- [ ] **Step 3: Apagar o `tasks.db` de teste (banco final é criado pela aplicação na Task 4)**

Run: `rm tasks.db`

- [ ] **Step 4: Commit**

```bash
git add app/database.py
git commit -m "Adiciona conexao com SQLite via SQLModel (engine e sessao)"
```

---

### Task 4: Rotas CRUD (`app/routes.py`) e integração no `app/main.py`

**Files:**
- Create: `app/routes.py`
- Modify: `app/main.py` (substituir o conteúdo mínimo da Task 1 pela versão final com lifespan e router)

**Interfaces:**
- Consumes: `Task`, `TaskCreate`, `TaskUpdate` de `app/models.py`; `get_session`, `create_db_and_tables` de `app/database.py`.
- Produces: `router` (APIRouter com as 5 rotas), incluído em `app.main:app`.

- [ ] **Step 1: Criar `app/routes.py`**

```python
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
```

- [ ] **Step 2: Substituir `app/main.py` pela versão final**

```python
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import create_db_and_tables
from app.routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # "lifespan" é a forma atual (recomendada pelo FastAPI) de rodar codigo
    # na inicializacao e no encerramento da aplicacao. Tudo antes do "yield"
    # roda quando o servidor sobe; depois do "yield" rodaria no encerramento
    # (aqui nao precisamos de nada no encerramento).
    create_db_and_tables()
    yield


app = FastAPI(
    title="API de Tarefas",
    description="API REST para gerenciamento de tarefas (To-Do), feita com FastAPI e SQLModel.",
    version="1.0.0",
    lifespan=lifespan,
)

# Conecta todas as rotas definidas em app/routes.py (POST/GET/PUT/DELETE
# /tasks...) a aplicacao principal.
app.include_router(router)


@app.get("/")
def read_root():
    return {"message": "API de Tarefas no ar"}
```

- [ ] **Step 3: Rodar o servidor e testar o fluxo completo do CRUD**

Run: `uvicorn app.main:app --reload`

Em outro terminal, execute em sequência:

Run: `curl -s -X POST http://127.0.0.1:8000/tasks -H "Content-Type: application/json" -d "{\"title\": \"Estudar FastAPI\"}"`

Expected: `{"title":"Estudar FastAPI","completed":false,"id":1}` (HTTP 201)

Run: `curl -s http://127.0.0.1:8000/tasks`

Expected: lista com a tarefa criada: `[{"title":"Estudar FastAPI","completed":false,"id":1}]`

Run: `curl -s http://127.0.0.1:8000/tasks/1`

Expected: `{"title":"Estudar FastAPI","completed":false,"id":1}`

Run: `curl -s http://127.0.0.1:8000/tasks/999`

Expected: HTTP 404 com corpo `{"detail":"Tarefa com id 999 nao encontrada"}`

Run: `curl -s -X PUT http://127.0.0.1:8000/tasks/1 -H "Content-Type: application/json" -d "{\"completed\": true}"`

Expected: `{"title":"Estudar FastAPI","completed":true,"id":1}`

Run: `curl -s "http://127.0.0.1:8000/tasks?completed=true"`

Expected: lista contendo a tarefa 1 (agora concluída)

Run: `curl -s -o /dev/null -w "%{http_code}\n" -X DELETE http://127.0.0.1:8000/tasks/1`

Expected: `204`

Run: `curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8000/tasks/1`

Expected: `404` (tarefa foi removida)

Pare o servidor com Ctrl+C.

- [ ] **Step 4: Commit**

```bash
git add app/routes.py app/main.py
git commit -m "Implementa as rotas CRUD de tarefas e integra no app principal"
```

---

### Task 5: Verificação de persistência entre reinícios

**Files:**
- Nenhum arquivo novo — apenas verificação manual.

- [ ] **Step 1: Subir o servidor, criar uma tarefa, parar o servidor**

Run: `uvicorn app.main:app --reload`

Em outro terminal:

Run: `curl -s -X POST http://127.0.0.1:8000/tasks -H "Content-Type: application/json" -d "{\"title\": \"Tarefa persistente\"}"`

Expected: HTTP 201 com a tarefa criada.

Pare o servidor com Ctrl+C.

- [ ] **Step 2: Subir o servidor de novo e confirmar que a tarefa continua lá**

Run: `uvicorn app.main:app --reload`

Run: `curl -s http://127.0.0.1:8000/tasks`

Expected: a lista ainda contém "Tarefa persistente" — confirma que o SQLite (`tasks.db`) preserva os dados entre reinícios do servidor.

Pare o servidor com Ctrl+C.

- [ ] **Step 3: Limpar o banco de teste antes do commit final**

Run: `rm tasks.db`

(Esse arquivo é recriado automaticamente na próxima vez que o servidor subir, e já está no `.gitignore`, então não deve ir para o repositório.)

Nenhum commit necessário nesta task (não há mudança de código).

---

### Task 6: `README.md`

**Files:**
- Create: `README.md`

- [ ] **Step 1: Criar `README.md`**

```markdown
# API de Tarefas (To-Do)

API REST simples para gerenciamento de tarefas, construída com Python e FastAPI. Este é o segundo projeto do meu portfólio de back-end, complementando um projeto anterior de To-Do List em Angular.

## O que a API faz

Permite criar, listar, buscar, atualizar e remover tarefas através de uma API REST com CRUD completo. Cada tarefa tem um título e um status de conclusão (`completed`), que começa como `false` ao ser criada.

## Tecnologias utilizadas

- **Python**
- **FastAPI** — framework web para construção da API
- **SQLModel** — biblioteca que une validação de dados (Pydantic) e acesso ao banco (SQLAlchemy) em um único modelo
- **SQLite** — banco de dados leve em arquivo, usado para persistir as tarefas
- **Uvicorn** — servidor ASGI usado para rodar a aplicação

## Como rodar o projeto localmente

1. Clone o repositório e entre na pasta do projeto.
2. Crie um ambiente virtual:
   ```bash
   python -m venv venv
   ```
3. Ative o ambiente virtual:
   - Windows (PowerShell): `venv\Scripts\Activate.ps1`
   - Windows (Git Bash) / Linux / macOS: `source venv/Scripts/activate` (ou `source venv/bin/activate` no Linux/macOS)
4. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
5. Inicie o servidor:
   ```bash
   uvicorn app.main:app --reload
   ```
6. A API estará disponível em `http://127.0.0.1:8000`.

Um arquivo `tasks.db` (SQLite) é criado automaticamente na primeira execução, na raiz do projeto, e os dados são mantidos entre reinícios do servidor.

## Documentação automática

O FastAPI gera documentação interativa automaticamente. Com o servidor rodando, acesse:

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

Nessas telas é possível testar todas as rotas diretamente pelo navegador.

## Rotas disponíveis

### Criar tarefa

`POST /tasks`

Requisição:
```json
{
  "title": "Estudar FastAPI"
}
```

Resposta (201 Created):
```json
{
  "id": 1,
  "title": "Estudar FastAPI",
  "completed": false
}
```

### Listar tarefas

`GET /tasks`

Filtro opcional por status: `GET /tasks?completed=true`

Resposta (200 OK):
```json
[
  {
    "id": 1,
    "title": "Estudar FastAPI",
    "completed": false
  }
]
```

### Buscar uma tarefa específica

`GET /tasks/{id}`

Resposta (200 OK):
```json
{
  "id": 1,
  "title": "Estudar FastAPI",
  "completed": false
}
```

Se o id não existir, resposta (404 Not Found):
```json
{
  "detail": "Tarefa com id 99 nao encontrada"
}
```

### Atualizar tarefa

`PUT /tasks/{id}`

Requisição (título e/ou status, ambos opcionais):
```json
{
  "completed": true
}
```

Resposta (200 OK):
```json
{
  "id": 1,
  "title": "Estudar FastAPI",
  "completed": true
}
```

### Remover tarefa

`DELETE /tasks/{id}`

Resposta: `204 No Content` (sem corpo)

Se o id não existir, resposta (404 Not Found):
```json
{
  "detail": "Tarefa com id 99 nao encontrada"
}
```

## Estrutura do projeto

```
app/
├── main.py       # cria a aplicacao FastAPI e inclui as rotas
├── database.py   # conexao com o SQLite
├── models.py     # modelos de dados (SQLModel)
└── routes.py     # rotas do CRUD de tarefas
```

## Fora de escopo (por enquanto)

Autenticação, múltiplos usuários, deploy em produção, testes automatizados e interface visual não fazem parte deste projeto — o foco aqui é demonstrar a construção de uma API back-end.
```

- [ ] **Step 2: Commit**

```bash
git add README.md
git commit -m "Adiciona README com documentacao completa da API"
```

---

## Depois do plano

Ao final de todas as tasks, sugerir ao usuário criar o repositório `todo-api-fastapi` no GitHub e conectar o remoto (`git remote add origin ...`), mas essa ação depende de confirmação explícita do usuário antes de qualquer `git push`.
