from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.medicao import MedicaoResponse

class EventoResposta(BaseModel):
    id: int
    medicao_id: int
    registrado_em: datetime
    model_config = ConfigDict(from_attributes=True)

class EventoDetalhadoResposta(BaseModel):
    evento: EventoResposta
    medicao: MedicaoResponse
    model_config = ConfigDict(from_attributes=True)
