from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.permissions import TODAS, MODERADOR, exigir_autenticacao, exigir_permissao, garantir_acesso
from app.database.connection import get_db

from app.models.sensor import Sensor
from app.models.usuario import Usuario
from app.routers.parametros_comuns import Deslocamento, Limite

from app.schemas.sensor import SensorAtualizar, SensorCriar, SensorResposta, SensorResposta
from app.services.sensor_service import SensorService

router = APIRouter(prefix="/sensores", tags=["Sensores"])

pode_ler = [Depends(exigir_permissao(*TODAS))]
moderador = [Depends(exigir_permissao(*MODERADOR))]


def _autorizado(db: Session, usuario: Usuario, sensor_id: int, permitidas) -> Sensor:
    sensor = SensorService.buscar_por_id(db, sensor_id)
    garantir_acesso(db, usuario, sensor.fazenda_id, permitidas)
    return sensor


@router.post("", response_model=SensorResposta, status_code=201, dependencies= moderador)
def salvar(
    dados: SensorCriar,
    usuario: Usuario = Depends(exigir_autenticacao),
    db: Session = Depends(get_db),
):
    garantir_acesso(db, usuario, dados.fazenda_id, MODERADOR)
    return SensorService.criar(db, dados)


@router.get("", response_model=list[SensorResposta], dependencies= pode_ler)
def listar(
    fazenda_id: int,
    limite: Limite = 50,
    deslocamento: Deslocamento = 0,
    usuario: Usuario = Depends(exigir_autenticacao),
    db: Session = Depends(get_db),
):
    garantir_acesso(db, usuario, fazenda_id, TODAS)
    return SensorService.listar(db, fazenda_id, limite, deslocamento)


@router.get("/{sensor_id}", response_model=SensorResposta, dependencies= pode_ler)
def buscar_por_id(
    sensor_id: int,
    usuario: Usuario = Depends(exigir_autenticacao),
    db: Session = Depends(get_db),
):
    return _autorizado(db, usuario, sensor_id, TODAS)


@router.patch("/{sensor_id}", response_model=SensorResposta, dependencies= moderador)
def atualizar(
    sensor_id: int,
    dados: SensorAtualizar,
    usuario: Usuario = Depends(exigir_autenticacao),
    db: Session = Depends(get_db),
):
    _autorizado(db, usuario, sensor_id, MODERADOR)
    return SensorService.atualizar(db, sensor_id, dados)


@router.delete("/{sensor_id}", status_code=204, dependencies= moderador)
def deletar(
    sensor_id: int,
    usuario: Usuario = Depends(exigir_autenticacao),
    db: Session = Depends(get_db),
):
    _autorizado(db, usuario, sensor_id, MODERADOR)
    SensorService.deletar(db, sensor_id)
