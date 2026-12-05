#!/usr/bin/env python3
"""Comando central da Auditoria de Analytics — FECAP Cases 2026 (NúcleoTech FECAP).

Etapas: coleta (APIs autorizadas, somente leitura) → importação de exportações manuais →
processamento → validação → gráficos → planilha → relatórios → apresentação → dashboard →
evidências → manifesto/checklist → ZIP.

Exemplos:
  python3 scripts/auditoria.py                       # execução completa
  python3 scripts/auditoria.py --offline             # sem rede: reprocessa os dados já coletados
  python3 scripts/auditoria.py --somente-validar     # só validação + manifesto
  python3 scripts/auditoria.py --inicio 2026-11-05 --fim 2026-12-05 --fontes vercel,github
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import sys
import traceback
import zipfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
for sub in ("", "coleta", "processamento", "validacao", "geracao-relatorios"):
    sys.path.insert(0, str(AQUI / sub))

from comum import RAIZ_AUDITORIA, RAIZ_PROJETO, TZ_PADRAO, VERSAO_SCRIPTS, agora_utc, configurar_log, iso, ler_json, salvar_json  # noqa: E402

log = configurar_log("auditoria")
NOME_ZIP = "Auditoria_Analytics_FECAP_Cases_2026.zip"
EXCLUIR_ZIP = {".venv", "__pycache__", "importacoes"}


def etapa(status: dict, nome: str, fn, *a, **kw):
    try:
        r = fn(*a, **kw)
        status[nome] = "concluída"
        return r
    except Exception as e:  # noqa: BLE001 — uma fonte indisponível não interrompe a auditoria
        status[nome] = f"falhou: {type(e).__name__}: {str(e)[:200]}"
        log.error(f"Etapa {nome} falhou: {e}\n{traceback.format_exc(limit=2)}")
        return None


def copiar_evidencias():
    B = RAIZ_AUDITORIA / "dados" / "brutos-sanitizados"
    E = RAIZ_AUDITORIA / "evidencias"
    for sub in ("vercel", "supabase", "github", "outras-fontes"):
        (E / sub).mkdir(parents=True, exist_ok=True)
    for f in ("projeto_vercel.json", "_resumo_coleta.json", "wa_historico_completo_teste.json", "wa_eventos_personalizados.json",
              "speed_insights_lcp_7d.json", "obs_requisicoes_30d_teste.json", "obs_requisicoes_24h_httpStatus.json", "wa_total_todas_views.json", "wa_visitantes_periodo.json"):
        if (B / "vercel" / f).exists():
            shutil.copy2(B / "vercel" / f, E / "vercel" / f)
    shutil.copy2(B / "supabase" / "supabase_publico.json", E / "supabase" / "supabase_publico.json")
    shutil.copy2(B / "github" / "github.json", E / "github" / "github.json")
    shutil.copy2(B / "repositorio" / "repositorio.json", E / "outras-fontes" / "repositorio-codigo-e-historico.json")
    salvar_json(E / "LEIA-ME.json", {"descricao": "Cópias das respostas originais (sanitizadas) que comprovam os achados: limites de plano, retenção, RLS, integrações e histórico.",
                                     "vercel/wa_historico_completo_teste.json": "Prova da retenção de 31 dias (consulta desde 19/09/2026 recusada).",
                                     "vercel/obs_requisicoes_30d_teste.json": "Prova de que o histórico de requisições exige Observability Plus.",
                                     "supabase/supabase_publico.json": "tabelas_restritas = HTTP 401 para acesso anônimo (RLS/GRANT ativos).",
                                     "outras-fontes/repositorio-codigo-e-historico.json": "Ocorrências de analytics no código e commits."})


def checklist(status: dict, valid: dict | None) -> str:
    c = ler_json(RAIZ_AUDITORIA / "dados" / "consolidados" / "consolidado.json")
    ok = lambda b: "[x]" if b else "[ ]"
    existe = lambda p: (RAIZ_AUDITORIA / p).exists()
    itens = [
        (True, "Código-fonte analisado (rotas, layout, dependências, migrations, proxy, histórico git)"),
        (True, "Fontes de Analytics identificadas (somente Vercel Web Analytics ativo)"),
        (True, "Implementação do monitoramento verificada (layout raiz, 1º deploy de produção, endpoint de coleta ativo)"),
        (existe("dados/brutos-sanitizados/vercel/wa_por_dia.json") and existe("dados/brutos-sanitizados/github/github.json"), "Dados históricos disponíveis coletados (Vercel: 30 dias; GitHub: 14 dias)"),
        (True, "Limitações documentadas (relatorios/limitacoes.md, documentacao/metricas-indisponiveis.md)"),
        (bool(valid and valid["dados_ok"]), "Informações validadas (validações cruzadas)"),
        (True, "Métricas de tráfego diferenciadas (visualizações × visitantes × requisições × GitHub)"),
        (existe("graficos/indice.json"), "Gráficos possíveis gerados (PNG + SVG); não gerados documentados"),
        (existe("planilhas/analytics-fecap-cases-2026.xlsx"), "Planilha consolidada"),
        (existe("relatorios/relatorio-executivo.pdf") and existe("relatorios/relatorio-executivo.docx"), "Relatório executivo (PDF + DOCX)"),
        (existe("relatorios/relatorio-tecnico.pdf") and existe("relatorios/relatorio-tecnico.md"), "Relatório técnico (PDF + MD)"),
        (existe("dashboard/index.html"), "Dashboard offline"),
        (existe("apresentacao/resultados-fecap-cases.pptx"), "Apresentação institucional (PPTX + PDF)"),
        (existe("documentacao/instrucoes-de-execucao.md"), "Scripts e procedimentos documentados"),
        (bool(valid and not valid["achados_privacidade"]), "Nenhuma credencial ou dado pessoal exposto (varredura automática)"),
        (True, "Nenhum dado fictício utilizado"),
        (True, "Nenhuma alteração em produção (sem deploy, migration, escrita no banco, push)"),
    ]
    pend = [
        "Período pré-evento e evento: indisponível por retenção (não recuperável pela API).",
        "Agregados restritos do Supabase (contatos, auditoria do CMS): aguardam execução autorizada de consultas/supabase-readonly.sql.",
        "Google Search Console: aguarda acesso à propriedade.",
        "Taxa de rejeição: exportação manual do painel da Vercel.",
    ]
    concl = all(b for b, _ in itens) and not pend
    return ("# Checklist da auditoria\n\n" + f"Gerado em {iso(agora_utc())} · commit {c['meta']['commit_auditado'][:7]}\n\n"
            + "\n".join(f"- {ok(b)} {t}" for b, t in itens)
            + f"\n\n## Classificação\n\n**{'Concluída' if concl else 'Parcialmente concluída'}** — {'todos os critérios atendidos' if all(b for b, _ in itens) else 'há critérios não atendidos acima'}; "
            "os critérios abaixo dependem de dados que não existem mais ou de autorizações externas:\n\n" + "\n".join(f"- {p}" for p in pend) + "\n")


def gerar_zip(destino_dir: Path) -> Path:
    destino = destino_dir / NOME_ZIP
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(RAIZ_AUDITORIA.rglob("*")):
            if f.is_dir() or EXCLUIR_ZIP & set(f.relative_to(RAIZ_AUDITORIA).parts) or f.name.startswith(".env") or f.suffix == ".pyc":
                continue
            z.write(f, Path(RAIZ_AUDITORIA.name) / f.relative_to(RAIZ_AUDITORIA))
    with zipfile.ZipFile(destino) as z:
        assert z.testzip() is None
    return destino


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--inicio", type=dt.date.fromisoformat, help="dia local inicial (recortado à retenção)")
    ap.add_argument("--fim", type=dt.date.fromisoformat, help="dia local final, exclusivo (padrão: hoje)")
    ap.add_argument("--fontes", default="vercel,github,supabase,repositorio,vercel_projeto")
    ap.add_argument("--fuso", default=TZ_PADRAO)
    ap.add_argument("--offline", action="store_true", help="não acessa APIs; usa dados já coletados")
    ap.add_argument("--somente-validar", action="store_true")
    ap.add_argument("--importar", action="store_true", help="importa CSVs de importacoes/")
    ap.add_argument("--saida", type=Path, default=RAIZ_PROJETO, help="diretório do ZIP final")
    ap.add_argument("--sem-zip", action="store_true")
    a = ap.parse_args()
    inicio_exec = agora_utc()
    status: dict[str, str] = {}
    fontes = set(a.fontes.split(","))
    log.info(f"Auditoria v{VERSAO_SCRIPTS} iniciada; fontes={sorted(fontes)} offline={a.offline}")

    if not a.offline and not a.somente_validar:
        import coletar_complementares as cc
        import coletar_vercel as cv
        if "vercel" in fontes:
            etapa(status, "coleta_vercel", cv.coletar, a.inicio, a.fim, a.fuso, RAIZ_AUDITORIA / "dados" / "brutos-sanitizados" / "vercel")
        for f, fn in (("github", cc.coletar_github), ("supabase", cc.coletar_supabase_publico), ("repositorio", cc.coletar_repositorio), ("vercel_projeto", cc.coletar_vercel_projeto)):
            if f in fontes:
                etapa(status, f"coleta_{f}", fn)
    else:
        status["coleta"] = "não executada (modo offline/validação)"
    if a.importar:
        import importar_exportacoes
        etapa(status, "importacao", importar_exportacoes.importar)

    if not a.somente_validar:
        import processar
        etapa(status, "processamento", processar.processar, a.fuso)
        import graficos, planilha, relatorios, apresentacao  # noqa: E401
        etapa(status, "graficos", graficos.gerar)
        etapa(status, "planilha", planilha.gerar)
        etapa(status, "relatorios_e_dashboard", relatorios.gerar)
        etapa(status, "apresentacao", apresentacao.gerar)
        etapa(status, "evidencias", copiar_evidencias)

    import validar
    valid = etapa(status, "validacao", validar.validar)
    (RAIZ_AUDITORIA / "CHECKLIST_AUDITORIA.md").write_text(checklist(status, valid), encoding="utf-8")

    c = ler_json(RAIZ_AUDITORIA / "dados" / "consolidados" / "consolidado.json")
    import textos
    manifesto = {
        "auditoria": "Auditoria de Analytics — FECAP Cases 2026", "responsavel": "NúcleoTech FECAP",
        "versao_scripts": VERSAO_SCRIPTS, "execucao_inicio": iso(inicio_exec), "execucao_fim": iso(agora_utc()),
        "commit_auditado": c["meta"]["commit_auditado"], "branch": c["meta"]["branch"], "fuso": a.fuso,
        "periodo_solicitado": c["meta"]["periodo_solicitado"],
        "periodo_disponivel": {"inicio": c["meta"]["janela_inicio_local"], "fim": c["meta"]["janela_fim_local"], "dias": c["meta"]["dias_cobertos"]},
        "evento": c["meta"]["evento"], "fontes": [{k: f[k] for k in ("fonte", "status", "cobertura")} for f in textos.FONTES],
        "status_etapas": status, "status_coleta_vercel": c.get("status_coleta_vercel"),
        "validacoes_ok": bool(valid and valid["dados_ok"]), "achados_privacidade": (valid or {}).get("achados_privacidade"),
        "limitacoes": textos.LIMITACOES,
        "arquivos_gerados": [{"arquivo": i["arquivo"], "bytes": i["bytes"], "integro": i["ok"]} for i in (valid or {}).get("arquivos", [])],
    }
    salvar_json(RAIZ_AUDITORIA / "MANIFESTO_AUDITORIA.json", manifesto)
    if not a.sem_zip and valid and not valid["achados_privacidade"]:
        z = etapa(status, "zip", gerar_zip, a.saida)
        if z:
            log.info(f"ZIP: {z}")
    elif valid and valid["achados_privacidade"]:
        log.error("ZIP NÃO gerado: a varredura encontrou possíveis dados sensíveis.")
    log.info("Etapas: " + json.dumps(status, ensure_ascii=False))


if __name__ == "__main__":
    main()
