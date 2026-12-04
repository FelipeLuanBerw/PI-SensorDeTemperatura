from fastapi import Depends, HTTPException

from routes.autenticacao import obter_usuario_atual


def exigir_permissao(*permissoes):

    def verificar(usuario=Depends(obter_usuario_atual)):

        if usuario.permissao not in permissoes:

            raise HTTPException(
                status_code=403,
                detail="Você não possui permissão para acessar este recurso"
            )

        return usuario

    return verificar