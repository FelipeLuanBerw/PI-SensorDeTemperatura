from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.services.erros import Conflito, ErroServico, NaoEncontrado, RegraInvalida

_STATUS = {NaoEncontrado: 404, Conflito: 409, RegraInvalida: 422}


def registrar_handlers(app: FastAPI):

    @app.exception_handler(ErroServico)
    async def erro_servico_handler(request: Request, exc: ErroServico):
        codigo = next((c for tipo, c in _STATUS.items() if isinstance(exc, tipo)), 400)
        return JSONResponse(status_code=codigo, content={"detail": str(exc)})
