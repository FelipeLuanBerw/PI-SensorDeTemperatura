from app.database.connection import Base, engine
from app.models.medicao import Medicao

Base.metadata.create_all(bind=engine)

print("Tabelas criadas com sucesso!")
