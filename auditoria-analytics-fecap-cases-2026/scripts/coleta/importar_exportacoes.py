"""Importação de exportações manuais (CSV) para complementar a auditoria.

Estrutura esperada (crie as pastas conforme a fonte):
  importacoes/vercel/*.csv          exportações do painel Vercel Analytics (Pages, Referrers, Countries…)
  importacoes/supabase/*.csv        resultados de consultas/supabase-readonly.sql (Q1…Q10)
  importacoes/search-console/*.csv  Desempenho › Resultados da pesquisa (Consultas, Páginas, Países, Datas)

Cada CSV é lido, verificado contra colunas identificadoras (e-mail, IP, nome) e copiado para
dados/brutos-sanitizados/importacoes/ junto com um registro de procedência. Arquivos com
colunas pessoais são rejeitados. Os dados importados ficam listados no manifesto e devem ser
incorporados aos relatórios após revisão humana (o período e a definição de cada métrica variam
conforme a exportação).
"""
from __future__ import annotations

import csv
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comum import RAIZ_AUDITORIA, agora_utc, configurar_log, iso, salvar_json  # noqa: E402

COLUNAS_PROIBIDAS = {"email", "e-mail", "ip", "ip_address", "client_ip", "name", "nome", "full_name", "telefone", "phone", "message", "mensagem", "user_id", "visitor_id"}
log = configurar_log("importacao")


def importar() -> list[dict]:
    origem = RAIZ_AUDITORIA / "importacoes"
    destino = RAIZ_AUDITORIA / "dados" / "brutos-sanitizados" / "importacoes"
    registros = []
    for f in sorted(origem.rglob("*.csv")):
        with open(f, newline="", encoding="utf-8-sig") as fh:
            leitor = csv.reader(fh)
            cab = next(leitor, [])
            linhas = list(leitor)
        proibidas = {c.strip().lower() for c in cab} & COLUNAS_PROIBIDAS
        reg = {"arquivo": str(f.relative_to(origem)), "fonte": f.parent.name, "colunas": cab, "linhas": len(linhas),
               "sha256": hashlib.sha256(f.read_bytes()).hexdigest(), "importado_em": iso(agora_utc())}
        if proibidas:
            reg["status"] = f"REJEITADO: colunas pessoais {sorted(proibidas)}"
        else:
            (destino / f.parent.name).mkdir(parents=True, exist_ok=True)
            (destino / f.parent.name / f.name).write_bytes(f.read_bytes())
            reg["status"] = "importado (pendente de revisão para entrar nos relatórios)"
        registros.append(reg)
        log.info(f"Importação {reg['arquivo']}: {reg['status']}")
    if not registros:
        log.info("Importação: nenhuma exportação manual encontrada em importacoes/")
    salvar_json(destino / "_registro_importacoes.json", registros)
    return registros


if __name__ == "__main__":
    importar()
