from datetime import datetime, timedelta, timezone

import jwt

from pwdlib import PasswordHash

from core.config import settings


password_hash = PasswordHash.recommended()


# Gera o hash da senha
def hash_senha(senha: str):

    return password_hash.hash(senha)


# Verifica a senha
def verificar_senha(senha: str, senha_hash: str):

    return password_hash.verify(
        senha,
        senha_hash
    )


# Gera o JWT
def criar_token(dados: dict):

    payload = dados.copy()

    expiracao = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload.update({
        "exp": expiracao
    })

    token = jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

    return token


# Valida o JWT
def verificar_token(token: str):

    try:

        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        return payload

    except jwt.InvalidTokenError:

        return None