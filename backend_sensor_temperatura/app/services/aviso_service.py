
from sqlalchemy.orm import Session

from app.models.aviso import Aviso
from app.services.eventos import EventosService


class AvisoService:

    def criar(db: Session, medicao_id: int) -> Aviso:
        return EventosService.criar(db, Aviso, medicao_id)
        
    def listar(
        db: Session, fazenda_id: int, limite: int = 50, deslocamento: int = 0
    ) -> list[Aviso]:
        return EventosService.listar(db, Aviso, fazenda_id, limite, deslocamento)


    def buscar_por_id(db: Session, alerta_id: int) -> Aviso:
        return EventosService.buscar_por_id(db, Aviso, alerta_id)