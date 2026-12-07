from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session


from app.core.permissions import TODAS, exigir_autenticacao, exigir_permissao, garantir_acesso

from app.database.connection import get_db

from app.models.usuario import Usuario
from app.routers.parametros_comuns import Deslocamento, Limite

from app.schemas.evento import EventoDetalhadoResposta, EventoResposta
from app.services.alerta_service import AlertaService
from app.services.medicao_service import MedicaoService


router = APIRouter(prefix="/alertas", tags=["Alertas"])


@router.get("", response_model=list[EventoDetalhadoResposta])
def listar(
    fazenda_id: int,
    limite: Limite = 100,
    deslocamento: Deslocamento = 0,
    usuario: Usuario = Depends(exigir_permissao(*TODAS)),
    db: Session = Depends(get_db),
):
    garantir_acesso(db, usuario, fazenda_id, TODAS)
    alertas = AlertaService.listar(db, fazenda_id, limite, deslocamento)
    resultado = []

    for alerta in alertas:
        medicao = MedicaoService.buscar_por_id(
            db=db,
            medicao_id=alerta.medicao_id
        )

        garantir_acesso(
            db, usuario, medicao.sensor.fazenda_id, TODAS
        )

        resultado.append({
            "evento": alerta,
            "medicao": medicao
        })

    return resultado



@router.get("/{alerta_id}", response_model=EventoDetalhadoResposta)
def buscar_por_id(
    alerta_id: int,
    usuario: Usuario = Depends(exigir_permissao(*TODAS)),
    db: Session = Depends(get_db),
):
    alerta = AlertaService.buscar_por_id(db, alerta_id)
    medicao = MedicaoService.buscar_por_id(db=db, medicao_id= alerta.medicao_id)
    garantir_acesso(db, usuario, alerta.medicao.sensor.fazenda_id, TODAS)

    return {
        "evento": alerta, 
        "medicao" : medicao
        }
