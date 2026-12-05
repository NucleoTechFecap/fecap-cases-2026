# Permissões necessárias

| Fonte | Permissão | Onde obter | Formato esperado para importação |
|---|---|---|---|
| Vercel Web Analytics | Membro da equipe 'Nucleo Tech's projects' (leitura) | `vercel login` (OAuth). Nunca colar token em chat. | Automático (JSON) ou CSV exportado do painel em importacoes/vercel/ |
| Vercel — histórico > 31 dias | Plano Pro/Enterprise (retenção maior) — decisão administrativa | Painel Vercel › Settings › Billing | — |
| Vercel Observability Plus | Assinatura add-on | Painel Vercel › Observability | — |
| Supabase (agregados restritos) | Papel somente leitura ou acesso ao SQL Editor do projeto vphuduiodyeyhgolwcab | Owner da organização Supabase | CSV por consulta em importacoes/supabase/<consulta>.csv |
| Google Search Console | Usuário com acesso de leitura à propriedade fecapcases.com.br | search.google.com/search-console › Configurações › Usuários | CSV de 'Desempenho' em importacoes/search-console/ |
| GitHub traffic | Push/admin no repositório | `gh auth login` | Automático |
