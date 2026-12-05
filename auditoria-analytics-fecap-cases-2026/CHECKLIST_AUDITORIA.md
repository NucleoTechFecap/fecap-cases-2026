# Checklist da auditoria

Gerado em 2026-12-05T21:18:55Z · commit 6050a4e

- [x] Código-fonte analisado (rotas, layout, dependências, migrations, proxy, histórico git)
- [x] Fontes de Analytics identificadas (somente Vercel Web Analytics ativo)
- [x] Implementação do monitoramento verificada (layout raiz, 1º deploy de produção, endpoint de coleta ativo)
- [x] Dados históricos disponíveis coletados (Vercel: 30 dias; GitHub: 14 dias)
- [x] Limitações documentadas (relatorios/limitacoes.md, documentacao/metricas-indisponiveis.md)
- [x] Informações validadas (validações cruzadas)
- [x] Métricas de tráfego diferenciadas (visualizações × visitantes × requisições × GitHub)
- [x] Gráficos possíveis gerados (PNG + SVG); não gerados documentados
- [x] Planilha consolidada
- [x] Relatório executivo (PDF + DOCX)
- [x] Relatório técnico (PDF + MD)
- [x] Dashboard offline
- [x] Apresentação institucional (PPTX + PDF)
- [x] Scripts e procedimentos documentados
- [x] Nenhuma credencial ou dado pessoal exposto (varredura automática)
- [x] Nenhum dado fictício utilizado
- [x] Nenhuma alteração em produção (sem deploy, migration, escrita no banco, push)

## Classificação

**Parcialmente concluída** — todos os critérios atendidos; os critérios abaixo dependem de dados que não existem mais ou de autorizações externas:

- Período pré-evento e evento: indisponível por retenção (não recuperável pela API).
- Agregados restritos do Supabase (contatos, auditoria do CMS): aguardam execução autorizada de consultas/supabase-readonly.sql.
- Google Search Console: aguarda acesso à propriedade.
- Taxa de rejeição: exportação manual do painel da Vercel.
