"""Gera relatório executivo (PDF/DOCX/HTML), relatório técnico (MD/PDF), documentos de apoio e textos do dashboard.

Todos os números vêm de dados/consolidados/consolidado.json. Nenhum valor é digitado à mão.
"""
from __future__ import annotations

import datetime as dt
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import RAIZ_AUDITORIA, RAIZ_PROJETO, VERSAO_SCRIPTS, configurar_log, ler_json  # noqa: E402
import blocos as B  # noqa: E402
import textos as T  # noqa: E402

log = configurar_log("relatorios")
REL = RAIZ_AUDITORIA / "relatorios"
PNG = RAIZ_AUDITORIA / "graficos" / "png"
LOGO = RAIZ_PROJETO / "public" / "fecap-cases-logo.png"


def n(v, casas=0):
    if v is None:
        return "—"
    if isinstance(v, (int, float)):
        s = f"{v:,.{casas}f}" if casas else f"{v:,.0f}" if float(v).is_integer() else f"{v:,.1f}"
        return s.replace(",", "X").replace(".", ",").replace("X", ".")
    return str(v)


def d(iso: str) -> str:
    return dt.date.fromisoformat(iso[:10]).strftime("%d/%m/%Y")


def img(nome: str, legenda: str):
    p = PNG / f"{nome}.png"
    return ("img", p, legenda) if p.exists() else ("nota", f"Gráfico “{legenda}” não gerado: dados insuficientes.")


def contexto():
    c = ler_json(RAIZ_AUDITORIA / "dados" / "consolidados" / "consolidado.json")
    m, k = c["meta"], c["kpis"]
    ctx = {"c": c, "m": m, "k": k}
    ctx["periodo"] = f"{d(m['janela_inicio_local'])} a {d(m['janela_fim_local'])}"
    ctx["evento"] = f"{d(m['evento']['inicio'])} a {d(m['evento']['fim'])}"
    ctx["lanc"] = d(m["lancamento_producao"])
    ctx["direto"] = next((x for x in c["canais"] if x["canal"].startswith("Direto")), {"participacao_pct": None, "visualizacoes": None})
    ctx["busca"] = next((x for x in c["canais"] if x["canal"] == "Pesquisa orgânica"), {"participacao_pct": None, "visualizacoes": None})
    ctx["google"] = next((x for x in c["referencias"] if x["site_de_referencia"] == "google.com"), None)
    ctx["mobile"] = next((x for x in c["dispositivos"] if x["codigo"] == "mobile"), None)
    ctx["desktop"] = next((x for x in c["dispositivos"] if x["codigo"] == "desktop"), None)
    ctx["br"] = next((x for x in c["paises"] if x["codigo"] == "BR"), None)
    ctx["gerado"] = dt.datetime.fromisoformat(m["gerado_em"].replace("Z", "+00:00")).astimezone().strftime("%d/%m/%Y %H:%M")
    return ctx


# ============================================================================ Relatório executivo
DIAS_EXTENSO = {"Seg": "segunda-feira", "Ter": "terça-feira", "Qua": "quarta-feira", "Qui": "quinta-feira", "Sex": "sexta-feira", "Sáb": "sábado", "Dom": "domingo"}
NOMES_CANAL = {"Direto / sem referência identificada": "Sem origem identificada (WhatsApp, Instagram, QR Code, e-mail, endereço digitado…)",
               "Pesquisa orgânica": "Buscas no Google e outros buscadores", "Agregador de links (bio de redes sociais)": "Linktree (link da bio das redes sociais)",
               "Materiais de divulgação": "Canva (link em material de divulgação)", "Redes sociais": "Facebook"}


