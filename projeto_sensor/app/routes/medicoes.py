from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.medicao import MedicaoCreate
from app.services.monitoramento_service import MonitoramentoService


router = APIRouter(prefix="/medicoes", tags=["Medições"])


@router.post("/", status_code=204)
def receber_medicao(
    dados: MedicaoCreate,
    db: Session = Depends(get_db)
):
    try:
        MonitoramentoService.processar(
            db=db,
            dados=dados
        )

        return Response(status_code=204)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Erro ao processar medição"
        )