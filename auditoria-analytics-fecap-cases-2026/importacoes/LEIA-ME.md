# Importações manuais

Coloque aqui exportações autorizadas (CSV) e rode `python3 scripts/auditoria.py --importar`.

- `vercel/` — CSVs exportados do painel Vercel Analytics (Pages, Referrers, Countries, Devices…), nome: `<painel>-<inicio>-<fim>.csv`
- `supabase/` — resultado de cada consulta de `consultas/supabase-readonly.sql`, nome: `q1-contatos-por-mes.csv` etc.
- `search-console/` — Desempenho › Resultados da pesquisa (Consultas, Páginas, Países, Dispositivos, Datas)

CSVs com colunas pessoais (e-mail, nome, IP, telefone, mensagem, user_id) são rejeitados automaticamente.
Esta pasta não entra no ZIP de entregáveis.
