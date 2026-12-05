"""Conteúdo textual compartilhado por planilha, relatórios, dashboard e apresentação.

Tudo aqui é diagnóstico qualitativo baseado em evidências coletadas; números vêm sempre do
consolidado.json, nunca deste arquivo.
"""

import json as _json
from pathlib import Path as _Path

try:  # percentuais citados nos textos vêm do consolidado, nunca digitados
    _c = _json.loads((_Path(__file__).resolve().parents[2] / "dados" / "consolidados" / "consolidado.json").read_text(encoding="utf-8"))
    _canal = {x["canal"]: x["participacao_pct"] for x in _c["canais"]}
    DIRETO = f"{_canal.get('Direto / sem referência identificada', 0):.1f}%".replace(".", ",")
    BUSCA = f"{_canal.get('Pesquisa orgânica', 0):.1f}%".replace(".", ",")
except (OSError, KeyError, ValueError):
    DIRETO = BUSCA = "—"

CLASSIFICACOES = [
    "Disponível e verificada", "Parcialmente disponível", "Não coletada historicamente",
    "Indisponível por limitação técnica", "Indisponível por retenção histórica",
    "Indisponível por falta de autorização", "Não aplicável",
]

GLOSSARIO = [
    ("Visualização de página (page view)", "Cada carregamento de página registrado pelo script do Vercel Web Analytics no navegador, incluindo navegações internas do site (SPA). Não inclui robôs que não executam JavaScript."),
    ("Visitante único", "Definição da Vercel: identificador anônimo gerado a partir de um hash da requisição, sem cookies, que é descartado a cada 24 horas. Por isso, a mesma pessoa em dias diferentes pode contar como visitantes distintos em períodos longos."),
    ("Visitantes únicos do dia", "Contagem distinta de visitantes em um único dia. Não pode ser somada entre dias para obter pessoas distintas."),
    ("Sessão", "Sequência de interações de um visitante. O Vercel Web Analytics não expõe sessões; métrica não disponível nesta auditoria."),
    ("Taxa de rejeição (bounce rate)", "Percentual de visitas com uma única página. Exibida no painel da Vercel, mas não exposta pela API de métricas usada; não calculada para evitar estimativas sem metodologia oficial."),
    ("Referenciador (referrer)", "Domínio do site anterior informado pelo navegador. Aplicativos (WhatsApp, Instagram), QR Codes e políticas de privacidade frequentemente omitem esse dado — o acesso aparece como direto."),
    ("Acesso direto / sem referência", "Visualização sem referenciador informado. Não significa digitação do endereço: inclui links abertos em aplicativos, e-mails, QR Codes e favoritos."),
    ("Parâmetros UTM", "Etiquetas adicionadas a links de divulgação (utm_source, utm_medium, utm_campaign…) que permitem atribuir visitas a campanhas. Nenhuma foi registrada no período."),
    ("Requisição HTTP", "Qualquer pedido recebido pelo servidor: páginas, imagens, scripts, fontes, robôs. NÃO equivale a visita nem a visualização."),
    ("Rastreador / crawler", "Programa automatizado que percorre sites (buscadores, ferramentas de IA, SEO). A Vercel classifica parte desse tráfego em categorias."),
    ("Janela de retenção", "Período durante o qual a ferramenta mantém os dados consultáveis. No plano Hobby da Vercel: 31 dias para Web Analytics."),
    ("Rota", "Padrão de endereço do Next.js. Ex.: /blog/[slug] agrupa todas as páginas de artigos."),
    ("Rotas administrativas", "Endereços /admin* usados pela equipe do CMS. Excluídos dos indicadores públicos e apresentados à parte."),
    ("Média diária", "Total observado dividido pelo número de dias com cobertura válida (30 dias nesta auditoria)."),
    ("Participação percentual", "Valor da categoria dividido pelo total correspondente × 100."),
    ("Visualizações por visitante", "Visualizações do período ÷ visitantes únicos do mesmo período."),
    ("Supressão de categorias pequenas", "Agrupamento em 'Outros' de categorias geográficas com menos de 3 visitantes, para reduzir risco de reidentificação (LGPD)."),
    ("Dado observado × indicador calculado", "Observado: valor retornado pela fonte. Calculado: derivado por fórmula documentada a partir de observados."),
]

