# Changelog — Auditoria de Analytics FECAP Cases 2026

## 1.0.0 — 2026-12-05
- Primeira execução completa da auditoria sobre o commit `6050a4e` (branch `feat/galeria-drive`, idêntico ao conteúdo de produção `078333c` exceto pelo merge).
- Coleta via API oficial de Observability da Vercel (`vercel metrics`), GitHub (`gh`), Supabase público (PostgREST anon) e repositório local.
- Correção metodológica durante a execução: consultas de 30 dias tinham granularidade elevada pela API para 4 h, deslocando dias e horários em Brasília; a coleta passou a ser feita dia a dia, com verificação automática da granularidade efetiva.
- Entregáveis: relatórios executivo e técnico, planilha (24 abas), 16 gráficos (PNG + SVG), dashboard offline, apresentação (15 slides), scripts reproduzíveis, consultas SQL somente leitura, manifesto e checklist.
