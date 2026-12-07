from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, aliased

from app.core.permissions import MODERADOR, checar_permissao, exigir_autenticacao, exigir_permissao, exigir_superadmin
from app.database.connection import get_db

from app.models.permissao import Permissao
from app.models.usuario import Usuario
from app.models.usuario_fazenda import UsuarioFazenda
from app.routers.parametros_comuns import Deslocamento, Limite

from app.schemas.usuario import UsuarioAtualizar, UsuarioCriar, UsuarioResposta
from app.services.usuario_service import UsuarioService 

router = APIRouter(prefix="/usuarios", tags=["Usuários"])
pode_administrar = [Depends(exigir_permissao(MODERADOR))]

def _proprio_ou_superadmin(usuario: Usuario, usuario_id: int) -> None:
    if usuario.id != usuario_id and not usuario.superadmin:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Permissão insuficiente")

@router.post(
    "",
    response_model=UsuarioResposta,
    status_code=201,
    dependencies= pode_administrar,
)
def salvar(dados: UsuarioCriar, db: Session = Depends(get_db)):
    return UsuarioService.criar(db, dados) 


@router.get(
    "", response_model=list[UsuarioResposta], dependencies=pode_administrar
)
def listar(
    limite: Limite = 50, deslocamento: Deslocamento = 0, db: Session = Depends(get_db)
):
    return UsuarioService.listar(db, limite, deslocamento)


@router.get("/{usuario_id}", response_model=UsuarioResposta)
def buscar_por_id(
    usuario_id: int,
    atual: Usuario = Depends(exigir_autenticacao),
    db: Session = Depends(get_db),
):
    _proprio_ou_superadmin(atual, usuario_id)
    usuario = UsuarioService.buscar_por_id(db, usuario_id)
    if usuario is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Usuário não encontrado")
    return usuario


@router.patch("/{usuario_id}", response_model=UsuarioResposta)
def atualizar(
    usuario_id: int,
    dados: UsuarioAtualizar,
    atual: Usuario = Depends(exigir_autenticacao),
    db: Session = Depends(get_db),
):
    _proprio_ou_superadmin(atual, usuario_id)
    if dados.ativo is False and atual.id == usuario_id:
        raise HTTPException(status.HTTP_409_CONFLICT, "Você não pode se desativar")
    return UsuarioService.atualizar(db, usuario_id, dados)


@router.delete("/{usuario_id}", status_code=204)
def deletar(
    usuario_id: int,
    atual: Usuario = Depends(exigir_permissao(*MODERADOR)),
    db: Session = Depends(get_db),
):
    if atual.id == usuario_id:
        raise HTTPException(status.HTTP_409_CONFLICT, "Você não pode se desativar")
    UsuarioService.deletar(db, usuario_id)
