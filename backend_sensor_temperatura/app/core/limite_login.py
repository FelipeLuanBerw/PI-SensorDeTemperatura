

import threading
import time

MAX_FALHAS = 5
JANELA = 15 * 60

_falhas: dict[str, list[float]] = {}
_trava = threading.Lock()


def _recentes(chave: str, agora: float) -> list[float]:
    lista = [t for t in _falhas.get(chave, []) if agora - t < JANELA]
    if lista:
        _falhas[chave] = lista
    else:
        _falhas.pop(chave, None)
    return lista


def bloqueado(chave: str) -> int:
    agora = time.monotonic()
    with _trava:
        lista = _recentes(chave, agora)
        if len(lista) >= MAX_FALHAS:
            return int(JANELA - (agora - lista[0])) + 1
        return 0


def registrar_falha(chave: str) -> None:
    with _trava:
        _recentes(chave, time.monotonic())
        _falhas.setdefault(chave, []).append(time.monotonic())


def limpar(chave: str) -> None:
    with _trava:
        _falhas.pop(chave, None)
