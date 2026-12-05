# Auditoria de Analytics — FECAP Cases 2026

**NúcleoTech FECAP · Núcleo de Tecnologia · Centro Universitário FECAP**, em colaboração com a organização estudantil FECAP Cases.

Auditoria de acessos, visualizações e engajamento do site oficial **https://www.fecapcases.com.br**, feita só com dados reais e verificáveis.

> **Limitação principal:** o projeto usa o plano Hobby da Vercel, que mantém apenas **31 dias** de Web Analytics.
> Os dados disponíveis cobrem **05/11/2026 a 04/12/2026** (pós-evento). A divulgação e a semana do evento (19 a 23/10/2026)
> **não podem mais ser comprovadas**. Nenhum valor indisponível foi substituído por zero ou estimado.

## Comece por aqui

| Para | Abra |
|---|---|
| Visão rápida | `RESUMO_EXECUTIVO.md` |
| Apresentar a coordenadores/professores | `relatorios/relatorio-executivo.pdf` (ou `.docx`) · `apresentacao/resultados-fecap-cases.pptx` |
| Explorar os números | `dashboard/index.html` (abre offline, sem login) · `planilhas/analytics-fecap-cases-2026.xlsx` |
| Detalhes técnicos e reprodução | `relatorios/relatorio-tecnico.pdf` · `documentacao/instrucoes-de-execucao.md` |
| O que não pôde ser medido | `relatorios/limitacoes.md` · `documentacao/metricas-indisponiveis.md` |
| Próximos passos | `relatorios/plano-de-melhorias.md` · `relatorios/diagnostico-analytics.md` |
| Status da auditoria | `CHECKLIST_AUDITORIA.md` · `MANIFESTO_AUDITORIA.json` |

## Estrutura

```
relatorios/      relatório executivo (PDF/DOCX/HTML), técnico (PDF/MD/HTML), metodologia, limitações, diagnóstico, plano
apresentacao/    resultados-fecap-cases.pptx e .pdf (15 slides)
planilhas/       analytics-fecap-cases-2026.xlsx (24 abas, filtros, fórmulas)
dashboard/       painel offline (index.html + data.js/data.json)
dados/           brutos-sanitizados/ → processados/ (CSV) → consolidados/consolidado.json
graficos/        png/ e svg/ + indice.json (inclui os gráficos não gerados e o motivo)
evidencias/      respostas originais que comprovam limites, retenção, RLS e integrações
scripts/         auditoria.py (comando central), coleta/, processamento/, validacao/, geracao-relatorios/
consultas/       supabase-readonly.sql (agregados, READ ONLY, não executadas — falta autorização)
importacoes/     coloque aqui exportações manuais (CSV) e rode com --importar
documentacao/    instruções, fontes, permissões, métricas indisponíveis, glossário
```

## Reexecutar

```bash
cd auditoria-analytics-fecap-cases-2026
python3 scripts/auditoria.py            # coleta + tudo (requer `vercel login` e `gh auth login`)
python3 scripts/auditoria.py --offline  # só reprocessa
```

## Privacidade e segurança

- Somente operações de leitura. Nenhum deploy, migration, escrita no banco ou push.
- Somente dados agregados; dimensões identificadoras (visitorId, IP, user-agent) são bloqueadas no código.
- Países com menos de 3 visitantes foram agregados. Logs e JSONs passam por varredura automática de segredos.
- A pasta está excluída do Git localmente (`.git/info/exclude`). **Uso interno; compartilhe só os relatórios.**
