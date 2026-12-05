"""Gera os gráficos (PNG 200 dpi + SVG) exclusivamente a partir de dados/consolidados/consolidado.json.

Gráficos sem dados reais não são gerados: o motivo fica registrado em graficos/indice.json.
Paleta derivada da identidade do site (app/globals.css) e validada para daltonismo
(validador de paleta: CVD ΔE mín. 8,3; contraste baixo do ocre compensado por rótulos diretos).
"""
from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comum import RAIZ_AUDITORIA, configurar_log, ler_json, salvar_json  # noqa: E402

CANAL_SIMPLES = {"Direto / sem referência identificada": "Sem origem identificada", "Pesquisa orgânica": "Buscas (Google e outros)",
                 "Agregador de links (bio de redes sociais)": "Linktree", "Materiais de divulgação": "Canva", "Redes sociais": "Facebook"}
AZUL, LARANJA, VERDE, OCRE = "#392bfa", "#ff4b23", "#0f8a6a", "#c98a00"
TINTA, TINTA2, GRADE, FUNDO = "#062f68", "#5b6477", "#e6e8ee", "#ffffff"
SAIDA = RAIZ_AUDITORIA / "graficos"
log = configurar_log("graficos")

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GRADE, "axes.labelcolor": TINTA2,
    "xtick.color": TINTA2, "ytick.color": TINTA2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRADE, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "figure.facecolor": FUNDO, "axes.facecolor": FUNDO, "svg.fonttype": "none",
})

indice: list[dict] = []


def fig_base(titulo: str, subtitulo: str, largura=11, altura=5.2):
    fig, ax = plt.subplots(figsize=(largura, altura))
    fig.subplots_adjust(top=0.80, bottom=0.17, left=0.08, right=0.97)
    fig.text(0.08, 0.95, titulo, fontsize=15, fontweight="bold", color=TINTA, va="top")
    fig.text(0.08, 0.885, subtitulo, fontsize=10, color=TINTA2, va="top")
    return fig, ax


def salvar(fig, nome: str, titulo: str, descricao: str, unidade: str, periodo: str, fonte: str, extracao: str, nota: str = ""):
    rodape = f"Fonte: {fonte} · {periodo} · coletado em {extracao}" + (f"\nNota: {nota}" if nota else "")
    fig.text(0.08, 0.015, rodape, fontsize=7.5, color=TINTA2, va="bottom")
    (SAIDA / "png").mkdir(parents=True, exist_ok=True)
    (SAIDA / "svg").mkdir(parents=True, exist_ok=True)
    fig.savefig(SAIDA / "png" / f"{nome}.png", dpi=200)
    fig.savefig(SAIDA / "svg" / f"{nome}.svg")
    plt.close(fig)
    indice.append({"arquivo": nome, "titulo": titulo, "descricao": descricao, "unidade": unidade, "periodo": periodo,
                   "fonte": fonte, "extracao": extracao, "nota": nota, "gerado": True})


def nao_gerado(nome: str, titulo: str, motivo: str):
    indice.append({"arquivo": nome, "titulo": titulo, "gerado": False, "motivo": motivo})


def barras_h(ax, rotulos, valores, cor=AZUL, fmt="{:.0f}", extra=None):
    y = range(len(rotulos))[::-1]
    ax.barh(list(y), valores, color=cor, height=0.62, edgecolor=FUNDO, linewidth=2)
    ax.set_yticks(list(y), rotulos)
    ax.grid(axis="y", visible=False)
    mx = max(valores) if valores else 1
    for yi, v, e in zip(y, valores, extra or [None] * len(valores)):
        ax.text(v + mx * 0.01, yi, fmt.format(v) + (f"  {e}" if e else ""), va="center", fontsize=9, color=TINTA)
    ax.set_xlim(0, mx * (1.45 if extra else 1.15))


