"""Processamento e consolidação dos dados brutos sanitizados.

Entradas: dados/brutos-sanitizados/{vercel,github,supabase,repositorio}/*.json (+ importacoes/ opcional)
Saídas:   dados/processados/*.csv, dados/consolidados/consolidado.json, dashboard/data.json

Regras metodológicas aplicadas (ver relatorios/metodologia.md):
  * Indicadores principais consideram somente páginas públicas (exclui /admin*).
  * Visitantes únicos de dia/semana/mês/período vêm de consultas distintas da fonte; nunca são somados.
  * Horários convertidos de UTC para o fuso configurado (America/Sao_Paulo) a partir da série horária.
  * Indisponível nunca vira zero: usa-se None + status de disponibilidade.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import sys
from collections import defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comum import RAIZ_AUDITORIA, TZ_PADRAO, VERSAO_SCRIPTS, agora_utc, coluna_valor, configurar_log, iso, ler_json, salvar_json  # noqa: E402

BRUTOS = RAIZ_AUDITORIA / "dados" / "brutos-sanitizados"
PROC = RAIZ_AUDITORIA / "dados" / "processados"
CONS = RAIZ_AUDITORIA / "dados" / "consolidados"
log = configurar_log("processamento")

LIMIAR_SUPRESSAO = 3  # categorias geográficas com menos visitantes que isso são agregadas (LGPD)
DIAS_SEMANA = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]

NOMES_PAGINAS = {
    "/": "Página inicial", "/sobre": "Sobre", "/programacao": "Programação", "/ingressos": "Ingressos",
    "/patrocinadores": "Patrocinadores", "/galeria": "Galeria", "/duvidas": "Dúvidas frequentes",
    "/contato": "Contato", "/blog": "Página principal do blog", "/blog/[slug]": "Artigos do blog (somados)",
}

CANAIS = {
    "": ("Direto / sem referência identificada", "Direto"),
    "google.com": ("Pesquisa orgânica", "Google"), "bing.com": ("Pesquisa orgânica", "Bing"),
    "br.search.yahoo.com": ("Pesquisa orgânica", "Yahoo"), "duckduckgo.com": ("Pesquisa orgânica", "DuckDuckGo"),
    "facebook.com": ("Redes sociais", "Facebook"), "m.facebook.com": ("Redes sociais", "Facebook"),
    "l.facebook.com": ("Redes sociais", "Facebook"), "instagram.com": ("Redes sociais", "Instagram"),
    "l.instagram.com": ("Redes sociais", "Instagram"), "linkedin.com": ("Redes sociais", "LinkedIn"),
    "lnkd.in": ("Redes sociais", "LinkedIn"), "tiktok.com": ("Redes sociais", "TikTok"),
    "t.co": ("Redes sociais", "X/Twitter"), "wa.me": ("Mensageria", "WhatsApp"), "web.whatsapp.com": ("Mensageria", "WhatsApp"),
    "linktr.ee": ("Agregador de links (bio de redes sociais)", "Linktree"),
    "canva.com": ("Materiais de divulgação", "Canva (link em material/apresentação)"),
}
PAISES = {"BR": "Brasil", "US": "Estados Unidos", "CA": "Canadá", "DE": "Alemanha", "NL": "Países Baixos",
          "PT": "Portugal", "AR": "Argentina", "GB": "Reino Unido", "FR": "França", "ES": "Espanha", "": "Não identificado"}
DISPOSITIVOS = {"desktop": "Computador", "mobile": "Celular", "tablet": "Tablet", "": "Não identificado"}


def resumo(nome: str):
    d = ler_json(BRUTOS / "vercel" / f"{nome}.json")
    if "error" in d:
        return None
    return d


def valor_resposta(d: dict):
    """Valor do resumo de uma resposta. Consulta bem-sucedida sem eventos = zero observado; erro = None."""
    if not d or "error" in d:
        return None
    if not d.get("summary"):
        return 0
    s = d["summary"][0]
    return s[coluna_valor(s)]


def valor_total(nome: str):
    return valor_resposta(resumo(nome))


def grupos(nome: str, dims: list[str]) -> dict[tuple, int]:
    d = resumo(nome)
    if not d:
        return {}
    out = {}
    for r in d["summary"]:
        out[tuple((r.get(k) or "") for k in dims)] = r[coluna_valor(r)]
    return out


def serie(nome: str, dims: list[str] | None = None) -> list[tuple]:
    d = resumo(nome)
    if not d:
        return []
    dims = dims or []
    out = []
    for r in d["data"]:
        out.append((dt.datetime.fromisoformat(r["timestamp"].replace("Z", "+00:00")),
                    *[(r.get(k) or "") for k in dims], r[coluna_valor(r)]))
    return out


def escrever_csv(nome: str, linhas: list[dict]) -> None:
    PROC.mkdir(parents=True, exist_ok=True)
    if not linhas:
        return
    with open(PROC / f"{nome}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0].keys()))
        w.writeheader()
        w.writerows(linhas)


def pct(a, b):
    return None if not b or a is None else round(a / b * 100, 1)


def processar(tz_nome: str = TZ_PADRAO) -> dict:
    tz = ZoneInfo(tz_nome)
    col = ler_json(BRUTOS / "vercel" / "_resumo_coleta.json")
    ini = dt.datetime.fromisoformat(col["janela"]["inicio_utc"].replace("Z", "+00:00"))
    fim = dt.datetime.fromisoformat(col["janela"]["fim_utc"].replace("Z", "+00:00"))
    dias_cobertos = round((fim - ini).total_seconds() / 86400)
    sup = ler_json(BRUTOS / "supabase" / "supabase_publico.json")
    gh = ler_json(BRUTOS / "github" / "github.json")
    repo = ler_json(BRUTOS / "repositorio" / "repositorio.json")
    vproj = ler_json(BRUTOS / "vercel" / "projeto_vercel.json")
    evento_ini = dt.date.fromisoformat(sup["evento_conteudo_publicado"].get("startDate", "2026-10-19"))
    evento_fim = dt.date.fromisoformat(sup["evento_conteudo_publicado"].get("endDate", "2026-10-23"))
    prod = sorted([d for d in vproj["deployments"] if d["alvo"] == "production"], key=lambda d: d["criado_em_ms"])
    lancamento = dt.datetime.fromtimestamp(prod[0]["criado_em_ms"] / 1000, dt.timezone.utc)

    # ---------------- Séries temporais (páginas públicas)
    pordia = ler_json(BRUTOS / "vercel" / "wa_por_dia.json")

    def resumo_grupos(resp: dict, dim: str) -> dict[str, int]:
        if not resp or "error" in resp:
            return {}
        return {(r.get(dim) or ""): r[coluna_valor(r)] for r in resp.get("summary", [])}

    horario = []
    for x in pordia:
        for r in x["views_horario"].get("data", []):
            horario.append((dt.datetime.fromisoformat(r["timestamp"].replace("Z", "+00:00")), r[coluna_valor(r)]))
    por_dia_views: dict[dt.date, int] = defaultdict(int)
    mapa = [[0] * 24 for _ in range(7)]
    por_hora_local = defaultdict(int)
    for ts, v in horario:
        loc = ts.astimezone(tz)
        por_dia_views[loc.date()] += v
        mapa[loc.weekday()][loc.hour] += v
        por_hora_local[loc.hour] += v
    granularidade_ok = all(x["views_horario"].get("_coleta", {}).get("granularidade_respeitada") for x in pordia)
    vis_dia = {dt.date.fromisoformat(x["dia_local"]): valor_resposta(x["resposta"]) for x in pordia}
    admin_dia = {dt.date.fromisoformat(x["dia_local"]): valor_resposta(x["admin_views"]) for x in pordia}
    dias = []
    d = ini.astimezone(tz).date()
    while d < fim.astimezone(tz).date():
        dias.append({"data": d.isoformat(), "dia_semana": DIAS_SEMANA[d.weekday()],
                     "visualizacoes": por_dia_views.get(d, 0), "visitantes_unicos_do_dia": vis_dia.get(d),
                     "visualizacoes_admin_excluidas": admin_dia.get(d, 0)})
        d += dt.timedelta(days=1)
    escrever_csv("diario", dias)

    def periodo(nome):
        out = []
        for x in ler_json(BRUTOS / "vercel" / f"wa_por_{nome}.json"):
            a = dt.datetime.fromisoformat(x["inicio_local"]).date()
            b = dt.datetime.fromisoformat(x["fim_local"]).date() - dt.timedelta(days=1)
            esperado = 7 if nome == "semana" else None
            ndias = (b - a).days + 1
            out.append({"rotulo": f"{a.strftime('%d/%m')}–{b.strftime('%d/%m')}" if nome == "semana" else a.strftime("%m/%Y"),
                        "inicio": a.isoformat(), "fim": b.isoformat(), "dias_cobertos": ndias,
                        "periodo_completo": (ndias == esperado) if esperado else (ndias == ((a.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1)).day),
                        "visualizacoes": sum(r["visualizacoes"] for r in dias if a.isoformat() <= r["data"] <= b.isoformat()),
                        "visitantes_unicos": valor_resposta(x["visitantes"]),
                        "visualizacoes_consulta_agregada": valor_resposta(x["visualizacoes"])})
        return out
    semanas, meses = periodo("semana"), periodo("mes")
    escrever_csv("semanal", semanas)
    escrever_csv("mensal", meses)
    escrever_csv("mapa_calor_dia_hora", [{"dia_semana": DIAS_SEMANA[i], **{f"{h:02d}h": mapa[i][h] for h in range(24)}} for i in range(7)])

    total_pub_views = valor_total("wa_pageviews_periodo")
    total_pub_vis = valor_total("wa_visitantes_periodo")
    total_views = valor_total("wa_total_todas_views")
    total_vis = valor_total("wa_total_todas_visitantes")
    adm_views = valor_total("wa_total_admin_views")
    adm_vis = valor_total("wa_total_admin_visitantes")
    soma_serie = sum(v for _, v in horario)

    # ---------------- Páginas
    rv, ru = grupos("wa_dim_route_views", ["route"]), grupos("wa_dim_route_visitantes", ["route"])
    pv, pu = grupos("wa_dim_requestPath_views", ["requestPath"]), grupos("wa_dim_requestPath_visitantes", ["requestPath"])
    rr = grupos("wa_dim_route_x_referrer_views", ["route", "referrerHostname"])
    rd = grupos("wa_dim_route_x_device_views", ["route", "deviceType"])
    info_rota = defaultdict(lambda: {"dias": defaultdict(int), "primeiro": None, "ultimo": None})
    for x in pordia:
        dia = dt.date.fromisoformat(x["dia_local"])
        for rota, v in resumo_grupos(x["por_rota"], "route").items():
            if v <= 0:
                continue
            i = info_rota[rota]
            i["dias"][dia] += v
            i["primeiro"] = min(i["primeiro"] or dia, dia)
            i["ultimo"] = max(i["ultimo"] or dia, dia)
    paginas, admin = [], []
    for (rota,), v in sorted(rv.items(), key=lambda kv: -kv[1]):
        if rota.startswith("/admin"):
            admin.append({"rota": rota, "visualizacoes": v, "visitantes_unicos": ru.get((rota,))})
            continue
        i = info_rota.get(rota)
        refs = sorted(((ref or "(direto)", n) for (r, ref), n in rr.items() if r == rota), key=lambda x: -x[1])[:3]
        devs = {DISPOSITIVOS.get(dv, dv): n for (r, dv), n in rd.items() if r == rota}
        pico = max(i["dias"].items(), key=lambda kv: kv[1]) if i else None
        paginas.append({"rota": rota, "pagina": NOMES_PAGINAS.get(rota, rota), "visualizacoes": v,
                        "visitantes_unicos": ru.get((rota,)), "participacao_pct": pct(v, total_pub_views),
                        "media_diaria": round(v / dias_cobertos, 2),
                        "primeiro_dia_com_acesso_na_janela": i["primeiro"].isoformat() if i else None,
                        "ultimo_dia_com_acesso_na_janela": i["ultimo"].isoformat() if i else None,
                        "dia_de_maior_movimento": f"{pico[0].isoformat()} ({pico[1]})" if pico else None,
                        "principais_origens": "; ".join(f"{a} ({b})" for a, b in refs),
                        "computador": devs.get("Computador", 0), "celular": devs.get("Celular", 0),
                        "taxa_rejeicao": "Indisponível (não exposta pela API no plano Hobby)",
                        "tempo_medio_permanencia": "Não coletado (Vercel Web Analytics não mede)"})
    escrever_csv("paginas", paginas)
    escrever_csv("rotas_administrativas", admin)

    # ---------------- Blog
    posts = {p["slug"]: p for p in (sup["blog_posts_publicos"]["itens"] or [])}
    artigos = []
    for (caminho,), v in pv.items():
        if caminho.startswith("/blog/"):
            slug = caminho.removeprefix("/blog/").rstrip("/")
            p = posts.get(slug)
            artigos.append({"slug": slug, "titulo": p["title"] if p else "(slug não encontrado entre publicações no ar)",
                            "publicado_em": (p or {}).get("published_at", "")[:10], "visualizacoes": v,
                            "visitantes_unicos": pu.get((caminho,)), "participacao_no_blog_pct": None})
    for slug, p in posts.items():
        if not any(a["slug"] == slug for a in artigos):
            artigos.append({"slug": slug, "titulo": p["title"], "publicado_em": (p.get("published_at") or "")[:10],
                            "visualizacoes": 0, "visitantes_unicos": 0, "participacao_no_blog_pct": None})
    artigos.sort(key=lambda a: (-a["visualizacoes"], a["titulo"]))
    views_artigos = sum(a["visualizacoes"] for a in artigos)
    for a in artigos:
        a["participacao_no_blog_pct"] = pct(a["visualizacoes"], views_artigos)
    escrever_csv("blog_artigos", artigos)
    blog_home = rv.get(("/blog",), 0)
    blog = {"artigos_publicados": len(posts), "artigos_com_visualizacao_na_janela": sum(1 for a in artigos if a["visualizacoes"] > 0),
            "visualizacoes_artigos": views_artigos, "visualizacoes_pagina_blog": blog_home,
            "visitantes_artigos": ru.get(("/blog/[slug]",)), "visitantes_pagina_blog": ru.get(("/blog",)),
            "participacao_blog_no_trafego_pct": pct(views_artigos + blog_home, total_pub_views),
            "categorias_publicas": sup["blog_categorias_publicas"]["quantidade"], "tags_publicas": sup["blog_tags_publicas"]["quantidade"],
            "primeira_publicacao": min((p["published_at"] for p in posts.values() if p.get("published_at")), default=None),
            "ultima_publicacao": max((p["published_at"] for p in posts.values() if p.get("published_at")), default=None)}

    # ---------------- Aquisição
    refv, refu = grupos("wa_dim_referrerHostname_views", ["referrerHostname"]), grupos("wa_dim_referrerHostname_visitantes", ["referrerHostname"])
    referencias, canais = [], defaultdict(lambda: {"visualizacoes": 0, "visitantes_soma_por_origem": 0, "origens": []})
    for (ref,), v in sorted(refv.items(), key=lambda kv: -kv[1]):
        canal, origem = CANAIS.get(ref, ("Outros sites de referência", ref))
        referencias.append({"site_de_referencia": ref or "(sem referência)", "canal": canal, "origem": origem,
                            "visualizacoes": v, "visitantes_unicos": refu.get((ref,)), "participacao_pct": pct(v, total_pub_views)})
        c = canais[canal]; c["visualizacoes"] += v; c["visitantes_soma_por_origem"] += refu.get((ref,)) or 0; c["origens"].append(origem)
    canais_l = [{"canal": k, "visualizacoes": c["visualizacoes"], "participacao_pct": pct(c["visualizacoes"], total_pub_views),
                 "visitantes_soma_por_origem": c["visitantes_soma_por_origem"], "origens": ", ".join(sorted(set(c["origens"])))}
                for k, c in sorted(canais.items(), key=lambda kv: -kv[1]["visualizacoes"])]
    escrever_csv("origens_referencia", referencias)
    escrever_csv("canais", canais_l)
    ref_dia = defaultdict(lambda: defaultdict(int))
    for x in pordia:
        for ref, v in resumo_grupos(x["por_referencia"], "referrerHostname").items():
            ref_dia[x["dia_local"]][CANAIS.get(ref, ("Outros sites de referência",))[0]] += v
    utm = {k: grupos(f"wa_dim_{k}_views", [k]) for k in ("utmSource", "utmMedium", "utmCampaign", "utmContent", "utmTerm")}
    utm_com_valor = {k: {kk[0]: vv for kk, vv in g.items() if kk[0]} for k, g in utm.items()}

    # ---------------- Tecnologia e geografia
    def dim(nome, mapa_nomes=None, suprimir=False):
        gv, gu = grupos(f"wa_dim_{nome}_views", [nome]), grupos(f"wa_dim_{nome}_visitantes", [nome])
        linhas, outros_v, outros_u, outros_n = [], 0, 0, 0
        for (k,), v in sorted(gv.items(), key=lambda kv: -kv[1]):
            u = gu.get((k,))
            if suprimir and (u or 0) < LIMIAR_SUPRESSAO:
                outros_v += v; outros_u += u or 0; outros_n += 1
                continue
            linhas.append({"categoria": (mapa_nomes or {}).get(k, k or "Não identificado"), "codigo": k,
                           "visualizacoes": v, "visitantes_unicos": u, "participacao_pct": pct(v, total_pub_views)})
        if outros_n:
            linhas.append({"categoria": f"Outros ({outros_n} países)", "codigo": "*",
                           "visualizacoes": outros_v, "visitantes_unicos": outros_u, "participacao_pct": pct(outros_v, total_pub_views)})
        return linhas
    dispositivos = dim("deviceType", DISPOSITIVOS)
    sistemas = dim("osName")
    navegadores = dim("browserName")
    paises = dim("country", PAISES, suprimir=True)
    for nome, l in (("dispositivos", dispositivos), ("sistemas_operacionais", sistemas), ("navegadores", navegadores), ("paises", paises)):
        escrever_csv(nome, l)
    dev_dia = defaultdict(lambda: defaultdict(int))
    for x in pordia:
        for dv, v in resumo_grupos(x["por_dispositivo"], "deviceType").items():
            dev_dia[x["dia_local"]][DISPOSITIVOS.get(dv, dv)] += v
    rota_dia = {x["dia_local"]: {NOMES_PAGINAS.get(r, r): v for r, v in resumo_grupos(x["por_rota"], "route").items()} for x in pordia}

    # ---------------- Períodos do evento
    hoje = agora_utc().astimezone(tz).date()
    janela_ini, janela_fim = ini.astimezone(tz).date(), fim.astimezone(tz).date() - dt.timedelta(days=1)
    def cobertura(a, b):
        a2, b2 = max(a, janela_ini), min(b, janela_fim)
        return max(0, (b2 - a2).days + 1), a2, b2
    periodos = []
    for nome, a, b in (("Divulgação (antes do evento)", lancamento.astimezone(tz).date(), evento_ini - dt.timedelta(days=1)),
                       ("Durante o evento", evento_ini, evento_fim),
                       ("Depois do evento", evento_fim + dt.timedelta(days=1), hoje - dt.timedelta(days=1))):
        total = (b - a).days + 1
        cob, a2, b2 = cobertura(a, b)
        linhas = [r for r in dias if a.isoformat() <= r["data"] <= b.isoformat()]
        v = sum(r["visualizacoes"] for r in linhas) if cob else None
        periodos.append({"periodo": nome, "inicio": a.isoformat(), "fim": b.isoformat(), "dias_no_periodo": total,
                         "dias_com_dados": cob, "cobertura_pct": pct(cob, total),
                         "visualizacoes_observadas": v, "media_diaria_visualizacoes": round(v / cob, 2) if cob else None,
                         "situacao": ("Indisponível: números apagados após 31 dias" if cob == 0 else
                                      ("Parcialmente disponível" if cob < total else "Disponível e conferida"))})
    escrever_csv("comparativo_evento", periodos)

    # ---------------- Indicadores
    pico_dia = max(dias, key=lambda r: r["visualizacoes"])
    pico_vis = max((r for r in dias if r["visitantes_unicos_do_dia"] is not None), key=lambda r: r["visitantes_unicos_do_dia"])
    pico_hora = max(horario, key=lambda x: x[1])
    hora_mais = max(por_hora_local.items(), key=lambda kv: kv[1])
    dia_sem = [sum(mapa[i]) for i in range(7)]
    soma_vis_diarios = sum(r["visitantes_unicos_do_dia"] or 0 for r in dias)
    req24 = valor_total("obs_requisicoes_24h_total")
    bots = grupos("obs_requisicoes_24h_botCategory", ["botCategory"])
    req_host = grupos("obs_requisicoes_24h_requestHostname", ["requestHostname"])
    req_rota = grupos("obs_requisicoes_24h_route", ["route"])
    def tipo_rota(r):
        if r.startswith("/_next/static") and r.endswith((".woff2", ".woff", ".ttf")): return "Fontes"
        if r.startswith("/_next/static") and r.endswith(".css"): return "Folhas de estilo"
        if r.startswith("/_next/static") or r.endswith(".js"): return "Scripts"
        if r.endswith((".png", ".jpg", ".jpeg", ".svg", ".webp", ".ico", ".gif")) or r.startswith("/_next/image"): return "Imagens"
        if r.endswith("/view") or "/script.js" in r: return "Coleta do Vercel Analytics"
        if r in ("/robots.txt", "/sitemap.xml", "/llms.txt"): return "robots.txt / sitemap / llms.txt"
        if r.startswith("/admin"): return "Rotas administrativas"
        if r.startswith("/api"): return "APIs"
        if r == "/404": return "Página 404"
        return "Páginas públicas"
    req_tipo = defaultdict(int)
    for (r,), n in req_rota.items():
        req_tipo[tipo_rota(r)] += n
    soma_rotas = sum(req_rota.values())
    req_tipo_l = [{"tipo": k, "requisicoes": n, "participacao_pct": pct(n, req24)} for k, n in sorted(req_tipo.items(), key=lambda kv: -kv[1])]
    if req24 and soma_rotas < req24:
        req_tipo_l.append({"tipo": "Não detalhado (fora do limite de rotas retornadas)", "requisicoes": req24 - soma_rotas, "participacao_pct": pct(req24 - soma_rotas, req24)})
    escrever_csv("requisicoes_24h_por_tipo", req_tipo_l)
    BOTS = {"": "Sem classificação de robô", "unknown": "Não determinado (unknown)", "ai_crawler": "Rastreador de IA",
            "ai_assistant": "Assistente de IA", "search_engine_crawler": "Rastreador de buscador", "preview": "Gerador de prévia de link",
            "search_engine_optimization": "Ferramenta de SEO"}
    bots_l = [{"categoria": BOTS.get(k, k), "codigo": k or "(vazio)", "requisicoes": n, "participacao_pct": pct(n, req24)} for (k,), n in sorted(bots.items(), key=lambda kv: -kv[1])]
    escrever_csv("requisicoes_24h_por_categoria_robo", bots_l)

    kpis = {
        "visualizacoes_paginas_publicas": total_pub_views, "visitantes_unicos_paginas_publicas": total_pub_vis,
        "visualizacoes_todas_rotas": total_views, "visitantes_unicos_todas_rotas": total_vis,
        "visualizacoes_admin": adm_views, "visitantes_unicos_admin": adm_vis,
        "sessoes": None, "novos_visitantes": None, "visitantes_recorrentes": None,
        "media_diaria_visualizacoes": round(total_pub_views / dias_cobertos, 2),
        "media_diaria_visitantes_unicos_do_dia": round(soma_vis_diarios / dias_cobertos, 2),
        "visualizacoes_por_visitante": round(total_pub_views / total_pub_vis, 2) if total_pub_vis else None,
        "dia_maior_visualizacao": pico_dia, "dia_maior_visitantes": pico_vis,
        "maior_pico_horario": {"inicio_local": pico_hora[0].astimezone(tz).isoformat(timespec="minutes"), "visualizacoes": pico_hora[1]},
        "hora_do_dia_com_mais_visualizacoes": {"hora_local": f"{hora_mais[0]:02d}h", "visualizacoes": hora_mais[1]},
        "dia_da_semana_com_mais_visualizacoes": {"dia": DIAS_SEMANA[dia_sem.index(max(dia_sem))], "visualizacoes": max(dia_sem)},
        "pagina_mais_acessada": paginas[0] if paginas else None,
        "principal_origem_identificada": next((r for r in referencias if r["site_de_referencia"] != "(sem referência)"), None),
        "maior_canal": canais_l[0] if canais_l else None,
        "dispositivo_predominante": dispositivos[0] if dispositivos else None,
        "pais_predominante": paises[0] if paises else None, "paises_distintos": len(grupos("wa_dim_country_views", ["country"])),
        "taxa_rejeicao": None, "tempo_medio_permanencia": None, "eventos_personalizados": None, "conversoes": None,
        "requisicoes_http_24h": req24, "dias_com_zero_visualizacoes": sum(1 for r in dias if r["visualizacoes"] == 0),
    }

    # ---------------- Validação cruzada
    validacoes = [
        {"verificacao": "Soma da série horária (consultas diárias) = total do período (views públicas)", "esperado": total_pub_views, "obtido": soma_serie, "ok": soma_serie == total_pub_views},
        {"verificacao": "Granularidade horária efetivamente respeitada pela API em todos os dias", "esperado": True, "obtido": granularidade_ok, "ok": granularidade_ok},
        {"verificacao": "Soma diária por rota = série diária", "esperado": soma_serie, "obtido": sum(sum(resumo_grupos(x["por_rota"], "route").values()) for x in pordia), "ok": sum(sum(resumo_grupos(x["por_rota"], "route").values()) for x in pordia) == soma_serie},
        {"verificacao": "Views públicas + admin = views de todas as rotas", "esperado": total_views, "obtido": (total_pub_views or 0) + (adm_views or 0), "ok": (total_pub_views or 0) + (adm_views or 0) == total_views},
        {"verificacao": "Soma das rotas = total de todas as rotas", "esperado": total_views, "obtido": sum(rv.values()), "ok": sum(rv.values()) == total_views},
        {"verificacao": "Soma por dispositivo = total público", "esperado": total_pub_views, "obtido": sum(r["visualizacoes"] for r in dispositivos), "ok": sum(r["visualizacoes"] for r in dispositivos) == total_pub_views},
        {"verificacao": "Soma por origem = total público", "esperado": total_pub_views, "obtido": sum(refv.values()), "ok": sum(refv.values()) == total_pub_views},
        {"verificacao": "Soma por país = total público", "esperado": total_pub_views, "obtido": sum(r["visualizacoes"] for r in paises), "ok": sum(r["visualizacoes"] for r in paises) == total_pub_views},
        {"verificacao": "Consultas agregadas por semana somadas = total público (tolerância 1%)", "esperado": total_pub_views, "obtido": sum(s["visualizacoes_consulta_agregada"] for s in semanas), "ok": abs(sum(s["visualizacoes_consulta_agregada"] for s in semanas) - total_pub_views) <= 0.01 * total_pub_views, "nota": "Divergência pequena entre consultas distintas da API; relatórios usam a série horária"},
        {"verificacao": "Consultas agregadas por mês somadas = total público (tolerância 1%)", "esperado": total_pub_views, "obtido": sum(m["visualizacoes_consulta_agregada"] for m in meses), "ok": abs(sum(m["visualizacoes_consulta_agregada"] for m in meses) - total_pub_views) <= 0.01 * total_pub_views, "nota": "Divergência pequena entre consultas distintas da API; relatórios usam a série horária"},
        {"verificacao": "Visitantes do período <= soma dos visitantes diários", "esperado": f"<= {soma_vis_diarios}", "obtido": total_pub_vis, "ok": (total_pub_vis or 0) <= soma_vis_diarios},
        {"verificacao": "Visitantes de cada semana <= visitantes do período", "esperado": f"<= {total_pub_vis}", "obtido": max(s["visitantes_unicos"] for s in semanas), "ok": max(s["visitantes_unicos"] for s in semanas) <= (total_pub_vis or 0)},
        {"verificacao": "Ambiente: 100% produção (páginas públicas)", "esperado": total_pub_views, "obtido": grupos("wa_dim_environment_views", ["environment"]).get(("production",)), "ok": grupos("wa_dim_environment_views", ["environment"]).get(("production",)) == total_pub_views},
    ]
    for v in validacoes:
        v.setdefault("nota", "")
    escrever_csv("validacoes", validacoes)

    consolidado = {
        "meta": {"gerado_em": iso(agora_utc()), "versao_scripts": VERSAO_SCRIPTS, "fuso": tz_nome,
                 "janela_inicio_local": janela_ini.isoformat(), "janela_fim_local": janela_fim.isoformat(), "dias_cobertos": dias_cobertos,
                 "janela_inicio_utc": iso(ini), "janela_fim_utc": iso(fim), "coleta_vercel_em": ler_json(BRUTOS / "vercel" / "wa_pageviews_periodo.json")["_coleta"]["coletado_em"],
                 "granularidade_horaria_respeitada": granularidade_ok,
                 "janela_requisicoes_24h": col.get("janela_requisicoes"),
                 "commit_auditado": repo["commit_head"], "branch": repo["branch"], "lancamento_producao": lancamento.astimezone(tz).isoformat(timespec="minutes"),
                 "evento": {"inicio": evento_ini.isoformat(), "fim": evento_fim.isoformat(), "fonte": "Conteúdo publicado no CMS (get_published_landing) e lib/landing/defaults.ts"},
                 "periodo_solicitado": {"inicio": lancamento.astimezone(tz).date().isoformat(), "fim": hoje.isoformat()}},
        "kpis": kpis, "diario": dias, "semanal": semanas, "mensal": meses,
        "mapa_calor": {"dias": DIAS_SEMANA, "horas": list(range(24)), "valores": mapa},
        "por_hora_local": [por_hora_local.get(h, 0) for h in range(24)],
        "paginas": paginas, "rotas_administrativas": admin, "blog": blog, "artigos": artigos,
        "referencias": referencias, "canais": canais_l, "canais_por_dia": {k: dict(v) for k, v in ref_dia.items()},
        "utm": utm_com_valor, "dispositivos": dispositivos, "dispositivos_por_dia": {k: dict(v) for k, v in dev_dia.items()}, "paginas_por_dia": rota_dia,
        "sistemas": sistemas, "navegadores": navegadores, "paises": paises, "periodos_evento": periodos,
        "requisicoes_24h": {"total": req24, "por_tipo": req_tipo_l, "por_categoria_robo": bots_l,
                            "por_hostname": [{"hostname": k[0], "requisicoes": n} for k, n in req_host.items()],
                            "rotas_top": [{"rota": k[0], "requisicoes": n, "tipo": tipo_rota(k[0])} for k, n in sorted(req_rota.items(), key=lambda kv: -kv[1])[:25]]},
        "github": {"repo": gh["repo"], "views": gh["trafego_views"], "clones": gh["trafego_clones"], "referrers": gh["trafego_popular_referrers"],
                   "paths": gh["trafego_popular_paths"], "pull_requests": gh["pull_requests"], "contribuidores": gh["contribuidores_quantidade"],
                   "commits_main": len(gh["commits_main"]) if isinstance(gh["commits_main"], list) else None, "linguagens": gh["linguagens"]},
        "supabase": {"tabelas_restritas_http": sup["tabelas_restritas"], "publicacoes": len(posts), "tabelas_public": repo["tabelas_public"]},
        "repositorio": {"commits_total": len(repo["commits"]), "ocorrencias_analytics": repo["ocorrencias_analytics"],
                        "commits_vercel_analytics": repo["commits_que_tocam_vercel_analytics"], "arquivos_env_versionados": repo["arquivos_env_versionados"],
                        "deployments": vproj["deployments"]},
        "validacoes": validacoes, "status_coleta_vercel": col["status"],
    }
    salvar_json(CONS / "consolidado.json", consolidado)
    painel = {k: consolidado[k] for k in consolidado if k not in ("status_coleta_vercel",)}
    salvar_json(RAIZ_AUDITORIA / "dashboard" / "data.json", painel)
    (RAIZ_AUDITORIA / "dashboard" / "data.js").write_text("window.AUDITORIA_DATA = " + json.dumps(painel, ensure_ascii=False) + ";\n", encoding="utf-8")
    falhas = [v for v in validacoes if not v["ok"]]
    log.info(f"Processamento concluído: {total_pub_views} views públicas, {total_pub_vis} visitantes; validações com divergência: {len(falhas)}")
    return consolidado


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fuso", default=TZ_PADRAO)
    processar(ap.parse_args().fuso)
