"""SensorService."""

from sqlalchemy import select
from sqlalchemy.orm import Session


from app.models.sensor import Sensor

from app.schemas.sensor import SensorAtualizar, SensorCriar
from app.services.fazenda_service import FazendaService
from app.services.erros import NaoEncontrado, RegraInvalida

class SensorService:

    def criar(db: Session, dados: SensorCriar) -> Sensor:
        if not FazendaService.buscar_por_id(db, dados.fazenda_id).ativo:
            raise RegraInvalida("Fazenda inativa")
        sensor = Sensor(**dados.model_dump())
        db.add(sensor)
        db.commit()
        return sensor


    def listar(
        db: Session, fazenda_id: int, limite: int = 50, deslocamento: int = 0
    ) -> list[Sensor]:
        consulta = (
            select(Sensor)
            .where(Sensor.fazenda_id == fazenda_id)
            .order_by(Sensor.id)
            .limit(limite)
            .offset(deslocamento)
        )
        return list(db.scalars(consulta))


    def buscar_por_id(db: Session, sensor_id: int) -> Sensor:
        sensor = db.get(Sensor, sensor_id)
        if sensor is None:
            raise NaoEncontrado("Sensor não encontrado")
        return sensor


    def atualizar(db: Session, sensor_id: int, dados: SensorAtualizar) -> Sensor:
        sensor = SensorService.buscar_por_id(db, sensor_id)
        for nome, valor in dados.model_dump(exclude_unset=True, exclude_none=True).items():
            setattr(sensor, nome, valor)
        db.commit()
        return sensor


    def deletar(db: Session, sensor_id: int) -> None:
        db.delete(SensorService.buscar_por_id(db, sensor_id))
        db.commit()
