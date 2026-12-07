from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.permissions import MODERADOR, TODAS, exigir_autenticacao, exigir_permissao, garantir_acesso


from app.database.connection import get_db
from app.models.usuario import Usuario
from app.routers.parametros_comuns import Deslocamento, Limite

from app.schemas.evento import EventoDetalhadoResposta
from app.services.registro_periodico_service import RegistroPeriodicoService
from app.services.medicao_service import MedicaoService

router = APIRouter(prefix="/periodicos", tags=["Periodicos"])


@router.get("", response_model=list[EventoDetalhadoResposta])
def listar(
    fazenda_id: int,
    limite: Limite = 50,
    deslocamento: Deslocamento = 0,
    usuario: Usuario = Depends(exigir_permissao(*TODAS)),
    db: Session = Depends(get_db),
):
    garantir_acesso(db, usuario, fazenda_id, TODAS)
    periodicos = RegistroPeriodicoService.listar(db, fazenda_id, limite, deslocamento)
    resultado = []

    for registro in periodicos:
        medicao = MedicaoService.buscar_por_id(
            db=db,
            medicao_id=registro.medicao_id
        )

        garantir_acesso(
            db, usuario, medicao.sensor.fazenda_id, TODAS
        )

        resultado.append({
            "evento": registro,
            "medicao": medicao
        })

    return resultado

@router.get("/{periodico_id}", response_model=EventoDetalhadoResposta)
def buscar_por_id(
    periodico_id: int,
    usuario: Usuario = Depends(exigir_permissao(*TODAS)),
    db: Session = Depends(get_db),
):
    periodico = RegistroPeriodicoService.buscar_por_id(db, periodico_id)
    medicao = MedicaoService.buscar_por_id(db=db, medicao_id= periodico.medicao_id)
    garantir_acesso(db, usuario, periodico.medicao.sensor.fazenda_id, TODAS)
    return {
        "evento": periodico, 
        "medicao" : medicao
    }