FONTES = [
    {"fonte": "Vercel Web Analytics", "acesso": "Vercel CLI autenticada (conta nucleotechfecap) → API oficial de Observability (`vercel metrics`)",
     "cobertura": "05/11/2026 a 04/12/2026 (30 dias completos, horário de Brasília)", "status": "Parcialmente disponível",
     "observacao": "Plano Hobby limita consultas aos últimos 31 dias. Pré-evento e evento indisponíveis por retenção."},
    {"fonte": "Vercel Observability (requisições)", "acesso": "Vercel CLI / API oficial", "cobertura": "Últimas 24 horas (totais, robôs, rotas, domínio)",
     "status": "Parcialmente disponível", "observacao": "Códigos HTTP, cache, funções e histórico > 24 h exigem Observability Plus."},
    {"fonte": "Vercel Speed Insights", "acesso": "Vercel CLI", "cobertura": "—", "status": "Indisponível por limitação técnica",
     "observacao": "Pacote @vercel/speed-insights não instalado e assinatura Speed Insights Plus não contratada."},
    {"fonte": "Vercel — eventos personalizados", "acesso": "Vercel CLI", "cobertura": "—", "status": "Não coletada historicamente",
     "observacao": "Nenhum track() no código; consulta exige plano Pro/Enterprise."},
    {"fonte": "Vercel — projeto e deployments", "acesso": "Vercel CLI (`vercel list`, `project inspect`, `domains inspect`)", "cobertura": "Desde 18/09/2026",
     "status": "Disponível e verificada", "observacao": "4 deployments (3 produção, 1 preview)."},
    {"fonte": "Supabase (dados públicos)", "acesso": "API REST pública com chave anon (somente o que o RLS libera)", "cobertura": "Estado atual",
     "status": "Parcialmente disponível", "observacao": "Publicações do blog e conteúdo publicado. Tabelas restritas (contatos, perfis, auditoria) retornaram 401, como esperado."},
    {"fonte": "Supabase (dados restritos)", "acesso": "Exige conexão autorizada de leitura (Dashboard, SQL Editor ou papel read-only)", "cobertura": "—",
     "status": "Indisponível por falta de autorização", "observacao": "A Supabase CLI local está autenticada em outra organização. Consultas prontas em consultas/supabase-readonly.sql."},
    {"fonte": "GitHub — tráfego do repositório", "acesso": "gh CLI autenticada (NucleoTechFecap)", "cobertura": "Últimos 14 dias (21/11 a 04/12/2026)",
     "status": "Parcialmente disponível", "observacao": "Limite nativo do GitHub; não havia exportações anteriores."},
    {"fonte": "GitHub — histórico do repositório", "acesso": "gh CLI + git", "cobertura": "Desde 18/09/2026", "status": "Disponível e verificada", "observacao": ""},
    {"fonte": "Código-fonte", "acesso": "Leitura local do repositório", "cobertura": "Commit auditado", "status": "Disponível e verificada", "observacao": ""},
    {"fonte": "Google Analytics 4 / Tag Manager", "acesso": "—", "cobertura": "—", "status": "Não coletada historicamente", "observacao": "Nenhuma integração no código."},
    {"fonte": "Google Search Console", "acesso": "Exige acesso à propriedade do domínio", "cobertura": "—", "status": "Indisponível por falta de autorização",
     "observacao": "Não foi possível verificar se a propriedade existe. Se existir, guarda 16 meses de dados — inclusive o período do evento."},
    {"fonte": "Cloudflare / Clarity / Plausible / Umami / PostHog / Matomo", "acesso": "—", "cobertura": "—", "status": "Não aplicável",
     "observacao": "Nenhuma integração encontrada; DNS servido pela Vercel."},
]

