from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base

class UsuarioFazenda(Base):

    __tablename__ = "usuarios_fazendas"
    __table_args__ = (
        UniqueConstraint("usuario_id", "fazenda_id", name="uq_usuario_fazenda"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id", ondelete="CASCADE")
    )
    fazenda_id: Mapped[int] = mapped_column(
        ForeignKey("fazendas.id", ondelete="CASCADE"), index=True
    )
    permissao: Mapped[str] = mapped_column(String(30))

    usuario: Mapped["Usuario"] = relationship(back_populates="fazendas") # type: ignore
    fazenda: Mapped["Fazenda"] = relationship(back_populates="usuarios") # type: ignore
