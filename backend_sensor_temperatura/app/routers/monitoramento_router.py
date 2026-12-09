from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.core.permissions import exigir_chave_dispositivo
from app.database.connection import get_db
from app.schemas.monitoramento import MonitoramentoCreate
from app.services.email_service import EmailService
from app.services.erros import ErroServico
from app.services.monitoramento_service import MonitoramentoService


router = APIRouter(prefix="/monitoramento", tags=["Monitoramento"])


@router.post("/", status_code=204, dependencies=[Depends(exigir_chave_dispositivo)])
def receber_medicao(
    dados: MonitoramentoCreate,
    tarefas: BackgroundTasks,
    db: Session = Depends(get_db),
):
    try:
        evento = MonitoramentoService.processar(db=db, dados=dados)
    except ErroServico:
        raise
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Erro ao processar medição"
        )

    if evento:
        tarefas.add_task(EmailService.notificar_evento, *evento)

    return Response(status_code=204)