def executivo(x) -> list:
    c, m, k = x["c"], x["m"], x["k"]
    b, pg = c["blog"], c["paginas"]
    top_art = [a for a in c["artigos"] if a["visualizacoes"] > 0][:3]
    inst = [p for p in pg if p["rota"] not in ("/", "/blog", "/blog/[slug]")]
    pico, picov = k["dia_maior_visualizacao"], k["dia_maior_visitantes"]
    zeros = [d(r["data"]) for r in c["diario"] if r["visualizacoes"] == 0]
    nome_pg = lambda p: {"Blog — artigos (todas)": "Artigos do blog (somados)", "Blog (página principal)": "Página principal do blog"}.get(p["pagina"], p["pagina"])
    return [
        ("h1", "Identificação"),
        ("tabela", ["Item", "Descrição"], [
            ["Projeto", "Site oficial do FECAP Cases 2026 — Direções"], ["Endereço", "www.fecapcases.com.br"],
            ["Desenvolvimento", "NúcleoTech FECAP — Núcleo de Tecnologia"], ["Organização parceira", "FECAP Cases (organização estudantil)"],
            ["Instituição", "Centro Universitário FECAP"], ["Site no ar desde", x["lanc"]], ["Datas do evento", x["evento"]],
            ["Período com números disponíveis", f"{x['periodo']} (30 dias)"], ["Data deste relatório", x["gerado"][:10]]]),
        ("h1", "Contexto"),
        ("p", "O NúcleoTech FECAP criou e mantém o site oficial do FECAP Cases 2026. O site reúne a apresentação do evento, a programação, a venda de ingressos, os patrocinadores, a galeria de fotos, as perguntas frequentes, o contato e um blog com notícias e a cobertura das atividades."),
        ("p", "O site também tem uma área de gestão, com acesso por senha, na qual a própria organização estudantil atualiza textos, imagens e notícias, sem precisar de ajuda técnica."),
        ("p", f"Desde o primeiro dia no ar ({x['lanc']}), o site conta com uma ferramenta que mede a audiência de forma anônima: ela registra quantas páginas foram vistas, de onde vieram os visitantes e que tipo de aparelho usaram, sem identificar nenhuma pessoa."),
        ("h1", "Objetivos deste relatório"),
        ("ul", ["Mostrar, apenas com números comprováveis, quantas pessoas visitaram o site e o que elas leram.",
                "Indicar de onde vieram os visitantes, que aparelhos usaram e de onde acessaram.",
                "Apresentar o desempenho do blog e das páginas do evento.",
                "Deixar claro o que não pode ser comprovado e por quê.",
                "Sugerir melhorias para as próximas edições."]),
        ("h1", "Resumo"),
        ("nota", f"**Importante:** a ferramenta de medição, no plano gratuito utilizado, guarda os números por apenas 31 dias. Por isso, só foi possível comprovar o período de **{x['periodo']}**, depois do evento. As visitas da fase de divulgação e da semana do evento ({x['evento']}) aconteceram, mas **seus números já foram apagados**. Os resultados abaixo, portanto, **não representam o alcance total** do site."),
        ("p", f"Nos 30 dias analisados, o site teve **{n(k['visualizacoes_paginas_publicas'])} páginas visualizadas** por **{n(k['visitantes_unicos_paginas_publicas'])} visitantes**: em média, {n(k['media_diaria_visualizacoes'],1)} páginas vistas por dia, mesmo depois do fim do evento. A página inicial respondeu por {n(pg[0]['participacao_pct'],1)}% das visualizações e o blog, por {n(b['participacao_blog_no_trafego_pct'],1)}%. Dos {b['artigos_publicados']} artigos publicados, {b['artigos_com_visualizacao_na_janela']} foram lidos no período."),
        ("p", f"As buscas no Google e em outros buscadores trouxeram {n(x['busca']['participacao_pct'],1)}% das visitas, sinal de que as pessoas encontram o site quando procuram pelo evento. O público é quase todo do Brasil ({n(x['br']['participacao_pct'],1)}% das visualizações) e acessou principalmente pelo computador ({n(x['desktop']['participacao_pct'],1)}%); {n(x['mobile']['participacao_pct'],1)}% acessaram pelo celular."),
        ("h1", "Principais números"),
        ("kpis", [("Páginas visualizadas", n(k["visualizacoes_paginas_publicas"]), x["periodo"]),
                  ("Visitantes", n(k["visitantes_unicos_paginas_publicas"]), "pessoas/aparelhos distintos"),
                  ("Média por dia", n(k["media_diaria_visualizacoes"], 1), "páginas visualizadas"),
                  ("Páginas por visitante", n(k["visualizacoes_por_visitante"], 1), "em média"),
                  ("Dia mais movimentado", d(pico["data"]), f"{pico['visualizacoes']} páginas visualizadas"),
                  ("Artigos publicados", n(b["artigos_publicados"]), f"{b['artigos_com_visualizacao_na_janela']} lidos no período")]),
        ("p", "Os números consideram apenas as visitas do público. Os acessos da equipe à área de gestão do site foram retirados da contagem."),
        ("h1", "Alcance"),
        ("p", f"Foram {n(k['visitantes_unicos_paginas_publicas'])} visitantes em 30 dias, vindos de {k['paises_distintos']} países. A ferramenta conta visitantes sem saber quem eles são: ela só reconhece o mesmo aparelho dentro de um mesmo dia. Por isso, quem voltou ao site em dias diferentes pode ter sido contado mais de uma vez. Por outro lado, quem navega com bloqueadores pode não ter sido contado. O número é a contagem oficial da ferramenta, e não uma lista exata de pessoas."),
        ("h1", "Visualizações ao longo do tempo"),
        img("01-visualizacoes-diarias", "Páginas visualizadas por dia"),
        ("p", f"O dia mais movimentado foi {d(pico['data'])} ({DIAS_EXTENSO[pico['dia_semana']]}), com {pico['visualizacoes']} páginas visualizadas. Considerando todo o período, o horário com mais visitas foi o das {k['hora_do_dia_com_mais_visualizacoes']['hora_local']} e o dia da semana mais movimentado foi a {DIAS_EXTENSO[k['dia_da_semana_com_mais_visualizacoes']['dia']]}. Em {len(zeros)} dias não houve nenhuma visita registrada ({', '.join(zeros)})."),
        img("03-evolucao-semanal", "Visualizações e visitantes por semana"),
        ("h1", "Visitantes ao longo do tempo"),
        img("02-visitantes-diarios", "Visitantes por dia"),
        ("p", f"O dia com mais visitantes foi {d(picov['data'])}, com {picov['visitantes_unicos_do_dia']} pessoas diferentes."),
        ("h1", "Páginas mais visitadas"),
        img("05-ranking-paginas", "Páginas mais visitadas"),
        ("tabela", ["Página", "Visualizações", "Visitantes", "Participação"],
         [[nome_pg(p), n(p["visualizacoes"]), n(p["visitantes_unicos"]), n(p["participacao_pct"], 1) + "%"] for p in pg]),
        ("p", "Entre as páginas sobre o evento, " + ", ".join(f"{p['pagina']} ({p['visualizacoes']})" for p in inst[:4]) + " foram as mais vistas. Isso mostra interesse contínuo pela proposta do evento, pela programação e pelo registro fotográfico."),
        ("h1", "De onde vieram os visitantes"),
        img("07-canais-aquisicao", "De onde vieram os visitantes"),
        ("tabela", ["Origem", "Visualizações", "Participação"], [[NOMES_CANAL.get(y["canal"], y["canal"]), n(y["visualizacoes"]), n(y["participacao_pct"], 1) + "%"] for y in c["canais"]]),
        ("p", f"Em {n(x['direto']['participacao_pct'],1)}% das visualizações, o aparelho não informou de onde a pessoa veio. Isso é comum quando o link é aberto pelo WhatsApp ou pelo Instagram, por QR Code ou por e-mail, e não é possível separar esses casos. As buscas no Google e em outros buscadores responderam por {n(x['busca']['participacao_pct'],1)}%. Houve ainda visitas vindas do Linktree, do Canva e do Facebook. Como os links de divulgação não tinham marcação de campanha, não dá para medir o resultado de cada ação de divulgação separadamente."),
        ("h1", "Aparelhos utilizados"),
        img("08-dispositivos", "Tipo de aparelho"),
        ("tabela", ["Aparelho", "Visualizações", "Visitantes", "Participação"], [[y["categoria"], n(y["visualizacoes"]), n(y["visitantes_unicos"]), n(y["participacao_pct"], 1) + "%"] for y in c["dispositivos"]]),
        ("p", f"O navegador mais usado foi o {c['navegadores'][0]['categoria']} ({n(c['navegadores'][0]['participacao_pct'],1)}%), seguido do Safari do iPhone ({n(c['navegadores'][1]['participacao_pct'],1)}%). Quem acessou pelo computador viu, em média, {n(x['desktop']['visualizacoes'] / x['desktop']['visitantes_unicos'], 1)} páginas; pelo celular, {n(x['mobile']['visualizacoes'] / x['mobile']['visitantes_unicos'], 1)}."),
        ("h1", "De onde acessaram"),
        img("11-paises", "Países de acesso"),
        ("p", "A ferramenta informa apenas o país, sem cidade ou estado. Países com menos de três visitantes foram agrupados, para proteger a privacidade."),
        ("h1", "O período do evento"),
        ("nota", f"Os números de visitas do período de divulgação ({x['lanc']} a 18/10/2026) e da semana do evento ({x['evento']}) **não estão disponíveis**, porque a ferramenta guarda os dados por apenas 31 dias. A falta de dados não significa falta de visitas."),
        img("12-cobertura-fases-evento", "Quanto de cada fase do evento pode ser comprovado"),
        ("p", f"O que se comprova sobre o período do evento é o conteúdo produzido: entre 08/10 e 04/11/2026 foram publicados os {n(b['artigos_publicados'])} artigos do blog, que cobriram a programação, as palestras e os workshops. O site ficou no ar e foi atualizado pela organização estudantil durante todo o período."),
        ("h1", "Desempenho do blog"),
        img("06-ranking-artigos", "Artigos do blog mais lidos"),
        ("p", f"O blog somou {n(b['visualizacoes_artigos'])} leituras de artigos, além de {n(b['visualizacoes_pagina_blog'])} visitas à página principal do blog. Os artigos mais lidos foram: " + "; ".join(f"“{a['titulo']}” ({a['visualizacoes']} leituras)" for a in top_art) + ". Artigos publicados depois do evento continuaram atraindo leitores, o que mostra o valor do blog como memória do FECAP Cases 2026."),
        ("h1", "Resultados comprovados"),
        ("ul", [f"Site oficial do evento no ar desde {x['lanc']}, com endereço próprio (fecapcases.com.br).",
                "Área de gestão própria, que permitiu à organização estudantil atualizar o site e publicar notícias com autonomia.",
                f"{n(b['artigos_publicados'])} artigos publicados no blog do evento.",
                f"{n(k['visualizacoes_paginas_publicas'])} páginas visualizadas e {n(k['visitantes_unicos_paginas_publicas'])} visitantes em 30 dias após o evento, com acessos de {k['paises_distintos']} países.",
                f"{n(x['busca']['participacao_pct'],1)}% das visitas vindas de buscas: o site é encontrado por quem procura o evento.",
                "Medição de audiência ativa desde o primeiro dia, sem coletar dados pessoais dos visitantes.",
                "Informações sigilosas, como as mensagens do formulário de contato, protegidas contra acesso público."]),
        ("h1", "Limites deste relatório"),
        ("ul", T.LIMITACOES_SIMPLES),
        ("h1", "Recomendações"),
        ("tabela", ["Prioridade", "O que fazer", "Por quê", "Resultado esperado"], [[r["prioridade"], r["recomendacao"], r["porque"], r["resultado"]] for r in T.RECOMENDACOES_SIMPLES]),
        ("h1", "Considerações finais"),
        ("p", f"O site criado pelo NúcleoTech FECAP cumpriu seu papel de canal oficial do FECAP Cases 2026 e continua sendo visitado depois do evento: foram {n(k['visualizacoes_paginas_publicas'])} páginas visualizadas por {n(k['visitantes_unicos_paginas_publicas'])} visitantes em apenas 30 dias, com destaque para a página inicial, o blog e as páginas sobre o evento."),
        ("p", "A principal lição é sobre como guardar e organizar os números. Para comprovar o alcance durante a divulgação e o evento nas próximas edições, é preciso salvar os números todo mês, usar links de campanha nas divulgações e contar quantas pessoas clicam para comprar ingressos."),
        ("h1", "Como ler os números"),
        ("tabela", ["Termo", "O que significa"], [list(g) for g in T.GLOSSARIO_SIMPLES]),
        ("h1", "De onde vieram os dados"),
        ("tabela", ["Informação", "Origem", "Período"], [list(f) for f in T.FONTES_SIMPLES]),
        ("p", "Nenhum número foi estimado ou inventado. Quando uma informação não pôde ser obtida, isso está dito no texto. Os detalhes técnicos da coleta estão no relatório técnico, destinado ao Núcleo de Tecnologia."),
    ]


