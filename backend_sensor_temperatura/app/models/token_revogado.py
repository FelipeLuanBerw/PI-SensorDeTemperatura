import datetime

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base

class TokenRevogado(Base):

    __tablename__ = "tokens_revogados"

    jti: Mapped[str] = mapped_column(String(36), primary_key=True)
    expira_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True) # type: ignore
