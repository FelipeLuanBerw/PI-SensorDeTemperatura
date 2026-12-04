
from sqlalchemy.orm import Session

from app.models.alerta import Alerta


class AlertaService:

    @staticmethod
    def criar(db: Session, medicao_id: int) -> Alerta:

        alerta = Alerta(
            medicao_id=medicao_id
        )

        db.add(alerta)
        db.flush()

        return alerta

    @staticmethod
    def listar(db: Session) -> list[Alerta]:
        return db.query(Alerta).all()

    @staticmethod
    def buscar_por_id(
        db: Session,
        alerta_id: int
    ) -> Alerta | None:

        return db.get(Alerta, alerta_id)