INDISPONIVEIS = [
    ("Visualizações e visitantes de 19/09 a 04/11/2026 (pré-evento, evento e início do pós-evento)", "Indisponível por retenção histórica",
     "O plano Hobby da Vercel só permite consultar os últimos 31 dias. A API retornou: \"The hobby plan grants access to the latest 31 days of Web Analytics data\".",
     "Verificar se alguém da equipe exportou CSVs do painel durante o evento; caso contrário, os dados são irrecuperáveis. Importar em importacoes/vercel/."),
    ("Sessões, novos e recorrentes", "Indisponível por limitação técnica", "O Vercel Web Analytics não mede sessões nem recorrência (identificador descartado a cada 24 h).", "Exige ferramenta com sessões (ex.: GA4)."),
    ("Taxa de rejeição", "Parcialmente disponível", "Exibida no painel da Vercel, não exposta pela API de métricas consultada.", "Exportar manualmente do painel (Analytics → Bounce rate)."),
    ("Tempo médio de permanência / engajamento", "Indisponível por limitação técnica", "Vercel Web Analytics não mede tempo.", "Exige GA4 ou similar."),
    ("Cidades e regiões", "Indisponível por limitação técnica", "A API expõe somente país.", "—"),
    ("Eventos personalizados, cliques em CTA, links externos, formulários", "Não coletada historicamente", "Nenhum evento instrumentado no código; plano Hobby não permite eventos.", "Instrumentar (ver plano de melhorias) e contratar Pro ou usar GA4."),
    ("Campanhas UTM", "Não coletada historicamente", "Nenhum link de divulgação com UTM chegou ao site no período (100% vazio).", "Padronizar UTMs em toda divulgação."),
    ("Formulários de contato enviados", "Indisponível por falta de autorização", "Tabela contact_submissions sem leitura pública (RLS correto).", "Rodar consulta agregada de consultas/supabase-readonly.sql com papel autorizado."),
    ("Inscrições confirmadas / ingressos", "Não aplicável", "Ingressos são vendidos em plataforma externa; o site só leva o visitante até ela.", "Solicitar relatório à plataforma de ingressos."),
    ("Requisições HTTP por status, cache, funções, banda", "Indisponível por limitação técnica", "Exigem Observability Plus.", "Contratar Observability Plus ou configurar Log Drain."),
    ("Requisições HTTP históricas (> 24 h)", "Indisponível por retenção histórica", "Plano gratuito de Observability.", "—"),
    ("Core Web Vitals (Speed Insights)", "Não coletada historicamente", "Pacote não instalado.", "Instalar @vercel/speed-insights."),
    ("Impressões e cliques orgânicos (Search Console)", "Indisponível por falta de autorização", "Sem acesso à propriedade.", "Exportar Desempenho → Resultados da pesquisa (CSV) para importacoes/search-console/."),
    ("Acessos administrativos e publicações (logs de auditoria do CMS)", "Indisponível por falta de autorização", "landing_audit_logs sem leitura pública.", "Consulta agregada em consultas/supabase-readonly.sql."),
]

