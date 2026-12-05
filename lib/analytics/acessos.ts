import dados from "@/auditoria-analytics-fecap-cases-2026/dashboard/data.json";

/**
 * Números de acesso ao site, vindos da auditoria de analytics
 * (auditoria-analytics-fecap-cases-2026/, gerada por scripts/auditoria.py).
 * Só totais agregados e anônimos. Aqui se escolhe o que vai para o painel e se
 * troca o vocabulário técnico por nomes que qualquer pessoa entende.
 */

const NOMES_ORIGEM: Record<string, string> = {
  "Direto / sem referência identificada": "Sem origem identificada",
  "Pesquisa orgânica": "Buscas (Google e outros)",
  "Agregador de links (bio de redes sociais)": "Linktree",
  "Materiais de divulgação": "Canva",
  "Redes sociais": "Facebook",
};

export type Fatia = { nome: string; valor: number; pct: number; visitantes?: number };

export type DadosAcessos = {
  periodo: { inicio: string; fim: string; dias: number };
  evento: { inicio: string; fim: string };
  noArDesde: string;
  atualizadoEm: string;
  totais: { visualizacoes: number; visitantes: number; mediaDia: number; paginasPorVisitante: number; paises: number };
  pico: { data: string; diaSemana: string; visualizacoes: number };
  diario: { data: string; diaSemana: string; visualizacoes: number; visitantes: number | null }[];
  semanal: { rotulo: string; completa: boolean; visualizacoes: number; visitantes: number }[];
  porHora: number[];
  mapaCalor: { dias: string[]; valores: number[][] };
  paginas: Fatia[];
  origens: Fatia[];
  aparelhos: Fatia[];
  paises: Fatia[];
  navegadores: Fatia[];
  blog: { publicados: number; lidos: number; participacaoPct: number };
  artigos: { titulo: string; slug: string; leituras: number; leitores: number }[];
  fases: { nome: string; inicio: string; fim: string; dias: number; diasComDados: number; visualizacoes: number | null }[];
};

const fatias = (lista: { categoria: string; visualizacoes: number; participacao_pct: number; visitantes_unicos?: number }[]): Fatia[] =>
  lista.map((x) => ({ nome: x.categoria, valor: x.visualizacoes, pct: x.participacao_pct, visitantes: x.visitantes_unicos }));

export function getDadosAcessos(): DadosAcessos {
  const { meta, kpis } = dados;
  return {
    periodo: { inicio: meta.janela_inicio_local, fim: meta.janela_fim_local, dias: meta.dias_cobertos },
    evento: { inicio: meta.evento.inicio, fim: meta.evento.fim },
    noArDesde: meta.lancamento_producao.slice(0, 10),
    atualizadoEm: meta.gerado_em,
    totais: {
      visualizacoes: kpis.visualizacoes_paginas_publicas,
      visitantes: kpis.visitantes_unicos_paginas_publicas,
      mediaDia: kpis.media_diaria_visualizacoes,
      paginasPorVisitante: kpis.visualizacoes_por_visitante,
      paises: kpis.paises_distintos,
    },
    pico: {
      data: kpis.dia_maior_visualizacao.data,
      diaSemana: kpis.dia_maior_visualizacao.dia_semana,
      visualizacoes: kpis.dia_maior_visualizacao.visualizacoes,
    },
    diario: dados.diario.map((d) => ({ data: d.data, diaSemana: d.dia_semana, visualizacoes: d.visualizacoes, visitantes: d.visitantes_unicos_do_dia })),
    semanal: dados.semanal.map((s) => ({ rotulo: s.rotulo, completa: s.periodo_completo, visualizacoes: s.visualizacoes, visitantes: s.visitantes_unicos })),
    porHora: dados.por_hora_local,
    mapaCalor: { dias: dados.mapa_calor.dias, valores: dados.mapa_calor.valores },
    paginas: dados.paginas.map((p) => ({ nome: p.pagina, valor: p.visualizacoes, pct: p.participacao_pct, visitantes: p.visitantes_unicos })),
    origens: dados.canais.map((c) => ({ nome: NOMES_ORIGEM[c.canal] ?? c.canal, valor: c.visualizacoes, pct: c.participacao_pct })),
    aparelhos: fatias(dados.dispositivos),
    paises: fatias(dados.paises),
    navegadores: fatias(dados.navegadores),
    blog: {
      publicados: dados.blog.artigos_publicados,
      lidos: dados.blog.artigos_com_visualizacao_na_janela,
      participacaoPct: dados.blog.participacao_blog_no_trafego_pct,
    },
    artigos: dados.artigos
      .filter((a) => a.visualizacoes > 0)
      .map((a) => ({ titulo: a.titulo, slug: a.slug, leituras: a.visualizacoes, leitores: a.visitantes_unicos })),
    fases: dados.periodos_evento.map((f) => ({
      nome: f.periodo,
      inicio: f.inicio,
      fim: f.fim,
      dias: f.dias_no_periodo,
      diasComDados: f.dias_com_dados,
      visualizacoes: f.visualizacoes_observadas,
    })),
  };
}

/** Arquivos da auditoria que o painel serve (só para quem está logado). */
export const RELATORIOS = {
  "relatorio-executivo.pdf": { caminho: "relatorios/relatorio-executivo.pdf", tipo: "application/pdf", abrir: true },
  "relatorio-executivo.docx": {
    caminho: "relatorios/relatorio-executivo.docx",
    tipo: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    abrir: false,
  },
  "apresentacao.pdf": { caminho: "apresentacao/resultados-fecap-cases.pdf", tipo: "application/pdf", abrir: true },
  "apresentacao.pptx": {
    caminho: "apresentacao/resultados-fecap-cases.pptx",
    tipo: "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    abrir: false,
  },
  "planilha.xlsx": {
    caminho: "planilhas/analytics-fecap-cases-2026.xlsx",
    tipo: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    abrir: false,
  },
  "relatorio-tecnico.pdf": { caminho: "relatorios/relatorio-tecnico.pdf", tipo: "application/pdf", abrir: true },
} as const;

export type NomeRelatorio = keyof typeof RELATORIOS;
