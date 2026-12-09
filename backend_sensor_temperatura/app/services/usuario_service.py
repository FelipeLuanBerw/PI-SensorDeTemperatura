"""Usuario_Service: usuários e seus vínculos com fazendas."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core import security

from app.models.fazenda import Fazenda
from app.models.permissao import Permissao
from app.models.usuario import Usuario
from app.models.usuario_fazenda import UsuarioFazenda

from app.schemas.usuario import UsuarioAtualizar, UsuarioCriar
from app.services.erros import Conflito, NaoEncontrado


class EmailJaCadastrado(Conflito):
    pass

class UsuarioService:

    def _salvar(db: Session) -> None:
        try:
            db.commit()
        except IntegrityError as erro:
            db.rollback()
            raise EmailJaCadastrado("E-mail já cadastrado") from erro


    def criar(db: Session, dados: UsuarioCriar) -> Usuario:
        usuario = Usuario(
            nome=dados.nome,
            email=dados.email.strip().lower(),
            senha=security.hash_password(dados.senha),
        )
        db.add(usuario)
        UsuarioService._salvar(db)
        
        return usuario


    def listar(db: Session, limite: int = 50, deslocamento: int = 0) -> list[Usuario]:
        consulta = select(Usuario).order_by(Usuario.id).limit(limite).offset(deslocamento)
        return list(db.scalars(consulta))


    def buscar_por_id(db: Session, usuario_id: int) -> Usuario | None:
        return db.get(Usuario, usuario_id)


    def buscar_por_email(db: Session, email: str) -> Usuario | None:
        return db.scalar(select(Usuario).where(Usuario.email == email.strip().lower()))


    def _obter(db: Session, usuario_id: int) -> Usuario:
        usuario = UsuarioService.buscar_por_id(db, usuario_id)
        if usuario is None:
            raise NaoEncontrado("Usuário não encontrado")
        return usuario


    def atualizar(db: Session, usuario_id: int, dados: UsuarioAtualizar) -> Usuario:
        usuario = UsuarioService._obter(db, usuario_id)
        campos = dados.model_dump(exclude_unset=True, exclude_none=True)
        if "email" in campos:
            campos["email"] = campos["email"].strip().lower()
        if "senha" in campos:
            campos["senha"] = security.hash_password(campos["senha"])
        for nome, valor in campos.items():
            setattr(usuario, nome, valor)
        UsuarioService._salvar(db)
        return usuario


    def desativar(db: Session, usuario_id: int) -> None:
        UsuarioService._obter(db, usuario_id).ativo = False
        db.commit()


    def _vinculo(db: Session, usuario_id: int, fazenda_id: int) -> UsuarioFazenda | None:
        return db.scalar(
            select(UsuarioFazenda).where(
                UsuarioFazenda.usuario_id == usuario_id,
                UsuarioFazenda.fazenda_id == fazenda_id,
            )
        )


    def vincular_fazenda(
        db: Session, usuario_id: int, fazenda_id: int, permissao: Permissao
    ) -> UsuarioFazenda:
        UsuarioService._obter(db, usuario_id)
        if db.get(Fazenda, fazenda_id) is None:
            raise NaoEncontrado("Fazenda não encontrada")
        vinculo = UsuarioService._vinculo(db, usuario_id, fazenda_id)
        if vinculo is None:
            vinculo = UsuarioFazenda(usuario_id=usuario_id, fazenda_id=fazenda_id)
            db.add(vinculo)
        elif vinculo.permissao == Permissao.MODERADOR and Permissao(permissao) != Permissao.MODERADOR:
            UsuarioService._exigir_outro_admin(db, vinculo)
        vinculo.permissao = Permissao(permissao)
        db.commit()
        return vinculo


    def desvincular_fazenda(db: Session, usuario_id: int, fazenda_id: int) -> None:
        vinculo = UsuarioService._vinculo(db, usuario_id, fazenda_id)
        if vinculo is None:
            raise NaoEncontrado("Vínculo não encontrado")
        if vinculo.permissao == Permissao.MODERADOR:
            UsuarioService._exigir_outro_admin(db, vinculo)
        db.delete(vinculo)
        db.commit()


    def _exigir_outro_admin(db: Session, vinculo: UsuarioFazenda) -> None:
        outro = db.scalar(
            select(UsuarioFazenda.id)
            .where(
                UsuarioFazenda.fazenda_id == vinculo.fazenda_id,
                UsuarioFazenda.permissao == Permissao.MODERADOR,
                UsuarioFazenda.id != vinculo.id,
            )
            .limit(1)
        )
        if outro is None:
            raise Conflito("A fazenda precisa de pelo menos um moderador")
    
    def checaAdmin(db: Session, usuario_id: int) -> bool:
            usuario = UsuarioService.buscar_por_id(db, usuario_id)
            if usuario is None:
                raise NaoEncontrado("Usuário não encontrado")
            return usuario.superadmin