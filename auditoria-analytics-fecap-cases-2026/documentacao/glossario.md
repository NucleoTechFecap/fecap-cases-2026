# Glossário

| Termo | Definição |
|---|---|
| Visualização de página (page view) | Cada carregamento de página registrado pelo script do Vercel Web Analytics no navegador, incluindo navegações internas do site (SPA). Não inclui robôs que não executam JavaScript. |
| Visitante único | Definição da Vercel: identificador anônimo gerado a partir de um hash da requisição, sem cookies, que é descartado a cada 24 horas. Por isso, a mesma pessoa em dias diferentes pode contar como visitantes distintos em períodos longos. |
| Visitantes únicos do dia | Contagem distinta de visitantes em um único dia. Não pode ser somada entre dias para obter pessoas distintas. |
| Sessão | Sequência de interações de um visitante. O Vercel Web Analytics não expõe sessões; métrica não disponível nesta auditoria. |
| Taxa de rejeição (bounce rate) | Percentual de visitas com uma única página. Exibida no painel da Vercel, mas não exposta pela API de métricas usada; não calculada para evitar estimativas sem metodologia oficial. |
| Referenciador (referrer) | Domínio do site anterior informado pelo navegador. Aplicativos (WhatsApp, Instagram), QR Codes e políticas de privacidade frequentemente omitem esse dado — o acesso aparece como direto. |
| Acesso direto / sem referência | Visualização sem referenciador informado. Não significa digitação do endereço: inclui links abertos em aplicativos, e-mails, QR Codes e favoritos. |
| Parâmetros UTM | Etiquetas adicionadas a links de divulgação (utm_source, utm_medium, utm_campaign…) que permitem atribuir visitas a campanhas. Nenhuma foi registrada no período. |
| Requisição HTTP | Qualquer pedido recebido pelo servidor: páginas, imagens, scripts, fontes, robôs. NÃO equivale a visita nem a visualização. |
| Rastreador / crawler | Programa automatizado que percorre sites (buscadores, ferramentas de IA, SEO). A Vercel classifica parte desse tráfego em categorias. |
| Janela de retenção | Período durante o qual a ferramenta mantém os dados consultáveis. No plano Hobby da Vercel: 31 dias para Web Analytics. |
| Rota | Padrão de endereço do Next.js. Ex.: /blog/[slug] agrupa todas as páginas de artigos. |
| Rotas administrativas | Endereços /admin* usados pela equipe do CMS. Excluídos dos indicadores públicos e apresentados à parte. |
| Média diária | Total observado dividido pelo número de dias com cobertura válida (30 dias nesta auditoria). |
| Participação percentual | Valor da categoria dividido pelo total correspondente × 100. |
| Visualizações por visitante | Visualizações do período ÷ visitantes únicos do mesmo período. |
| Supressão de categorias pequenas | Agrupamento em 'Outros' de categorias geográficas com menos de 3 visitantes, para reduzir risco de reidentificação (LGPD). |
| Dado observado × indicador calculado | Observado: valor retornado pela fonte. Calculado: derivado por fórmula documentada a partir de observados. |
