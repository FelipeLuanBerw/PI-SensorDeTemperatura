
from sqlalchemy.orm import Session

from app.models.alerta import Alerta
from app.services.eventos import EventosService



class AlertaService:

    def criar(db: Session, medicao_id: int) -> Alerta:
        return EventosService.criar(db, Alerta, medicao_id)
        
    def listar(
        db: Session, fazenda_id: int, limite: int = 50, deslocamento: int = 0
    ) -> list[Alerta]:
        return EventosService.listar(db, Alerta, fazenda_id, limite, deslocamento)


    def buscar_por_id(db: Session, alerta_id: int) -> Alerta:
        return EventosService.buscar_por_id(db, Alerta, alerta_id)