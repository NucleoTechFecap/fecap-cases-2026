-- =====================================================================
-- Auditoria de Analytics — FECAP Cases 2026 · NúcleoTech FECAP
-- Consultas SOMENTE LEITURA e SOMENTE AGREGADAS para o banco Supabase (PostgreSQL).
--
-- Situação nesta auditoria: NÃO EXECUTADAS no banco de produção, por falta de credencial de
-- leitura autorizada (a Supabase CLI local está autenticada em outra organização). Os dados
-- públicos (publicações do blog) foram obtidos pela API REST pública — ver relatório técnico.
--
-- Como executar (pessoa autorizada da organização dona do projeto Supabase):
--   1. Dashboard Supabase › SQL Editor  — ou —  psql com um papel somente leitura.
--   2. Cole o arquivo inteiro. Ele abre uma transação READ ONLY com limite de tempo.
--   3. Exporte cada resultado em CSV para importacoes/supabase/<nome-da-consulta>.csv
--   4. Rode: python3 scripts/auditoria.py --importar
--
-- Privacidade (LGPD): nenhuma consulta retorna nome, e-mail, mensagem, IP ou identificador.
-- Tabelas reais extraídas de supabase/migrations/*.sql (commit auditado).
-- =====================================================================

begin transaction isolation level repeatable read read only;
set local statement_timeout = '15s';
set local timezone = 'America/Sao_Paulo';

-- Q1. Formulários de contato recebidos por mês (contagem apenas; sem conteúdo)
select date_trunc('month', created_at)::date as mes, count(*) as contatos_recebidos
from public.contact_submissions
group by 1 order by 1;

-- Q2. Formulários de contato por fase do evento (evento: 19 a 23/10/2026)
select case
         when created_at < '2026-10-19' then '1. pré-evento'
         when created_at < '2026-10-24' then '2. durante o evento'
         else '3. pós-evento' end as fase,
       count(*) as contatos_recebidos
from public.contact_submissions
group by 1 order by 1;

-- Q3. Publicações do blog por status (inclui rascunhos; exclui excluídas logicamente)
select status, count(*) as publicacoes,
       count(*) filter (where deleted_at is not null) as excluidas_logicamente
from public.blog_posts
group by status order by status;

-- Q4. Publicações do blog por mês de publicação
select date_trunc('month', published_at)::date as mes, count(*) as publicadas
from public.blog_posts
where status = 'published' and deleted_at is null and published_at is not null
group by 1 order by 1;

-- Q5. Versões publicadas da landing (atividade de publicação do CMS) por mês
select date_trunc('month', created_at)::date as mes, count(*) as versoes_publicadas
from public.landing_versions
group by 1 order by 1;

-- Q6. Ações registradas na auditoria do CMS, por tipo e mês (sem usuário)
select date_trunc('month', created_at)::date as mes, action, entity_type, count(*) as acoes
from public.landing_audit_logs
group by 1, 2, 3 order by 1, 4 desc;

-- Q7. Pessoas distintas que realizaram ações no CMS por mês (somente contagem)
select date_trunc('month', created_at)::date as mes, count(distinct user_id) as pessoas_ativas_no_cms
from public.landing_audit_logs
group by 1 order by 1;

-- Q8. Perfis administrativos por papel (sem nomes) — NÃO são visitantes do site
select role, count(*) as perfis
from public.profiles
group by role order by role;

-- Q9. Biblioteca de mídia: arquivos e volume por pasta
select folder, count(*) as arquivos, round(sum(size) / 1024.0 / 1024.0, 2) as megabytes
from public.landing_assets
group by folder order by 2 desc;

-- Q10. Confirmação de que não existem tabelas de analytics próprias (esperado: zero linhas)
select table_schema, table_name
from information_schema.tables
where table_schema = 'public'  -- auth.sessions existe, mas são sessões de LOGIN do painel, não visitas
  and table_name ~* '(analytics|page_?views?|visitor|session|access_log|event_log|click)';

rollback;
