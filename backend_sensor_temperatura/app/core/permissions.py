import hmac
from collections.abc import Callable

from fastapi import Depends, Header, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import TokenInvalido

from app.database.connection import get_db

from app.models.permissao import Permissao
from app.models.usuario import Usuario
from app.models.usuario_fazenda import UsuarioFazenda
from app.services.autenticacao_service import AutenticacaoService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def nao_autorizado(detalhe: str) -> HTTPException:
    return HTTPException(
        status.HTTP_401_UNAUTHORIZED, detalhe, {"WWW-Authenticate": "Bearer"}
    )


def exigir_autenticacao(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> Usuario:
    try:
        return AutenticacaoService.obter_usuario_atual(db, token)
    except TokenInvalido as erro:
        raise nao_autorizado(str(erro)) from erro


def checar_permissao(
    db: Session, usuario_id: int, fazenda_id: int, permitidas: tuple[Permissao, ...]
) -> bool:
    permissao = db.scalar(
        select(UsuarioFazenda.permissao).where(
            UsuarioFazenda.usuario_id == usuario_id,
            UsuarioFazenda.fazenda_id == fazenda_id,
        )
    )

    return permissao in permitidas


def exigir_permissao(*permitidas: Permissao) -> Callable[..., Usuario]:

    def dependencia(
        fazenda_id: int,
        usuario: Usuario = Depends(exigir_autenticacao),
        db: Session = Depends(get_db),
    ) -> Usuario:
        if not usuario.superadmin and not checar_permissao(
            db, usuario.id, fazenda_id, permitidas
        ):
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Permissão insuficiente")
        return usuario

    return dependencia


TODAS = tuple(Permissao)
MODERADOR = (Permissao.MODERADOR,)
USUARIO = (Permissao.USUARIO,)

def garantir_acesso(
    db: Session, usuario: Usuario, fazenda_id: int, permitidas: tuple[Permissao, ...]
) -> None:
    if usuario.superadmin or checar_permissao(db, usuario.id, fazenda_id, permitidas):
        return
    if checar_permissao(db, usuario.id, fazenda_id, TODAS):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Permissão insuficiente")
    raise HTTPException(status.HTTP_404_NOT_FOUND, "Recurso não encontrado")


def exigir_superadmin(usuario: Usuario = Depends(exigir_autenticacao)) -> Usuario:
    if not usuario.superadmin:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Permissão insuficiente")
    return usuario


def exigir_chave_dispositivo(x_api_key: str | None = Header(None, alias="X-API-Key")) -> None:
    chave = get_settings().device_api_key
    if chave is None:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE, "Chave de dispositivo não configurada"
        )
    esperada = chave.get_secret_value().encode()
    if not x_api_key or not hmac.compare_digest(x_api_key.encode(), esperada):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Chave de dispositivo inválida")
