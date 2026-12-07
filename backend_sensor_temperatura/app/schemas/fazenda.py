from pydantic import BaseModel, ConfigDict, Field

from app.schemas.base import Resposta


class FazendaCriar(BaseModel):
    nome: str = Field(min_length=1, max_length=120)
    endereco: str = Field(min_length=1, max_length=255)


class FazendaAtualizar(BaseModel):
    nome: str | None = Field(None, min_length=1, max_length=120)
    endereco: str | None = Field(None, min_length=1, max_length=255)
    ativo: bool | None = None


class FazendaResposta(Resposta):
    id: int
    nome: str
    endereco: str
    ativo: bool
    

class FazendaRespostaMinhas(Resposta):
    id: int
    nome: str
    endereco: str
    ativo: bool
    permissao: str
    
class MembroResposta(Resposta):
    usuario_id: int
    nome: str
    email: str
    ativo: bool
    permissao: str
    