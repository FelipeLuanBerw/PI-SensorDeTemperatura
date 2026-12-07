from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base

class Usuario(Base):
    
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    senha: Mapped[str] = mapped_column(String(255))  
    ativo: Mapped[bool] = mapped_column(default=True)
    superadmin: Mapped[bool] = mapped_column(default=False)

    fazendas: Mapped[list["UsuarioFazenda"]] = relationship( # type: ignore
        back_populates="usuario", cascade="all, delete-orphan"
    )