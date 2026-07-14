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
  "detail": "Tarefa com id 99 não encontrada"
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
  "detail": "Tarefa com id 99 não encontrada"
}
```

## Estrutura do projeto

```
app/
├── __init__.py   # marca a pasta como um pacote Python
├── main.py       # cria a aplicação FastAPI e inclui as rotas
├── database.py   # conexão com o SQLite
├── models.py     # modelos de dados (SQLModel)
└── routes.py     # rotas do CRUD de tarefas
```

## Fora de escopo (por enquanto)

Autenticação, múltiplos usuários, deploy em produção, testes automatizados e interface visual não fazem parte deste projeto — o foco aqui é demonstrar a construção de uma API back-end.
