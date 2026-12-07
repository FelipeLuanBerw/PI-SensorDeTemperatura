
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.services.usuario_service import EmailJaCadastrado


def registrar_handlers(app: FastAPI):

    @app.exception_handler(EmailJaCadastrado)
    async def email_duplicado_handler(
        request: Request,
        exc: EmailJaCadastrado
    ):
        return JSONResponse(
            status_code=409,
            content={"detail": str(exc)}
        )
