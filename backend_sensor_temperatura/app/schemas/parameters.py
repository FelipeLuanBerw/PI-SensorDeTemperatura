from pydantic import BaseModel, Field, ConfigDict


class ParametersUpdate(BaseModel):
    indice_temperatura_umidade_aviso: float = Field(gt=0)
    indice_temperatura_umidade_alerta: float = Field(gt=0)
    intervalo_envio_periodico: int = Field(gt=0)


class ParametersResponse(BaseModel):
    id: int
    indice_temperatura_umidade_aviso: int
    indice_temperatura_umidade_alerta: int
    intervalo_envio_periodico: int

    model_config = ConfigDict(from_attributes=True)