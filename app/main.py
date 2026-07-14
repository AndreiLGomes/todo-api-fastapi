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
