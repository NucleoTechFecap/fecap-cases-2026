"""Coleta de Vercel Web Analytics e Observability (somente leitura, dados agregados).

Fonte: API oficial de Observability da Vercel, acessada pelo comando `vercel metrics`
(Vercel CLI autenticada). Não usa endpoints internos e não agrupa por dimensões
identificadoras (visitorId, IP, user-agent).

Restrições do plano Hobby verificadas em 2026-12-05:
  * Web Analytics: somente os últimos 31 dias ("The hobby plan grants access to the latest 31 days").
  * Observability (requisições): consultas acima de ~1 dia exigem Observability Plus.
  * Eventos personalizados: exigem plano Pro/Enterprise.
  * Speed Insights: exige assinatura Speed Insights Plus.
"""
from __future__ import annotations

import argparse
import datetime as dt
import sys
import time
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comum import RAIZ_AUDITORIA, TZ_PADRAO, agora_utc, configurar_log, iso, salvar_json, vercel_metrics  # noqa: E402

PV = "vercel.analytics.page_view.count"
UNICO = "unique/visitorId"
FILTRO_PUBLICO = "NOT requestPath:/admin*"  # sintaxe KQL aceita pela API (validada em 2026-12-05)
FILTRO_ADMIN = "requestPath:/admin*"
RETENCAO_DIAS_HOBBY = 31
DIMENSOES_WA = ["route", "requestPath", "requestHostname", "referrerHostname", "country", "deviceType",
                "osName", "browserName", "utmSource", "utmMedium", "utmCampaign", "utmContent", "utmTerm",
                "environment", "botStatus"]
DIMENSOES_REQ = ["httpStatus", "pathType", "cacheResult", "botCategory", "requestHostname", "environment",
                 "route", "requestMethod"]


def janela_disponivel(inicio_local: dt.date | None, fim_local: dt.date | None, tz: ZoneInfo) -> tuple[dt.datetime, dt.datetime, str]:
    """Calcula a janela [início, fim) em dias locais completos, respeitando a retenção do plano."""
    agora = agora_utc()
    piso = agora - dt.timedelta(days=RETENCAO_DIAS_HOBBY) + dt.timedelta(hours=1)
    primeiro_dia_completo = (piso.astimezone(tz) + dt.timedelta(days=1)).date()
    hoje_local = agora.astimezone(tz).date()
    ini = max(inicio_local or primeiro_dia_completo, primeiro_dia_completo)
    fim = min(fim_local or hoje_local, hoje_local)  # exclusivo: o dia de hoje (parcial) fica de fora
    nota = "janela recortada pela retenção do plano Hobby" if (inicio_local and inicio_local < primeiro_dia_completo) else ""
    para_utc = lambda d: dt.datetime.combine(d, dt.time(0), tz).astimezone(dt.timezone.utc)
    return para_utc(ini), para_utc(fim), nota


