from pydantic import BaseModel, Field, ConfigDict


class ParametersUpdate(BaseModel):
    indice_temperatura_umidade_aviso: float = Field(gt=0)
    indice_temperatura_umidade_alerta: float = Field(gt=0)
    send_interval: int = Field(gt=0)


class ParametersResponse(BaseModel):
    id: int
    indice_temperatura_umidade_aviso: int
    indice_temperatura_umidade_alerta: int
    send_interval: int

    model_config = ConfigDict(from_attributes=True)