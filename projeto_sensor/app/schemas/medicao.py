from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class MedicaoCreate(BaseModel):
    motivo: str = Field(min_length=1, max_length=20)
    temperatura: float = Field(ge=-40, le=80)
    umidade: float = Field(ge=0, le=100)
    dispositivo_id: int = Field(gt=0)


class MedicaoResponse(MedicaoCreate):
    id: int
    registrado_em: datetime

    model_config = ConfigDict(from_attributes=True)
