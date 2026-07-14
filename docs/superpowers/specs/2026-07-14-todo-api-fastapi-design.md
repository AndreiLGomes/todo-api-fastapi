# Design — API de Tarefas (Projeto 2 do portfólio)

## Objetivo

Criar uma API REST de gerenciamento de tarefas (To-Do) usando Python e FastAPI,
com CRUD completo, persistência em SQLite e documentação automática, para
compor um portfólio de back-end (segundo de quatro projetos, complementando o
primeiro projeto em Angular).

## Contexto do usuário

Desenvolvedor com experiência forte em front-end (Angular) e base prévia em
Python e Java, sem experiência profissional recente em nenhum dos dois. Está
usando este projeto para aprender e demonstrar noções de back-end. Pediu
código bem comentado, explicando conceitos de FastAPI/Pydantic ainda não
familiares, pois aprende melhor com explicações detalhadas e passo a passo.

## Escopo

Inclui: CRUD completo de tarefas, validação de dados, persistência em SQLite,
documentação automática (`/docs`), tratamento de erros claro.

Fora de escopo: autenticação/login, múltiplos usuários, deploy em produção,
testes automatizados (a menos que seja rápido de adicionar depois), interface
visual.

## Stack técnica

- **Python + FastAPI** — framework da API
- **Uvicorn** — servidor ASGI para rodar a aplicação
- **SQLModel** — biblioteca do mesmo criador do FastAPI que une modelo de
  banco (SQLAlchemy) e schema de validação (Pydantic) em uma única classe,
  reduzindo duplicação de código. Escolhida em vez de SQLAlchemy + Pydantic
  separados (mais boilerplate) ou sqlite3 puro (exigiria SQL manual), por ser
  a opção recomendada pela própria documentação do FastAPI para projetos deste
  porte e por ter sintaxe próxima ao Pydantic puro, facilitando o aprendizado.
- **SQLite** — banco leve em arquivo (`tasks.db`), sobrevive a reinícios do
  servidor sem exigir infraestrutura extra.

## Estrutura de pastas

```
projeto 2/
├── app/
│   ├── __init__.py
│   ├── main.py        # cria a instância do FastAPI, inclui o router, cria as tabelas na inicialização
│   ├── database.py     # engine do SQLite e função de sessão (dependency injection)
│   ├── models.py        # classes SQLModel: Task, TaskCreate, TaskUpdate
│   └── routes.py         # as 5 rotas do CRUD, via APIRouter
├── docs/
│   └── superpowers/specs/   # specs de design (este arquivo)
├── requirements.txt
├── README.md
└── .gitignore
```

Pacote `app/` com módulos separados por responsabilidade (modelos, banco,
rotas, ponto de entrada), sem subpastas extras — suficiente para o tamanho do
projeto e didático para mostrar separação de camadas em um portfólio.

## Modelo de dados

Três variações da entidade `Task`, todas em `app/models.py`:

- **`Task`** (tabela completa): `id: int` (chave primária, auto-incremento),
  `title: str` (obrigatório), `completed: bool` (padrão `False`)
- **`TaskCreate`**: apenas `title` — usado no corpo do `POST /tasks`, para que
  o cliente não possa definir `id` nem `completed` na criação
- **`TaskUpdate`**: `title` e `completed`, ambos opcionais — usado no corpo do
  `PUT /tasks/{id}`, permitindo atualizar um ou ambos os campos

## Rotas

| Método | Rota | Entrada | Saída | Erros |
|---|---|---|---|---|
| POST | `/tasks` | `TaskCreate` (title) | `Task` criada, HTTP 201 | 422 se title vazio/ausente (validação automática do Pydantic) |
| GET | `/tasks?completed=` | query param `completed` opcional (bool) | lista de `Task` | — |
| GET | `/tasks/{id}` | id na URL | `Task` | 404 com mensagem clara se o id não existir |
| PUT | `/tasks/{id}` | `TaskUpdate` (title e/ou completed) | `Task` atualizada | 404 se o id não existir |
| DELETE | `/tasks/{id}` | id na URL | HTTP 204, sem corpo | 404 se o id não existir |

## Tratamento de erros

Erros 404 são lançados via `HTTPException(status_code=404, detail="Tarefa com
id X não encontrada")` — mensagem clara em português, não apenas o código HTTP
cru. Validação de entrada (título vazio, tipos incorretos) é feita
automaticamente pelo Pydantic/SQLModel, retornando HTTP 422 com detalhes do
campo inválido.

## Testes

Sem testes automatizados nesta etapa, conforme escopo definido pelo usuário —
a verificação é feita manualmente pela tela `/docs` (Swagger UI) gerada
automaticamente pelo FastAPI.

## Entregáveis

1. Código-fonte completo em `app/`
2. `README.md` em português: o que a API faz, tecnologias usadas, como rodar
   localmente, lista de rotas com exemplos de requisição/resposta, como
   acessar `/docs`
3. `requirements.txt` com as dependências (`fastapi`, `uvicorn`, `sqlmodel`)
4. Sugestão de nome de repositório GitHub: `todo-api-fastapi`
