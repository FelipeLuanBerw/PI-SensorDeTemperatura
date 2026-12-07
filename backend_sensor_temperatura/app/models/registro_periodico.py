from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base
from app.models.evento_medicao_mixin import EventoMedicaoMixin

class RegistroPeriodico(EventoMedicaoMixin, Base):
    __tablename__ = "registros_periodicos"

    medicao: Mapped["Medicao"] = relationship(back_populates="registro_periodico") # type: ignore