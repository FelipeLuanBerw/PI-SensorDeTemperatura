from pydantic import BaseModel, EmailStr, Field


from app.models.permissao import Permissao
from app.schemas.base import Resposta


class UsuarioCriar(BaseModel):
    nome: str = Field(min_length=1, max_length=120)
    email: EmailStr
    senha: str = Field(min_length=8, max_length=128)


class UsuarioAtualizar(BaseModel):
    nome: str | None = Field(None, min_length=1, max_length=120)
    email: EmailStr | None = None
    senha: str | None = Field(None, min_length=8, max_length=128)
    ativo: bool | None = None


class UsuarioResposta(Resposta):
    id: int
    nome: str
    email: str
    ativo: bool
    superadmin: bool


class VinculoEntrada(BaseModel):
    permissao: Permissao


class VinculoResposta(Resposta):
    id: int
    usuario_id: int
    fazenda_id: int
    permissao: Permissao
