"""Envio de e-mail quando um aviso ou alerta é registrado."""

import html
import logging
import re
import smtplib
import ssl
import threading
import time
from datetime import datetime, timezone
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from zoneinfo import ZoneInfo

from sqlalchemy import select

from app.core.config import get_settings
from app.database import connection
from app.models.fazenda import Fazenda
from app.models.medicao import Medicao
from app.models.usuario import Usuario
from app.models.usuario_fazenda import UsuarioFazenda

log = logging.getLogger("app.email")

ROTULOS = {"ALERTA": "Alerta", "AVISO": "Aviso"}

_CONTROLE = re.compile(r"[\x00-\x1f\x7f]+")
_ultimo_envio: dict[tuple[int, str], float] = {}
_trava = threading.Lock()


def _linha(texto: str) -> str:
    return _CONTROLE.sub(" ", str(texto)).strip()


def _fuso() -> ZoneInfo:
    try:
        return ZoneInfo(get_settings().email_fuso)
    except Exception:
        return ZoneInfo("UTC")


def _formatar_data(momento: datetime | None) -> str:
    if momento is None:
        momento = datetime.now(timezone.utc)
    if momento.tzinfo is None:
        momento = momento.replace(tzinfo=timezone.utc)
    return momento.astimezone(_fuso()).strftime("%d/%m/%Y %H:%M:%S")


def _numero(valor: float) -> str:
    return f"{valor:g}".replace(".", ",")


def montar_mensagem(
    *,
    remetente: str,
    destinatario: str,
    motivo: str,
    fazenda: str,
    sensor_id: int,
    localizacao: str,
    registrado_em: datetime | None,
    temperatura: float,
    umidade: float,
    itu: int,
) -> EmailMessage:
    rotulo = ROTULOS.get(motivo, motivo.title())
    quando = _formatar_data(registrado_em)
    fazenda = _linha(fazenda)
    localizacao = _linha(localizacao)

    campos = [
        ("Motivo", rotulo),
        ("Fazenda", fazenda),
        ("Sensor", f"{sensor_id} ({localizacao})"),
        ("Data e hora", quando),
        ("Temperatura", f"{_numero(temperatura)} °C"),
        ("Umidade", f"{_numero(umidade)} %"),
        ("ITU", str(itu)),
    ]

    texto = f"{rotulo} registrado na fazenda {fazenda}.\n\n"
    texto += "\n".join(f"{nome}: {valor}" for nome, valor in campos) + "\n"

    linhas = "".join(
        f"<tr><th align='left' style='padding:4px 12px 4px 0'>{html.escape(n)}</th>"
        f"<td style='padding:4px 0'>{html.escape(v)}</td></tr>"
        for n, v in campos
    )
    cor = "#b42318" if motivo == "ALERTA" else "#b54708"
    corpo = (
        f"<div style='font-family:Arial,sans-serif;color:#222'>"
        f"<h2 style='color:{cor};margin:0 0 8px'>{html.escape(rotulo)}: {html.escape(fazenda)}</h2>"
        f"<table cellspacing='0'>{linhas}</table></div>"
    )

    msg = EmailMessage()
    msg["Subject"] = f"[{rotulo}] {fazenda} - ITU {itu} - {quando}"
    msg["From"] = remetente
    msg["To"] = destinatario
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid()
    msg.set_content(texto)
    msg.add_alternative(corpo, subtype="html")
    return msg


def _destinatarios(db, fazenda_id: int) -> list[str]:
    emails = db.scalars(
        select(Usuario.email)
        .join(UsuarioFazenda, UsuarioFazenda.usuario_id == Usuario.id)
        .where(UsuarioFazenda.fazenda_id == fazenda_id, Usuario.ativo.is_(True))
        .order_by(Usuario.id)
    )
    vistos: dict[str, None] = {}
    for e in emails:
        e = _linha(e).lower()
        if e and "@" in e:
            vistos.setdefault(e, None)
    return list(vistos)


def _reservar_envio(sensor_id: int, motivo: str) -> bool:
    intervalo = get_settings().email_intervalo_minutos * 60
    chave = (sensor_id, motivo)
    agora = time.monotonic()
    with _trava:
        anterior = _ultimo_envio.get(chave)
        if intervalo and anterior is not None and agora - anterior < intervalo:
            return False
        _ultimo_envio[chave] = agora
        return True


def _liberar_envio(sensor_id: int, motivo: str) -> None:
    with _trava:
        _ultimo_envio.pop((sensor_id, motivo), None)


def _enviar(mensagens: list[EmailMessage]) -> int:
    cfg = get_settings()
    contexto = ssl.create_default_context()
    if cfg.smtp_ssl:
        servidor = smtplib.SMTP_SSL(cfg.smtp_host, cfg.smtp_port, timeout=cfg.smtp_timeout, context=contexto)
    else:
        servidor = smtplib.SMTP(cfg.smtp_host, cfg.smtp_port, timeout=cfg.smtp_timeout)
    enviados = 0
    with servidor:
        if not cfg.smtp_ssl and cfg.smtp_starttls:
            servidor.starttls(context=contexto)
        if cfg.smtp_user and cfg.smtp_password:
            servidor.login(cfg.smtp_user, cfg.smtp_password.get_secret_value())
        for msg in mensagens:
            try:
                servidor.send_message(msg)
                enviados += 1
            except smtplib.SMTPException as erro:
                log.warning("Falha ao enviar e-mail a um destinatário: %s", type(erro).__name__)
    return enviados


class EmailService:

    @staticmethod
    def notificar_evento(motivo: str, medicao_id: int) -> None:
        """Roda depois da resposta; nunca levanta exceção."""
        try:
            EmailService._notificar(motivo, medicao_id)
        except Exception as erro:
            log.error("Falha ao notificar %s (medição %s): %s", motivo, medicao_id, type(erro).__name__)

    @staticmethod
    def _notificar(motivo: str, medicao_id: int) -> None:
        cfg = get_settings()
        
        if not cfg.smtp_host or not cfg.smtp_from:
            log.info("SMTP não configurado; e-mail não enviado.")
            return

        db = connection.SessionLocal()
        try:
            medicao = db.get(Medicao, medicao_id)
            if medicao is None:
                return
            sensor = medicao.sensor
            fazenda = db.get(Fazenda, sensor.fazenda_id)
            if fazenda is None or not fazenda.ativo:
                return
            evento = medicao.alerta if motivo == "ALERTA" else medicao.aviso
            registrado_em = evento.registrado_em if evento else None
            destinatarios = _destinatarios(db, fazenda.id)
            dados = dict(
                remetente=cfg.smtp_from,
                motivo=motivo,
                fazenda=fazenda.nome,
                sensor_id=sensor.id,
                localizacao=sensor.localizacao,
                registrado_em=registrado_em,
                temperatura=medicao.temperatura,
                umidade=medicao.umidade,
                itu=medicao.indice_temperatura_umidade,
            )
            sensor_id = sensor.id
        finally:
            db.close()

        if not destinatarios:
            print("sem destinatarios")
            return
        if not _reservar_envio(sensor_id, motivo):
            log.info("E-mail de %s do sensor %s suprimido (intervalo mínimo).", motivo, sensor_id)
            return

        mensagens = [montar_mensagem(destinatario=d, **dados) for d in destinatarios]
        try:
            enviados = _enviar(mensagens)
        except Exception:
            _liberar_envio(sensor_id, motivo)
            raise
        if enviados == 0:
            _liberar_envio(sensor_id, motivo)
        log.info("%s do sensor %s: %d de %d e-mails enviados.", motivo, sensor_id, enviados, len(mensagens))
