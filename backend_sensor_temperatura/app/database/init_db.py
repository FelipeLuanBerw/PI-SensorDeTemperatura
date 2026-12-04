from app.database.connection import Base, engine

from app.models.medicao import Medicao
from app.models.alerta import Alerta


Base.metadata.create_all(bind=engine)

print("Tabelas criadas com sucesso.")
