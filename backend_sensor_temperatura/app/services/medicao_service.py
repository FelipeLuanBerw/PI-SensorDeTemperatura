
from sqlalchemy.orm import Session

from app.models.medicao import Medicao
from app.services.erros import NaoEncontrado

class MedicaoService:

    @staticmethod
    def criar(
        db: Session,
        motivo: str,
        temperatura: float,
        umidade: float,
        itu: int,
        dispositivo_id: int
    ) -> Medicao:

        medicao = Medicao(
            motivo=motivo,
            temperatura=temperatura,
            umidade=umidade,
            indice_temperatura_umidade=itu,
            sensor_id=dispositivo_id
        )

        db.add(medicao)
        db.flush()

        return medicao
    
    def buscar_por_id(db: Session, medicao_id: int) -> Medicao:
        medicao = db.get(Medicao, medicao_id)
        if medicao is None:
            raise NaoEncontrado("Fazenda não encontrada")
        return medicao


        
