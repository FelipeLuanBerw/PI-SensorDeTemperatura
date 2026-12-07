
from fastapi import FastAPI

from app.database.connection import Base, engine
from app.exceptions.exception_handler import registrar_handlers
from app.routers import alertas_router, autenticacao_router, avisos_router, fazenda_router, monitoramento_router, parameters_router, periodico_router, sensores_router, usuario_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Sistema de Monitoramento",
    description="API para monitoramento de temperatura e umidade",
    version="1.0.0"
)

registrar_handlers(app)

app.include_router(alertas_router.router)
app.include_router(autenticacao_router.router)
app.include_router(avisos_router.router)
app.include_router(fazenda_router.router)
app.include_router(parameters_router.router)
app.include_router(usuario_router.router)
app.include_router(monitoramento_router.router)
app.include_router(sensores_router.router)
app.include_router(periodico_router.router)


@app.get("/")
def inicio():
    return {
        "mensagem": "API funcionando!",
        "projeto": "Monitoramento de temperatura e umidade"
    }


@app.get("/status")
def status():
    return {"status": "online"}
