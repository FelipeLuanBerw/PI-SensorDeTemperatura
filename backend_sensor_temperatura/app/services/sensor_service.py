
from sqlalchemy.orm import Session

from models.sensor import Sensor
from schemas.sensor import SensorUpdate


class SensorService:

    @staticmethod
    def atualizar_sensor(db: Session, dados: SensorUpdate):

        sensor = db.query(Sensor).filter(
            Sensor.id == dados.id
        ).first()

        if sensor is None:

            sensor = Sensor(
                id=dados.id,
                temperatura_maxima=dados.temperatura_maxima,
                intervalo_leitura=dados.intervalo_leitura,
                intervalo_envio_periodico=dados.intervalo_envio_periodico
            )

            db.add(sensor)

        else:

        
            sensor.temperatura_maxima = dados.temperatura_maxima
            sensor.intervalo_leitura = dados.intervalo_leitura
            sensor.intervalo_envio_periodico = dados.intervalo_envio_periodico

        db.commit()
        db.refresh(sensor)

        return sensor

    @staticmethod
    def buscar_sensor(db: Session, sensor_id: int):

        return db.query(Sensor).filter(
            Sensor.id == sensor_id
        ).first()

    @staticmethod
    def listar_sensores(db: Session):

        return db.query(Sensor).order_by(
            Sensor.id.asc()
        ).all()
