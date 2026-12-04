
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.aviso import Aviso
from app.schemas.aviso import AvisoResponse
from app.services.aviso_service import AvisoService

router = APIRouter(prefix="/alertas", tags=["Alertas"])


@router.get("/", response_model=list[AvisoResponse])
def listar_avisos(db: Session = Depends(get_db)):
    avisos = AvisoService.listar(db=db)
    if not avisos:
        raise HTTPException(status_code=404, detail="Avisos não encontrados!")
    
    return avisos
    

@router.get("/{aviso_id}", response_model=AvisoResponse)
def consultar(
    aviso_id: int,
    db: Session = Depends(get_db)
):

    aviso = AvisoService.buscar_por_id(db=db, aviso_id=aviso_id)
    if not aviso:
        raise HTTPException(
            status_code=404,
            detail="Aviso não encontrado!"
        )

    return aviso
