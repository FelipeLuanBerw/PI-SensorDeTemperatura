from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core import limite_login
from app.core.permissions import exigir_autenticacao, nao_autorizado, oauth2_scheme
from app.core.security import TokenInvalido
from app.database.connection import get_db
from app.models.usuario import Usuario

from app.schemas.autenticacao import RefreshEntrada, Tokens, adminResponse
from app.schemas.usuario import UsuarioResposta
from app.services.autenticacao_service import AutenticacaoService, CredenciaisInvalidas
from app.services.usuario_service import UsuarioService

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/login", response_model=Tokens)
def login(
    request: Request,
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    origem = request.client.host if request.client else "?"
    chave = f"{origem}|{form.username.strip().lower()}"
    espera = limite_login.bloqueado(chave)
    if espera:
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS,
            "Muitas tentativas. Tente novamente mais tarde.",
            {"Retry-After": str(espera)},
        )
    try:
        tokens = AutenticacaoService.login(db, form.username, form.password)
    except CredenciaisInvalidas as erro:
        limite_login.registrar_falha(chave)
        raise nao_autorizado(str(erro)) from erro
    limite_login.limpar(chave)
    return tokens


@router.get("/me", response_model=UsuarioResposta)
def obter_usuario_atual(usuario: Usuario = Depends(exigir_autenticacao)):
    return usuario


@router.post("/refresh", response_model=Tokens)
def renovar_token(dados: RefreshEntrada, db: Session = Depends(get_db)):
    try:
        return AutenticacaoService.renovar_access_token(db, dados.refresh_token)
    except TokenInvalido as erro:
        raise nao_autorizado(str(erro)) from erro


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    dados: RefreshEntrada,
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
):
    try:
        AutenticacaoService.logout(db, token, dados.refresh_token)
    except TokenInvalido as erro:
        raise nao_autorizado(str(erro)) from erro
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@router.get("/admin", response_model=adminResponse)
def verificar_admin(
    usuario: Usuario = Depends(exigir_autenticacao),
    db: Session = Depends(get_db)):  
    resposta = UsuarioService.checaAdmin(db = db, usuario_id = usuario.id )
    return {"admin" : resposta}
    