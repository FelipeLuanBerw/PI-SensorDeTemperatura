from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, relationship


from app.database.connection import Base
from app.models.evento_medicao_mixin import EventoMedicaoMixin

class Aviso(EventoMedicaoMixin, Base):
    __tablename__ = "avisos"

    medicao: Mapped["Medicao"] = relationship(back_populates="aviso") # type: ignore