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
