from sqlalchemy.orm import Mapped, relationship

from app.database.connection import Base
from app.models.evento_medicao_mixin import EventoMedicaoMixin

class Alerta(EventoMedicaoMixin, Base):
    __tablename__ = "alertas"

    medicao: Mapped["Medicao"] = relationship(back_populates="alerta") # type: ignore