def gerar() -> list[dict]:
    c = ler_json(RAIZ_AUDITORIA / "dados" / "consolidados" / "consolidado.json")
    m = c["meta"]
    fmt_d = lambda s: dt.date.fromisoformat(s).strftime("%d/%m/%Y")
    periodo = f"{fmt_d(m['janela_inicio_local'])} a {fmt_d(m['janela_fim_local'])} ({m['dias_cobertos']} dias)"
    extr = dt.datetime.fromisoformat(m["coleta_vercel_em"].replace("Z", "+00:00")).astimezone().strftime("%d/%m/%Y")
    WA = "medição de audiência do site"
    pub = "Não inclui os acessos da equipe à área de gestão do site."
    dias = c["diario"]
    datas = [dt.date.fromisoformat(d["data"]) for d in dias]

    # 1. Evolução diária de visualizações
    fig, ax = fig_base("Páginas visualizadas por dia", f"Total: {c['kpis']['visualizacoes_paginas_publicas']} visualizações em {m['dias_cobertos']} dias · média de {c['kpis']['media_diaria_visualizacoes']:.1f} por dia".replace(".", ","))
    vals = [d["visualizacoes"] for d in dias]
    ax.bar(datas, vals, color=AZUL, width=0.75, edgecolor=FUNDO, linewidth=1)
    top = sorted(range(len(vals)), key=lambda i: -vals[i])[:3]
    for i in top:
        ax.annotate(f"{vals[i]}", (datas[i], vals[i]), xytext=(0, 4), textcoords="offset points", ha="center", fontsize=9, color=TINTA, fontweight="bold")
    ax.set_ylabel("visualizações")
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d/%m"))
    salvar(fig, "01-visualizacoes-diarias", "Páginas visualizadas por dia", "Quantidade de páginas abertas pelo público em cada dia.",
           "visualizações de página", periodo, WA, extr, pub + " Os dias anteriores a 05/11/2026 não estão disponíveis: a ferramenta guarda os números por apenas 31 dias.")

    # 2. Visitantes por dia
    fig, ax = fig_base("Visitantes por dia", "Pessoas diferentes em cada dia (não somar os dias: a mesma pessoa pode ter voltado)")
    vv = [d["visitantes_unicos_do_dia"] or 0 for d in dias]
    ax.bar(datas, vv, color=LARANJA, width=0.75, edgecolor=FUNDO, linewidth=1)
    for i in sorted(range(len(vv)), key=lambda i: -vv[i])[:3]:
        ax.annotate(f"{vv[i]}", (datas[i], vv[i]), xytext=(0, 4), textcoords="offset points", ha="center", fontsize=9, color=TINTA, fontweight="bold")
    ax.set_ylabel("visitantes no dia")
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d/%m"))
    salvar(fig, "02-visitantes-diarios", "Visitantes por dia", "Pessoas diferentes que visitaram o site em cada dia.",
           "visitantes", periodo, WA, extr, pub + f" Total de visitantes no período inteiro: {c['kpis']['visitantes_unicos_paginas_publicas']}.")

    # 3. Semanal (duas visões, mesmo eixo de tempo, sem eixo duplo)
    s = c["semanal"]
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.8))
    fig.subplots_adjust(top=0.78, bottom=0.2, left=0.07, right=0.98, wspace=0.25)
    fig.text(0.07, 0.95, "Evolução semanal", fontsize=15, fontweight="bold", color=TINTA, va="top")
    fig.text(0.07, 0.885, "Semanas de segunda a domingo; a primeira e a última são parciais (*)", fontsize=10, color=TINTA2, va="top")
    rot = [x["rotulo"] + ("" if x["periodo_completo"] else "*") for x in s]
    for ax, campo, cor, tit in ((axs[0], "visualizacoes", AZUL, "Visualizações"), (axs[1], "visitantes_unicos", LARANJA, "Visitantes da semana")):
        v = [x[campo] for x in s]
        ax.bar(rot, v, color=cor, width=0.6)
        ax.set_title(tit, loc="left", fontsize=11, color=TINTA)
        for i, val in enumerate(v):
            ax.text(i, val, str(val), ha="center", va="bottom", fontsize=9, color=TINTA)
        ax.tick_params(axis="x", labelsize=8.5)
        ax.grid(axis="x", visible=False)
    salvar(fig, "03-evolucao-semanal", "Evolução semanal", "Páginas visualizadas e visitantes em cada semana.",
           "visualizações / visitantes", periodo, WA, extr, pub + " Os visitantes de semanas diferentes não devem ser somados.")

    # 4. Mensal
    ms = c["mensal"]
    fig, ax = fig_base("Visualizações e visitantes por mês (meses parciais)", "Novembro: 05 a 30 · Dezembro: 01 a 04 — não comparar como meses completos", largura=8, altura=4.6)
    x = range(len(ms))
    ax.bar([i - 0.2 for i in x], [mm["visualizacoes"] for mm in ms], width=0.38, color=AZUL, label="Visualizações")
    ax.bar([i + 0.2 for i in x], [mm["visitantes_unicos"] for mm in ms], width=0.38, color=LARANJA, label="Visitantes do mês")
    for i, mm in enumerate(ms):
        ax.text(i - 0.2, mm["visualizacoes"], str(mm["visualizacoes"]), ha="center", va="bottom", fontsize=9, color=TINTA)
        ax.text(i + 0.2, mm["visitantes_unicos"], str(mm["visitantes_unicos"]), ha="center", va="bottom", fontsize=9, color=TINTA)
    ax.set_xticks(list(x), [f"{mm['rotulo']} ({mm['dias_cobertos']} dias)" for mm in ms])
    ax.legend(frameon=False, loc="upper right")
    ax.grid(axis="x", visible=False)
    salvar(fig, "04-evolucao-mensal", "Evolução mensal", "Totais por mês dentro do período disponível.", "visualizações / visitantes", periodo, WA, extr, pub)

    # 5. Ranking de páginas
    pg = c["paginas"]
    fig, ax = fig_base("Páginas mais visitadas", "Visualizações de cada página (os artigos do blog aparecem somados em uma linha)", altura=5.4)
    fig.subplots_adjust(left=0.24)
    barras_h(ax, [p["pagina"] for p in pg], [p["visualizacoes"] for p in pg],
             extra=[f"({p['participacao_pct']:.1f}% · {p['visitantes_unicos']} visitante{'' if p['visitantes_unicos'] == 1 else 's'})".replace(".", ",", 1) for p in pg])
    ax.set_xlabel("visualizações")
    salvar(fig, "05-ranking-paginas", "Páginas mais visitadas", "Páginas do site ordenadas por visualizações.", "visualizações", periodo, WA, extr, pub)

    # 6. Ranking de artigos
    art = [a for a in c["artigos"] if a["visualizacoes"] > 0]
    if art:
        fig, ax = fig_base("Artigos do blog mais acessados", f"{len(art)} de {c['blog']['artigos_publicados']} artigos publicados foram lidos ao menos uma vez no período", altura=6.2)
        fig.subplots_adjust(left=0.42)
        tit = [(a["titulo"][:62] + "…") if len(a["titulo"]) > 63 else a["titulo"] for a in art]
        barras_h(ax, tit, [a["visualizacoes"] for a in art], cor=LARANJA, extra=[f"({a['visitantes_unicos']} leitor{'' if a['visitantes_unicos'] == 1 else 'es'})" for a in art])
        ax.tick_params(axis="y", labelsize=8.5)
        ax.set_xlabel("visualizações")
        salvar(fig, "06-ranking-artigos", "Artigos do blog mais acessados", "Leituras de cada artigo do blog.",
               "visualizações", periodo, WA + " e lista de artigos publicados no site", extr)

    # 7. Canais
    ca = c["canais"]
    fig, ax = fig_base("Como os visitantes chegaram ao site", "Visualizações conforme o lugar de onde o visitante veio")
    fig.subplots_adjust(left=0.33)
    barras_h(ax, [CANAL_SIMPLES.get(x["canal"], x["canal"]) for x in ca], [x["visualizacoes"] for x in ca], extra=[f"({x['participacao_pct']:.1f}%)".replace(".", ",") for x in ca])
    ax.set_xlabel("visualizações")
    salvar(fig, "07-canais-aquisicao", "De onde vieram os visitantes", "Origem das visitas.", "visualizações", periodo, WA, extr,
           "“Sem origem identificada” inclui links abertos no WhatsApp ou Instagram, QR Codes, e-mails e endereços digitados. Os links de divulgação não tinham marcação de campanha.")

    # 8-11. Dispositivos, navegadores, SO, países
    for nome, chave, titulo, cor, nota in (
        ("08-dispositivos", "dispositivos", "Tipo de aparelho", AZUL, ""),
        ("09-navegadores", "navegadores", "Navegadores", AZUL, "“Instagram App” e “Facebook” são navegadores internos dos aplicativos."),
        ("10-sistemas-operacionais", "sistemas", "Sistemas operacionais", AZUL, ""),
        ("11-paises", "paises", "Países de acesso", AZUL, "Países com menos de 3 visitantes foram agrupados em “Outros” para proteger a privacidade."),
    ):
        L = c[chave]
        fig, ax = fig_base(titulo, "Visualizações e participação no total", altura=max(3.6, 0.45 * len(L) + 2))
        fig.subplots_adjust(left=0.30)
        barras_h(ax, [x["categoria"] for x in L], [x["visualizacoes"] for x in L], cor=cor,
                 extra=[f"({x['participacao_pct']:.1f}% · {x['visitantes_unicos']} visitante{'' if x['visitantes_unicos'] == 1 else 's'})".replace(".", ",", 1) for x in L])
        ax.set_xlabel("visualizações")
        salvar(fig, nome, titulo, f"Visitas por {titulo.lower()}.", "visualizações", periodo, WA, extr, (pub + " " + nota).strip())

    # 12. Comparativo do evento = cobertura (não há números a comparar)
    pe = c["periodos_evento"]
    fig, ax = fig_base("Quanto de cada fase do evento pode ser comprovado", "Dias de cada fase com números de visitas disponíveis (barra cheia = fase inteira comprovada)", altura=4.2)
    fig.subplots_adjust(left=0.2)
    y = list(range(len(pe)))[::-1]
    ax.barh(y, [100] * len(pe), color=GRADE, height=0.55)
    ax.barh(y, [p["cobertura_pct"] for p in pe], color=AZUL, height=0.55)
    ax.set_yticks(y, [f"{p['periodo']}\n{fmt_d(p['inicio'])}–{fmt_d(p['fim'])}" for p in pe], fontsize=9)
    for yi, p in zip(y, pe):
        txt = f"{p['dias_com_dados']} de {p['dias_no_periodo']} dias" + (f" · {p['visualizacoes_observadas']} visualizações" if p["visualizacoes_observadas"] is not None else " · números já apagados")
        ax.text(101, yi, txt, va="center", fontsize=9, color=TINTA)
    ax.set_xlim(0, 175); ax.set_xticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
    ax.grid(axis="y", visible=False)
    salvar(fig, "12-cobertura-fases-evento", "Fases do evento comprovadas", "Mostra quais fases do evento têm números de visitas.",
           "% de dias com números", f"{fmt_d(pe[0]['inicio'])} a {fmt_d(pe[-1]['fim'])}", WA, extr,
           f"Evento: {fmt_d(m['evento']['inicio'])} a {fmt_d(m['evento']['fim'])}. A divulgação e o evento não podem ser comparados: a ferramenta apaga os números após 31 dias.")

    # 13. Mapa de calor
    mc = c["mapa_calor"]
    fig, ax = fig_base("Quando o site é acessado", "Visualizações por dia da semana e hora (horário de Brasília), somando todo o período", altura=4.6)
    cmap = LinearSegmentedColormap.from_list("azul", ["#f3f2ff", "#b9b3fd", AZUL, "#1a1270"])
    im = ax.imshow(mc["valores"], aspect="auto", cmap=cmap)
    ax.set_yticks(range(7), mc["dias"]); ax.set_xticks(range(0, 24, 2), [f"{h:02d}h" for h in range(0, 24, 2)])
    ax.grid(False)
    for i in range(7):
        for h in range(24):
            v = mc["valores"][i][h]
            if v >= 4:
                ax.text(h, i, v, ha="center", va="center", fontsize=7.5, color="white" if v > max(map(max, mc["valores"])) * 0.55 else TINTA)
    cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.01); cb.set_label("visualizações", color=TINTA2); cb.outline.set_visible(False)
    salvar(fig, "13-mapa-calor-dia-hora", "Dias e horários de maior acesso", "Visualizações por dia da semana e hora.", "visualizações", periodo, WA, extr,
           pub + " Os números aparecem nos horários com 4 ou mais visualizações.")

    # 15. Requisições HTTP (24h)
    rq = c["requisicoes_24h"]
    if rq["total"]:
        j = m["janela_requisicoes_24h"]
        per = f"{dt.datetime.fromisoformat(j['inicio_utc'].replace('Z','+00:00')).astimezone().strftime('%d/%m %H:%M')} a {dt.datetime.fromisoformat(j['fim_utc'].replace('Z','+00:00')).astimezone().strftime('%d/%m %H:%M')} (24 h)"
        fig, axs = plt.subplots(1, 2, figsize=(12, 4.8))
        fig.subplots_adjust(top=0.78, bottom=0.2, left=0.2, right=0.97, wspace=0.85)
        fig.text(0.02, 0.95, f"Requisições HTTP nas últimas 24 horas: {rq['total']}", fontsize=15, fontweight="bold", color=TINTA, va="top")
        fig.text(0.02, 0.885, "Requisições incluem robôs, arquivos e imagens — NÃO equivalem a visitas", fontsize=10, color=TINTA2, va="top")
        t = rq["por_tipo"]; b = rq["por_categoria_robo"]
        barras_h(axs[0], [x["tipo"][:34] for x in t], [x["requisicoes"] for x in t]); axs[0].set_title("Por tipo de recurso", loc="left", color=TINTA)
        barras_h(axs[1], [x["categoria"][:34] for x in b], [x["requisicoes"] for x in b], cor=LARANJA); axs[1].set_title("Por classificação de robô (Vercel)", loc="left", color=TINTA)
        for a in axs: a.tick_params(axis="y", labelsize=8)
        salvar(fig, "15-requisicoes-http-24h", "Requisições HTTP (24 h)", "Distribuição das requisições recebidas pela borda da Vercel.", "requisições", per,
               "Vercel Observability (plano gratuito)", extr, "Histórico maior e códigos HTTP exigem Observability Plus (não contratado).")

    # 18. GitHub
    g = c["github"]
    if isinstance(g["views"], dict) and isinstance(g["clones"], dict):
        fig, ax = fig_base("Repositório GitHub — visualizações e clonagens (14 dias)", f"Visualizações: {g['views']['count']} ({g['views']['uniques']} visitante) · Clonagens: {g['clones']['count']} ({g['clones']['uniques']} únicos)", altura=4.4)
        dv = [dt.date.fromisoformat(x["timestamp"][:10]) for x in g["views"]["views"]]
        dc = [dt.date.fromisoformat(x["timestamp"][:10]) for x in g["clones"]["clones"]]
        ax.bar([d - dt.timedelta(hours=5) for d in dv], [x["count"] for x in g["views"]["views"]], width=0.4, color=AZUL, label="Visualizações")
        ax.bar([d + dt.timedelta(hours=5) for d in dc], [x["count"] for x in g["clones"]["clones"]], width=0.4, color=LARANJA, label="Clonagens")
        ax.legend(frameon=False); ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d/%m"))
        salvar(fig, "18-github-trafego", "Tráfego do repositório GitHub", "Métricas nativas de tráfego do GitHub (janela fixa de 14 dias, dias em UTC).",
               "visualizações / clonagens", f"{dv[0].strftime('%d/%m/%Y')} a {dv[-1].strftime('%d/%m/%Y')}", "GitHub REST API (traffic)", extr,
               "Não somar ao tráfego do site. Clonagens incluem automações (ex.: integração com a Vercel).")

    # 19. Páginas institucionais
    inst = [p for p in pg if p["rota"] in ("/sobre", "/programacao", "/ingressos", "/patrocinadores", "/galeria", "/duvidas", "/contato")]
    fig, ax = fig_base("Páginas sobre o evento: visualizações e visitantes", "Comparação entre as páginas do site (exceto página inicial e blog)", altura=4.8)
    x = range(len(inst))
    ax.bar([i - 0.2 for i in x], [p["visualizacoes"] for p in inst], width=0.38, color=AZUL, label="Visualizações")
    ax.bar([i + 0.2 for i in x], [p["visitantes_unicos"] for p in inst], width=0.38, color=LARANJA, label="Visitantes")
    for i, p in enumerate(inst):
        ax.text(i - 0.2, p["visualizacoes"], p["visualizacoes"], ha="center", va="bottom", fontsize=8.5, color=TINTA)
        ax.text(i + 0.2, p["visitantes_unicos"], p["visitantes_unicos"], ha="center", va="bottom", fontsize=8.5, color=TINTA)
    ax.set_xticks(list(x), [p["pagina"] for p in inst], fontsize=9)
    ax.legend(frameon=False); ax.grid(axis="x", visible=False)
    salvar(fig, "19-paginas-institucionais", "Páginas sobre o evento", "Visualizações e visitantes de cada página sobre o evento.", "visualizações / visitantes", periodo, WA, extr, pub)

    # Gráficos não gerados por falta de dados reais
    nao_gerado("14-campanhas-utm", "Principais campanhas", "Nenhum parâmetro UTM registrado no período (utmSource/utmMedium/utmCampaign vazios em 100% das visualizações).")
    nao_gerado("16-evolucao-erros", "Evolução de erros HTTP", "Códigos de status HTTP e histórico de requisições exigem Observability Plus (não contratado).")
    nao_gerado("17-funil-conversao", "Funil de conversão", "Não há eventos de conversão instrumentados (cliques em inscrição, envio de formulário); eventos personalizados exigem plano Pro.")
    nao_gerado("20-evolucao-interacoes", "Evolução das interações", "Nenhum evento de interação é coletado (Analytics só registra visualizações de página).")
    nao_gerado("12b-comparativo-pre-durante-pos", "Comparativo numérico pré/durante/pós-evento", "Pré-evento e evento sem dados (retenção de 31 dias expirada). Substituído pelo gráfico 12 de cobertura.")
    salvar_json(SAIDA / "indice.json", indice)
    log.info(f"Gráficos gerados: {sum(1 for i in indice if i['gerado'])}; não gerados (sem dados): {sum(1 for i in indice if not i['gerado'])}")
    return indice


if __name__ == "__main__":
    gerar()