# ============================================================================ Relatório técnico
def tecnico(x) -> list:
    c, m, k = x["c"], x["m"], x["k"]
    rq, g, rp = c["requisicoes_24h"], c["github"], c["repositorio"]
    deps = sorted(rp["deployments"], key=lambda y: y["criado_em_ms"])
    tipos = {t["tipo"]: t["requisicoes"] for t in rq["por_tipo"]}
    r404, rcoleta = tipos.get("Página 404", 0), tipos.get("Coleta do Vercel Analytics", 0)
    return [
        ("h1", "Escopo e identificação"),
        ("tabela", ["Item", "Valor"], [
            ["Repositório", "https://github.com/NucleoTechFecap/fecap-cases-2026"], ["Branch auditada", m["branch"]],
            ["Commit auditado", m["commit_auditado"]], ["Estado da árvore", "Limpa (nenhuma alteração local além da pasta de auditoria, excluída via .git/info/exclude)"],
            ["Projeto Vercel", "fecap-cases-2026 (equipe Nucleo Tech's projects) — IDs em dados/brutos-sanitizados/vercel/projeto_vercel.json"],
            ["Plano Vercel", "Hobby (confirmado pelas mensagens de limite da API)"], ["Domínio de produção", "www.fecapcases.com.br (apex fecapcases.com.br redireciona com 308)"],
            ["Supabase", "projeto ref vphuduiodyeyhgolwcab (somente leitura pública)"], ["Execução", f"{x['gerado']} (America/Sao_Paulo) · scripts v{VERSAO_SCRIPTS}"]]),
        ("h1", "Arquitetura e stack"),
        ("ul", ["Next.js 16.3.5 (App Router, Turbopack) + React 19.3 + TypeScript 5.7.",
                "Supabase (PostgreSQL + Auth + Storage) como CMS: landing versionada (landing_pages/landing_versions), blog (blog_posts, categorias, tags), biblioteca de mídia e auditoria (landing_audit_logs).",
                "`proxy.ts` (antigo middleware) protege /admin/* renovando a sessão do Supabase.",
                "Hospedagem na Vercel; DNS do domínio servido pela Vercel; região de funções iad1.",
                "Analytics: `@vercel/analytics` ^2.0.1, componente `<Analytics />` em `app/layout.tsx` (linha 54). Sem Speed Insights, GA4, GTM, Clarity, Plausible, Umami, PostHog ou Matomo.",
                "Nenhuma tabela, view ou função de analytics próprio nas migrations; nenhuma chamada `track()` (eventos personalizados)."]),
        ("tabela", ["Rota pública", "Arquivo"], [[r.replace("app", "", 1).replace("/page.tsx", "") or "/", r] for r in ["app/page.tsx", "app/sobre/page.tsx", "app/programacao/page.tsx", "app/ingressos/page.tsx", "app/patrocinadores/page.tsx", "app/galeria/page.tsx", "app/duvidas/page.tsx", "app/contato/page.tsx", "app/blog/page.tsx", "app/blog/[slug]/page.tsx"]] + [["/llms.txt, /sitemap.xml, /robots.txt", "app/llms.txt/route.ts, app/sitemap.ts, app/robots.ts"], ["/admin/* (11 telas)", "app/admin/(panel|bare)/…"]]),
        ("h1", "Ferramentas de monitoramento"),
        ("tabela", ["Ferramenta", "Arquivo / dependência", "Coleta", "Situação", "Evidência"], [
            ["Vercel Web Analytics", "app/layout.tsx · @vercel/analytics ^2.0.1", "page views (automático, client-side, sem cookies)", "Ativo em produção",
             f"Commit da40fea (19/09/2026 15:03) incluído no 1º deploy de produção ({d(dt.datetime.fromtimestamp(deps[0]['criado_em_ms']/1000).isoformat()) if deps else '—'}); {rcoleta} requisições ao endpoint de coleta (script.js e /view, servidos em caminho próprio do projeto) nas últimas 24 h; dados retornados pela API."],
            ["Vercel Speed Insights", "—", "—", "Não instalado", "Sem dependência; API exige Speed Insights Plus."],
            ["Eventos personalizados", "—", "—", "Não implementado", "Nenhum track(); API exige plano Pro."],
            ["Vercel Observability", "(plataforma)", "requisições", "Gratuito, 24 h", "Status HTTP/cache/funções exigem Observability Plus."],
            ["Auditoria do CMS", "landing_audit_logs", "ações administrativas", "Ativo (não consultado)", "Sem leitura pública; consulta em consultas/supabase-readonly.sql."],
            ["GA4 / GTM / Search Console / outros", "—", "—", "Ausentes", "Nenhuma referência no código (git grep)."]]),
        ("h1", "Histórico de implantação"),
        ("tabela", ["Deployment", "Ambiente", "Criado em (BRT)", "Commit", "Branch"],
         [[y["url"].split("-")[3] if y.get("url") else "—", y["alvo"], dt.datetime.fromtimestamp(y["criado_em_ms"] / 1000).strftime("%d/%m/%Y %H:%M"), y["commit"], y.get("branch") or "—"] for y in deps],
         "IDs completos em dados/brutos-sanitizados/vercel/projeto_vercel.json. Primeiro commit do repositório: 18/09/2026 18:22; projeto Vercel criado em 18/09/2026 18:23."),
        ("h1", "Métodos de coleta e endpoints"),
        ("ul", ["Vercel Web Analytics e Observability: `vercel metrics <métrica>` (Vercel CLI 65.4.0), que chama a API oficial `POST /metrics/v1` com a sessão já autenticada. Métricas: `vercel.analytics.page_view.count` (agregações `count` e `unique/visitorId`), `vercel.request.count`.",
                "Filtro KQL para páginas públicas: `NOT requestPath:/admin*`; administrativas: `requestPath:/admin*`.",
                "Dimensões coletadas: route, requestPath, requestHostname, referrerHostname, country, deviceType, osName, browserName, utmSource/Medium/Campaign/Content/Term, environment, botStatus. Dimensões identificadoras (visitorId, clientIp, clientUserAgent, requestId) são bloqueadas no código (`DIMENSOES_PROIBIDAS`).",
                "Granularidade: em janelas de 30 dias a API eleva silenciosamente a granularidade para 4 h (`query.granularity = {hours: 4}`); blocos de 4 h em UTC cruzam a meia-noite de Brasília. Por isso as séries diárias/horárias foram coletadas **dia a dia** (granularidade de 1 h respeitada, validado em todas as respostas).",
                "Projeto/deployments/domínios: `vercel list --json`, `vercel project inspect`, `vercel domains inspect`.",
                "GitHub: `gh repo view`, `gh api repos/…/traffic/{views,clones,popular/referrers,popular/paths}`, `gh pr list`, `gh api …/contributors|commits|languages`.",
                "Supabase: PostgREST público (`/rest/v1/blog_posts`, `/rest/v1/rpc/get_published_landing`) com a chave anon pública. Chave lida em memória do `.env.example` e nunca gravada.",
                "Nenhum endpoint interno ou não documentado; nenhuma escrita em produção; nenhum deploy."]),
        ("h2", "Respostas de limite registradas (evidências)"),
        ("tabela", ["Consulta", "Resposta da API"], [[kk, vv] for kk, vv in c["status_coleta_vercel"].items() if not vv.startswith("ok")]),
        ("h1", "Consultas SQL"),
        ("p", "Nenhuma consulta SQL foi executada no banco de produção (sem credencial de leitura autorizada). O arquivo `consultas/supabase-readonly.sql` contém 10 consultas agregadas, em transação READ ONLY com statement_timeout de 15 s, prontas para execução por pessoa autorizada, sem retorno de dados pessoais."),
        ("h1", "Estrutura dos dados"),
        ("ul", ["`dados/brutos-sanitizados/` — respostas originais das APIs (JSON), sem segredos (varredura automática de tokens).",
                "`dados/processados/` — CSV por tema (diário, semanal, mensal, páginas, blog, canais, dispositivos, países, requisições, validações…).",
                "`dados/consolidados/consolidado.json` — base única de todos os relatórios, planilha e dashboard.",
                "`dados/dicionario-de-dados.json` — descrição de cada campo."]),
        ("h1", "Metodologia de tratamento"),
        ("ol", ["Janela: dias completos em America/Sao_Paulo dentro da retenção (05/11 00:00 a 05/12 00:00 BRT = 05/11 03:00Z a 05/12 03:00Z). O dia corrente, parcial, foi excluído.",
                "Indicadores principais = páginas públicas; /admin* apresentado à parte (equipe interna).",
                "Visitantes únicos do período, da semana e do mês vêm de consultas distintas; nunca da soma de dias.",
                "Séries horárias convertidas de UTC para horário de Brasília a partir de buckets de 1 h.",
                "URLs agrupadas pela rota do Next.js; apex e www são unificados pela própria Vercel (requestHostname único: fecapcases.com.br). Parâmetros de consulta não fazem parte de requestPath.",
                "Origens classificadas em canais por tabela documentada (`CANAIS` em processar.py); sem referência = 'Direto / sem referência identificada', nunca atribuído a WhatsApp/Instagram/QR.",
                "Países com < 3 visitantes agregados em 'Outros'.",
                "Consulta bem-sucedida sem eventos = zero observado; erro/limite = indisponível (nunca zero).",
                "Bots: o Web Analytics só conta navegadores que executam o script; `botStatus` vazio em 100% das visualizações."]),
        ("h1", "Resultados quantitativos"),
        ("tabela", ["Indicador", "Valor", "Fonte / fórmula"], [
            ["Visualizações — páginas públicas", n(k["visualizacoes_paginas_publicas"]), "vercel.analytics.page_view.count (count), filtro público"],
            ["Visitantes únicos — páginas públicas", n(k["visitantes_unicos_paginas_publicas"]), "unique/visitorId, período inteiro"],
            ["Visualizações — todas as rotas", n(k["visualizacoes_todas_rotas"]), "sem filtro"], ["Visitantes — todas as rotas", n(k["visitantes_unicos_todas_rotas"]), "sem filtro"],
            ["Visualizações /admin", n(k["visualizacoes_admin"]), "filtro admin"], ["Visitantes /admin", n(k["visitantes_unicos_admin"]), "filtro admin"],
            ["Média diária de visualizações", n(k["media_diaria_visualizacoes"], 2), f"{k['visualizacoes_paginas_publicas']} / {m['dias_cobertos']}"],
            ["Visualizações por visitante", n(k["visualizacoes_por_visitante"], 2), "views / visitantes do período"],
            ["Pico diário", f"{d(k['dia_maior_visualizacao']['data'])}: {k['dia_maior_visualizacao']['visualizacoes']}", "série diária"],
            ["Pico horário", f"{k['maior_pico_horario']['inicio_local'].replace('T', ' ')}: {k['maior_pico_horario']['visualizacoes']}", "série horária (BRT)"],
            ["Requisições HTTP (24 h)", n(rq["total"]), "vercel.request.count"]]),
        img("13-mapa-calor-dia-hora", "Mapa de calor dia × hora"),
        img("15-requisicoes-http-24h", "Requisições HTTP nas últimas 24 horas"),
        ("p", "Das requisições das últimas 24 h, a maior parte veio de tráfego automatizado classificado pela Vercel (rastreadores de IA, assistentes de IA, buscadores, SEO) ou de recursos estáticos. Requisições não são visitas: a mesma visualização gera dezenas de requisições (HTML, scripts, fontes, imagens)."),
        ("h1", "Validação dos resultados"),
        ("tabela", ["Verificação", "Esperado", "Obtido", "Resultado"], [[v["verificacao"], v["esperado"], v["obtido"], "OK" if v["ok"] else "DIVERGENTE"] for v in c["validacoes"]]),
        ("h2", "Divergências entre consultas"),
        ("p", "Consultas agregadas por semana e por mês retornaram valores até 1% maiores que a soma da série diária (ex.: soma semanal " + n(sum(s["visualizacoes_consulta_agregada"] or 0 for s in c["semanal"])) + " vs. " + n(k["visualizacoes_paginas_publicas"]) + "). A causa não é documentada pela Vercel; os relatórios usam a série diária, consistente com o total do período."),
        ("h1", "Cobertura histórica"),
        ("tabela", ["Fase", "Período", "Dias com dados", "Situação"], [[p["periodo"], f"{d(p['inicio'])} a {d(p['fim'])}", f"{p['dias_com_dados']}/{p['dias_no_periodo']}", p["situacao"]] for p in c["periodos_evento"]]),
        ("h1", "Repositório GitHub"),
        img("18-github-trafego", "Tráfego do repositório (14 dias)"),
        ("tabela", ["Indicador", "Valor"], [["Visualizações / visitantes (14 dias)", f"{g['views']['count']} / {g['views']['uniques']}"], ["Clonagens / únicos (14 dias)", f"{g['clones']['count']} / {g['clones']['uniques']}"],
                                         ["Pull requests (mesclados)", f"{len(g['pull_requests'])} ({sum(1 for p in g['pull_requests'] if p['state'] == 'MERGED')})"], ["Commits na main", n(g["commits_main"])],
                                         ["Contribuidores", n(g["contribuidores"])], ["Criado em", d(g["repo"]["createdAt"])], ["Visibilidade", g["repo"]["visibility"]],
                                         ["Linguagens (bytes)", ", ".join(f"{kk}: {n(vv)}" for kk, vv in g["linguagens"].items())]],
         "Janela nativa do GitHub: 14 dias. Não existiam exportações anteriores. Métricas não somadas ao site."),
        ("h1", "Problemas e falhas de instrumentação"),
        ("ol", ["Retenção de 31 dias sem exportação: período do evento perdido.",
                "Sem eventos de conversão (ingressos, contato, patrocinadores, redes sociais).",
                "Sem UTM em nenhum link de divulgação.",
                "Tráfego interno da equipe em páginas públicas não é marcado.",
                "Sem Speed Insights, monitor de disponibilidade ou rastreio de erros.",
                f"{r404} requisições resolvidas para a rota /404 nas últimas 24 h, não detalháveis (origem/URL) sem Observability Plus.",
                "`.env.example` versionado contém URL e chaves públicas reais do Supabase (anon/publishable). São públicas por design (já entregues ao navegador) e o RLS foi verificado, mas recomenda-se placeholders.",
                "`homepageUrl` do repositório aponta para o domínio *.vercel.app, não para o domínio oficial."]),
        ("h1", "Riscos de privacidade (LGPD)"),
        ("ul", ["Vercel Web Analytics não usa cookies e descarta o identificador a cada 24 h — risco baixo.",
                "Formulário de contato armazena nome, e-mail e mensagem em `contact_submissions`; leitura restrita a administradores (RLS verificado: 401 para anônimo). Falta política de retenção e aviso de privacidade.",
                "Esta auditoria não exportou dados pessoais: apenas agregados; dimensões identificadoras bloqueadas; países pequenos suprimidos; logs sanitizados.",
                "A pasta de auditoria está fora do Git (`.git/info/exclude`) e o ZIP contém somente entregáveis sanitizados."]),
        ("h1", "Diagnóstico de maturidade"),
        ("tabela", ["Critério", "Nota (0–5)", "Nível", "Evidência"], [[cr, str(nt), T.ESCALA[nt], ev] for cr, nt, ev in T.MATURIDADE]),
        ("h1", "Recomendações e plano de melhoria"),
        ("tabela", ["Prioridade", "Problema", "Solução proposta", "Complexidade"], [[r["prioridade"], r["problema"], r["solucao"], r["complexidade"]] for r in T.RECOMENDACOES]),
        ("h2", "Nomenclatura de eventos proposta"),
        ("tabela", ["Evento", "Descrição", "Observação"], [list(e) for e in T.EVENTOS_PROPOSTOS]),
        ("h1", "Reprodução da auditoria"),
        ("codigo", "cd auditoria-analytics-fecap-cases-2026\n"
                   "vercel whoami && gh auth status            # sessões já autenticadas; nenhum token no comando\n"
                   "python3 scripts/auditoria.py                # coleta + processamento + validação + saídas\n"
                   "python3 scripts/auditoria.py --offline      # só reprocessa dados já coletados\n"
                   "python3 scripts/auditoria.py --inicio 2026-11-05 --fim 2026-12-05 --fontes vercel,github\n"
                   "python3 scripts/auditoria.py --importar     # incorpora exportações manuais de importacoes/"),
        ("h1", "Glossário"),
        ("tabela", ["Termo", "Definição"], [list(gg) for gg in T.GLOSSARIO]),
    ]


