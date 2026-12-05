# Limitações da auditoria

1. Retenção de 31 dias do Vercel Web Analytics (plano Hobby): os dados de 19/09 a 04/11/2026, que incluem a divulgação e a semana do evento (19 a 23/10/2026), expiraram e não podem ser recuperados pela API.
2. Os números desta auditoria representam somente o período de 05/11 a 04/12/2026, ou seja, uma fase pós-evento. Eles NÃO representam o alcance total da plataforma e não devem ser apresentados como tal.
3. Visitantes únicos da Vercel são estimados por um identificador anônimo diário; em períodos longos, a mesma pessoa pode ser contada mais de uma vez. O total de 30 dias é a contagem oficial da fonte, não um censo de pessoas.
4. Bloqueadores de anúncios e navegadores com proteção de rastreamento podem impedir o script de Analytics; os números são um piso, não um teto.
5. Acessos internos da equipe às páginas públicas não podem ser separados (não há marcação de tráfego interno); apenas as rotas /admin foram excluídas.
6. Origem de tráfego depende do referenciador enviado pelo navegador: 83,6% das visualizações chegaram sem referência e não podem ser atribuídas a um canal.
7. Não há instrumentação de eventos, conversões, sessões, tempo de permanência ou UTMs.
8. Requisições HTTP só estão disponíveis para as últimas 24 horas e sem código de status.
9. Dados restritos do Supabase (contatos, auditoria do CMS, usuários) não foram consultados por falta de credencial de leitura autorizada.
10. Consultas agregadas distintas da API podem divergir em até 1% (ex.: soma semanal 306 vs. série 304); os relatórios usam a série diária como base.
11. Métricas de tráfego do GitHub cobrem só 14 dias e não se relacionam com o site.

## Métricas indisponíveis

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
