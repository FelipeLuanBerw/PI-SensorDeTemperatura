
from sqlalchemy import Column, BigInteger, Integer, Float
from database import Base

class Parametro(Base):
    __tablename__ = "parametros"

    id = Column(Integer, primary_key=True, index=True)

    indice_temperatura_umidade_aviso = Column(
        Integer,
        nullable=False
    )
    
    indice_temperatura_umidade_alerta = Column(
        Integer,
        nullable=False
    )
    
    intervalo_envio_periodico = Column(
        BigInteger,
        nullable=False
    )
