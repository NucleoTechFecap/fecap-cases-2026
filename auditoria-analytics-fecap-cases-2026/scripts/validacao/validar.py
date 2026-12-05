"""Validação final: consistência dos dados, integridade dos arquivos e varredura de segredos/dados pessoais."""
from __future__ import annotations

import json
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comum import RAIZ_AUDITORIA, _RE_SEGREDO, configurar_log, ler_json  # noqa: E402

log = configurar_log("validacao")
RE_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}")
RE_IPV4 = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
EMAILS_PERMITIDOS = {"pessoa@fecap.br"}  # exemplo fictício do README do projeto
TEXTO = {".md", ".json", ".csv", ".html", ".js", ".css", ".sql", ".log", ".txt", ".py"}


def varrer(pastas: list[Path]) -> list[str]:
    achados = []
    for pasta in pastas:
        for f in pasta.rglob("*"):
            if f.is_dir() or ".venv" in f.parts or "__pycache__" in f.parts:
                continue
            if f.suffix in TEXTO:
                t = f.read_text(encoding="utf-8", errors="ignore")
                if _RE_SEGREDO.search(t):
                    achados.append(f"possível segredo: {f.relative_to(RAIZ_AUDITORIA)}")
                for e in set(RE_EMAIL.findall(t)) - EMAILS_PERMITIDOS:
                    if not e.endswith((".png", ".svg", ".js")):
                        achados.append(f"e-mail: {f.relative_to(RAIZ_AUDITORIA)} -> {e[:3]}***")
                for ip in set(RE_IPV4.findall(t)):
                    if not ip.startswith(("127.", "0.", "10.", "1.", "2.", "3.", "4.", "5.", "6.", "7.", "8.", "9.")) and all(int(p) < 256 for p in ip.split(".")):
                        achados.append(f"possível IP: {f.relative_to(RAIZ_AUDITORIA)} -> {ip}")
            elif f.suffix in {".docx", ".xlsx", ".pptx"}:
                with zipfile.ZipFile(f) as z:
                    t = " ".join(z.read(n).decode("utf-8", "ignore") for n in z.namelist() if n.endswith(".xml"))
                if _RE_SEGREDO.search(t):
                    achados.append(f"possível segredo em {f.name}")
    return achados


def integridade() -> list[dict]:
    res = []
    for f in sorted(RAIZ_AUDITORIA.rglob("*")):
        if f.is_dir() or ".venv" in f.parts or "__pycache__" in f.parts:
            continue
        ok, nota = f.stat().st_size > 0, ""
        try:
            if f.suffix == ".json":
                json.loads(f.read_text(encoding="utf-8"))
            elif f.suffix in {".docx", ".xlsx", ".pptx"}:
                with zipfile.ZipFile(f) as z:
                    ok = z.testzip() is None
            elif f.suffix == ".pdf":
                ok = f.read_bytes()[:5] == b"%PDF-"
            elif f.suffix == ".png":
                ok = f.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
        except Exception as e:  # noqa: BLE001
            ok, nota = False, str(e)[:120]
        res.append({"arquivo": str(f.relative_to(RAIZ_AUDITORIA)), "bytes": f.stat().st_size, "ok": ok, "nota": nota})
    return res


def validar() -> dict:
    c = ler_json(RAIZ_AUDITORIA / "dados" / "consolidados" / "consolidado.json")
    dados_ok = all(v["ok"] for v in c["validacoes"])
    # Nenhuma métrica indisponível substituída por zero: KPIs indisponíveis devem ser None.
    for kk in ("sessoes", "taxa_rejeicao", "tempo_medio_permanencia", "eventos_personalizados", "conversoes"):
        if c["kpis"].get(kk) is not None:
            dados_ok = False
            log.error(f"KPI indisponível com valor: {kk}")
    achados = varrer([RAIZ_AUDITORIA / p for p in ("dados", "relatorios", "dashboard", "planilhas", "apresentacao", "documentacao", "logs", "evidencias", "consultas", "graficos")] +
                     [RAIZ_AUDITORIA])
    integ = integridade()
    ruins = [i for i in integ if not i["ok"]]
    log.info(f"Validação: dados={'ok' if dados_ok else 'falha'}; achados de privacidade={len(achados)}; arquivos com problema={len(ruins)}")
    for a in achados:
        log.warning(a)
    return {"dados_ok": dados_ok, "achados_privacidade": achados, "arquivos_com_problema": ruins, "arquivos": integ}


if __name__ == "__main__":
    r = validar()
    sys.exit(0 if r["dados_ok"] and not r["achados_privacidade"] and not r["arquivos_com_problema"] else 1)
