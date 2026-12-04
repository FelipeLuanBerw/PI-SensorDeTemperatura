
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Carrega as configurações do .env
load_dotenv()

# Obtém a URL do banco
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL não foi configurada!")

# Cria a conexão com PostgreSQL
engine = create_engine(DATABASE_URL)

# Cria sessões para acessar o banco
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base para criação das tabelas
Base = declarative_base()


# Disponibiliza uma sessão para os endpoints
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
