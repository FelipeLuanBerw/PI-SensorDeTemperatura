from fastapi import APIRouter, Depends, HTTPException, status

from fastapi.security import (
    OAuth2PasswordBearer,
    OAuth2PasswordRequestForm
)

from sqlalchemy.orm import Session

from app.core.permissions import exigir_permissao
from database.connection import get_db

from schemas.usuario import (
    UsuarioCreate,
    UsuarioResponse,
    TokenResponse
)

from services.usuario_service import UsuarioService

from services.autenticacao_service import AutenticacaoService

from core.security import verificar_token

from models.usuario import Usuario


router = APIRouter(
    prefix="/auth",
    tags=["Autenticação"]
)


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login"
)


@router.post(
    "/register",
    response_model=UsuarioResponse,
    status_code=status.HTTP_201_CREATED
)
def registrar(
    dados: UsuarioCreate,
    db: Session = Depends(get_db)
):

    usuario = UsuarioService.criar(db, dados)

    if usuario is None:

        raise HTTPException(
            status_code=409,
            detail="Email já cadastrado"
        )

    return usuario


@router.post(
    "/login",
    response_model=TokenResponse
)
def login(
    dados: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):

    token = AutenticacaoService.autenticar(
        db,
        dados.username,
        dados.password
    )

    if not token:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou senha incorretos",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return {
        "access_token": token,
        "token_type": "bearer"
    }


# USUÁRIO AUTENTICADO
def obter_usuario_atual(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):

    payload = verificar_token(token)

    if payload is None:

        raise HTTPException(
            status_code=401,
            detail="Token inválido ou expirado",
            headers={"WWW-Authenticate": "Bearer"}
        )

    usuario_id = payload.get("sub")

    if usuario_id is None or not usuario_id.isdigit():

        raise HTTPException(
            status_code=401,
            detail="Token inválido"
        )

    usuario = db.query(Usuario).filter(
        Usuario.id == int(usuario_id)
    ).first()

    if usuario is None or not usuario.ativo:

        raise HTTPException(
            status_code=401,
            detail="Usuário não autorizado"
        )

    return usuario


# PERFIL DO USUÁRIO
@router.get(
    "/me",
    response_model=UsuarioResponse
)
def meu_perfil(
    usuario: Usuario = Depends(obter_usuario_atual)
):

    return usuario

#Exemplo rota protegida
@router.get(
    "/",
    response_model=list[UsuarioResponse]
)
def listar_usuarios(
    db: Session = Depends(get_db),

    usuario: Usuario = Depends(
        exigir_permissao("administrador")
    )
):

    return UsuarioService.listar_todos(db)