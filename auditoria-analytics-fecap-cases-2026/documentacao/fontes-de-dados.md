# Fontes de dados

| Fonte | Acesso | Cobertura | Situação | Observação |
|---|---|---|---|---|
| Vercel Web Analytics | Vercel CLI autenticada (conta nucleotechfecap) → API oficial de Observability (`vercel metrics`) | 05/11/2026 a 04/12/2026 (30 dias completos, horário de Brasília) | Parcialmente disponível | Plano Hobby limita consultas aos últimos 31 dias. Pré-evento e evento indisponíveis por retenção. |
| Vercel Observability (requisições) | Vercel CLI / API oficial | Últimas 24 horas (totais, robôs, rotas, domínio) | Parcialmente disponível | Códigos HTTP, cache, funções e histórico > 24 h exigem Observability Plus. |
| Vercel Speed Insights | Vercel CLI | — | Indisponível por limitação técnica | Pacote @vercel/speed-insights não instalado e assinatura Speed Insights Plus não contratada. |
| Vercel — eventos personalizados | Vercel CLI | — | Não coletada historicamente | Nenhum track() no código; consulta exige plano Pro/Enterprise. |
| Vercel — projeto e deployments | Vercel CLI (`vercel list`, `project inspect`, `domains inspect`) | Desde 18/09/2026 | Disponível e verificada | 4 deployments (3 produção, 1 preview). |
| Supabase (dados públicos) | API REST pública com chave anon (somente o que o RLS libera) | Estado atual | Parcialmente disponível | Publicações do blog e conteúdo publicado. Tabelas restritas (contatos, perfis, auditoria) retornaram 401, como esperado. |
| Supabase (dados restritos) | Exige conexão autorizada de leitura (Dashboard, SQL Editor ou papel read-only) | — | Indisponível por falta de autorização | A Supabase CLI local está autenticada em outra organização. Consultas prontas em consultas/supabase-readonly.sql. |
| GitHub — tráfego do repositório | gh CLI autenticada (NucleoTechFecap) | Últimos 14 dias (21/11 a 04/12/2026) | Parcialmente disponível | Limite nativo do GitHub; não havia exportações anteriores. |
| GitHub — histórico do repositório | gh CLI + git | Desde 18/09/2026 | Disponível e verificada |  |
| Código-fonte | Leitura local do repositório | Commit auditado | Disponível e verificada |  |
| Google Analytics 4 / Tag Manager | — | — | Não coletada historicamente | Nenhuma integração no código. |
| Google Search Console | Exige acesso à propriedade do domínio | — | Indisponível por falta de autorização | Não foi possível verificar se a propriedade existe. Se existir, guarda 16 meses de dados — inclusive o período do evento. |
| Cloudflare / Clarity / Plausible / Umami / PostHog / Matomo | — | — | Não aplicável | Nenhuma integração encontrada; DNS servido pela Vercel. |
