from pydantic import BaseModel, Field


class MonitoramentoCreate(BaseModel):
    dispositivo_id: int = Field(gt=0)
    temperatura: float = Field(ge=-10, le=50)
    umidade: float = Field(ge=0, le=100)

