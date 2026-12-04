from typing import Optional

from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UsuarioCreate(BaseModel):

    nome: str = Field(min_length=2, max_length=100)
    email: EmailStr
    senha: str = Field(min_length=8, max_length=128)


class UsuarioResponse(BaseModel):

    id: int
    nome: str
    email: EmailStr
    ativo: bool
    permissao: str
    model_config = ConfigDict(from_attributes=True)
    

class UsuarioUpdate(BaseModel):

    nome: Optional[str] = Field(default=None, min_length=2, max_length=100)
    email: Optional[EmailStr] = None
    senha: Optional[str] = Field(default=None, min_length=8, max_length=128)


class TokenResponse(BaseModel):

    access_token: str
    token_type: str = "bearer"