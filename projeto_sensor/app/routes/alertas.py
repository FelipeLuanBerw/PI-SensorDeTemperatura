
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.alerta import Alerta
from app.schemas.alerta import AlertaResponse
from app.services.alerta_service import AlertaService

router = APIRouter(prefix="/alertas", tags=["Alertas"])


@router.get("/", response_model=list[AlertaResponse])
def listar_alertas(db: Session = Depends(get_db)):
    return (
        db.query(Alerta)
        .order_by(Alerta.registrado_em.desc())
        .all()
    )

@router.get("/{alerta_id}", response_model=AlertaResponse)
def consultar(
    alerta_id: int,
    db: Session = Depends(get_db)
):

    alerta = AlertaService.buscar_por_id(db=db, alerta_id= alerta_id)
    if not alerta:
        raise HTTPException(
            status_code=404,
            detail="Alerta não encontrado!"
        )

    return alerta
