import type { Metadata } from "next";
import { Fases, Indicadores, ListaBarras, MapaCalor } from "@/components/admin/acessos/Elementos";
import { GraficoAparelhos, GraficoHorarios, GraficoOrigens } from "@/components/admin/acessos/GraficosChartjs";
import { GraficoDiario, GraficoPaginas, GraficoSemanal } from "@/components/admin/acessos/GraficosRecharts";
import { getDadosAcessos } from "@/lib/analytics/acessos";
import { requirePanelAccess } from "@/lib/landing/auth";
import "../../acessos.css";

export const metadata: Metadata = { title: "Acessos do site | Admin | FECAP Cases" };

const DIAS: Record<string, string> = { Seg: "segunda", Ter: "terça", Qua: "quarta", Qui: "quinta", Sex: "sexta", Sáb: "sábado", Dom: "domingo" };
const br = (iso: string) => iso.slice(0, 10).split("-").reverse().join("/");
const num = (n: number, casas = 0) => n.toLocaleString("pt-BR", { maximumFractionDigits: casas });

const DOCUMENTOS = [
  { arquivo: "relatorio-executivo.pdf", titulo: "Relatório de resultados", formato: "PDF", descricao: "Versão completa, em linguagem simples.", destaque: true },
  { arquivo: "relatorio-executivo.docx", titulo: "Relatório de resultados", formato: "Word", descricao: "Mesmo conteúdo, para editar." },
  { arquivo: "apresentacao.pdf", titulo: "Apresentação", formato: "PDF", descricao: "15 slides para reuniões." },
  { arquivo: "apresentacao.pptx", titulo: "Apresentação", formato: "PowerPoint", descricao: "Para editar ou apresentar." },
  { arquivo: "planilha.xlsx", titulo: "Planilha com os números", formato: "Excel", descricao: "Todos os dados, com gráficos." },
  { arquivo: "relatorio-tecnico.pdf", titulo: "Relatório técnico", formato: "PDF", descricao: "Detalhes da coleta, para o NúcleoTech." },
];

