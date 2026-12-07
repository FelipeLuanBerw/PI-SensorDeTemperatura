from datetime import datetime, timezone

from sqlalchemy import delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core import security
from app.core.security import TokenInvalido

from app.models.token_revogado import TokenRevogado
from app.models.usuario import Usuario

from app.schemas.autenticacao import Tokens
from app.schemas.usuario import UsuarioCriar

from app.services.usuario_service import UsuarioService

_HASH_FICTICIO = security.hash_password("senha-ficticia")


class CredenciaisInvalidas(Exception):
    pass


class AutenticacaoService:

    def registrar(db: Session, dados: UsuarioCriar) -> Usuario:
        return UsuarioService.criar(db, dados)


    def autenticar(db: Session, email: str, senha: str) -> Usuario:
        usuario = UsuarioService.buscar_por_email(db, email)
        senha_hash = usuario.senha if usuario else _HASH_FICTICIO
        senha_ok = security.verificar_senha(senha, senha_hash)
        if usuario is None or not senha_ok or not usuario.ativo:
            raise CredenciaisInvalidas("E-mail ou senha inválidos")
        return usuario


    def criar_access_token(usuario: Usuario) -> str:
        return security.criar_access_token(usuario.id)


    def criar_refresh_token(usuario: Usuario) -> str:
        return security.criar_refresh_token(usuario.id)


    def _emitir_tokens(usuario: Usuario) -> Tokens:
        return Tokens(
            access_token=AutenticacaoService.criar_access_token(usuario),
            refresh_token=AutenticacaoService.criar_refresh_token(usuario),
        )


    def login(db: Session, email: str, senha: str) -> Tokens:
        return AutenticacaoService._emitir_tokens(AutenticacaoService.autenticar(db, email, senha))


    def _validar(db: Session, token: str, tipo: str) -> tuple[Usuario, dict]:
        payload = security.verificar_token(token, tipo)
        if db.get(TokenRevogado, payload["jti"]):
            raise TokenInvalido("Token revogado")
        usuario = UsuarioService.buscar_por_id(db, int(payload["sub"]))
        if usuario is None or not usuario.ativo:
            raise TokenInvalido("Usuário inexistente ou inativo")
        return usuario, payload


    def obter_usuario_atual(db: Session, access_token: str) -> Usuario:
        return AutenticacaoService._validar(db, access_token, "access")[0]


    def revogar_token(db: Session, *payloads: dict) -> None:
        agora = datetime.now(timezone.utc)
        db.execute(delete(TokenRevogado).where(TokenRevogado.expira_em < agora))
        for p in payloads:
            expira = datetime.fromtimestamp(p["exp"], timezone.utc)
            db.add(TokenRevogado(jti=p["jti"], expira_em=expira))
        try:
            db.commit()
        except IntegrityError as erro:  # outra requisição revogou antes
            db.rollback()
            raise TokenInvalido("Token revogado") from erro


    def renovar_access_token(db: Session, refresh_token: str) -> Tokens:
        usuario, payload = AutenticacaoService._validar(db, refresh_token, "refresh")
        AutenticacaoService.revogar_token(db, payload)
        return AutenticacaoService._emitir_tokens(usuario)


    def logout(db: Session, access_token: str, refresh_token: str) -> None:
        usuario, acesso = AutenticacaoService._validar(db, access_token, "access")
        dono, refresh = AutenticacaoService._validar(db, refresh_token, "refresh")
        if dono.id != usuario.id:
            raise TokenInvalido("Os tokens pertencem a usuários diferentes")
        AutenticacaoService.revogar_token(db, acesso, refresh)
