

from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base

class Parametros(Base):
    __tablename__ = "parametros"

    id: Mapped[int] = mapped_column(primary_key=True)
    indice_temperatura_umidade_aviso: Mapped[int]
    indice_temperatura_umidade_alerta: Mapped[int]
    intervalo_envio_periodico: Mapped[int]