from sqlalchemy import ForeignKey
from app.database.connection import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Medicao(Base):
    __tablename__ = "medicoes"

    id: Mapped[int] = mapped_column(primary_key=True)
    
    motivo: Mapped[str]
    temperatura: Mapped[float]
    umidade: Mapped[float]
    indice_temperatura_umidade: Mapped[int]
    sensor_id: Mapped[int] = mapped_column(
        ForeignKey("sensores.id", ondelete="CASCADE"), index=True
    )

    sensor: Mapped["Sensor"] = relationship(back_populates="medicoes") # type: ignore
    alerta: Mapped["Alerta | None"] = relationship( # type: ignore
        back_populates="medicao", cascade="all, delete-orphan"
    )
    aviso: Mapped["Aviso | None"] = relationship( # type: ignore
        back_populates="medicao", cascade="all, delete-orphan"
    )
    registro_periodico: Mapped["RegistroPeriodico | None"] = relationship( # type: ignore
        back_populates="medicao", cascade="all, delete-orphan"
    )