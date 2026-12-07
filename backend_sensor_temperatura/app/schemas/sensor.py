from pydantic import BaseModel, Field

from app.schemas.base import Resposta


class SensorCriar(BaseModel):
    fazenda_id: int
    localizacao: str = Field(min_length=1, max_length=255)


class SensorAtualizar(BaseModel):
    localizacao: str | None = Field(None, min_length=1, max_length=255)


class SensorResposta(Resposta):
    id: int
    fazenda_id: int
    localizacao: str
