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
