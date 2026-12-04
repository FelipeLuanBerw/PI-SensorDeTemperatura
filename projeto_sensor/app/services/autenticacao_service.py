from sqlalchemy.orm import Session

from models.usuario import Usuario

from core.security import (
    verificar_senha,
    criar_token
)


class AutenticacaoService:

    @staticmethod
    def autenticar(db: Session, email: str, senha: str):

        usuario = db.query(Usuario).filter(
            Usuario.email == email
        ).first()

        if not usuario:
            return None

        if not verificar_senha(senha, usuario.senha):
            return None

        if not usuario.ativo:
            return None

        token = criar_token({
            "sub": str(usuario.id)
        })

        return token