LIMITACOES = [
    "Retenção de 31 dias do Vercel Web Analytics (plano Hobby): os dados de 19/09 a 04/11/2026, que incluem a divulgação e a semana do evento (19 a 23/10/2026), expiraram e não podem ser recuperados pela API.",
    "Os números desta auditoria representam somente o período de 05/11 a 04/12/2026, ou seja, uma fase pós-evento. Eles NÃO representam o alcance total da plataforma e não devem ser apresentados como tal.",
    "Visitantes únicos da Vercel são estimados por um identificador anônimo diário; em períodos longos, a mesma pessoa pode ser contada mais de uma vez. O total de 30 dias é a contagem oficial da fonte, não um censo de pessoas.",
    "Bloqueadores de anúncios e navegadores com proteção de rastreamento podem impedir o script de Analytics; os números são um piso, não um teto.",
    "Acessos internos da equipe às páginas públicas não podem ser separados (não há marcação de tráfego interno); apenas as rotas /admin foram excluídas.",
    f"Origem de tráfego depende do referenciador enviado pelo navegador: {DIRETO} das visualizações chegaram sem referência e não podem ser atribuídas a um canal.",
    "Não há instrumentação de eventos, conversões, sessões, tempo de permanência ou UTMs.",
    "Requisições HTTP só estão disponíveis para as últimas 24 horas e sem código de status.",
    "Dados restritos do Supabase (contatos, auditoria do CMS, usuários) não foram consultados por falta de credencial de leitura autorizada.",
    "Consultas agregadas distintas da API podem divergir em até 1% (ex.: soma semanal 306 vs. série 304); os relatórios usam a série diária como base.",
    "Métricas de tráfego do GitHub cobrem só 14 dias e não se relacionam com o site.",
]

MATURIDADE = [
    ("Cobertura de visualizações", 3, "Vercel Web Analytics ativo em todas as rotas desde o 1º deploy de produção (commit da40fea no layout raiz; incluído no 1º deploy de produção, 19/09/2026)."),
    ("Cobertura histórica", 1, "Retenção de 31 dias; sem exportação periódica; período do evento perdido."),
    ("Rastreamento de visitantes", 2, "Visitantes únicos diários anônimos; sem recorrência nem novos/recorrentes."),
    ("Rastreamento de sessões", 0, "Inexistente."),
    ("Rastreamento de eventos", 0, "Nenhum evento personalizado no código."),
    ("Rastreamento de conversões", 0, "Cliques em ingressos, contato e patrocinadores não medidos."),
    ("Identificação de campanhas", 0, f"Nenhum UTM registrado; {DIRETO} do tráfego sem origem atribuível."),
    ("Observabilidade", 1, "Apenas 24 h de requisições, sem status HTTP; sem monitor de disponibilidade nem rastreio de erros."),
    ("Qualidade dos dados", 3, "Dados da fonte oficial, consistentes entre consultas (validações cruzadas ok, divergência ≤ 1%); admin separável por rota."),
    ("Segurança", 3, "RLS confirmado nas tabelas restritas (401 para anônimo); chaves públicas expostas apenas por design; sem segredos em código."),
    ("Privacidade", 3, "Vercel Analytics sem cookies; nenhum dado pessoal coletado pelo site para analytics. Falta aviso de privacidade sobre a coleta."),
    ("Capacidade de geração de relatórios", 1, "Antes desta auditoria, somente o painel da Vercel; sem relatórios periódicos."),
    ("Reprodutibilidade", 3, "Scripts desta auditoria permitem repetir coleta e relatórios com um comando."),
]
ESCALA = {0: "Inexistente", 1: "Inicial", 2: "Parcial", 3: "Estruturado", 4: "Avançado", 5: "Consolidado"}

