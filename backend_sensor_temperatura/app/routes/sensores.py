
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db

from schemas.sensor import (
    SensorUpdate,
    SensorResponse
)

from services.sensor_service import (
    atualizar_sensor,
    buscar_sensor,
    listar_sensores
)


router = APIRouter(
    prefix="/sensores",
    tags=["Sensores"]
)


# CADASTRAR OU ATUALIZAR SENSOR
@router.put("/", response_model=SensorResponse)
def atualizar(
    dados: SensorUpdate,
    db: Session = Depends(get_db)
):

    return atualizar_sensor(db, dados)


# LISTAR TODOS OS SENSORES
@router.get("/", response_model=list[SensorResponse])
def listar(db: Session = Depends(get_db)):

    return listar_sensores(db)


# CONSULTAR SENSOR PELO ID
@router.get("/{sensor_id}", response_model=SensorResponse)
def consultar(
    sensor_id: int,
    db: Session = Depends(get_db)
):

    sensor = buscar_sensor(db, sensor_id)

    if not sensor:
        raise HTTPException(
            status_code=404,
            detail="Sensor não encontrado"
        )

    return sensor
