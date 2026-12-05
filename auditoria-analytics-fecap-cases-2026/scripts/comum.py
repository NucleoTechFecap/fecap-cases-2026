"""Utilidades compartilhadas da auditoria de analytics FECAP Cases 2026.

Nenhuma credencial é lida, impressa ou gravada por este módulo. As chamadas à Vercel
usam a sessão já autenticada da Vercel CLI (`vercel login`) e as do GitHub a sessão do
`gh` CLI. Nada aqui escreve em produção: todas as operações são de leitura.
"""
from __future__ import annotations

import datetime as dt
import json
import logging
import os
import re
import subprocess
import time
from pathlib import Path
from zoneinfo import ZoneInfo

VERSAO_SCRIPTS = "1.0.0"
RAIZ_AUDITORIA = Path(__file__).resolve().parent.parent
RAIZ_PROJETO = RAIZ_AUDITORIA.parent
TZ_PADRAO = "America/Sao_Paulo"

# Dimensões que identificam indivíduos: NUNCA são usadas em group-by nem exportadas.
DIMENSOES_PROIBIDAS = {"visitorId", "clientIp", "clientUserAgent", "requestId", "clientJa4Digest", "asnId"}

_RE_SEGREDO = re.compile(
    r"(eyJ[a-zA-Z0-9_\-]{10,}\.[a-zA-Z0-9_\-]{10,}\.[a-zA-Z0-9_\-]{10,}"  # JWT
    r"|sb_(publishable|secret)_[A-Za-z0-9_\-]+"
    r"|gh[pousr]_[A-Za-z0-9]{20,}"
    r"|vercel_[A-Za-z0-9]{20,}"
    r"|Bearer\s+[A-Za-z0-9._\-]+)"
)


def sanitizar_texto(texto: str) -> str:
    """Remove qualquer coisa com cara de token/chave antes de gravar logs ou evidências."""
    return _RE_SEGREDO.sub("[REMOVIDO]", texto)


def agora_utc() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def iso(d: dt.datetime) -> str:
    return d.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def configurar_log(nome: str = "auditoria") -> logging.Logger:
    caminho = RAIZ_AUDITORIA / "logs" / "auditoria-sanitizada.log"
    caminho.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger(nome)
    if not logger.handlers:
        logger.setLevel(logging.INFO)

        class _Sanitiza(logging.Filter):
            def filter(self, record: logging.LogRecord) -> bool:
                record.msg = sanitizar_texto(str(record.msg))
                return True

        fh = logging.FileHandler(caminho, encoding="utf-8")
        fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s [%(name)s] %(message)s"))
        sh = logging.StreamHandler()
        sh.setFormatter(logging.Formatter("%(levelname)s %(message)s"))
        for h in (fh, sh):
            h.addFilter(_Sanitiza())
            logger.addHandler(h)
    return logger


def salvar_json(caminho: Path, dados) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    texto = json.dumps(dados, ensure_ascii=False, indent=2)
    caminho.write_text(sanitizar_texto(texto), encoding="utf-8")


def ler_json(caminho: Path):
    return json.loads(caminho.read_text(encoding="utf-8"))


def executar(cmd: list[str], cwd: Path | None = None, timeout: int = 180) -> tuple[int, str, str]:
    proc = subprocess.run(cmd, cwd=cwd or RAIZ_PROJETO, capture_output=True, text=True, timeout=timeout)
    return proc.returncode, proc.stdout, proc.stderr


def _extrair_json(texto: str):
    inicio = texto.find("{")
    if inicio < 0:
        raise ValueError("saída sem JSON")
    return json.loads(texto[inicio:])


def vercel_metrics(metrica: str, inicio: dt.datetime, fim: dt.datetime, *, agregacao: str | None = None,
                   group_by: list[str] | None = None, granularidade: str = "1h", limite: int = 200,
                   filtro: str | None = None, tentativas: int = 3) -> dict:
    """Consulta a API oficial de Observability da Vercel através do comando `vercel metrics`."""
    for d in group_by or []:
        if d in DIMENSOES_PROIBIDAS:
            raise ValueError(f"Dimensão identificadora proibida pela política de privacidade: {d}")
    cmd = ["vercel", "metrics", metrica, "--since", iso(inicio), "--until", iso(fim),
           "--granularity", granularidade, "--json", "--non-interactive"]
    if agregacao:
        cmd += ["--aggregation", agregacao]
    for d in group_by or []:
        cmd += ["--group-by", d]
    if group_by:
        cmd += ["--limit", str(limite)]
    if filtro:
        cmd += ["--query", filtro]
    ultimo_erro = None
    for n in range(tentativas):
        _, out, err = executar(cmd)
        try:
            dados = _extrair_json(out)
        except ValueError:
            ultimo_erro = {"code": "sem_json", "message": sanitizar_texto((err or out)[-400:])}
            time.sleep(2 * (n + 1))
            continue
        if "error" in dados and dados["error"].get("code") in {"rate_limited", "too_many_requests"}:
            ultimo_erro = dados["error"]
            time.sleep(5 * (n + 1))
            continue
        dados.setdefault("_coleta", {})
        efetiva = (dados.get("query") or {}).get("granularity") or {}
        pedida = {"1m": {"minutes": 1}, "5m": {"minutes": 5}, "15m": {"minutes": 15}, "1h": {"hours": 1}, "4h": {"hours": 4}, "1d": {"days": 1}}.get(granularidade)
        dados["_coleta"].update({"comando": " ".join(cmd), "coletado_em": iso(agora_utc()),
                                 "granularidade_pedida": pedida, "granularidade_efetiva": efetiva,
                                 "granularidade_respeitada": (efetiva == pedida) if efetiva else None})
        return dados
    return {"error": ultimo_erro or {"code": "desconhecido"}, "_coleta": {"comando": " ".join(cmd), "coletado_em": iso(agora_utc())}}


def coluna_valor(registro: dict) -> str:
    """Nome da coluna numérica de um registro retornado por `vercel metrics`."""
    for k in registro:
        if k.startswith("vercel_"):
            return k
    raise KeyError("coluna de valor não encontrada")
