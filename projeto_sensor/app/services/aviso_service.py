
from sqlalchemy.orm import Session

from app.models.aviso import Aviso


class AvisoService:

    @staticmethod
    def criar(db: Session, medicao_id: int) -> Aviso:

        aviso = Aviso(
            medicao_id=medicao_id
        )

        db.add(aviso)
        db.flush()

        return aviso

    @staticmethod
    def listar(db: Session) -> list[Aviso]:
        return db.query(Aviso).all()

    @staticmethod
    def buscar_por_id(
        db: Session,
        aviso_id: int
    ) -> Aviso | None:

        return db.query(Aviso).filter(
            Aviso.id == aviso_id
        ).first()
