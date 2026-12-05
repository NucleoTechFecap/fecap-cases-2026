# Métricas indisponíveis

Ausência de dado não é ausência de acesso. Nenhuma métrica indisponível foi substituída por zero.

| Métrica | Classificação | Motivo | Como obter |
|---|---|---|---|
| Visualizações e visitantes de 19/09 a 04/11/2026 (pré-evento, evento e início do pós-evento) | Indisponível por retenção histórica | O plano Hobby da Vercel só permite consultar os últimos 31 dias. A API retornou: "The hobby plan grants access to the latest 31 days of Web Analytics data". | Verificar se alguém da equipe exportou CSVs do painel durante o evento; caso contrário, os dados são irrecuperáveis. Importar em importacoes/vercel/. |
| Sessões, novos e recorrentes | Indisponível por limitação técnica | O Vercel Web Analytics não mede sessões nem recorrência (identificador descartado a cada 24 h). | Exige ferramenta com sessões (ex.: GA4). |
| Taxa de rejeição | Parcialmente disponível | Exibida no painel da Vercel, não exposta pela API de métricas consultada. | Exportar manualmente do painel (Analytics → Bounce rate). |
| Tempo médio de permanência / engajamento | Indisponível por limitação técnica | Vercel Web Analytics não mede tempo. | Exige GA4 ou similar. |
| Cidades e regiões | Indisponível por limitação técnica | A API expõe somente país. | — |
| Eventos personalizados, cliques em CTA, links externos, formulários | Não coletada historicamente | Nenhum evento instrumentado no código; plano Hobby não permite eventos. | Instrumentar (ver plano de melhorias) e contratar Pro ou usar GA4. |
| Campanhas UTM | Não coletada historicamente | Nenhum link de divulgação com UTM chegou ao site no período (100% vazio). | Padronizar UTMs em toda divulgação. |
| Formulários de contato enviados | Indisponível por falta de autorização | Tabela contact_submissions sem leitura pública (RLS correto). | Rodar consulta agregada de consultas/supabase-readonly.sql com papel autorizado. |
| Inscrições confirmadas / ingressos | Não aplicável | Ingressos são vendidos em plataforma externa; o site só leva o visitante até ela. | Solicitar relatório à plataforma de ingressos. |
| Requisições HTTP por status, cache, funções, banda | Indisponível por limitação técnica | Exigem Observability Plus. | Contratar Observability Plus ou configurar Log Drain. |
| Requisições HTTP históricas (> 24 h) | Indisponível por retenção histórica | Plano gratuito de Observability. | — |
| Core Web Vitals (Speed Insights) | Não coletada historicamente | Pacote não instalado. | Instalar @vercel/speed-insights. |
| Impressões e cliques orgânicos (Search Console) | Indisponível por falta de autorização | Sem acesso à propriedade. | Exportar Desempenho → Resultados da pesquisa (CSV) para importacoes/search-console/. |
| Acessos administrativos e publicações (logs de auditoria do CMS) | Indisponível por falta de autorização | landing_audit_logs sem leitura pública. | Consulta agregada em consultas/supabase-readonly.sql. |
