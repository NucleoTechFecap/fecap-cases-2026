# Plano de melhorias de Analytics e observabilidade

Propostas documentadas. **Nada foi implantado em produção nesta auditoria.**

### [Crítica] Dados expiram em 31 dias

- **Impacto:** Perda permanente do histórico (já ocorreu com o período do evento).
- **Solução:** Agendar exportação mensal com `auditoria.py --fontes vercel` (executada manualmente ou em CI com token próprio) antes de cada janela expirar; guardar os JSON/CSV em local institucional.
- **Complexidade:** Baixa
- **Resultado esperado:** Histórico contínuo a partir de agora.

### [Crítica] Verificar exportações manuais do período do evento

- **Impacto:** Sem elas, não há como comprovar o alcance durante o evento.
- **Solução:** Perguntar à equipe se houve capturas/CSV do painel da Vercel em outubro; verificar o Google Search Console do domínio (guarda 16 meses).
- **Complexidade:** Baixa
- **Resultado esperado:** Possível recuperação parcial de indicadores do evento.

### [Alta] Sem atribuição de campanhas

- **Impacto:** Impossível medir o retorno de Instagram, WhatsApp, LinkedIn e QR Codes.
- **Solução:** Padronizar UTMs (utm_source=instagram|whatsapp|linkedin|qrcode, utm_medium=social|mensagem|impresso, utm_campaign=fecap-cases-2027-<acao>) em todos os links e QR Codes.
- **Complexidade:** Baixa
- **Resultado esperado:** Origem atribuível para a maior parte das visitas.

### [Alta] Conversões não medidas

- **Impacto:** Não se sabe quantos visitantes foram para a compra de ingressos ou enviaram contato.
- **Solução:** Instrumentar eventos registration_click, contact_form_submit, sponsor_click, social_link_click (Vercel Pro) ou adotar GA4 com consentimento.
- **Complexidade:** Média
- **Resultado esperado:** Funil visita → clique em ingresso → contato.

### [Alta] Plano Hobby em uso institucional

- **Impacto:** Retenção curta, sem eventos; os termos do plano Hobby destinam-se a uso pessoal e não comercial — avaliar a adequação ao uso institucional.
- **Solução:** Avaliar com a FECAP plano Pro (ou programa educacional da Vercel) para a próxima edição.
- **Complexidade:** Baixa (decisão administrativa)
- **Resultado esperado:** Retenção estendida e eventos personalizados.

### [Média] Sem Core Web Vitals

- **Impacto:** Desempenho percebido não monitorado.
- **Solução:** Instalar @vercel/speed-insights no layout raiz.
- **Complexidade:** Baixa
- **Resultado esperado:** LCP, INP, CLS por rota.

### [Média] Sem monitoramento de disponibilidade e erros

- **Impacto:** Quedas e erros 5xx passam despercebidos.
- **Solução:** Monitor externo gratuito de uptime para a home e /blog; alertas de deploy falho na Vercel; captura de erros (ex.: Sentry plano gratuito).
- **Complexidade:** Baixa
- **Resultado esperado:** Disponibilidade comprovável.

### [Média] Tráfego interno misturado

- **Impacto:** Equipe infla visualizações das páginas públicas.
- **Solução:** Usar o recurso beforeSend do <Analytics /> para ignorar navegadores marcados pela equipe (flag em localStorage).
- **Complexidade:** Baixa
- **Resultado esperado:** Indicadores públicos mais limpos.

### [Média] Search Console não verificado

- **Impacto:** Sem dados de impressões/cliques orgânicos (14,8% do tráfego vem de busca).
- **Solução:** Verificar/obter acesso à propriedade fecapcases.com.br e exportar desempenho mensalmente.
- **Complexidade:** Baixa
- **Resultado esperado:** Consultas e posições de busca.

### [Média] Formulário de contato sem métrica agregada

- **Impacto:** Conversão de contato desconhecida.
- **Solução:** Executar periodicamente a contagem agregada de contact_submissions (somente COUNT por mês) com papel read-only.
- **Complexidade:** Baixa
- **Resultado esperado:** Contatos por mês.

### [Baixa] Aviso de privacidade

- **Impacto:** Transparência LGPD sobre a coleta de métricas e do formulário.
- **Solução:** Publicar página de privacidade explicando Vercel Analytics (sem cookies) e o uso dos dados do formulário.
- **Complexidade:** Baixa
- **Resultado esperado:** Conformidade e transparência.

### [Baixa] Chaves públicas do Supabase versionadas em .env.example

- **Impacto:** Baixo (chaves anon/publishable são públicas por design e protegidas por RLS), mas prática não recomendada.
- **Solução:** Substituir valores reais por placeholders no .env.example.
- **Complexidade:** Baixa
- **Resultado esperado:** Higiene de configuração.

## Padronização de UTM

| Parâmetro | Valores sugeridos |
|---|---|
| utm_source | instagram, whatsapp, linkedin, tiktok, email, qrcode, site-fecap, parceiro-<nome> |
| utm_medium | social, mensagem, email, impresso, referral, pago |
| utm_campaign | fecap-cases-2027-<acao> (ex.: fecap-cases-2027-lancamento) |
| utm_content | variação da peça (story-1, post-carrossel, cartaz-a3) |

## Eventos personalizados propostos

| Evento | Descrição | Observação |
|---|---|---|
| page_view | Visualização de página | Automático no Vercel Web Analytics — NÃO enviar manualmente (duplicaria). |
| navigation_click | Clique no menu principal | Manual (rótulo do item). |
| registration_click | Clique em 'Comprar ingresso'/'Inscreva-se' | Manual; é intenção, não inscrição confirmada. |
| registration_complete | Inscrição confirmada | Só pela plataforma de ingressos (fora do site). |
| contact_form_start | Primeiro campo do formulário preenchido | Manual. |
| contact_form_submit | Envio com sucesso do formulário | Manual, após resposta OK da server action. |
| schedule_view | Abertura da programação | Coberto por page_view de /programacao; evento só se houver abas/filtros. |
| speaker_view | Abertura de card de palestrante | Manual. |
| sponsor_click | Clique em logo de patrocinador | Manual (nome do patrocinador). |
| blog_article_view | Leitura de artigo | Coberto por page_view de /blog/[slug]; evento opcional para leitura até o fim. |
| faq_open | Abertura de pergunta do FAQ | Manual (número da pergunta). |
| social_link_click | Clique em rede social | Manual (rede). |
| file_download | Download de arquivo | Manual. |
| external_link_click | Clique em link externo | Manual (domínio de destino, sem URL completa). |

## Cronograma sugerido

1. Imediato: verificar exportações antigas e Search Console; agendar exportação mensal.
2. Antes da próxima divulgação: UTMs padronizados e QR Codes com UTM.
3. Próxima versão do site: eventos de conversão, Speed Insights, marcação de tráfego interno, página de privacidade.
4. Próxima edição: avaliar plano Pro e dashboard administrativo de métricas.