def coletar(inicio_local: dt.date | None, fim_local: dt.date | None, tz_nome: str, saida: Path) -> dict:
    log = configurar_log("coleta.vercel")
    tz = ZoneInfo(tz_nome)
    ini, fim, nota = janela_disponivel(inicio_local, fim_local, tz)
    log.info(f"Vercel Web Analytics: janela {iso(ini)} -> {iso(fim)} {nota}")
    resultado = {"janela": {"inicio_utc": iso(ini), "fim_utc": iso(fim), "fuso": tz_nome, "nota": nota}, "status": {}}

    def guardar(nome: str, dados: dict) -> None:
        salvar_json(saida / f"{nome}.json", dados)
        ok = "error" not in dados
        resultado["status"][nome] = "ok" if ok else f"erro: {dados['error'].get('message')}"
        log.info(f"  {nome}: {'ok' if ok else dados['error'].get('message')}")
        time.sleep(0.4)

    # 0) Totais do período: todas as rotas, só públicas e só administrativas (uso interno da equipe).
    guardar("wa_total_todas_views", vercel_metrics(PV, ini, fim))
    guardar("wa_total_todas_visitantes", vercel_metrics(PV, ini, fim, agregacao=UNICO))
    guardar("wa_total_admin_views", vercel_metrics(PV, ini, fim, filtro=FILTRO_ADMIN))
    guardar("wa_total_admin_visitantes", vercel_metrics(PV, ini, fim, agregacao=UNICO, filtro=FILTRO_ADMIN))

    # 1) Totais do período (consultas próprias; o resumo independe da granularidade).
    guardar("wa_pageviews_periodo", vercel_metrics(PV, ini, fim, filtro=FILTRO_PUBLICO))
    guardar("wa_visitantes_periodo", vercel_metrics(PV, ini, fim, agregacao=UNICO, filtro=FILTRO_PUBLICO))

    # 2) Consultas POR DIA LOCAL. Em janelas de 30 dias a API eleva a granularidade para 4 h
    #    (verificado: query.granularity = {"hours": 4}), e blocos de 4 h em UTC cruzam a meia-noite
    #    de Brasília. Consultando dia a dia, a granularidade de 1 h é respeitada e os dias são exatos.
    dias, semanas, meses = [], {}, {}
    d = ini
    while d < fim:
        prox = (d.astimezone(tz) + dt.timedelta(days=1)).replace(hour=0).astimezone(dt.timezone.utc)
        dias.append({
            "dia_local": d.astimezone(tz).date().isoformat(), "inicio_utc": iso(d), "fim_utc": iso(prox),
            "views_horario": vercel_metrics(PV, d, prox, filtro=FILTRO_PUBLICO),
            "resposta": vercel_metrics(PV, d, prox, agregacao=UNICO, filtro=FILTRO_PUBLICO),
            "admin_views": vercel_metrics(PV, d, prox, filtro=FILTRO_ADMIN),
            "por_rota": vercel_metrics(PV, d, prox, group_by=["route"], filtro=FILTRO_PUBLICO),
            "por_referencia": vercel_metrics(PV, d, prox, group_by=["referrerHostname"], filtro=FILTRO_PUBLICO),
            "por_dispositivo": vercel_metrics(PV, d, prox, group_by=["deviceType"], filtro=FILTRO_PUBLICO),
        })
        local = d.astimezone(tz).date()
        semana = local - dt.timedelta(days=local.weekday())
        semanas.setdefault(semana, [d, prox])[1] = prox
        meses.setdefault(local.replace(day=1), [d, prox])[1] = prox
        log.info(f"  dia {local}: ok")
        d = prox
    salvar_json(saida / "wa_por_dia.json", dias)
    respeitada = all(x["views_horario"].get("_coleta", {}).get("granularidade_respeitada") for x in dias)
    resultado["status"]["wa_por_dia"] = ("ok" if all("error" not in x["resposta"] for x in dias) else "parcial") + ("" if respeitada else " (granularidade não respeitada)")
    for nome, grupos in (("semana", semanas), ("mes", meses)):
        lista = []
        for chave, (a, b) in sorted(grupos.items()):
            lista.append({"inicio_local": a.astimezone(tz).isoformat(), "fim_local": b.astimezone(tz).isoformat(),
                          "rotulo": chave.isoformat(),
                          "visitantes": vercel_metrics(PV, a, b, agregacao=UNICO, filtro=FILTRO_PUBLICO),
                          "visualizacoes": vercel_metrics(PV, a, b, filtro=FILTRO_PUBLICO)})
        salvar_json(saida / f"wa_por_{nome}.json", lista)
        resultado["status"][f"wa_por_{nome}"] = "ok"

    # 4) Dimensões. "route" é coletada sem filtro (para mostrar as rotas administrativas à parte);
    #    as demais dimensões consideram apenas páginas públicas.
    for dim in DIMENSOES_WA:
        filtro = None if dim == "route" else FILTRO_PUBLICO
        guardar(f"wa_dim_{dim}_views", vercel_metrics(PV, ini, fim, group_by=[dim], filtro=filtro))
        guardar(f"wa_dim_{dim}_visitantes", vercel_metrics(PV, ini, fim, agregacao=UNICO, group_by=[dim], filtro=filtro))
    guardar("wa_dim_route_x_referrer_views", vercel_metrics(PV, ini, fim, group_by=["route", "referrerHostname"], filtro=FILTRO_PUBLICO))
    guardar("wa_dim_route_x_device_views", vercel_metrics(PV, ini, fim, group_by=["route", "deviceType"], filtro=FILTRO_PUBLICO))

    # 5) Tentativas que documentam limitações do plano (resultado esperado: erro de permissão).
    guardar("wa_eventos_personalizados", vercel_metrics("vercel.analytics.event.count", ini, fim))
    guardar("speed_insights_lcp_7d", vercel_metrics("vercel.speed_insights.lcp_ms", fim - dt.timedelta(days=6), fim, agregacao="p75"))
    guardar("wa_historico_completo_teste", vercel_metrics(PV, dt.datetime(2026, 9, 19, 23, tzinfo=dt.timezone.utc), fim, granularidade="1d"))
    guardar("obs_requisicoes_30d_teste", vercel_metrics("vercel.request.count", ini, fim, granularidade="1d"))

    # 6) Observability gratuita: somente as últimas 24 horas. Requisições HTTP NÃO são visitas.
    fim_req = agora_utc().replace(minute=0, second=0)
    ini_req = fim_req - dt.timedelta(hours=24)
    resultado["janela_requisicoes"] = {"inicio_utc": iso(ini_req), "fim_utc": iso(fim_req)}
    guardar("obs_requisicoes_24h_total", vercel_metrics("vercel.request.count", ini_req, fim_req, granularidade="1h"))
    for dim in DIMENSOES_REQ:
        guardar(f"obs_requisicoes_24h_{dim}", vercel_metrics("vercel.request.count", ini_req, fim_req, group_by=[dim]))
    guardar("obs_funcoes_24h_status", vercel_metrics("vercel.function_invocation.count", ini_req, fim_req, group_by=["httpStatus"]))
    guardar("obs_funcoes_24h_duracao", vercel_metrics("vercel.function_invocation.function_duration_ms", ini_req, fim_req, agregacao="avg"))
    guardar("obs_funcoes_24h_duracao_p95", vercel_metrics("vercel.function_invocation.function_duration_ms", ini_req, fim_req, agregacao="p95"))
    guardar("obs_ttfb_24h_p75", vercel_metrics("vercel.function_invocation.ttfb_ms", ini_req, fim_req, agregacao="p75"))
    guardar("obs_transferencia_24h", vercel_metrics("vercel.request.fdt_total_bytes", ini_req, fim_req))
    guardar("obs_ai_crawlers_24h", vercel_metrics("vercel.ai_traffic.crawler.count", ini_req, fim_req))

    salvar_json(saida / "_resumo_coleta.json", resultado)
    return resultado


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--inicio", type=dt.date.fromisoformat)
    ap.add_argument("--fim", type=dt.date.fromisoformat, help="exclusivo")
    ap.add_argument("--fuso", default=TZ_PADRAO)
    ap.add_argument("--saida", type=Path, default=RAIZ_AUDITORIA / "dados" / "brutos-sanitizados" / "vercel")
    a = ap.parse_args()
    coletar(a.inicio, a.fim, a.fuso, a.saida)


if __name__ == "__main__":
    main()
