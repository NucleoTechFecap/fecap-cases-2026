# Relatório Técnico de Auditoria de Analytics — FECAP Cases 2026

NúcleoTech FECAP · 05/12/2026 18:18 · uso interno

# Escopo e identificação

| Item | Valor |
|---|---|
| Repositório | https://github.com/NucleoTechFecap/fecap-cases-2026 |
| Branch auditada | feat/galeria-drive |
| Commit auditado | 6050a4e0549bd8bbf7bcfb45ae9a07db77b3ce13 |
| Estado da árvore | Limpa (nenhuma alteração local além da pasta de auditoria, excluída via .git/info/exclude) |
| Projeto Vercel | fecap-cases-2026 (equipe Nucleo Tech's projects) — IDs em dados/brutos-sanitizados/vercel/projeto_vercel.json |
| Plano Vercel | Hobby (confirmado pelas mensagens de limite da API) |
| Domínio de produção | www.fecapcases.com.br (apex fecapcases.com.br redireciona com 308) |
| Supabase | projeto ref vphuduiodyeyhgolwcab (somente leitura pública) |
| Execução | 05/12/2026 18:18 (America/Sao_Paulo) · scripts v1.0.0 |

# Arquitetura e stack

- Next.js 16.3.5 (App Router, Turbopack) + React 19.3 + TypeScript 5.7.
- Supabase (PostgreSQL + Auth + Storage) como CMS: landing versionada (landing_pages/landing_versions), blog (blog_posts, categorias, tags), biblioteca de mídia e auditoria (landing_audit_logs).
- `proxy.ts` (antigo middleware) protege /admin/* renovando a sessão do Supabase.
- Hospedagem na Vercel; DNS do domínio servido pela Vercel; região de funções iad1.
- Analytics: `@vercel/analytics` ^2.0.1, componente `<Analytics />` em `app/layout.tsx` (linha 54). Sem Speed Insights, GA4, GTM, Clarity, Plausible, Umami, PostHog ou Matomo.
- Nenhuma tabela, view ou função de analytics próprio nas migrations; nenhuma chamada `track()` (eventos personalizados).

| Rota pública | Arquivo |
|---|---|
| / | app/page.tsx |
| /sobre | app/sobre/page.tsx |
| /programacao | app/programacao/page.tsx |
| /ingressos | app/ingressos/page.tsx |
| /patrocinadores | app/patrocinadores/page.tsx |
| /galeria | app/galeria/page.tsx |
| /duvidas | app/duvidas/page.tsx |
| /contato | app/contato/page.tsx |
| /blog | app/blog/page.tsx |
| /blog/[slug] | app/blog/[slug]/page.tsx |
| /llms.txt, /sitemap.xml, /robots.txt | app/llms.txt/route.ts, app/sitemap.ts, app/robots.ts |
| /admin/* (11 telas) | app/admin/(panel\|bare)/… |

# Ferramentas de monitoramento

| Ferramenta | Arquivo / dependência | Coleta | Situação | Evidência |
|---|---|---|---|---|
| Vercel Web Analytics | app/layout.tsx · @vercel/analytics ^2.0.1 | page views (automático, client-side, sem cookies) | Ativo em produção | Commit da40fea (19/09/2026 15:03) incluído no 1º deploy de produção (19/09/2026); 12 requisições ao endpoint de coleta (script.js e /view, servidos em caminho próprio do projeto) nas últimas 24 h; dados retornados pela API. |
| Vercel Speed Insights | — | — | Não instalado | Sem dependência; API exige Speed Insights Plus. |
| Eventos personalizados | — | — | Não implementado | Nenhum track(); API exige plano Pro. |
| Vercel Observability | (plataforma) | requisições | Gratuito, 24 h | Status HTTP/cache/funções exigem Observability Plus. |
| Auditoria do CMS | landing_audit_logs | ações administrativas | Ativo (não consultado) | Sem leitura pública; consulta em consultas/supabase-readonly.sql. |
| GA4 / GTM / Search Console / outros | — | — | Ausentes | Nenhuma referência no código (git grep). |

# Histórico de implantação

| Deployment | Ambiente | Criado em (BRT) | Commit | Branch |
|---|---|---|---|---|
| 873jdtss1 | production | 19/09/2026 20:09 | 3df1d98 | main |
| 31llmvu99 | production | 05/10/2026 22:05 | 4144b66 | main |
| cw5u9mv1e | preview | 21/10/2026 14:16 | 6050a4e | feat/galeria-drive |
| imwfqae2y | production | 21/10/2026 14:24 | 078333c | main |

*IDs completos em dados/brutos-sanitizados/vercel/projeto_vercel.json. Primeiro commit do repositório: 18/09/2026 18:22; projeto Vercel criado em 18/09/2026 18:23.*

# Métodos de coleta e endpoints

- Vercel Web Analytics e Observability: `vercel metrics <métrica>` (Vercel CLI 65.4.0), que chama a API oficial `POST /metrics/v1` com a sessão já autenticada. Métricas: `vercel.analytics.page_view.count` (agregações `count` e `unique/visitorId`), `vercel.request.count`.
- Filtro KQL para páginas públicas: `NOT requestPath:/admin*`; administrativas: `requestPath:/admin*`.
- Dimensões coletadas: route, requestPath, requestHostname, referrerHostname, country, deviceType, osName, browserName, utmSource/Medium/Campaign/Content/Term, environment, botStatus. Dimensões identificadoras (visitorId, clientIp, clientUserAgent, requestId) são bloqueadas no código (`DIMENSOES_PROIBIDAS`).
- Granularidade: em janelas de 30 dias a API eleva silenciosamente a granularidade para 4 h (`query.granularity = {hours: 4}`); blocos de 4 h em UTC cruzam a meia-noite de Brasília. Por isso as séries diárias/horárias foram coletadas **dia a dia** (granularidade de 1 h respeitada, validado em todas as respostas).
- Projeto/deployments/domínios: `vercel list --json`, `vercel project inspect`, `vercel domains inspect`.
- GitHub: `gh repo view`, `gh api repos/…/traffic/{views,clones,popular/referrers,popular/paths}`, `gh pr list`, `gh api …/contributors|commits|languages`.
- Supabase: PostgREST público (`/rest/v1/blog_posts`, `/rest/v1/rpc/get_published_landing`) com a chave anon pública. Chave lida em memória do `.env.example` e nunca gravada.
- Nenhum endpoint interno ou não documentado; nenhuma escrita em produção; nenhum deploy.

## Respostas de limite registradas (evidências)

| Consulta | Resposta da API |
|---|---|
| wa_eventos_personalizados | erro: Accessing Analytics custom events requires an Enterprise or Pro plan. |
| speed_insights_lcp_7d | erro: A subscription to Speed Insights Plus is required |
| wa_historico_completo_teste | erro: The hobby plan grants access to the latest 31 days of Web Analytics data. |
| obs_requisicoes_30d_teste | erro: Observability Plus is required for this query. |
| obs_requisicoes_24h_httpStatus | erro: Observability Plus is required for this query. |
| obs_requisicoes_24h_pathType | erro: Observability Plus is required for this query. |
| obs_requisicoes_24h_cacheResult | erro: Observability Plus is required for this query. |
| obs_requisicoes_24h_environment | erro: Observability Plus is required for this query. |
| obs_requisicoes_24h_requestMethod | erro: Observability Plus is required for this query. |
| obs_funcoes_24h_status | erro: Observability Plus is required for function invocations that start more than 30 minutes ago. |
| obs_funcoes_24h_duracao | erro: Observability Plus is required for function invocations that start more than 30 minutes ago. |
| obs_funcoes_24h_duracao_p95 | erro: Observability Plus is required for function invocations that start more than 30 minutes ago. |
| obs_ttfb_24h_p75 | erro: Observability Plus is required for function invocations that start more than 30 minutes ago. |
| obs_transferencia_24h | erro: Observability Plus is required for this query. |
| obs_ai_crawlers_24h | erro: Observability Plus is required for this query. |

# Consultas SQL

Nenhuma consulta SQL foi executada no banco de produção (sem credencial de leitura autorizada). O arquivo `consultas/supabase-readonly.sql` contém 10 consultas agregadas, em transação READ ONLY com statement_timeout de 15 s, prontas para execução por pessoa autorizada, sem retorno de dados pessoais.

# Estrutura dos dados

- `dados/brutos-sanitizados/` — respostas originais das APIs (JSON), sem segredos (varredura automática de tokens).
- `dados/processados/` — CSV por tema (diário, semanal, mensal, páginas, blog, canais, dispositivos, países, requisições, validações…).
- `dados/consolidados/consolidado.json` — base única de todos os relatórios, planilha e dashboard.
- `dados/dicionario-de-dados.json` — descrição de cada campo.

# Metodologia de tratamento

1. Janela: dias completos em America/Sao_Paulo dentro da retenção (05/11 00:00 a 05/12 00:00 BRT = 05/11 03:00Z a 05/12 03:00Z). O dia corrente, parcial, foi excluído.
2. Indicadores principais = páginas públicas; /admin* apresentado à parte (equipe interna).
3. Visitantes únicos do período, da semana e do mês vêm de consultas distintas; nunca da soma de dias.
4. Séries horárias convertidas de UTC para horário de Brasília a partir de buckets de 1 h.
5. URLs agrupadas pela rota do Next.js; apex e www são unificados pela própria Vercel (requestHostname único: fecapcases.com.br). Parâmetros de consulta não fazem parte de requestPath.
6. Origens classificadas em canais por tabela documentada (`CANAIS` em processar.py); sem referência = 'Direto / sem referência identificada', nunca atribuído a WhatsApp/Instagram/QR.
7. Países com < 3 visitantes agregados em 'Outros'.
8. Consulta bem-sucedida sem eventos = zero observado; erro/limite = indisponível (nunca zero).
9. Bots: o Web Analytics só conta navegadores que executam o script; `botStatus` vazio em 100% das visualizações.

# Resultados quantitativos

| Indicador | Valor | Fonte / fórmula |
|---|---|---|
| Visualizações — páginas públicas | 304 | vercel.analytics.page_view.count (count), filtro público |
| Visitantes únicos — páginas públicas | 127 | unique/visitorId, período inteiro |
| Visualizações — todas as rotas | 347 | sem filtro |
| Visitantes — todas as rotas | 128 | sem filtro |
| Visualizações /admin | 43 | filtro admin |
| Visitantes /admin | 6 | filtro admin |
| Média diária de visualizações | 10,13 | 304 / 30 |
| Visualizações por visitante | 2,39 | views / visitantes do período |
| Pico diário | 09/11/2026: 49 | série diária |
| Pico horário | 2026-12-03 15:00-03:00: 19 | série horária (BRT) |
| Requisições HTTP (24 h) | 365 | vercel.request.count |

![Mapa de calor dia × hora](../graficos/png/13-mapa-calor-dia-hora.png)

*Mapa de calor dia × hora*

![Requisições HTTP nas últimas 24 horas](../graficos/png/15-requisicoes-http-24h.png)

*Requisições HTTP nas últimas 24 horas*

Das requisições das últimas 24 h, a maior parte veio de tráfego automatizado classificado pela Vercel (rastreadores de IA, assistentes de IA, buscadores, SEO) ou de recursos estáticos. Requisições não são visitas: a mesma visualização gera dezenas de requisições (HTML, scripts, fontes, imagens).

# Validação dos resultados

| Verificação | Esperado | Obtido | Resultado |
|---|---|---|---|
| Soma da série horária (consultas diárias) = total do período (views públicas) | 304 | 304 | OK |
| Granularidade horária efetivamente respeitada pela API em todos os dias | True | True | OK |
| Soma diária por rota = série diária | 304 | 304 | OK |
| Views públicas + admin = views de todas as rotas | 347 | 347 | OK |
| Soma das rotas = total de todas as rotas | 347 | 347 | OK |
| Soma por dispositivo = total público | 304 | 304 | OK |
| Soma por origem = total público | 304 | 304 | OK |
| Soma por país = total público | 304 | 304 | OK |
| Consultas agregadas por semana somadas = total público (tolerância 1%) | 304 | 306 | OK |
| Consultas agregadas por mês somadas = total público (tolerância 1%) | 304 | 307 | OK |
| Visitantes do período <= soma dos visitantes diários | <= 129 | 127 | OK |
| Visitantes de cada semana <= visitantes do período | <= 127 | 49 | OK |
| Ambiente: 100% produção (páginas públicas) | 304 | 304 | OK |

## Divergências entre consultas

Consultas agregadas por semana e por mês retornaram valores até 1% maiores que a soma da série diária (ex.: soma semanal 306 vs. 304). A causa não é documentada pela Vercel; os relatórios usam a série diária, consistente com o total do período.

# Cobertura histórica

| Fase | Período | Dias com dados | Situação |
|---|---|---|---|
| Divulgação (antes do evento) | 19/09/2026 a 18/10/2026 | 0/30 | Indisponível: números apagados após 31 dias |
| Durante o evento | 19/10/2026 a 23/10/2026 | 0/5 | Indisponível: números apagados após 31 dias |
| Depois do evento | 24/10/2026 a 04/12/2026 | 30/42 | Parcialmente disponível |

# Repositório GitHub

![Tráfego do repositório (14 dias)](../graficos/png/18-github-trafego.png)

*Tráfego do repositório (14 dias)*

| Indicador | Valor |
|---|---|
| Visualizações / visitantes (14 dias) | 5 / 1 |
| Clonagens / únicos (14 dias) | 8 / 6 |
| Pull requests (mesclados) | 3 (3) |
| Commits na main | 18 |
| Contribuidores | 1 |
| Criado em | 18/09/2026 |
| Visibilidade | PUBLIC |
| Linguagens (bytes) | TypeScript: 587.237, CSS: 88.933, PLpgSQL: 32.483, JavaScript: 292 |

*Janela nativa do GitHub: 14 dias. Não existiam exportações anteriores. Métricas não somadas ao site.*

# Problemas e falhas de instrumentação

1. Retenção de 31 dias sem exportação: período do evento perdido.
2. Sem eventos de conversão (ingressos, contato, patrocinadores, redes sociais).
3. Sem UTM em nenhum link de divulgação.
4. Tráfego interno da equipe em páginas públicas não é marcado.
5. Sem Speed Insights, monitor de disponibilidade ou rastreio de erros.
6. 13 requisições resolvidas para a rota /404 nas últimas 24 h, não detalháveis (origem/URL) sem Observability Plus.
7. `.env.example` versionado contém URL e chaves públicas reais do Supabase (anon/publishable). São públicas por design (já entregues ao navegador) e o RLS foi verificado, mas recomenda-se placeholders.
8. `homepageUrl` do repositório aponta para o domínio *.vercel.app, não para o domínio oficial.

# Riscos de privacidade (LGPD)

- Vercel Web Analytics não usa cookies e descarta o identificador a cada 24 h — risco baixo.
- Formulário de contato armazena nome, e-mail e mensagem em `contact_submissions`; leitura restrita a administradores (RLS verificado: 401 para anônimo). Falta política de retenção e aviso de privacidade.
- Esta auditoria não exportou dados pessoais: apenas agregados; dimensões identificadoras bloqueadas; países pequenos suprimidos; logs sanitizados.
- A pasta de auditoria está fora do Git (`.git/info/exclude`) e o ZIP contém somente entregáveis sanitizados.

# Diagnóstico de maturidade

| Critério | Nota (0–5) | Nível | Evidência |
|---|---|---|---|
| Cobertura de visualizações | 3 | Estruturado | Vercel Web Analytics ativo em todas as rotas desde o 1º deploy de produção (commit da40fea no layout raiz; incluído no 1º deploy de produção, 19/09/2026). |
| Cobertura histórica | 1 | Inicial | Retenção de 31 dias; sem exportação periódica; período do evento perdido. |
| Rastreamento de visitantes | 2 | Parcial | Visitantes únicos diários anônimos; sem recorrência nem novos/recorrentes. |
| Rastreamento de sessões | 0 | Inexistente | Inexistente. |
| Rastreamento de eventos | 0 | Inexistente | Nenhum evento personalizado no código. |
| Rastreamento de conversões | 0 | Inexistente | Cliques em ingressos, contato e patrocinadores não medidos. |
| Identificação de campanhas | 0 | Inexistente | Nenhum UTM registrado; 83,6% do tráfego sem origem atribuível. |
| Observabilidade | 1 | Inicial | Apenas 24 h de requisições, sem status HTTP; sem monitor de disponibilidade nem rastreio de erros. |
| Qualidade dos dados | 3 | Estruturado | Dados da fonte oficial, consistentes entre consultas (validações cruzadas ok, divergência ≤ 1%); admin separável por rota. |
| Segurança | 3 | Estruturado | RLS confirmado nas tabelas restritas (401 para anônimo); chaves públicas expostas apenas por design; sem segredos em código. |
| Privacidade | 3 | Estruturado | Vercel Analytics sem cookies; nenhum dado pessoal coletado pelo site para analytics. Falta aviso de privacidade sobre a coleta. |
| Capacidade de geração de relatórios | 1 | Inicial | Antes desta auditoria, somente o painel da Vercel; sem relatórios periódicos. |
| Reprodutibilidade | 3 | Estruturado | Scripts desta auditoria permitem repetir coleta e relatórios com um comando. |

# Recomendações e plano de melhoria

| Prioridade | Problema | Solução proposta | Complexidade |
|---|---|---|---|
| Crítica | Dados expiram em 31 dias | Agendar exportação mensal com `auditoria.py --fontes vercel` (executada manualmente ou em CI com token próprio) antes de cada janela expirar; guardar os JSON/CSV em local institucional. | Baixa |
| Crítica | Verificar exportações manuais do período do evento | Perguntar à equipe se houve capturas/CSV do painel da Vercel em outubro; verificar o Google Search Console do domínio (guarda 16 meses). | Baixa |
| Alta | Sem atribuição de campanhas | Padronizar UTMs (utm_source=instagram\|whatsapp\|linkedin\|qrcode, utm_medium=social\|mensagem\|impresso, utm_campaign=fecap-cases-2027-<acao>) em todos os links e QR Codes. | Baixa |
| Alta | Conversões não medidas | Instrumentar eventos registration_click, contact_form_submit, sponsor_click, social_link_click (Vercel Pro) ou adotar GA4 com consentimento. | Média |
| Alta | Plano Hobby em uso institucional | Avaliar com a FECAP plano Pro (ou programa educacional da Vercel) para a próxima edição. | Baixa (decisão administrativa) |
| Média | Sem Core Web Vitals | Instalar @vercel/speed-insights no layout raiz. | Baixa |
| Média | Sem monitoramento de disponibilidade e erros | Monitor externo gratuito de uptime para a home e /blog; alertas de deploy falho na Vercel; captura de erros (ex.: Sentry plano gratuito). | Baixa |
| Média | Tráfego interno misturado | Usar o recurso beforeSend do <Analytics /> para ignorar navegadores marcados pela equipe (flag em localStorage). | Baixa |
| Média | Search Console não verificado | Verificar/obter acesso à propriedade fecapcases.com.br e exportar desempenho mensalmente. | Baixa |
| Média | Formulário de contato sem métrica agregada | Executar periodicamente a contagem agregada de contact_submissions (somente COUNT por mês) com papel read-only. | Baixa |
| Baixa | Aviso de privacidade | Publicar página de privacidade explicando Vercel Analytics (sem cookies) e o uso dos dados do formulário. | Baixa |
| Baixa | Chaves públicas do Supabase versionadas em .env.example | Substituir valores reais por placeholders no .env.example. | Baixa |

## Nomenclatura de eventos proposta

| Evento | Descrição | Observação |
|---|---|---|
| page_view | Visualização de página | Automático no Vercel Web Analytics — NÃO enviar manualmente (duplicaria). |
| navigation_click | Clique no menu principal | Manual (rótulo do item). |
| registration_click | Clique em 'Comprar ingresso'/'Inscreva-se' | Manual; é intenção, não inscrição confirmada. |
| registration_complete | Inscrição confirmada | Só pela plataforma de ingressos (fora do site). |
| contact_form_start | Primeiro campo do formulário preenchido | Manual. |
| contact_form_submit | Envio com sucesso do formulário | Manual, após resposta OK da server action. |
| schedule_view | Abertura da programação | Coberto por page_view de /programacao; evento só se houver abas/filtros. |
| speaker_view | Abertura de card de palestrante | Manual. |
| sponsor_click | Clique em logo de patrocinador | Manual (nome do patrocinador). |
| blog_article_view | Leitura de artigo | Coberto por page_view de /blog/[slug]; evento opcional para leitura até o fim. |
| faq_open | Abertura de pergunta do FAQ | Manual (número da pergunta). |
| social_link_click | Clique em rede social | Manual (rede). |
| file_download | Download de arquivo | Manual. |
| external_link_click | Clique em link externo | Manual (domínio de destino, sem URL completa). |

# Reprodução da auditoria

```
cd auditoria-analytics-fecap-cases-2026
vercel whoami && gh auth status            # sessões já autenticadas; nenhum token no comando
python3 scripts/auditoria.py                # coleta + processamento + validação + saídas
python3 scripts/auditoria.py --offline      # só reprocessa dados já coletados
python3 scripts/auditoria.py --inicio 2026-11-05 --fim 2026-12-05 --fontes vercel,github
python3 scripts/auditoria.py --importar     # incorpora exportações manuais de importacoes/
```

# Glossário

| Termo | Definição |
|---|---|
| Visualização de página (page view) | Cada carregamento de página registrado pelo script do Vercel Web Analytics no navegador, incluindo navegações internas do site (SPA). Não inclui robôs que não executam JavaScript. |
| Visitante único | Definição da Vercel: identificador anônimo gerado a partir de um hash da requisição, sem cookies, que é descartado a cada 24 horas. Por isso, a mesma pessoa em dias diferentes pode contar como visitantes distintos em períodos longos. |
| Visitantes únicos do dia | Contagem distinta de visitantes em um único dia. Não pode ser somada entre dias para obter pessoas distintas. |
| Sessão | Sequência de interações de um visitante. O Vercel Web Analytics não expõe sessões; métrica não disponível nesta auditoria. |
| Taxa de rejeição (bounce rate) | Percentual de visitas com uma única página. Exibida no painel da Vercel, mas não exposta pela API de métricas usada; não calculada para evitar estimativas sem metodologia oficial. |
| Referenciador (referrer) | Domínio do site anterior informado pelo navegador. Aplicativos (WhatsApp, Instagram), QR Codes e políticas de privacidade frequentemente omitem esse dado — o acesso aparece como direto. |
| Acesso direto / sem referência | Visualização sem referenciador informado. Não significa digitação do endereço: inclui links abertos em aplicativos, e-mails, QR Codes e favoritos. |
| Parâmetros UTM | Etiquetas adicionadas a links de divulgação (utm_source, utm_medium, utm_campaign…) que permitem atribuir visitas a campanhas. Nenhuma foi registrada no período. |
| Requisição HTTP | Qualquer pedido recebido pelo servidor: páginas, imagens, scripts, fontes, robôs. NÃO equivale a visita nem a visualização. |
| Rastreador / crawler | Programa automatizado que percorre sites (buscadores, ferramentas de IA, SEO). A Vercel classifica parte desse tráfego em categorias. |
| Janela de retenção | Período durante o qual a ferramenta mantém os dados consultáveis. No plano Hobby da Vercel: 31 dias para Web Analytics. |
| Rota | Padrão de endereço do Next.js. Ex.: /blog/[slug] agrupa todas as páginas de artigos. |
| Rotas administrativas | Endereços /admin* usados pela equipe do CMS. Excluídos dos indicadores públicos e apresentados à parte. |
| Média diária | Total observado dividido pelo número de dias com cobertura válida (30 dias nesta auditoria). |
| Participação percentual | Valor da categoria dividido pelo total correspondente × 100. |
| Visualizações por visitante | Visualizações do período ÷ visitantes únicos do mesmo período. |
| Supressão de categorias pequenas | Agrupamento em 'Outros' de categorias geográficas com menos de 3 visitantes, para reduzir risco de reidentificação (LGPD). |
| Dado observado × indicador calculado | Observado: valor retornado pela fonte. Calculado: derivado por fórmula documentada a partir de observados. |
