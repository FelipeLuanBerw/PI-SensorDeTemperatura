from sqlalchemy import literal, select
from sqlalchemy.orm import Session

from app.models.fazenda import Fazenda
from app.models.usuario import Usuario
from app.models.usuario_fazenda import UsuarioFazenda
from app.schemas.fazenda import FazendaAtualizar, FazendaCriar
from app.services.erros import NaoEncontrado

class FazendaService:

    def criar(db: Session, dados: FazendaCriar) -> Fazenda:
        fazenda = Fazenda(**dados.model_dump())
        db.add(fazenda)
        db.commit()
        
        return fazenda

    def listar(
        db: Session, limite: int = 100, deslocamento: int = 0
    ) -> list[Fazenda]:
        consulta = (
            select(Fazenda)
            .order_by(Fazenda.id)
            .limit(limite)
            .offset(deslocamento)
        )
        return list(db.scalars(consulta))


    def buscar_por_id(db: Session, fazenda_id: int) -> Fazenda:
        fazenda = db.get(Fazenda, fazenda_id)
        if fazenda is None:
            raise NaoEncontrado("Fazenda não encontrada")
        return fazenda


    def atualizar(db: Session, fazenda_id: int, dados: FazendaAtualizar) -> Fazenda:
        fazenda = FazendaService.buscar_por_id(db, fazenda_id)
        for nome, valor in dados.model_dump(exclude_unset=True, exclude_none=True).items():
            setattr(fazenda, nome, valor)
        db.commit()
        return fazenda


    def desativar(db: Session, fazenda_id: int) -> None:
        FazendaService.buscar_por_id(db, fazenda_id).ativo = False
        db.commit()

    
    def listar_minhas(db: Session, usuario_id: int):
        resultado = (
            db.query(Fazenda, UsuarioFazenda.permissao)
            .join(
                UsuarioFazenda,
                UsuarioFazenda.fazenda_id == Fazenda.id
            )
            .filter(
                UsuarioFazenda.usuario_id == usuario_id,
                Fazenda.ativo == True
            )
            .all()
        )
    
        

    def listar_minhas(db: Session, usuario_id: int):
        usuario = db.query(Usuario).filter(
            Usuario.id == usuario_id
        ).first()

        if usuario is None:
            return []

        if usuario.superadmin is True:
            fazendas = (
                db.query(Fazenda)
                .filter(Fazenda.ativo.is_(True))
                .all()
            )

            return [
                {
                    "id": fazenda.id,
                    "nome": fazenda.nome,
                    "endereco": fazenda.endereco,
                    "ativo": fazenda.ativo,
                    "permissao": "moderador",
                }
                for fazenda in fazendas
            ]

        resultado = (
            db.query(Fazenda, UsuarioFazenda.permissao)
            .join(
                UsuarioFazenda,
                UsuarioFazenda.fazenda_id == Fazenda.id
            )
            .filter(
                UsuarioFazenda.usuario_id == usuario_id,
                Fazenda.ativo.is_(True)
            )
            .all()
        )

        return [
            {
                "id": fazenda.id,
                "nome": fazenda.nome,
                "endereco": fazenda.endereco,
                "ativo": fazenda.ativo,
                "permissao": permissao,
            }
            for fazenda, permissao in resultado
        ]
    
    
    def listar_membros(
        db: Session,
        fazenda_id: int,
        limite: int = 200,
        deslocamento: int = 0,
    ):
        consulta = (
            select(
                Usuario.id,
                Usuario.nome,
                Usuario.email,
                Usuario.ativo,
                UsuarioFazenda.permissao,
            )
            .join(
                UsuarioFazenda,
                UsuarioFazenda.usuario_id == Usuario.id
            )
            .where(
                UsuarioFazenda.fazenda_id == fazenda_id
            )
            .order_by(Usuario.nome)
            .limit(limite)
            .offset(deslocamento)
        )

        resultado = db.execute(consulta)

        return [
            {
                "usuario_id": i,
                "nome": n,
                "email": e,
                "ativo": a,
                "permissao": str(papel),
            }
            for i, n, e, a, papel in resultado
        ]