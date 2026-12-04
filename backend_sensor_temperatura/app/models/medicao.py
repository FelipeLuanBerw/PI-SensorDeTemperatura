from sqlalchemy import Column, Integer, Float, String, DateTime
from sqlalchemy.sql import func
from app.database.connection import Base

class Medicao(Base):
    __tablename__ = "medicoes"

    id = Column(Integer, primary_key=True, index=True)
    motivo = Column(String(20), nullable=False)
    temperatura = Column(Float, nullable=False)
    umidade = Column(Float, nullable=False)
    dispositivo_id = Column(String(50), nullable=False)
    registrado_em = Column(DateTime(timezone=True), server_default=func.now())
