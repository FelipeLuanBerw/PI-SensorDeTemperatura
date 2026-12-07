"""Operações comuns a Alerta_Service e Aviso_Service."""

from sqlalchemy import select
from sqlalchemy.orm import Session


from app.models.medicao import Medicao
from app.models.sensor import Sensor
from app.services.erros import NaoEncontrado

class EventosService:

    def criar(db: Session, modelo, medicao_id: int):
        evento = modelo(medicao_id=medicao_id)
        db.add(evento)
        db.flush()
        return evento


    def listar(db: Session, modelo, fazenda_id: int, limite: int, deslocamento: int):
        consulta = (
            select(modelo)
            .join(Medicao, modelo.medicao_id == Medicao.id)
            .join(Sensor, Medicao.sensor_id == Sensor.id)
            .where(Sensor.fazenda_id == fazenda_id)
            .order_by(modelo.registrado_em.desc(), modelo.id.desc())
            .limit(limite)
            .offset(deslocamento)
        )
        return list(db.scalars(consulta))


    def buscar_por_id(db: Session, modelo, evento_id: int):
        evento = db.get(modelo, evento_id)
        if evento is None:
            raise NaoEncontrado(f"{modelo.__name__} não encontrado")
        return evento



