
from sqlalchemy.orm import Session

from app.models.parametro import Parametros

class ParametroService:

    @staticmethod
    def buscar(db: Session) -> Parametros:
        parametros = db.query(Parametros).filter(Parametros.id == 1).first()

        if not parametros:
            parametros = Parametros(id=1, indice_temperatura_umidade_aviso=68, indice_temperatura_umidade_alerta=72, intervalo_envio_periodico=60,)
            db.add(parametros)
            db.flush()

        return parametros

    @staticmethod
    def atualizar(db: Session, data) -> Parametros:
        parametros = ParametroService.buscar(db)

        parametros.indice_temperatura_umidade_aviso = (
            data.indice_temperatura_umidade_aviso
        )

        parametros.indice_temperatura_umidade_alerta = (
            data.indice_temperatura_umidade_alerta
        )

        parametros.intervalo_envio_periodico = (
            data.intervalo_envio_periodico
        )

        db.commit()
        db.refresh(parametros)

        return parametros

    @staticmethod
    def calcular_itu(temperatura: float, umidade: float) -> int:

        itu = (
            0.8 * temperatura
            + (umidade / 100) * (temperatura - 14.4)
            + 46.4
        )

        return round(itu)
