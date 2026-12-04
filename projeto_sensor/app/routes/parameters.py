from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.connection import get_db
from schemas.parameters import (
    ParametersUpdate,
    ParametersResponse
)
from services.parameters_service import ParametroService

router = APIRouter(
    prefix="/parametros",
    tags=["Parametros"]
)

@router.get("/", response_model=ParametersResponse)
def get_parameters(db: Session = Depends(get_db)):
    return ParametroService.buscar(db)


@router.put("/", response_model=ParametersResponse)
def put_parameters(
    data: ParametersUpdate,
    db: Session = Depends(get_db)
):
    return ParametroService.atualizar(db, data)