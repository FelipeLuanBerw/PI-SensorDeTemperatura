
from sqlalchemy import Column, BigInteger, Integer, String
from database import Base

ID_TYPE = BigInteger().with_variant(Integer, "sqlite")


class Sensor(Base):
    __tablename__ = "sensores"

    id = Column(ID_TYPE, primary_key=True, index=True)

    localizacao = Column(
        String(255),
        nullable= True
    )

