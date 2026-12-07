
import datetime

from sqlalchemy.orm import Session

from app.models.medicao import Medicao
from app.models.registro_periodico import RegistroPeriodico
from app.services.eventos import EventosService
from app.services.medicao_service import MedicaoService

class RegistroPeriodicoService:

    def criar(db: Session, medicao_id: int) -> RegistroPeriodico:
        return EventosService.criar(db, RegistroPeriodico, medicao_id)
        
    def listar(
        db: Session, fazenda_id: int, limite: int = 50, deslocamento: int = 0
    ) -> list[RegistroPeriodico]:
        return EventosService.listar(db, RegistroPeriodico, fazenda_id, limite, deslocamento)


    def buscar_por_id(db: Session, alerta_id: int) -> RegistroPeriodico:
        return EventosService.buscar_por_id(db, RegistroPeriodico, alerta_id)

    @staticmethod
    def registrar_periodicamente(
        db: Session,
        temperatura: float,
        umidade: float,
        itu: int,
        dispositivo_id: str,
        intervalo_periodico:int
    ) -> Medicao | None:

        ultima_medicao = db.query(RegistroPeriodico).filter(
            Medicao.sensor_id == dispositivo_id,
            Medicao.motivo == "PERIODICA"
        ).order_by(
            RegistroPeriodico.registrado_em.desc()
        ).first()

        agora = datetime.datetime.now(datetime.timezone.utc)

        if ultima_medicao:

            ultima_data = ultima_medicao.registrado_em

            if ultima_data.tzinfo is None:
                ultima_data = ultima_data.replace(
                    tzinfo=datetime.timezone.utc
                )

            intervalo = agora - ultima_data

            if intervalo < datetime.timedelta(hours=float(intervalo_periodico)):
                return None

        medicao = MedicaoService.criar(
            db=db,
            motivo="PERIODICA",
            temperatura=temperatura,
            umidade=umidade,
            itu= itu,
            dispositivo_id=dispositivo_id
        )
        
        return RegistroPeriodicoService.criar(db=db, medicao_id=medicao.id)