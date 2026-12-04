from datetime import datetime
from pydantic import BaseModel, ConfigDict
from app.models.medicao import Medicao


class AlertaResponse(BaseModel):
    id: int
    medicoes: Medicao
    registrado_em: datetime

    model_config = ConfigDict(from_attributes=True)