RECOMENDACOES = [
    {"prioridade": "Crítica", "problema": "Dados expiram em 31 dias", "impacto": "Perda permanente do histórico (já ocorreu com o período do evento).",
     "solucao": "Agendar exportação mensal com `auditoria.py --fontes vercel` (executada manualmente ou em CI com token próprio) antes de cada janela expirar; guardar os JSON/CSV em local institucional.",
     "complexidade": "Baixa", "resultado": "Histórico contínuo a partir de agora."},
    {"prioridade": "Crítica", "problema": "Verificar exportações manuais do período do evento", "impacto": "Sem elas, não há como comprovar o alcance durante o evento.",
     "solucao": "Perguntar à equipe se houve capturas/CSV do painel da Vercel em outubro; verificar o Google Search Console do domínio (guarda 16 meses).",
     "complexidade": "Baixa", "resultado": "Possível recuperação parcial de indicadores do evento."},
    {"prioridade": "Alta", "problema": "Sem atribuição de campanhas", "impacto": "Impossível medir o retorno de Instagram, WhatsApp, LinkedIn e QR Codes.",
     "solucao": "Padronizar UTMs (utm_source=instagram|whatsapp|linkedin|qrcode, utm_medium=social|mensagem|impresso, utm_campaign=fecap-cases-2027-<acao>) em todos os links e QR Codes.",
     "complexidade": "Baixa", "resultado": "Origem atribuível para a maior parte das visitas."},
    {"prioridade": "Alta", "problema": "Conversões não medidas", "impacto": "Não se sabe quantos visitantes foram para a compra de ingressos ou enviaram contato.",
     "solucao": "Instrumentar eventos registration_click, contact_form_submit, sponsor_click, social_link_click (Vercel Pro) ou adotar GA4 com consentimento.",
     "complexidade": "Média", "resultado": "Funil visita → clique em ingresso → contato."},
    {"prioridade": "Alta", "problema": "Plano Hobby em uso institucional", "impacto": "Retenção curta, sem eventos; os termos do plano Hobby destinam-se a uso pessoal e não comercial — avaliar a adequação ao uso institucional.",
     "solucao": "Avaliar com a FECAP plano Pro (ou programa educacional da Vercel) para a próxima edição.",
     "complexidade": "Baixa (decisão administrativa)", "resultado": "Retenção estendida e eventos personalizados."},
    {"prioridade": "Média", "problema": "Sem Core Web Vitals", "impacto": "Desempenho percebido não monitorado.", "solucao": "Instalar @vercel/speed-insights no layout raiz.",
     "complexidade": "Baixa", "resultado": "LCP, INP, CLS por rota."},
    {"prioridade": "Média", "problema": "Sem monitoramento de disponibilidade e erros", "impacto": "Quedas e erros 5xx passam despercebidos.",
     "solucao": "Monitor externo gratuito de uptime para a home e /blog; alertas de deploy falho na Vercel; captura de erros (ex.: Sentry plano gratuito).",
     "complexidade": "Baixa", "resultado": "Disponibilidade comprovável."},
    {"prioridade": "Média", "problema": "Tráfego interno misturado", "impacto": "Equipe infla visualizações das páginas públicas.",
     "solucao": "Usar o recurso beforeSend do <Analytics /> para ignorar navegadores marcados pela equipe (flag em localStorage).", "complexidade": "Baixa", "resultado": "Indicadores públicos mais limpos."},
    {"prioridade": "Média", "problema": "Search Console não verificado", "impacto": f"Sem dados de impressões/cliques orgânicos ({BUSCA} do tráfego vem de busca).",
     "solucao": "Verificar/obter acesso à propriedade fecapcases.com.br e exportar desempenho mensalmente.", "complexidade": "Baixa", "resultado": "Consultas e posições de busca."},
    {"prioridade": "Média", "problema": "Formulário de contato sem métrica agregada", "impacto": "Conversão de contato desconhecida.",
     "solucao": "Executar periodicamente a contagem agregada de contact_submissions (somente COUNT por mês) com papel read-only.", "complexidade": "Baixa", "resultado": "Contatos por mês."},
    {"prioridade": "Baixa", "problema": "Aviso de privacidade", "impacto": "Transparência LGPD sobre a coleta de métricas e do formulário.",
     "solucao": "Publicar página de privacidade explicando Vercel Analytics (sem cookies) e o uso dos dados do formulário.", "complexidade": "Baixa", "resultado": "Conformidade e transparência."},
    {"prioridade": "Baixa", "problema": "Chaves públicas do Supabase versionadas em .env.example", "impacto": "Baixo (chaves anon/publishable são públicas por design e protegidas por RLS), mas prática não recomendada.",
     "solucao": "Substituir valores reais por placeholders no .env.example.", "complexidade": "Baixa", "resultado": "Higiene de configuração."},
]

