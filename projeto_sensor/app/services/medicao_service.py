
from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session

from app.models.medicao import Medicao

class MedicaoService:

    @staticmethod
    def criar(
        db: Session,
        motivo: str,
        temperatura: float,
        umidade: float,
        dispositivo_id: str
    ) -> Medicao:

        medicao = Medicao(
            motivo=motivo,
            temperatura=temperatura,
            umidade=umidade,
            dispositivo_id=dispositivo_id
        )

        db.add(medicao)
        db.flush()

        return medicao

    @staticmethod
    def registrar_periodicamente(
        db: Session,
        temperatura: float,
        umidade: float,
        dispositivo_id: str,
        intervalo:int
    ) -> Medicao | None:

        ultima_medicao = db.query(Medicao).filter(
            Medicao.dispositivo_id == dispositivo_id,
            Medicao.motivo == "PERIODICA"
        ).order_by(
            Medicao.registrado_em.desc()
        ).first()

        agora = datetime.now(timezone.utc)

        if ultima_medicao:

            ultima_data = ultima_medicao.registrado_em

            if ultima_data.tzinfo is None:
                ultima_data = ultima_data.replace(
                    tzinfo=timezone.utc
                )

            intervalo = agora - ultima_data

            if intervalo < timedelta(hours=intervalo):
                return None

        return MedicaoService.criar(
            db=db,
            motivo="PERIODICA",
            temperatura=temperatura,
            umidade=umidade,
            dispositivo_id=dispositivo_id
        )
