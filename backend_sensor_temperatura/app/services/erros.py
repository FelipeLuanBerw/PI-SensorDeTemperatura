"""Erros de domínio. Os routers os convertem em respostas HTTP."""


class ErroServico(Exception):
    pass


class NaoEncontrado(ErroServico):  # 404
    pass


class Conflito(ErroServico):  # 409
    pass


class RegraInvalida(ErroServico):  # 422
    pass
