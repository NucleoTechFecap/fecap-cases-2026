# Instruções de execução

## Requisitos

- Python 3.11+ com pandas, matplotlib, openpyxl, python-docx, python-pptx (ver scripts/requirements.txt).
- Google Chrome ou Chromium (gera PDFs a partir de HTML).
- Vercel CLI autenticada (`vercel login`) e vinculada (pasta .vercel do projeto).
- GitHub CLI autenticada (`gh auth login`).

## Ambiente isolado (opcional)

```
python3 -m venv scripts/.venv && scripts/.venv/bin/pip install -r scripts/requirements.txt
scripts/.venv/bin/python scripts/auditoria.py
```

## Comando central

```
python3 scripts/auditoria.py [--inicio AAAA-MM-DD] [--fim AAAA-MM-DD] [--fontes vercel,github,supabase,repositorio,vercel_projeto]
                             [--fuso America/Sao_Paulo] [--offline] [--somente-validar] [--importar] [--saida DIR] [--sem-zip]
```

| Opção | Efeito |
|---|---|
| --offline | Não acessa nenhuma API; reprocessa dados/brutos-sanitizados. |
| --somente-validar | Executa só as validações e o manifesto. |
| --importar | Lê exportações manuais em importacoes/ (CSV) antes de processar. |
| --inicio/--fim | Janela (dias locais; fim exclusivo). Recortada automaticamente à retenção de 31 dias. |
| --fontes | Fontes habilitadas. |
| --saida | Diretório para o ZIP final. |

## Exportação manual pelo painel da Vercel (caso a API não esteja disponível)

1. Acesse vercel.com › equipe Nucleo Tech's projects › projeto fecap-cases-2026 › Analytics.
2. Selecione o intervalo (máximo disponível no plano) e o ambiente Production.
3. Em cada painel (Pages, Referrers, Countries, Devices, Browsers, OS), use o menu ⋯ › Export CSV, quando disponível; caso contrário, capture a tela com o intervalo visível.
4. Salve em importacoes/vercel/<painel>-<inicio>-<fim>.csv e rode `python3 scripts/auditoria.py --importar`.