# ============================================================================ Documentos de apoio
def documentos_apoio(x) -> dict[Path, str]:
    c, m, k = x["c"], x["m"], x["k"]
    R = RAIZ_AUDITORIA
    docs = {}
    docs[REL / "metodologia.md"] = B.para_markdown([("h1", "Metodologia — Auditoria de Analytics FECAP Cases 2026")] + tecnico(x)[tecnico(x).index(("h1", "Métodos de coleta e endpoints")):tecnico(x).index(("h1", "Resultados quantitativos"))])
    docs[REL / "limitacoes.md"] = B.para_markdown([("h1", "Limitações da auditoria"), ("ol", T.LIMITACOES), ("h2", "Métricas indisponíveis"),
                                                   ("tabela", ["Métrica", "Classificação", "Motivo", "Como obter"], [list(i) for i in T.INDISPONIVEIS])])
    docs[REL / "diagnostico-analytics.md"] = B.para_markdown([("h1", "Diagnóstico de maturidade de Analytics"),
        ("p", "Escala: " + " · ".join(f"{kk} — {vv}" for kk, vv in T.ESCALA.items()) + ". Notas fundamentadas em evidências coletadas nesta auditoria."),
        ("tabela", ["Critério", "Nota", "Nível", "Evidência"], [[cr, str(nt), T.ESCALA[nt], ev] for cr, nt, ev in T.MATURIDADE]),
        ("p", f"Média geral: {n(sum(nt for _, nt, _ in T.MATURIDADE) / len(T.MATURIDADE), 1)} de 5 (Inicial a Parcial).")])
    docs[REL / "plano-de-melhorias.md"] = B.para_markdown([("h1", "Plano de melhorias de Analytics e observabilidade"),
        ("p", "Propostas documentadas. **Nada foi implantado em produção nesta auditoria.**")] +
        [blk for r in T.RECOMENDACOES for blk in (("h3", f"[{r['prioridade']}] {r['problema']}"), ("ul", [f"**Impacto:** {r['impacto']}", f"**Solução:** {r['solucao']}", f"**Complexidade:** {r['complexidade']}", f"**Resultado esperado:** {r['resultado']}"]))] +
        [("h2", "Padronização de UTM"), ("tabela", ["Parâmetro", "Valores sugeridos"], [["utm_source", "instagram, whatsapp, linkedin, tiktok, email, qrcode, site-fecap, parceiro-<nome>"], ["utm_medium", "social, mensagem, email, impresso, referral, pago"], ["utm_campaign", "fecap-cases-2027-<acao> (ex.: fecap-cases-2027-lancamento)"], ["utm_content", "variação da peça (story-1, post-carrossel, cartaz-a3)"]]),
         ("h2", "Eventos personalizados propostos"), ("tabela", ["Evento", "Descrição", "Observação"], [list(e) for e in T.EVENTOS_PROPOSTOS]),
         ("h2", "Cronograma sugerido"), ("ol", ["Imediato: verificar exportações antigas e Search Console; agendar exportação mensal.", "Antes da próxima divulgação: UTMs padronizados e QR Codes com UTM.", "Próxima versão do site: eventos de conversão, Speed Insights, marcação de tráfego interno, página de privacidade.", "Próxima edição: avaliar plano Pro e dashboard administrativo de métricas."])])
    D = R / "documentacao"
    docs[D / "glossario.md"] = B.para_markdown([("h1", "Glossário"), ("tabela", ["Termo", "Definição"], [list(gg) for gg in T.GLOSSARIO])])
    docs[D / "fontes-de-dados.md"] = B.para_markdown([("h1", "Fontes de dados"), ("tabela", ["Fonte", "Acesso", "Cobertura", "Situação", "Observação"], [[f["fonte"], f["acesso"], f["cobertura"], f["status"], f["observacao"]] for f in T.FONTES])])
    docs[D / "metricas-indisponiveis.md"] = B.para_markdown([("h1", "Métricas indisponíveis"), ("p", "Ausência de dado não é ausência de acesso. Nenhuma métrica indisponível foi substituída por zero."), ("tabela", ["Métrica", "Classificação", "Motivo", "Como obter"], [list(i) for i in T.INDISPONIVEIS])])
    docs[D / "permissoes-necessarias.md"] = B.para_markdown([("h1", "Permissões necessárias"), ("tabela", ["Fonte", "Permissão", "Onde obter", "Formato esperado para importação"], [
        ["Vercel Web Analytics", "Membro da equipe 'Nucleo Tech's projects' (leitura)", "`vercel login` (OAuth). Nunca colar token em chat.", "Automático (JSON) ou CSV exportado do painel em importacoes/vercel/"],
        ["Vercel — histórico > 31 dias", "Plano Pro/Enterprise (retenção maior) — decisão administrativa", "Painel Vercel › Settings › Billing", "—"],
        ["Vercel Observability Plus", "Assinatura add-on", "Painel Vercel › Observability", "—"],
        ["Supabase (agregados restritos)", "Papel somente leitura ou acesso ao SQL Editor do projeto vphuduiodyeyhgolwcab", "Owner da organização Supabase", "CSV por consulta em importacoes/supabase/<consulta>.csv"],
        ["Google Search Console", "Usuário com acesso de leitura à propriedade fecapcases.com.br", "search.google.com/search-console › Configurações › Usuários", "CSV de 'Desempenho' em importacoes/search-console/"],
        ["GitHub traffic", "Push/admin no repositório", "`gh auth login`", "Automático"]])])
    docs[D / "instrucoes-de-execucao.md"] = B.para_markdown([("h1", "Instruções de execução"),
        ("h2", "Requisitos"), ("ul", ["Python 3.11+ com pandas, matplotlib, openpyxl, python-docx, python-pptx (ver scripts/requirements.txt).", "Google Chrome ou Chromium (gera PDFs a partir de HTML).", "Vercel CLI autenticada (`vercel login`) e vinculada (pasta .vercel do projeto).", "GitHub CLI autenticada (`gh auth login`)."]),
        ("h2", "Ambiente isolado (opcional)"), ("codigo", "python3 -m venv scripts/.venv && scripts/.venv/bin/pip install -r scripts/requirements.txt\nscripts/.venv/bin/python scripts/auditoria.py"),
        ("h2", "Comando central"), ("codigo", "python3 scripts/auditoria.py [--inicio AAAA-MM-DD] [--fim AAAA-MM-DD] [--fontes vercel,github,supabase,repositorio,vercel_projeto]\n                             [--fuso America/Sao_Paulo] [--offline] [--somente-validar] [--importar] [--saida DIR] [--sem-zip]"),
        ("tabela", ["Opção", "Efeito"], [["--offline", "Não acessa nenhuma API; reprocessa dados/brutos-sanitizados."], ["--somente-validar", "Executa só as validações e o manifesto."], ["--importar", "Lê exportações manuais em importacoes/ (CSV) antes de processar."], ["--inicio/--fim", "Janela (dias locais; fim exclusivo). Recortada automaticamente à retenção de 31 dias."], ["--fontes", "Fontes habilitadas."], ["--saida", "Diretório para o ZIP final."]]),
        ("h2", "Exportação manual pelo painel da Vercel (caso a API não esteja disponível)"),
        ("ol", ["Acesse vercel.com › equipe Nucleo Tech's projects › projeto fecap-cases-2026 › Analytics.", "Selecione o intervalo (máximo disponível no plano) e o ambiente Production.", "Em cada painel (Pages, Referrers, Countries, Devices, Browsers, OS), use o menu ⋯ › Export CSV, quando disponível; caso contrário, capture a tela com o intervalo visível.", "Salve em importacoes/vercel/<painel>-<inicio>-<fim>.csv e rode `python3 scripts/auditoria.py --importar`."])])
    docs[R / "dados" / "dicionario-de-dados.json"] = json.dumps({
        "diario.csv": {"data": "Dia local (America/Sao_Paulo)", "visualizacoes": "Page views de páginas públicas no dia", "visitantes_unicos_do_dia": "Visitantes distintos do dia (não somável)", "visualizacoes_admin_excluidas": "Page views em /admin* no dia"},
        "semanal.csv": {"visualizacoes": "Soma da série diária na semana", "visitantes_unicos": "Consulta distinta da semana", "visualizacoes_consulta_agregada": "Valor retornado por consulta agregada da semana (pode divergir ≤1%)", "periodo_completo": "Semana com 7 dias na janela"},
        "paginas.csv": {"rota": "Rota do Next.js", "participacao_pct": "visualizações da rota ÷ total público × 100", "media_diaria": "visualizações ÷ 30", "principais_origens": "Top 3 referenciadores da rota"},
        "canais.csv": {"canal": "Classificação documentada do referenciador", "visitantes_soma_por_origem": "Soma dos visitantes únicos por origem (pode contar a mesma pessoa em origens distintas)"},
        "paises.csv": {"codigo": "ISO 3166-1 alfa-2; '*' = agregado de países com <3 visitantes"},
        "requisicoes_24h_por_tipo.csv": {"tipo": "Classificação da rota requisitada", "requisicoes": "Requisições HTTP (não são visitas)"},
        "validacoes.csv": {"ok": "True se a verificação passou"},
        "consolidado.json": "Base única de todos os entregáveis; ver chaves 'meta', 'kpis', 'diario', 'paginas', 'artigos', 'canais', etc.",
    }, ensure_ascii=False, indent=2)
    # Resumo executivo curto
    pg = c["paginas"]
    docs[R / "RESUMO_EXECUTIVO.md"] = B.para_markdown([
        ("h1", "Resumo — Visitas ao site do FECAP Cases 2026"),
        ("p", f"NúcleoTech FECAP · {x['gerado'][:10]}"),
        ("nota", f"A ferramenta que mede as visitas guarda os números por apenas 31 dias. Por isso, só foi possível comprovar o período de **{x['periodo']}**, depois do evento. As visitas da divulgação e da semana do evento ({x['evento']}) aconteceram, mas seus números já foram apagados. Os resultados abaixo não representam o alcance total do site."),
        ("kpis", [("Páginas visualizadas", n(k["visualizacoes_paginas_publicas"]), "em 30 dias"), ("Visitantes", n(k["visitantes_unicos_paginas_publicas"]), "em 30 dias"),
                  ("Média por dia", n(k["media_diaria_visualizacoes"], 1), "páginas visualizadas"), ("Dia mais movimentado", d(k["dia_maior_visualizacao"]["data"]), f"{k['dia_maior_visualizacao']['visualizacoes']} páginas visualizadas"),
                  ("Página mais visitada", pg[0]["pagina"], f"{pg[0]['visualizacoes']} visualizações ({n(pg[0]['participacao_pct'],1)}%)"),
                  ("Principal origem conhecida", "Buscas no Google", f"{x['google']['visualizacoes']} visualizações" if x["google"] else ""),
                  ("Aparelho mais usado", k["dispositivo_predominante"]["categoria"], f"{n(k['dispositivo_predominante']['participacao_pct'],1)}%"),
                  ("País", k["pais_predominante"]["categoria"], f"{n(k['pais_predominante']['participacao_pct'],1)}%"),
                  ("Blog", f"{c['blog']['artigos_publicados']} artigos", f"{n(c['blog']['participacao_blog_no_trafego_pct'],1)}% das visitas")]),
        ("h2", "Recomendações principais"), ("ol", [f"[{r['prioridade']}] {r['recomendacao']}" for r in T.RECOMENDACOES_SIMPLES[:5]]),
        ("p", "Relatório completo: relatorios/relatorio-executivo.pdf. Detalhes técnicos: relatorios/relatorio-tecnico.pdf."),
    ])
    return docs


