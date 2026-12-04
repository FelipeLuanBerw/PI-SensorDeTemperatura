from sqlalchemy.orm import Session

from app.services.alerta_service import AlertaService
from app.services.aviso_service import AvisoService
from app.services.medicao_service import MedicaoService
from app.services.parameters_service import ParametroService
from app.services.sensor_service import SensorService


class MonitoramentoService:

    @staticmethod
    def processar(db: Session, dados):
        try:
            sensor = SensorService.buscar(db=db, id= int(dados.dispositivoId))
        
            temperatura = int(dados.temperatura)
            umidade = int(dados.umidade)
            
            itu = ParametroService.calcular_itu(
                temperatura,
                umidade
            )


            parametros = ParametroService.buscar(db)

            if itu >= parametros.indice_temperatura_umidade_alerta:

                medicao = MedicaoService.criar(
                    db=db,
                    motivo="ALERTA",
                    temperatura=temperatura,
                    umidade=umidade,
                    dispositivo_id=dados.dispositivo_id
                )

                AlertaService.criar(
                    db=db,
                    medicao_id=medicao.id
                )

            elif itu >= parametros.indice_temperatura_umidade_aviso:

                medicao = MedicaoService.criar(
                    db=db,
                    motivo="AVISO",
                    temperatura=temperatura,
                    umidade=umidade,
                    dispositivo_id=dados.dispositivo_id
                )

                AvisoService.criar(
                    db=db,
                    medicao_id=medicao.id
                )

            else:

                MedicaoService.registrar_periodicamente(
                    db=db,
                    temperatura=temperatura,
                    umidade=umidade,
                    dispositivo_id=dados.dispositivo_id,
                    intervalo=parametros.intervalo
                )

            db.commit()

        except Exception:
            db.rollback()
            raise