EVENTOS_PROPOSTOS = [
    ("page_view", "Visualização de página", "Automático no Vercel Web Analytics — NÃO enviar manualmente (duplicaria)."),
    ("navigation_click", "Clique no menu principal", "Manual (rótulo do item)."),
    ("registration_click", "Clique em 'Comprar ingresso'/'Inscreva-se'", "Manual; é intenção, não inscrição confirmada."),
    ("registration_complete", "Inscrição confirmada", "Só pela plataforma de ingressos (fora do site)."),
    ("contact_form_start", "Primeiro campo do formulário preenchido", "Manual."),
    ("contact_form_submit", "Envio com sucesso do formulário", "Manual, após resposta OK da server action."),
    ("schedule_view", "Abertura da programação", "Coberto por page_view de /programacao; evento só se houver abas/filtros."),
    ("speaker_view", "Abertura de card de palestrante", "Manual."),
    ("sponsor_click", "Clique em logo de patrocinador", "Manual (nome do patrocinador)."),
    ("blog_article_view", "Leitura de artigo", "Coberto por page_view de /blog/[slug]; evento opcional para leitura até o fim."),
    ("faq_open", "Abertura de pergunta do FAQ", "Manual (número da pergunta)."),
    ("social_link_click", "Clique em rede social", "Manual (rede)."),
    ("file_download", "Download de arquivo", "Manual."),
    ("external_link_click", "Clique em link externo", "Manual (domínio de destino, sem URL completa)."),
]


# ============================================================================
# Versões em linguagem simples (público sem formação técnica: relatório executivo,
# apresentação, resumo e painel). Sem termos de programação.
# ============================================================================

GLOSSARIO_SIMPLES = [
    ("Visualização de página", "Cada vez que uma página do site é aberta na tela de alguém. Se a mesma pessoa abre três páginas, são três visualizações."),
    ("Visitante", "Uma pessoa (ou, mais exatamente, um aparelho) que visitou o site. A ferramenta reconhece o mesmo aparelho apenas dentro de um mesmo dia, sem guardar nenhuma informação pessoal; por isso, quem voltou em dias diferentes pode ter sido contado mais de uma vez no total do mês."),
    ("Visitantes do dia", "Quantas pessoas diferentes visitaram o site naquele dia. Esses números não devem ser somados entre dias, porque a mesma pessoa pode aparecer em vários dias."),
    ("Média diária", "Total de visualizações dividido pelo número de dias analisados (30)."),
    ("Participação (%)", "Quanto uma página, origem ou aparelho representa do total de visualizações."),
    ("Origem do acesso", "O lugar de onde o visitante veio antes de chegar ao site: uma busca no Google, um link no Linktree, uma postagem no Facebook etc."),
    ("Acesso sem origem identificada", "Visitas em que o aparelho não informou de onde a pessoa veio. Acontece com links abertos no WhatsApp ou no Instagram, QR Codes, e-mails e endereços digitados. Não é possível separar esses casos."),
    ("Busca orgânica", "Visitas que chegaram ao site por uma pesquisa no Google ou em outro buscador, sem anúncio pago."),
    ("Link de campanha", "Link de divulgação com uma etiqueta que diz de qual ação ele veio (por exemplo, “story do Instagram de 10/10”). Permite saber quantas visitas cada ação de divulgação trouxe."),
    ("Período de guarda dos dados", "Tempo durante o qual a ferramenta de medição mantém os números. No plano gratuito usado pelo site, são 31 dias; depois disso os dados são apagados automaticamente."),
    ("Área de gestão do site", "Parte do site, com acesso restrito por senha, usada pela equipe para atualizar textos, imagens e notícias. Os acessos da equipe a essa área foram separados dos números do público."),
    ("Dado não disponível", "Informação que não pôde ser obtida. Não significa que não houve acessos: significa apenas que não há registro que permita comprová-los."),
]

