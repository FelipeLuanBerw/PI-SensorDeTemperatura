
from sqlalchemy.orm import Session

from models.usuario import Usuario
from schemas.usuario import UsuarioCreate
from core.security import hash_senha


class UsuarioService:

    @staticmethod
    def criar(db: Session, dados: UsuarioCreate):

        usuario = db.query(Usuario).filter(
            Usuario.email == dados.email
        ).first()

        if usuario:
            return None

        novo_usuario = Usuario(
            nome=dados.nome,
            email=dados.email,
            senha=hash_senha(dados.senha),
            permissao="usuario",
            ativo=True
        )

        db.add(novo_usuario)
        db.commit()
        db.refresh(novo_usuario)

        return novo_usuario

    @staticmethod
    def buscar_por_id(db: Session, usuario_id: int):

        return db.query(Usuario).filter(
            Usuario.id == usuario_id
        ).first()


    @staticmethod
    def buscar_por_email(db: Session, email: str):

        return db.query(Usuario).filter(
            Usuario.email == email
        ).first()


    @staticmethod
    def listar_todos(db: Session):

        return db.query(Usuario).all()


    @staticmethod
    def atualizar(db: Session, usuario_id: int, dados: dict):

        usuario = UsuarioService.buscar_por_id(
            db, usuario_id
        )

        if usuario is None:
            return None

        for campo, valor in dados.items():

            if campo == "senha":
                valor = hash_senha(valor)

            setattr(usuario, campo, valor)

        db.commit()
        db.refresh(usuario)

        return usuario

    @staticmethod
    def alterar_status(db: Session, usuario_id: int, ativo: bool):

        usuario = UsuarioService.buscar_por_id(
            db, usuario_id
        )

        if usuario is None:
            return None

        usuario.ativo = ativo

        db.commit()
        db.refresh(usuario)

        return usuario


    @staticmethod
    def alterar_permissao(db: Session, usuario_id: int, permissao: str):

        permissoes_validas = [
            "usuario",
            "moderador",
            "administrador"
        ]

        if permissao not in permissoes_validas:
            return None

        usuario = UsuarioService.buscar_por_id(
            db, usuario_id
        )

        if usuario is None:
            return None

        usuario.permissao = permissao

        db.commit()
        db.refresh(usuario)

        return usuario

    @staticmethod
    def excluir(db: Session, usuario_id: int):

        usuario = UsuarioService.buscar_por_id(
            db, usuario_id
        )

        if usuario is None:
            return False

        db.delete(usuario)
        db.commit()

        return True
