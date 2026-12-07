"""Security: hash de senha e tokens JWT. Não acessa o banco."""

import uuid
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from app.core.config import get_settings

ALGORITMO = "HS256"
_hasher = PasswordHasher()


class TokenInvalido(Exception):
    pass


def hash_password(senha: str) -> str:
    return _hasher.hash(senha)


def verificar_senha(senha: str, senha_hash: str) -> bool:
    try:
        return _hasher.verify(senha_hash, senha)
    except (VerificationError, InvalidHashError):
        return False


def _criar_token(usuario_id: int, tipo: str, validade: timedelta) -> str:
    agora = datetime.now(timezone.utc)
    payload = {
        "sub": str(usuario_id),
        "type": tipo,
        "jti": str(uuid.uuid4()),
        "iat": agora,
        "exp": agora + validade,
    }
    chave = get_settings().secret_key.get_secret_value()
    return jwt.encode(payload, chave, algorithm=ALGORITMO)


def criar_access_token(usuario_id: int) -> str:
    minutos = get_settings().access_token_minutos
    return _criar_token(usuario_id, "access", timedelta(minutes=minutos))


def criar_refresh_token(usuario_id: int) -> str:
    dias = get_settings().refresh_token_dias
    return _criar_token(usuario_id, "refresh", timedelta(days=dias))


def decodificar_token(token: str) -> dict:
    try:
        return jwt.decode(
            token,
            get_settings().secret_key.get_secret_value(),
            algorithms=[ALGORITMO],
            options={"require": ["sub", "type", "jti", "iat", "exp"]},
        )
    except jwt.InvalidTokenError as erro:
        raise TokenInvalido("Token inválido ou expirado") from erro


def verificar_token(token: str, tipo: str) -> dict:
    payload = decodificar_token(token)
    if payload["type"] != tipo:
        raise TokenInvalido("Tipo de token incorreto")
    return payload
