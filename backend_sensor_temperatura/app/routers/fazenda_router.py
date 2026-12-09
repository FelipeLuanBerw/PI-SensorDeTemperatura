from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.permissions import MODERADOR, TODAS, exigir_autenticacao, exigir_permissao, exigir_superadmin
from app.database.connection import get_db

from app.models.usuario import Usuario
from app.routers.parametros_comuns import Deslocamento, Limite

from app.schemas.fazenda import FazendaAtualizar, FazendaCriar, FazendaResposta, FazendaRespostaMinhas, MembroResposta
from app.schemas.usuario import VinculoEntrada, VinculoResposta
from app.services.fazenda_service import FazendaService 
from app.services.usuario_service import UsuarioService

router = APIRouter(prefix="/fazendas", tags=["Fazendas"])
pode_ler = [Depends(exigir_permissao(*TODAS))]
moderador = [Depends(exigir_permissao(*MODERADOR))]
pode_administrar = [Depends(exigir_superadmin)]

@router.post("", response_model=FazendaResposta, status_code=201)
def salvar(
    dados: FazendaCriar,
    usuario: Usuario = Depends(exigir_superadmin),
    db: Session = Depends(get_db),
):
    return FazendaService.criar(db, dados)


@router.get("", response_model=list[FazendaResposta])
def listar(
    limite: Limite = 50,
    deslocamento: Deslocamento = 0,
    usuario: Usuario = Depends(exigir_superadmin),
    db: Session = Depends(get_db),
):
    return FazendaService.listar(db, limite, deslocamento)

@router.get("/minhas", response_model=list[FazendaRespostaMinhas])
def listar_minhas(
    usuario: Usuario = Depends(exigir_autenticacao),
    db: Session = Depends(get_db),
):
    return FazendaService.listar_minhas(db, usuario.id)

@router.get("/{fazenda_id}", response_model=FazendaResposta, dependencies=pode_ler)
def buscar_por_id(fazenda_id: int, db: Session = Depends(get_db)):
    return FazendaService.buscar_por_id(db, fazenda_id)


@router.patch(
    "/{fazenda_id}", response_model=FazendaResposta, dependencies=pode_administrar
)
def atualizar(fazenda_id: int, dados: FazendaAtualizar, db: Session = Depends(get_db)):
    return FazendaService.atualizar(db, fazenda_id, dados)


@router.delete("/{fazenda_id}", status_code=204, dependencies=pode_administrar)
def desativar(fazenda_id: int, db: Session = Depends(get_db)):
    FazendaService.desativar(db, fazenda_id)


@router.put(
    "/{fazenda_id}/usuarios/{usuario_id}",
    response_model=VinculoResposta,
    dependencies=moderador
)
def vincular_usuario(
    fazenda_id: int,
    usuario_id: int,
    dados: VinculoEntrada,
    db: Session = Depends(get_db),
):
    return UsuarioService.vincular_fazenda(db, usuario_id, fazenda_id, dados.permissao)


@router.delete(
    "/{fazenda_id}/usuarios/{usuario_id}",
    status_code=204,
    dependencies=moderador,
)
def desvincular_usuario(
    fazenda_id: int, usuario_id: int, db: Session = Depends(get_db)
):
    UsuarioService.desvincular_fazenda(db, usuario_id, fazenda_id)

@router.get(
    "/{fazenda_id}/usuarios",
    response_model=list[MembroResposta],
    dependencies=moderador,
)
def listar_membros(
    fazenda_id: int,
    limite: Limite = 200,
    deslocamento: Deslocamento = 0,
    db: Session = Depends(get_db),
):
    return FazendaService.listar_membros(
        db=db,
        fazenda_id=fazenda_id,
        limite=limite,
        deslocamento=deslocamento,
    )