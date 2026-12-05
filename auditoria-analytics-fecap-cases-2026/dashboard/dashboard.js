/* Painel offline da auditoria — lê window.AUDITORIA_DATA (data.js) e window.AUDITORIA_TEXTOS (textos.js).
   Sem dependências externas, sem rede, sem credenciais. */
(function () {
  "use strict";
  const D = window.AUDITORIA_DATA, TX = window.AUDITORIA_TEXTOS || {};
  const AZUL = "#392bfa", LARANJA = "#ff4b23", VERDE = "#0f8a6a", OCRE = "#c98a00";
  const NS = "http://www.w3.org/2000/svg";
  const $ = (id) => document.getElementById(id);
  const fmt = (n) => (n === null || n === undefined) ? "—" : Number(n).toLocaleString("pt-BR", { maximumFractionDigits: 1 });
  const dBR = (iso) => iso.split("-").reverse().join("/");
  const tip = $("tooltip");
  const NOMES = { "Direto / sem referência identificada": "Sem origem identificada", "Pesquisa orgânica": "Buscas (Google e outros)",
    "Agregador de links (bio de redes sociais)": "Linktree", "Materiais de divulgação": "Canva", "Redes sociais": "Facebook" };
  const nome = (v) => NOMES[v] || v;

  function mostrarTip(ev, html) { tip.innerHTML = html; tip.hidden = false; moverTip(ev); }
  function moverTip(ev) {
    const x = ev.clientX ?? (ev.target.getBoundingClientRect().left + 10);
    const y = ev.clientY ?? ev.target.getBoundingClientRect().top;
    tip.style.left = Math.min(x + 14, innerWidth - 290) + "px"; tip.style.top = (y + 14) + "px";
  }
  function esconderTip() { tip.hidden = true; }
  function el(tag, attrs, pai) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (pai) pai.appendChild(e);
    return e;
  }
  function interativo(node, html) {
    node.setAttribute("tabindex", "0"); node.classList.add("barra");
    node.addEventListener("mouseenter", (e) => mostrarTip(e, html));
    node.addEventListener("mousemove", moverTip);
    node.addEventListener("mouseleave", esconderTip);
    node.addEventListener("focus", (e) => mostrarTip(e, html));
    node.addEventListener("blur", esconderTip);
  }

  // ---------- Gráfico de colunas (série diária)
  function colunas(alvo, rotulos, valores, cor, tipFn) {
    const c = $(alvo); c.innerHTML = "";
    const W = 1100, H = 260, m = { t: 18, r: 10, b: 30, l: 40 };
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Gráfico de colunas" }, c);
    const max = Math.max(1, ...valores.filter((v) => v != null));
    const passo = niceStep(max);
    const topo = Math.ceil(max / passo) * passo;
    const y = (v) => m.t + (H - m.t - m.b) * (1 - v / topo);
    for (let v = 0; v <= topo; v += passo) {
      el("line", { x1: m.l, x2: W - m.r, y1: y(v), y2: y(v), class: "grade" }, svg);
      el("text", { x: m.l - 6, y: y(v) + 4, "text-anchor": "end" }, svg).textContent = v;
    }
    const bw = (W - m.l - m.r) / Math.max(1, valores.length);
    const top3 = valores.map((v, i) => [v ?? 0, i]).sort((a, b) => b[0] - a[0]).slice(0, 3).map((x) => x[1]);
    valores.forEach((v, i) => {
      const x = m.l + i * bw + bw * 0.14, w = bw * 0.72;
      const val = v ?? 0, h = Math.max(val > 0 ? 2 : 0, y(0) - y(val));
      const r = el("rect", { x, y: y(0) - h, width: w, height: h, rx: Math.min(4, w / 2), fill: cor }, svg);
      const alvoHit = el("rect", { x: m.l + i * bw, y: m.t, width: bw, height: H - m.t - m.b, fill: "transparent" }, svg);
      interativo(alvoHit, tipFn(i));
      alvoHit.addEventListener("mouseenter", () => r.setAttribute("opacity", ".75"));
      alvoHit.addEventListener("mouseleave", () => r.setAttribute("opacity", "1"));
      if (top3.includes(i) && val > 0) el("text", { x: x + w / 2, y: y(val) - 5, "text-anchor": "middle", class: "valor" }, svg).textContent = val;
      if (valores.length <= 40 && (i % Math.ceil(valores.length / 12) === 0)) el("text", { x: x + w / 2, y: H - 10, "text-anchor": "middle" }, svg).textContent = rotulos[i];
    });
  }
  function niceStep(max) { const raw = max / 4; const p = Math.pow(10, Math.floor(Math.log10(raw || 1))); return [1, 2, 5, 10].map((k) => k * p).find((s) => s >= raw) || p * 10; }

  // ---------- Barras horizontais
  function barrasH(alvo, itens, cor, onClick) {
    const c = $(alvo); c.innerHTML = "";
    if (!itens.length) { c.innerHTML = "<p>Sem dados para o filtro atual.</p>"; return; }
    const lh = 34, W = 560, labelW = 200, H = itens.length * lh + 8;
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Gráfico de barras", class: "hb" }, c);
    const max = Math.max(...itens.map((i) => i.valor), 1), area = W - labelW - 130;
    itens.forEach((it, k) => {
      const y = 4 + k * lh;
      const t = el("text", { x: labelW - 8, y: y + lh / 2 + 4, "text-anchor": "end", class: "rotulo" }, svg);
      t.textContent = it.rotulo.length > 24 ? it.rotulo.slice(0, 23) + "…" : it.rotulo;
      const w = Math.max(it.valor > 0 ? 3 : 0, area * it.valor / max);
      const r = el("rect", { x: labelW, y: y + 5, width: w, height: lh - 10, rx: 4, fill: it.cor || cor }, svg);
      el("text", { x: labelW + w + 6, y: y + lh / 2 + 4, class: "valor" }, svg).textContent = fmt(it.valor) + (it.extra ? "  " + it.extra : "");
      const hit = el("rect", { x: 0, y, width: W, height: lh, fill: "transparent" }, svg);
      interativo(hit, `<strong>${it.rotulo}</strong><br>${it.tip || fmt(it.valor)}`);
      hit.addEventListener("mouseenter", () => r.setAttribute("opacity", ".75"));
      hit.addEventListener("mouseleave", () => r.setAttribute("opacity", "1"));
      if (onClick) { hit.style.cursor = "pointer"; hit.addEventListener("click", () => onClick(it)); hit.addEventListener("keydown", (e) => { if (e.key === "Enter") onClick(it); }); }
    });
  }

  // ---------- Mapa de calor
  function calor(alvo) {
    const c = $(alvo); c.innerHTML = "";
    const mc = D.mapa_calor, W = 560, cw = 20, ch = 26, l = 40, t = 6;
    const svg = el("svg", { viewBox: `0 0 ${W} ${t + 7 * ch + 26}`, role: "img", "aria-label": "Mapa de calor dia por hora" }, c);
    const max = Math.max(...mc.valores.flat(), 1);
    mc.valores.forEach((linha, i) => {
      el("text", { x: l - 6, y: t + i * ch + ch / 2 + 4, "text-anchor": "end" }, svg).textContent = mc.dias[i];
      linha.forEach((v, h) => {
        const a = v === 0 ? 0.04 : 0.15 + 0.85 * (v / max);
        const r = el("rect", { x: l + h * cw + 1, y: t + i * ch + 1, width: cw - 2, height: ch - 2, rx: 3, fill: AZUL, "fill-opacity": a }, svg);
        interativo(r, `<strong>${mc.dias[i]}, ${String(h).padStart(2, "0")}h</strong><br>${v} visualizações`);
      });
    });
    for (let h = 0; h < 24; h += 3) el("text", { x: l + h * cw + cw / 2, y: t + 7 * ch + 16, "text-anchor": "middle" }, svg).textContent = String(h).padStart(2, "0") + "h";
  }

  function tabela(alvo, cabec, linhas, numCols = []) {
    const th = cabec.map((h, i) => `<th class="${numCols.includes(i) ? "num" : ""}">${h}</th>`).join("");
    const tr = linhas.map((l) => "<tr>" + l.map((v, i) => `<td class="${numCols.includes(i) ? "num" : ""}">${v ?? "—"}</td>`).join("") + "</tr>").join("");
    $(alvo).innerHTML = `<table><thead><tr>${th}</tr></thead><tbody>${tr}</tbody></table>`;
  }
  function tagSituacao(s) {
    const cls = /^Disponível/.test(s) ? "ok" : /^Parcial/.test(s) ? "parcial" : "nao";
    return `<span class="tag ${cls}">${s}</span>`;
  }

  // ---------- Estado e filtros
  const dias = D.diario.map((d) => d.data);
  const estado = { ini: dias[0], fim: dias[dias.length - 1], pagina: "", canal: "", disp: "" };
  const somaPor = (mapaDia, sel) => {
    const out = {};
    dias.filter((d) => d >= estado.ini && d <= estado.fim).forEach((d) => {
      const g = mapaDia[d] || {};
      for (const k in g) if (!sel || k === sel) out[k] = (out[k] || 0) + g[k];
    });
    return out;
  };

  function preencherFiltros() {
    $("f-ini").min = $("f-fim").min = dias[0]; $("f-ini").max = $("f-fim").max = dias[dias.length - 1];
    $("f-ini").value = estado.ini; $("f-fim").value = estado.fim;
    const add = (sel, vals) => vals.forEach((v) => { const o = document.createElement("option"); o.value = v; o.textContent = nome(v); $(sel).appendChild(o); });
    add("f-pagina", D.paginas.map((p) => p.pagina));
    add("f-canal", D.canais.map((c) => c.canal));
    add("f-disp", D.dispositivos.map((d) => d.categoria));
    $("f-ini").addEventListener("change", (e) => { estado.ini = e.target.value || dias[0]; render(); });
    $("f-fim").addEventListener("change", (e) => { estado.fim = e.target.value || dias[dias.length - 1]; render(); });
    // A fonte não cruza página × canal × dispositivo por dia: um segmento por vez.
    [["f-pagina", "pagina"], ["f-canal", "canal"], ["f-disp", "disp"]].forEach(([id, k]) => $(id).addEventListener("change", (e) => {
      ["pagina", "canal", "disp"].forEach((o) => { if (o !== k) { estado[o] = ""; $("f-" + (o === "disp" ? "disp" : o)).value = ""; } });
      estado[k] = e.target.value; render();
    }));
    $("f-limpar").addEventListener("click", () => {
      Object.assign(estado, { ini: dias[0], fim: dias[dias.length - 1], pagina: "", canal: "", disp: "" });
      ["f-pagina", "f-canal", "f-disp"].forEach((i) => ($(i).value = "")); $("f-ini").value = estado.ini; $("f-fim").value = estado.fim; render();
    });
  }

  function serieFiltrada() {
    const sel = D.diario.filter((d) => d.data >= estado.ini && d.data <= estado.fim);
    const val = (d) => estado.pagina ? (D.paginas_por_dia[d.data] || {})[estado.pagina] || 0
      : estado.canal ? (D.canais_por_dia[d.data] || {})[estado.canal] || 0
      : estado.disp ? (D.dispositivos_por_dia[d.data] || {})[estado.disp] || 0
      : d.visualizacoes;
    return sel.map((d) => ({ ...d, v: val(d) }));
  }

  function cards() {
    const s = serieFiltrada(), k = D.kpis;
    const total = s.reduce((a, d) => a + d.v, 0);
    const completo = estado.ini === dias[0] && estado.fim === dias[dias.length - 1];
    const segmento = nome(estado.pagina || estado.canal || estado.disp);
    const somaVis = s.reduce((a, d) => a + (d.visitantes_unicos_do_dia || 0), 0);
    const pico = s.reduce((a, d) => (d.v > a.v ? d : a), { v: -1 });
    const cartoes = [
      { rot: "Páginas visualizadas", val: fmt(total), det: `${s.length} dias · média ${fmt(total / Math.max(1, s.length))} por dia` + (segmento ? ` · filtro: ${segmento}` : "") },
      segmento ? { rot: "Visitantes", nd: true, val: "Não disponível com este filtro", det: "A ferramenta não informa visitantes separados por esse filtro." }
        : completo ? { rot: "Visitantes", val: fmt(k.visitantes_unicos_paginas_publicas), det: "Pessoas diferentes no período inteiro" }
        : { rot: "Soma dos visitantes de cada dia", val: fmt(somaVis), det: "A mesma pessoa pode ter sido contada em mais de um dia" },
      { rot: "Dia de maior movimento", val: pico.v >= 0 ? dBR(pico.data).slice(0, 5) : "—", det: pico.v >= 0 ? `${pico.v} páginas visualizadas (${pico.dia_semana})` : "" },
      { rot: "Páginas por visitante", val: completo && !segmento ? fmt(k.visualizacoes_por_visitante) : "—", det: completo && !segmento ? "Média do período inteiro" : "Só pode ser calculado para o período inteiro, sem filtros" },
      { rot: "Tempo de visita", nd: true, val: "Não medido", det: "A ferramenta não registra quanto tempo cada pessoa ficou no site" },
      { rot: "Cliques em “Comprar ingresso”", nd: true, val: "Não medido", det: "O site ainda não conta cliques em botões" },
    ];
    $("cards").innerHTML = cartoes.map((c) => `<article class="card${c.nd ? " nd" : ""}"><p class="rot">${c.rot}</p><p class="val">${c.val}</p><p class="det">${c.det}</p></article>`).join("");
  }

  function render() {
    const s = serieFiltrada();
    const segmento = nome(estado.pagina || estado.canal || estado.disp);
    $("t-diario").textContent = "Páginas visualizadas por dia" + (segmento ? ` — ${segmento}` : "");
    $("filtro-nota").textContent = segmento ? "Só é possível usar um filtro por vez entre Página, Origem e Aparelho: a ferramenta não combina essas informações." : "";
    cards();
    colunas("g-diario", s.map((d) => dBR(d.data).slice(0, 5)), s.map((d) => d.v), AZUL,
      (i) => `<strong>${dBR(s[i].data)} (${s[i].dia_semana})</strong><br>${s[i].v} páginas visualizadas` + (segmento ? "" : `<br>${s[i].visitantes_unicos_do_dia ?? "—"} visitantes no dia`));
    colunas("g-visitantes", s.map((d) => dBR(d.data).slice(0, 5)), s.map((d) => d.visitantes_unicos_do_dia), LARANJA,
      (i) => `<strong>${dBR(s[i].data)}</strong><br>${s[i].visitantes_unicos_do_dia ?? "—"} visitantes no dia`);

    const pg = somaPor(D.paginas_por_dia, estado.pagina || null);
    const totPg = Object.values(pg).reduce((a, b) => a + b, 0) || 1;
    $("p-paginas-nota").textContent = (estado.canal || estado.disp) ? "O filtro de origem ou aparelho não se aplica a esta lista. Mostra o período escolhido." : "Período escolhido. Clique numa página para filtrar.";
    barrasH("g-paginas", Object.entries(pg).sort((a, b) => b[1] - a[1]).map(([r, v]) => ({ rotulo: r, valor: v, extra: `(${fmt(v / totPg * 100)}%)` })), AZUL,
      (it) => { $("f-pagina").value = it.rotulo; $("f-pagina").dispatchEvent(new Event("change")); });
    const cn = somaPor(D.canais_por_dia, estado.canal || null), totCn = Object.values(cn).reduce((a, b) => a + b, 0) || 1;
    barrasH("g-canais", Object.entries(cn).sort((a, b) => b[1] - a[1]).map(([r, v]) => ({ rotulo: nome(r), chave: r, valor: v, extra: `(${fmt(v / totCn * 100)}%)` })), AZUL,
      (it) => { $("f-canal").value = it.chave; $("f-canal").dispatchEvent(new Event("change")); });
    const dp = somaPor(D.dispositivos_por_dia, estado.disp || null), totDp = Object.values(dp).reduce((a, b) => a + b, 0) || 1;
    barrasH("g-disp", Object.entries(dp).sort((a, b) => b[1] - a[1]).map(([r, v]) => ({ rotulo: r, valor: v, extra: `(${fmt(v / totDp * 100)}%)` })), AZUL,
      (it) => { $("f-disp").value = it.rotulo; $("f-disp").dispatchEvent(new Event("change")); });
  }

  function estaticos() {
    const m = D.meta, k = D.kpis;
    $("sub-periodo").textContent = `Números de visitas: ${dBR(m.janela_inicio_local)} a ${dBR(m.janela_fim_local)} (${m.dias_cobertos} dias) · Evento: ${dBR(m.evento.inicio)} a ${dBR(m.evento.fim)}`;
    $("aviso-texto").textContent = `os números cobrem somente ${m.dias_cobertos} dias depois do evento. A ferramenta que mede as visitas guarda os dados por apenas 31 dias; por isso, os números da divulgação e da semana do evento (${dBR(m.evento.inicio)} a ${dBR(m.evento.fim)}) já foram apagados e não podem ser recuperados. Estes números não representam o alcance total do site. Os acessos da equipe à área de gestão do site não foram contados.`;
    tabela("t-semanal", ["Semana", "Páginas visualizadas", "Visitantes"], D.semanal.map((s) => [s.rotulo + (s.periodo_completo ? "" : "*"), fmt(s.visualizacoes), fmt(s.visitantes_unicos)]), [1, 2]);
    calor("g-calor");
    const rot = (l) => l.map((x) => ({ rotulo: x.categoria, valor: x.visualizacoes, extra: `(${fmt(x.participacao_pct)}%)`, tip: `${fmt(x.visualizacoes)} páginas visualizadas · ${fmt(x.visitantes_unicos)} visitantes` }));
    barrasH("g-paises", rot(D.paises), AZUL); barrasH("g-nav", rot(D.navegadores), AZUL); barrasH("g-so", rot(D.sistemas), AZUL);
    const b = D.blog;
    $("p-blog").textContent = `${b.artigos_publicados} artigos publicados (${dBR(b.primeira_publicacao.slice(0, 10))} a ${dBR(b.ultima_publicacao.slice(0, 10))}); ${b.artigos_com_visualizacao_na_janela} lidos no período. A página principal do blog teve ${b.visualizacoes_pagina_blog} visitas. O blog recebeu ${fmt(b.participacao_blog_no_trafego_pct)}% das visitas ao site.`;
    tabela("t-artigos", ["#", "Artigo", "Publicado em", "Leituras", "Leitores"], D.artigos.map((a, i) => [i + 1, a.titulo, a.publicado_em ? dBR(a.publicado_em) : "—", a.visualizacoes, a.visitantes_unicos]), [0, 3, 4]);
    tabela("t-refs", ["Site de onde veio", "Tipo de origem", "Páginas visualizadas", "Visitantes", "%"], D.referencias.map((r) => [r.site_de_referencia === "(sem referência)" ? "(não informado)" : r.site_de_referencia, nome(r.canal), r.visualizacoes, r.visitantes_unicos, fmt(r.participacao_pct)]), [2, 3, 4]);
    $("p-evento").textContent = `Evento de ${dBR(m.evento.inicio)} a ${dBR(m.evento.fim)}. Site no ar desde ${m.lancamento_producao.slice(0, 10).split("-").reverse().join("/")}. A falta de números não significa falta de visitas.`;
    tabela("t-evento", ["Fase", "Período", "Dias com números", "Páginas visualizadas", "Média por dia", "Situação"], D.periodos_evento.map((p) => [p.periodo, `${dBR(p.inicio)} a ${dBR(p.fim)}`, `${p.dias_com_dados} de ${p.dias_no_periodo}`, fmt(p.visualizacoes_observadas), fmt(p.media_diaria_visualizacoes), tagSituacao(p.situacao)]), [3, 4]);
    tabela("t-fontes", ["Informação", "Origem", "Período"], (TX.fontes || []).map((f) => [f[0], f[1], f[2]]));
    $("glossario").innerHTML = (TX.glossario || []).map(([t, d]) => `<dt>${t}</dt><dd>${d}</dd>`).join("");
    $("rodape").innerHTML = `<strong>NúcleoTech FECAP</strong> · Núcleo de Tecnologia · Centro Universitário FECAP — em colaboração com a organização estudantil FECAP Cases.<br>
      Números da ferramenta de medição de audiência do site, atualizados em ${new Date(m.gerado_em).toLocaleDateString("pt-BR", { timeZone: "America/Sao_Paulo" })}. Nenhum visitante é identificado: todos os números são totais anônimos.`;
  }

  preencherFiltros();
  estaticos();
  render();
})();
