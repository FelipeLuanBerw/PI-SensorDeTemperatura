from pydantic import BaseModel, Field, ConfigDict


class SensorUpdate(BaseModel):
    id: int = Field(gt=0)
    localizacao: str = Field(max_lenght = 255)


class SensorResponse(BaseModel):
    id: int
    localizacao : str
    
    
    model_config = ConfigDict(from_attributes=True)