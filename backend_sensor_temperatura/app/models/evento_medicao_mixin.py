import datetime

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

class EventoMedicaoMixin:

    id: Mapped[int] = mapped_column(primary_key=True)
    medicao_id: Mapped[int] = mapped_column(
        ForeignKey("medicoes.id", ondelete="CASCADE"), unique=True
    )
    registrado_em: Mapped[datetime] = mapped_column(  # type: ignore
        DateTime(timezone=True), server_default=func.now()
    )