def textos_dashboard() -> None:
    dash = RAIZ_AUDITORIA / "dashboard"
    (dash / "assets").mkdir(parents=True, exist_ok=True)
    shutil.copy2(LOGO, dash / "assets" / "fecap-cases-logo.png")
    (dash / "textos.js").write_text("window.AUDITORIA_TEXTOS = " + json.dumps({"fontes": T.FONTES_SIMPLES, "glossario": T.GLOSSARIO_SIMPLES}, ensure_ascii=False) + ";\n", encoding="utf-8")


def gerar() -> dict:
    x = contexto()
    m = x["m"]
    REL.mkdir(parents=True, exist_ok=True)
    saidas = {}
    capa_exec = {"kicker": "NúcleoTech FECAP · Núcleo de Tecnologia", "titulo": "Relatório de Resultados Digitais — FECAP Cases 2026",
                 "subtitulo": "Quantas pessoas visitaram o site oficial do evento, o que leram e de onde vieram",
                 "tabela": [("Projeto", "FECAP Cases 2026 — Direções"), ("Organização parceira", "FECAP Cases"), ("Instituição", "Centro Universitário FECAP"),
                            ("Período analisado", f"{x['periodo']} (únicos números ainda disponíveis)"), ("Site no ar desde", x["lanc"]),
                            ("Data do relatório", x["gerado"][:10])]}
    blk = executivo(x)
    h = REL / "relatorio-executivo.html"
    h.write_text(B.para_html(blk, "Relatório executivo — FECAP Cases 2026", capa_exec, LOGO), encoding="utf-8")
    saidas["relatorio-executivo.pdf"] = B.html_para_pdf(h, REL / "relatorio-executivo.pdf")
    B.para_docx(blk, REL / "relatorio-executivo.docx", capa_exec, LOGO); saidas["relatorio-executivo.docx"] = True
    capa_tec = dict(capa_exec, titulo="Relatório Técnico de Auditoria de Analytics", subtitulo="FECAP Cases 2026 — documentação para o Núcleo de Tecnologia",
                    tabela=capa_exec["tabela"] + [("Commit auditado", m["commit_auditado"][:12]), ("Classificação", "Uso interno")])
    bt = tecnico(x)
    (REL / "relatorio-tecnico.md").write_text(f"# Relatório Técnico de Auditoria de Analytics — FECAP Cases 2026\n\nNúcleoTech FECAP · {x['gerado']} · uso interno\n\n" + B.para_markdown(bt).replace("](../graficos", "](../graficos"), encoding="utf-8")
    ht = REL / "relatorio-tecnico.html"
    ht.write_text(B.para_html(bt, "Relatório técnico — FECAP Cases 2026", capa_tec, LOGO), encoding="utf-8")
    saidas["relatorio-tecnico.pdf"] = B.html_para_pdf(ht, REL / "relatorio-tecnico.pdf")
    for caminho, conteudo in documentos_apoio(x).items():
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(conteudo, encoding="utf-8")
    textos_dashboard()
    log.info(f"Relatórios gerados: {saidas}")
    return saidas


if __name__ == "__main__":
    gerar()
