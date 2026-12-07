"""Há um único conjunto de parâmetros, por isso só consulta e atualização."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.permissions import exigir_autenticacao, exigir_superadmin
from app.database.connection import get_db

from app.schemas.parameters import ParametersResponse, ParametersUpdate
from app.services.parameters_service import ParametroService

router = APIRouter(prefix="/parametros", tags=["Parâmetros"])


@router.get(
    "", response_model=ParametersResponse, dependencies=[Depends(exigir_autenticacao)]
)
def buscar(db: Session = Depends(get_db)):
    parametros = ParametroService.buscar(db)
    db.commit()
    return parametros


@router.patch(
    "", response_model=ParametersResponse, dependencies=[Depends(exigir_superadmin)]
)
def atualizar(dados: ParametersUpdate, db: Session = Depends(get_db)):
    return ParametroService.atualizar(db, dados)
