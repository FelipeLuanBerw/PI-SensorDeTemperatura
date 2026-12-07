from pydantic import BaseModel, ConfigDict


class RefreshEntrada(BaseModel):
    refresh_token: str


class Tokens(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    
class adminResponse(BaseModel):
    admin: bool
    model_config = ConfigDict(from_attributes=True)
