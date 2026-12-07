from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base

class Fazenda(Base):
    __tablename__ = "fazendas"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120))
    endereco: Mapped[str] = mapped_column(String(255))
    ativo: Mapped[bool] = mapped_column(default=True)

    usuarios: Mapped[list["UsuarioFazenda"]] = relationship( # type: ignore
        back_populates="fazenda", cascade="all, delete-orphan"
    )
    sensores: Mapped[list["Sensor"]] = relationship( # type: ignore
        back_populates="fazenda", cascade="all, delete-orphan"
    )