from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey
from sqlalchemy.sql import func

from app.database.connection import Base


class Alerta(Base):
    __tablename__ = "alertas"

    id = Column(Integer, primary_key=True, index=True)

    medicao_id = Column(
        Integer,
        ForeignKey("medicoes.id"),
        nullable=False
    )

    registrado_em = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
