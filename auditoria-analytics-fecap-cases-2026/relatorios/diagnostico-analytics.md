# Diagnóstico de maturidade de Analytics

Escala: 0 — Inexistente · 1 — Inicial · 2 — Parcial · 3 — Estruturado · 4 — Avançado · 5 — Consolidado. Notas fundamentadas em evidências coletadas nesta auditoria.

| Critério | Nota | Nível | Evidência |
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

Média geral: 1,5 de 5 (Inicial a Parcial).
