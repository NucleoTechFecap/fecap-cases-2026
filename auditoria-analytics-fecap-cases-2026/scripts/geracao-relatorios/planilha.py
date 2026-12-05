"""Gera planilhas/analytics-fecap-cases-2026.xlsx a partir do consolidado.json.

Totais e participações usam fórmulas do Excel (recalculadas ao abrir); a aba "Qualidade dos dados"
traz os valores esperados calculados em Python para conferência independente.
"""
from __future__ import annotations

import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import RAIZ_AUDITORIA, configurar_log, ler_json  # noqa: E402
import textos as T  # noqa: E402

AZUL, TINTA, PAPEL, LARANJA = "392BFA", "062F68", "FAF9F6", "FF4B23"
H = Font(bold=True, color="FFFFFF")
FILL_H = PatternFill("solid", fgColor=TINTA)
FILL_ND = PatternFill("solid", fgColor="FFF4E5")
FINO = Side(style="thin", color="DDDDDD")
log = configurar_log("planilha")
ND = "Indisponível"


def aba(wb, nome, titulo, nota, cabec, linhas, larguras=None, tabela=True, total=None, pct_col=None):
    ws = wb.create_sheet(nome[:31])
    ws["A1"] = titulo; ws["A1"].font = Font(bold=True, size=14, color=TINTA)
    ws["A2"] = nota; ws["A2"].font = Font(italic=True, size=9, color="5B6477")
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max(len(cabec), 4))
    ws.row_dimensions[2].height = 15 * max(1, len(nota) // 110 + 1)
    r0 = 4
    for j, c in enumerate(cabec, 1):
        cell = ws.cell(r0, j, c); cell.font = H; cell.fill = FILL_H
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    for i, linha in enumerate(linhas, r0 + 1):
        for j, v in enumerate(linha, 1):
            cell = ws.cell(i, j, ND if v is None else v)
            cell.border = Border(bottom=FINO)
            if v is None or (isinstance(v, str) and v.startswith(("Indisponível", "Não coletad", "Não calculável"))):
                cell.fill = FILL_ND
            if isinstance(v, float):
                cell.number_format = "0.00"
    n = len(linhas)
    if pct_col and total and n:
        # Participação % por fórmula: valor da linha / soma da coluna de valores.
        vcol = get_column_letter(total)
        for i in range(r0 + 1, r0 + 1 + n):
            c = ws.cell(i, pct_col, f"={vcol}{i}/SUM(${vcol}${r0+1}:${vcol}${r0+n})")
            c.number_format = "0.0%"
    if tabela and n:
        ref = f"A{r0}:{get_column_letter(len(cabec))}{r0+n}"
        t = Table(displayName="t_" + "".join(ch for ch in nome if ch.isalnum())[:20], ref=ref)
        t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
        ws.add_table(t)
    if total and n:
        tr = r0 + n + 1
        ws.cell(tr, 1, "Total (fórmula)").font = Font(bold=True)
        col = get_column_letter(total)
        ws.cell(tr, total, f"=SUM({col}{r0+1}:{col}{r0+n})").font = Font(bold=True)
    for j, w in enumerate(larguras or [24] * len(cabec), 1):
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = ws.cell(r0 + 1, 1)
    return ws, r0, n


def gerar() -> Path:
    c = ler_json(RAIZ_AUDITORIA / "dados" / "consolidados" / "consolidado.json")
    m, k = c["meta"], c["kpis"]
    per = f"{m['janela_inicio_local']} a {m['janela_fim_local']} ({m['dias_cobertos']} dias, {m['fuso']})"
    fonte = f"Fonte: Vercel Web Analytics (API oficial). Período: {per}. Extração: {m['coleta_vercel_em']} UTC. Páginas públicas (exclui /admin*)."
    wb = Workbook(); wb.remove(wb.active)

    # Resumo executivo
    ws = wb.create_sheet("Resumo executivo")
    ws["A1"] = "Auditoria de Acessos — FECAP Cases 2026 · NúcleoTech FECAP"; ws["A1"].font = Font(bold=True, size=16, color=TINTA)
    linhas = [
        ("Período com dados de visitação", per),
        ("Período solicitado (lançamento → hoje)", f"{m['periodo_solicitado']['inicio']} a {m['periodo_solicitado']['fim']}"),
        ("Evento", f"{m['evento']['inicio']} a {m['evento']['fim']} — sem dados de visitação (retenção expirada)"),
        ("Visualizações de páginas públicas", k["visualizacoes_paginas_publicas"]),
        ("Visitantes únicos (período, definição Vercel)", k["visitantes_unicos_paginas_publicas"]),
        ("Média diária de visualizações", k["media_diaria_visualizacoes"]),
        ("Dia com mais visualizações", f"{k['dia_maior_visualizacao']['data']} ({k['dia_maior_visualizacao']['visualizacoes']})"),
        ("Página mais acessada", f"{k['pagina_mais_acessada']['pagina']} ({k['pagina_mais_acessada']['visualizacoes']})"),
        ("Principal origem identificada", f"{k['principal_origem_identificada']['site_de_referencia']} ({k['principal_origem_identificada']['visualizacoes']})"),
        ("Dispositivo predominante", f"{k['dispositivo_predominante']['categoria']} ({k['dispositivo_predominante']['participacao_pct']}%)"),
        ("País predominante", f"{k['pais_predominante']['categoria']} ({k['pais_predominante']['participacao_pct']}%)"),
        ("Artigos publicados no blog", c["blog"]["artigos_publicados"]),
        ("Sessões", "Indisponível por limitação técnica"),
        ("Conversões", "Não coletada historicamente"),
        ("Commit auditado", m["commit_auditado"]),
    ]
    for i, (a, b) in enumerate(linhas, 3):
        ws.cell(i, 1, a).font = Font(bold=True, color=TINTA); ws.cell(i, 2, b)
        if isinstance(b, str) and b.startswith(("Indisponível", "Não coletada")):
            ws.cell(i, 2).fill = FILL_ND
    ws.cell(len(linhas) + 4, 1, "Atenção: os números cobrem apenas 30 dias pós-evento. Não representam o alcance total da plataforma.").font = Font(bold=True, color=LARANJA)
    ws.column_dimensions["A"].width = 46; ws.column_dimensions["B"].width = 70

    # Indicadores gerais
    ind = [
        ("Visualizações (páginas públicas)", k["visualizacoes_paginas_publicas"], "Observado", "Vercel WA", "Disponível e verificada"),
        ("Visitantes únicos (páginas públicas, período)", k["visitantes_unicos_paginas_publicas"], "Observado", "Vercel WA", "Disponível e verificada"),
        ("Visualizações (todas as rotas, inclui /admin)", k["visualizacoes_todas_rotas"], "Observado", "Vercel WA", "Disponível e verificada"),
        ("Visualizações administrativas (/admin*)", k["visualizacoes_admin"], "Observado", "Vercel WA", "Disponível e verificada"),
        ("Visitantes únicos administrativos", k["visitantes_unicos_admin"], "Observado", "Vercel WA", "Disponível e verificada"),
        ("Média diária de visualizações", k["media_diaria_visualizacoes"], "Calculado: visualizações / 30 dias", "Vercel WA", "Disponível e verificada"),
        ("Média dos visitantes únicos diários", k["media_diaria_visitantes_unicos_do_dia"], "Calculado: soma dos visitantes do dia / 30 (não são pessoas distintas)", "Vercel WA", "Disponível e verificada"),
        ("Visualizações por visitante", k["visualizacoes_por_visitante"], "Calculado: visualizações / visitantes do período", "Vercel WA", "Disponível e verificada"),
        ("Dias sem nenhuma visualização", k["dias_com_zero_visualizacoes"], "Observado", "Vercel WA", "Disponível e verificada"),
        ("Países distintos", k["paises_distintos"], "Observado", "Vercel WA", "Disponível e verificada"),
        ("Requisições HTTP (últimas 24 h)", k["requisicoes_http_24h"], "Observado (não equivale a visitas)", "Vercel Observability", "Parcialmente disponível"),
        ("Sessões", None, "—", "—", "Indisponível por limitação técnica"),
        ("Novos / recorrentes", None, "—", "—", "Indisponível por limitação técnica"),
        ("Taxa de rejeição", None, "—", "Painel Vercel (manual)", "Parcialmente disponível"),
        ("Tempo médio de permanência", None, "—", "—", "Indisponível por limitação técnica"),
        ("Eventos / cliques / conversões", None, "—", "—", "Não coletada historicamente"),
        ("Taxa de conversão", "Não calculável", "Denominador e numerador indisponíveis", "—", "Não coletada historicamente"),
    ]
    aba(wb, "Indicadores gerais", "Indicadores gerais", fonte, ["Indicador", "Valor", "Tipo / fórmula", "Fonte", "Situação"], ind, [44, 14, 52, 22, 32])

    # Diário (views + visitantes)
    di = [(d["data"], d["dia_semana"], d["visualizacoes"], d["visitantes_unicos_do_dia"], d["visualizacoes_admin_excluidas"]) for d in c["diario"]]
    ws, r0, n = aba(wb, "Visualizações diárias", "Visualizações por dia (horário de Brasília)", fonte,
                    ["Data", "Dia", "Visualizações", "Visitantes únicos do dia", "Visualizações /admin (excluídas)"], di, [14, 8, 14, 24, 30], total=3)
    ch = BarChart(); ch.title = "Visualizações por dia"; ch.y_axis.title = "visualizações"; ch.height, ch.width = 8, 22
    ch.add_data(Reference(ws, min_col=3, min_row=r0, max_row=r0 + n), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=r0 + 1, max_row=r0 + n)); ch.legend = None
    ws.add_chart(ch, "G4")
    aba(wb, "Visitantes diários", "Visitantes únicos por dia", fonte + " A soma da coluna NÃO representa pessoas distintas; o total do período é "
        f"{k['visitantes_unicos_paginas_publicas']} (consulta própria).", ["Data", "Dia", "Visitantes únicos do dia"],
        [(d["data"], d["dia_semana"], d["visitantes_unicos_do_dia"]) for d in c["diario"]], [14, 8, 24])
    aba(wb, "Dados semanais", "Semanas (segunda a domingo)", fonte + " Visitantes semanais vêm de consulta própria por semana (não somáveis).",
        ["Semana", "Início", "Fim", "Dias cobertos", "Semana completa?", "Visualizações (série diária)", "Visitantes únicos da semana", "Visualizações (consulta agregada da API)"],
        [(s["rotulo"], s["inicio"], s["fim"], s["dias_cobertos"], "Sim" if s["periodo_completo"] else "Não (parcial)", s["visualizacoes"], s["visitantes_unicos"], s["visualizacoes_consulta_agregada"]) for s in c["semanal"]],
        [14, 12, 12, 12, 16, 22, 24, 30], total=6)
    aba(wb, "Dados mensais", "Meses (parciais)", fonte, ["Mês", "Início", "Fim", "Dias cobertos", "Mês completo?", "Visualizações", "Visitantes únicos do mês", "Visualizações (consulta agregada)"],
        [(x["rotulo"], x["inicio"], x["fim"], x["dias_cobertos"], "Sim" if x["periodo_completo"] else "Não (parcial)", x["visualizacoes"], x["visitantes_unicos"], x["visualizacoes_consulta_agregada"]) for x in c["mensal"]],
        [10, 12, 12, 12, 16, 14, 24, 30], total=6)

    # Páginas
    pg = c["paginas"]
    ws, r0, n = aba(wb, "Páginas", "Páginas públicas por visualizações", fonte + " Variações de URL agrupadas pela rota do Next.js; domínio com/sem www unificado pela Vercel.",
                    ["Rota", "Página", "Visualizações", "Visitantes únicos", "Participação %", "Média diária", "1º dia com acesso", "Último dia com acesso",
                     "Dia de maior movimento", "Principais origens", "Computador", "Celular", "Taxa de rejeição", "Tempo médio"],
                    [(p["rota"], p["pagina"], p["visualizacoes"], p["visitantes_unicos"], None, p["media_diaria"], p["primeiro_dia_com_acesso_na_janela"],
                      p["ultimo_dia_com_acesso_na_janela"], p["dia_de_maior_movimento"], p["principais_origens"], p["computador"], p["celular"],
                      p["taxa_rejeicao"], p["tempo_medio_permanencia"]) for p in pg],
                    [16, 24, 13, 13, 12, 11, 14, 14, 18, 40, 11, 9, 26, 26], total=3, pct_col=5)
    ch = BarChart(); ch.type = "bar"; ch.title = "Visualizações por página"; ch.height, ch.width = 9, 18; ch.legend = None
    ch.add_data(Reference(ws, min_col=3, min_row=r0, max_row=r0 + n), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=2, min_row=r0 + 1, max_row=r0 + n)); ch.y_axis.scaling.orientation = "minMax"; ch.x_axis.scaling.orientation = "maxMin"
    ws.add_chart(ch, f"A{r0 + n + 4}")
    aba(wb, "Rotas administrativas", "Rotas administrativas (uso interno — fora dos indicadores públicos)", fonte.replace(" Páginas públicas (exclui /admin*).", ""),
        ["Rota", "Visualizações", "Visitantes únicos"], [(a["rota"], a["visualizacoes"], a["visitantes_unicos"]) for a in c["rotas_administrativas"]], [34, 14, 16], total=2)

    b = c["blog"]
    ws, r0, n = aba(wb, "Blog", f"Blog — {b['artigos_publicados']} artigos publicados; {b['artigos_com_visualizacao_na_janela']} com visualização na janela",
                    fonte + f" Página /blog: {b['visualizacoes_pagina_blog']} visualizações. Blog = {b['participacao_blog_no_trafego_pct']}% do tráfego público. Títulos via Supabase (publicações no ar).",
                    ["Título", "Slug", "Publicado em", "Visualizações", "Visitantes únicos", "Participação no blog %"],
                    [(a["titulo"], a["slug"], a["publicado_em"], a["visualizacoes"], a["visitantes_unicos"], None) for a in c["artigos"]],
                    [70, 40, 13, 13, 15, 20], total=4, pct_col=6)

    for nome, chave, tit in (("Dispositivos", "dispositivos", "Tipo de dispositivo"), ("Navegadores", "navegadores", "Navegadores"),
                             ("Sistemas operacionais", "sistemas", "Sistemas operacionais"), ("Países", "paises", "Países")):
        nota = fonte + (" Cidades/regiões indisponíveis (API expõe só país). Países com < 3 visitantes agregados em 'Outros' (LGPD)." if chave == "paises" else "")
        aba(wb, nome, tit, nota, ["Categoria", "Código da fonte", "Visualizações", "Visitantes únicos", "Participação %"],
            [(x["categoria"], x["codigo"], x["visualizacoes"], x["visitantes_unicos"], None) for x in c[chave]], [44, 16, 14, 16, 14], total=3, pct_col=5)

    aba(wb, "Origem do tráfego", "Sites de referência e canais", fonte + " 'Direto' inclui apps (WhatsApp, Instagram), QR Codes e e-mail — não atribuível. Visitantes por canal = soma por origem.",
        ["Site de referência", "Canal", "Origem", "Visualizações", "Visitantes únicos", "Participação %"],
        [(r["site_de_referencia"], r["canal"], r["origem"], r["visualizacoes"], r["visitantes_unicos"], None) for r in c["referencias"]], [26, 40, 34, 14, 16, 14], total=4, pct_col=6)
    utm_linhas = [(dim, val, n) for dim, g in c["utm"].items() for val, n in g.items()] or [("utm_source / medium / campaign / content / term", "Nenhum valor registrado", "Não coletada historicamente")]
    aba(wb, "Campanhas UTM", "Campanhas UTM", fonte + " 100% das visualizações sem parâmetros UTM.", ["Parâmetro", "Valor", "Visualizações"], utm_linhas, [44, 30, 26])
    aba(wb, "Conversões", "Conversões", "Nenhum evento de conversão é instrumentado no site; eventos personalizados exigem plano Pro.",
        ["Conversão", "Valor", "Situação"], [("Cliques em ingressos/inscrição", None, "Não coletada historicamente"), ("Inscrições confirmadas", None, "Não aplicável (plataforma externa)"),
                                            ("Formulários de contato enviados", None, "Indisponível por falta de autorização"), ("Downloads", None, "Não coletada historicamente"),
                                            ("Taxa de conversão", "Não calculável", "Não coletada historicamente")], [40, 18, 40])
    rq = c["requisicoes_24h"]
    j = m["janela_requisicoes_24h"]
    nota_rq = f"Fonte: Vercel Observability (gratuito). Janela: {j['inicio_utc']} a {j['fim_utc']} (24 h). Requisições NÃO equivalem a visitas. Códigos HTTP exigem Observability Plus."
    ws, r0, n = aba(wb, "Requisições HTTP", "Requisições HTTP nas últimas 24 horas", nota_rq, ["Agrupamento", "Categoria", "Requisições", "Participação %"],
                    [("Tipo de recurso", x["tipo"], x["requisicoes"], None) for x in rq["por_tipo"]], [22, 44, 14, 14], total=3, pct_col=4)
    r = r0 + n + 3
    for x in rq["por_categoria_robo"]:
        ws.cell(r, 1, "Classificação de robô"); ws.cell(r, 2, x["categoria"]); ws.cell(r, 3, x["requisicoes"]); r += 1
    for x in rq["por_hostname"]:
        ws.cell(r, 1, "Domínio"); ws.cell(r, 2, x["hostname"]); ws.cell(r, 3, x["requisicoes"]); r += 1
    for lbl, v in (("Respostas 2xx/3xx/4xx/5xx", "Indisponível por limitação técnica (Observability Plus)"), ("Taxa de erro HTTP", "Não calculável")):
        ws.cell(r, 1, lbl); ws.cell(r, 2, v).fill = FILL_ND; r += 1

    g = c["github"]
    gl = [("Visualizações (14 dias)", g["views"]["count"]), ("Visitantes únicos (14 dias)", g["views"]["uniques"]), ("Clonagens (14 dias)", g["clones"]["count"]),
          ("Clonadores únicos (14 dias)", g["clones"]["uniques"]), ("Pull requests", len(g["pull_requests"])), ("Pull requests mesclados", sum(1 for p in g["pull_requests"] if p["state"] == "MERGED")),
          ("Contribuidores", g["contribuidores"]), ("Commits na main", g["commits_main"]), ("Criado em", g["repo"]["createdAt"]), ("Último push", g["repo"]["pushedAt"]),
          ("Visibilidade", g["repo"]["visibility"]), ("Estrelas", g["repo"]["stargazerCount"]), ("Forks", g["repo"]["forkCount"])]
    gl += [(f"Referência: {x['referrer']}", x["count"]) for x in g["referrers"]] + [(f"Caminho: {x['title']}", x["count"]) for x in g["paths"]]
    gl += [(f"Dia {x['timestamp'][:10]} — visualizações / clonagens", f"{x['count']} / {next((y['count'] for y in g['clones']['clones'] if y['timestamp'] == x['timestamp']), 0)}") for x in g["views"]["views"]]
    aba(wb, "GitHub", "Repositório GitHub — NucleoTechFecap/fecap-cases-2026", "Fonte: GitHub REST API (traffic, janela fixa de 14 dias em UTC). NÃO somar ao tráfego do site.",
        ["Indicador", "Valor"], gl, [52, 30])
    aba(wb, "Comparativo do evento", "Pré-evento × evento × pós-evento", fonte + " Pré-evento e evento sem dados: não podem ser comparados.",
        ["Período", "Início", "Fim", "Dias no período", "Dias com dados", "Cobertura %", "Visualizações observadas", "Média diária", "Situação"],
        [(p["periodo"], p["inicio"], p["fim"], p["dias_no_periodo"], p["dias_com_dados"], p["cobertura_pct"], p["visualizacoes_observadas"], p["media_diaria_visualizacoes"], p["situacao"]) for p in c["periodos_evento"]],
        [18, 12, 12, 14, 14, 12, 22, 12, 52])
    mc = c["mapa_calor"]
    aba(wb, "Mapa de calor", "Visualizações por dia da semana × hora (Brasília)", fonte, ["Dia"] + [f"{h:02d}h" for h in range(24)],
        [[d] + mc["valores"][i] for i, d in enumerate(mc["dias"])], [8] + [6] * 24, tabela=False)

    # Qualidade dos dados
    q = [(v["verificacao"], str(v["esperado"]), str(v["obtido"]), "OK" if v["ok"] else "DIVERGENTE", v.get("nota", "")) for v in c["validacoes"]]
    q += [(f"Coleta Vercel: {kk}", "ok", vv, "OK" if vv.startswith("ok") else "LIMITAÇÃO", "") for kk, vv in c["status_coleta_vercel"].items()]
    aba(wb, "Qualidade dos dados", "Validações cruzadas e status de coleta", "Valores esperados calculados de forma independente pelos scripts de processamento.",
        ["Verificação", "Esperado", "Obtido", "Resultado", "Nota"], q, [70, 14, 50, 14, 60])
    aba(wb, "Métricas indisponíveis", "Métricas indisponíveis e como obtê-las", "Ausência de dados não significa ausência de acessos.",
        ["Métrica", "Classificação", "Motivo", "Como obter"], T.INDISPONIVEIS, [50, 34, 70, 70])
    aba(wb, "Dicionário de métricas", "Dicionário de métricas", "Definições usadas em todos os entregáveis.", ["Termo", "Definição"], T.GLOSSARIO, [40, 120])
    aba(wb, "Fontes de informação", "Fontes de informação", f"Coleta executada em {m['gerado_em']} UTC.", ["Fonte", "Acesso", "Cobertura", "Situação", "Observação"],
        [(f["fonte"], f["acesso"], f["cobertura"], f["status"], f["observacao"]) for f in T.FONTES], [34, 50, 40, 32, 70])

    for ws in wb.worksheets:
        ws.sheet_view.showGridLines = False
    wb.calculation.fullCalcOnLoad = True
    destino = RAIZ_AUDITORIA / "planilhas" / "analytics-fecap-cases-2026.xlsx"
    destino.parent.mkdir(parents=True, exist_ok=True)
    wb.save(destino)
    log.info(f"Planilha gerada: {destino.name} ({len(wb.worksheets)} abas)")
    return destino


if __name__ == "__main__":
    gerar()
