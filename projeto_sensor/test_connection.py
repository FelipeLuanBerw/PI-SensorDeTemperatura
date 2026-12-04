from sqlalchemy import text
from app.database.connection import engine

try:
    with engine.connect() as connection:
        resultado = connection.execute(
            text("SELECT version()")
        )

        print("Conexão realizada com sucesso!")
        print(resultado.fetchone()[0])

except Exception as erro:
    print("Erro ao conectar ao PostgreSQL:")
    print(erro)