// Visitas ao site, a partir da auditoria de analytics (só totais anônimos).
export default async function AcessosPage() {
  await requirePanelAccess();
  const d = getDadosAcessos();
  const { totais, pico } = d;

  return (
    <div className="adm-page adm-ac">
      <section className="adm-ac-hero">
        <div>
          <p className="adm-eyebrow">Acessos do site</p>
          <h1>
            Quem visitou <span>o site</span>
          </h1>
          <p>
            {br(d.periodo.inicio)} a {br(d.periodo.fim)} · {d.periodo.dias} dias depois do evento
          </p>
        </div>
        <div className="adm-home-hero-actions">
          <a className="adm-cta adm-cta-lime" href="/admin/relatorios/relatorio-executivo.pdf" target="_blank" rel="noopener">
            Abrir o relatório
          </a>
          <a className="adm-cta adm-cta-outline" href="/admin/relatorios/apresentacao.pdf" target="_blank" rel="noopener">
            Ver a apresentação
          </a>
        </div>
      </section>

      <aside className="adm-ac-aviso" role="note">
        <strong>Antes de ler:</strong> a ferramenta que mede as visitas guarda os números por apenas 31 dias. As visitas da divulgação e da
        semana do evento ({br(d.evento.inicio)} a {br(d.evento.fim)}) aconteceram, mas seus números já foram apagados. Por isso, o que está aqui
        não é o alcance total do site. Os acessos da equipe a este painel não foram contados.
      </aside>

      <Indicadores
        itens={[
          { rotulo: "Páginas visualizadas", valor: totais.visualizacoes, detalhe: `em ${d.periodo.dias} dias` },
          { rotulo: "Visitantes", valor: totais.visitantes, detalhe: "pessoas diferentes" },
          { rotulo: "Média por dia", valor: totais.mediaDia, casas: 1, detalhe: "páginas visualizadas" },
          { rotulo: "Páginas por visitante", valor: totais.paginasPorVisitante, casas: 1, detalhe: "em média" },
          { rotulo: "Dia mais movimentado", valor: 0, texto: br(pico.data).slice(0, 5), detalhe: `${pico.visualizacoes} páginas (${DIAS[pico.diaSemana] ?? pico.diaSemana})` },
        ]}
      />

      <section className="adm-ac-card adm-ac-largo">
        <header>
          <h2>Visitas dia a dia</h2>
          <p>Passe o mouse sobre as barras para ver os números de cada dia.</p>
        </header>
        <GraficoDiario diario={d.diario} pico={pico.data} />
      </section>

      <div className="adm-ac-grade">
        <section className="adm-ac-card">
          <header>
            <h2>Semana a semana</h2>
            <p>Páginas visualizadas e visitantes em cada semana.</p>
          </header>
          <GraficoSemanal semanal={d.semanal} />
        </section>
        <section className="adm-ac-card">
          <header>
            <h2>Horário das visitas</h2>
            <p>Soma de todo o período, no horário de Brasília. Em laranja, o horário de pico.</p>
          </header>
          <GraficoHorarios porHora={d.porHora} />
        </section>
      </div>

      <div className="adm-ac-grade">
        <section className="adm-ac-card">
          <header>
            <h2>Páginas mais visitadas</h2>
            <p>Os artigos do blog aparecem somados em uma linha.</p>
          </header>
          <GraficoPaginas paginas={d.paginas} />
        </section>
        <section className="adm-ac-card">
          <header>
            <h2>De onde vieram</h2>
            <p>
              “Sem origem identificada” inclui links abertos no WhatsApp e no Instagram, QR Codes e e-mails. Os links de divulgação não tinham
              marcação de campanha.
            </p>
          </header>
          <GraficoOrigens origens={d.origens} />
        </section>
      </div>

      <div className="adm-ac-grade">
        <section className="adm-ac-card">
          <header>
            <h2>Aparelhos</h2>
            <p>Tipo de aparelho usado para acessar o site.</p>
          </header>
          <GraficoAparelhos aparelhos={d.aparelhos} />
        </section>
        <section className="adm-ac-card">
          <header>
            <h2>Dias e horários de maior acesso</h2>
            <p>Cada quadradinho é uma hora de um dia da semana.</p>
          </header>
          <MapaCalor mapa={d.mapaCalor} />
        </section>
      </div>

      <div className="adm-ac-grade">
        <section className="adm-ac-card">
          <header>
            <h2>Artigos mais lidos</h2>
            <p>
              {d.blog.lidos} de {d.blog.publicados} artigos foram lidos no período. O blog recebeu {num(d.blog.participacaoPct, 1)}% das visitas.
            </p>
          </header>
          <ListaBarras
            cor="laranja"
            unidade="leituras"
            itens={d.artigos.slice(0, 8).map((a) => ({
              nome: a.titulo,
              valor: a.leituras,
              detalhe: `${a.leitores} ${a.leitores === 1 ? "leitor" : "leitores"}`,
              href: `/blog/${a.slug}`,
            }))}
          />
        </section>
        <div className="adm-ac-pilha">
          <section className="adm-ac-card">
            <header>
              <h2>Países</h2>
              <p>Países com menos de 3 visitantes foram agrupados para proteger a privacidade.</p>
            </header>
            <ListaBarras
              unidade="visitantes"
              itens={d.paises.map((p) => ({ nome: p.nome, valor: p.visitantes ?? 0, detalhe: `${num(p.pct, 1)}% das páginas visualizadas` }))}
            />
          </section>
          <section className="adm-ac-card">
            <header>
              <h2>O que pode ser comprovado</h2>
              <p>Site no ar desde {br(d.noArDesde)}. A falta de números não significa falta de visitas.</p>
            </header>
            <Fases fases={d.fases} />
          </section>
        </div>
      </div>

      <section className="adm-ac-card adm-ac-largo adm-ac-docs">
        <header>
          <h2>Relatórios para baixar</h2>
          <p>Os PDFs abrem numa nova aba. Os demais arquivos são baixados.</p>
        </header>
        <ul>
          {DOCUMENTOS.map((doc) => (
            <li key={doc.arquivo} data-destaque={doc.destaque ?? false}>
              <a href={`/admin/relatorios/${doc.arquivo}`} target={doc.formato === "PDF" ? "_blank" : undefined} rel="noopener">
                <span className="adm-ac-docs-formato">{doc.formato}</span>
                <strong>{doc.titulo}</strong>
                <small>{doc.descricao}</small>
              </a>
            </li>
          ))}
        </ul>
      </section>

      <p className="adm-ac-rodape">
        Números da ferramenta de medição de audiência do site, atualizados em {br(d.atualizadoEm)}. Nenhum visitante é identificado: todos os números são
        totais anônimos.
      </p>
    </div>
  );
}