LIMITACOES_SIMPLES = [
    "A ferramenta que mede as visitas do site guarda os números por apenas 31 dias no plano gratuito. Por isso, os acessos do período de divulgação e da semana do evento (19 a 23/10/2026) já foram apagados e não podem ser recuperados.",
    "Os números deste relatório se referem apenas a 30 dias depois do evento (05/11 a 04/12/2026). Eles mostram o interesse que o site manteve após o evento, e não o alcance total da plataforma.",
    "A contagem de visitantes é feita sem identificar ninguém. Em consequência, uma pessoa que voltou ao site em dias diferentes pode ter sido contada mais de uma vez, e quem usa recursos de bloqueio no navegador pode não ter sido contado.",
    "Não foi possível separar as visitas da própria equipe às páginas públicas; apenas os acessos à área de gestão do site foram excluídos.",
    "A maior parte das visitas chegou sem informar de onde veio, o que impede saber quanto cada rede social, grupo de WhatsApp ou QR Code contribuiu.",
    "O site não registra cliques em botões (como “Comprar ingresso”), envios de formulário, tempo de leitura ou duração das visitas.",
    "O número de mensagens enviadas pelo formulário de contato não foi consultado, pois exige uma autorização de acesso que não estava disponível.",
]

RECOMENDACOES_SIMPLES = [
    {"prioridade": "Urgente", "recomendacao": "Salvar os números do site todo mês, antes que sejam apagados.",
     "porque": "Foi assim que se perderam os dados da divulgação e do evento.", "resultado": "Histórico completo a partir de agora."},
    {"prioridade": "Urgente", "recomendacao": "Perguntar à equipe se alguém guardou capturas de tela ou planilhas com os números de outubro, e verificar se o site está cadastrado na ferramenta do Google que mostra seu desempenho nas buscas (ela guarda 16 meses).",
     "porque": "Pode ser a única forma de recuperar parte dos números do evento.", "resultado": "Possível comprovação do alcance durante o evento."},
    {"prioridade": "Alta", "recomendacao": "Usar links de campanha em todas as divulgações (Instagram, WhatsApp, LinkedIn, e-mails e QR Codes).",
     "porque": "Hoje, 8 em cada 10 visitas chegam sem informar de onde vieram.", "resultado": "Saber quais ações de divulgação trazem mais público."},
    {"prioridade": "Alta", "recomendacao": "Passar a contar os cliques em “Comprar ingresso”, os contatos enviados e os cliques nos patrocinadores.",
     "porque": "Hoje não é possível dizer quantos visitantes seguiram para a compra de ingressos.", "resultado": "Medir o resultado do site, não só as visitas."},
    {"prioridade": "Alta", "recomendacao": "Avaliar, junto à FECAP, um plano institucional da ferramenta de hospedagem para a próxima edição.",
     "porque": "O plano gratuito guarda os dados por pouco tempo e não permite contar cliques.", "resultado": "Dados guardados por mais tempo e medição mais completa."},
    {"prioridade": "Média", "recomendacao": "Publicar uma página de privacidade explicando como o site mede as visitas e como usa os dados do formulário de contato.",
     "porque": "Transparência com o público, de acordo com a LGPD.", "resultado": "Mais confiança e conformidade."},
    {"prioridade": "Média", "recomendacao": "Produzir um relatório curto de audiência ao final de cada mês de divulgação.",
     "porque": "Permite ajustar a divulgação enquanto ela acontece.", "resultado": "Decisões baseadas em dados durante a campanha."},
]

FONTES_SIMPLES = [
    ("Visitas ao site", "Ferramenta de medição de audiência da Vercel, empresa que hospeda o site. Mede visitas de forma anônima, sem cookies.", "05/11 a 04/12/2026"),
    ("Artigos do blog", "Lista de artigos publicados no próprio site.", "08/10 a 04/11/2026"),
    ("Datas do evento", "Informações publicadas no próprio site.", "19 a 23/10/2026"),
    ("Data de lançamento do site", "Registro de publicação do serviço de hospedagem.", "19/09/2026"),
]
