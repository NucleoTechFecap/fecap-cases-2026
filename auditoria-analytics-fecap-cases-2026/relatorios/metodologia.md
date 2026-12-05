# Metodologia — Auditoria de Analytics FECAP Cases 2026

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
