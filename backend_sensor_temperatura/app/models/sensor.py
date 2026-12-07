from sqlalchemy import BigInteger, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base

ID_TYPE = BigInteger().with_variant(Integer, "sqlite")


class Sensor(Base):
    __tablename__ = "sensores"

    id: Mapped[int] = mapped_column(primary_key=True)
    fazenda_id: Mapped[int] = mapped_column(
        ForeignKey("fazendas.id", ondelete="CASCADE"), index=True
    )
    localizacao: Mapped[str] = mapped_column(String(255))

    fazenda: Mapped["Fazenda"] = relationship(back_populates="sensores") # type: ignore
    medicoes: Mapped[list["Medicao"]] = relationship( # type: ignore
        back_populates="sensor", cascade="all, delete-orphan"
    )