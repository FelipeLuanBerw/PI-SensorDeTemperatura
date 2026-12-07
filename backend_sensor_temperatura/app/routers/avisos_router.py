from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.permissions import TODAS, exigir_autenticacao, exigir_permissao, garantir_acesso


from app.database.connection import get_db
from app.models.usuario import Usuario
from app.routers.parametros_comuns import Deslocamento, Limite

from app.schemas.evento import EventoDetalhadoResposta, EventoResposta
from app.services.aviso_service import AvisoService
from app.services.medicao_service import MedicaoService

router = APIRouter(prefix="/avisos", tags=["Avisos"])


@router.get("", response_model=list[EventoDetalhadoResposta])
def listar(
    fazenda_id: int,
    limite: Limite = 50,
    deslocamento: Deslocamento = 0,
    usuario: Usuario = Depends(exigir_permissao(*TODAS)),
    db: Session = Depends(get_db),
):
    avisos = AvisoService.listar(db, fazenda_id, limite, deslocamento)
    resultado = []

    for aviso in avisos:
        medicao = MedicaoService.buscar_por_id(
            db=db,
            medicao_id=aviso.medicao_id
        )

        garantir_acesso(
            db, usuario, medicao.sensor.fazenda_id, TODAS
        )

        resultado.append({
            "evento": aviso,
            "medicao": medicao
        })

    return resultado

@router.get("/{aviso_id}", response_model=EventoDetalhadoResposta)
def buscar_por_id(
    aviso_id: int,
    usuario: Usuario = Depends(exigir_permissao(*TODAS)),
    db: Session = Depends(get_db),
):
    aviso = AvisoService.buscar_por_id(db, aviso_id)
    medicao = MedicaoService.buscar_por_id(db=db, medicao_id= aviso.medicao_id)
    garantir_acesso(db, usuario, aviso.medicao.sensor.fazenda_id, TODAS)
    return {
        "evento": aviso, 
        "medicao" : medicao
    }
