"use client";

import { useState } from "react";
import { Bar, BarChart, CartesianGrid, Cell, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { DadosAcessos, Fatia } from "@/lib/analytics/acessos";
import { CORES, dataBR, fmt, useMovimentoReduzido, useVisivel } from "./animacao";

const EIXO = { fill: CORES.apagado, fontSize: 12 };

type LinhaDica = { nome: string; valor: string; cor?: string };

/** Caixa de dica no estilo do painel (fundo tinta, texto branco). */
function Dica({ titulo, linhas }: { titulo: string; linhas: LinhaDica[] }) {
  return (
    <div className="adm-ac-dica">
      <strong>{titulo}</strong>
      {linhas.map((l) => (
        <span key={l.nome}>
          {l.cor && <i style={{ background: l.cor }} aria-hidden="true" />}
          {l.valor} {l.nome}
        </span>
      ))}
    </div>
  );
}

/** Área reservada enquanto o gráfico ainda não entrou na tela (evita salto de layout). */
function Palco({ altura, children }: { altura: number; children: (animar: boolean) => React.ReactNode }) {
  const [ref, visivel] = useVisivel<HTMLDivElement>();
  const reduzido = useMovimentoReduzido();
  return (
    <div ref={ref} className="adm-ac-palco" style={{ height: altura }}>
      {visivel && children(!reduzido)}
    </div>
  );
}

// ---------------------------------------------------------------- Visitas por dia
export function GraficoDiario({ diario, pico }: { diario: DadosAcessos["diario"]; pico: string }) {
  const [medida, setMedida] = useState<"visualizacoes" | "visitantes">("visualizacoes");
  const cor = medida === "visualizacoes" ? CORES.azul : CORES.laranja;
  const nome = medida === "visualizacoes" ? "páginas visualizadas" : "visitantes";
  const dados = diario.map((d) => ({ ...d, rotulo: dataBR(d.data) }));

  return (
    <>
      <div className="adm-ac-alternar" role="group" aria-label="Escolher o que mostrar no gráfico">
        <button type="button" aria-pressed={medida === "visualizacoes"} onClick={() => setMedida("visualizacoes")}>
          Páginas visualizadas
        </button>
        <button type="button" aria-pressed={medida === "visitantes"} onClick={() => setMedida("visitantes")}>
          Visitantes
        </button>
      </div>
      <Palco altura={300}>
        {(animar) => (
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={dados} margin={{ top: 16, right: 8, bottom: 0, left: -18 }} barCategoryGap="18%">
              <CartesianGrid vertical={false} stroke={CORES.linha} />
              <XAxis dataKey="rotulo" tick={EIXO} tickLine={false} axisLine={{ stroke: CORES.linha }} interval="preserveStartEnd" minTickGap={18} />
              <YAxis tick={EIXO} tickLine={false} axisLine={false} allowDecimals={false} />
              <Tooltip
                cursor={{ fill: "rgba(57, 43, 250, 0.08)" }}
                content={({ active, payload }) => {
                  const d = active && payload?.[0]?.payload;
                  if (!d) return null;
                  return (
                    <Dica
                      titulo={`${dataBR(d.data, true)} (${d.diaSemana})`}
                      linhas={[
                        { nome: "páginas visualizadas", valor: fmt(d.visualizacoes), cor: CORES.azul },
                        { nome: "visitantes", valor: fmt(d.visitantes), cor: CORES.laranja },
                      ]}
                    />
                  );
                }}
              />
              <Bar
                key={medida}
                dataKey={medida}
                name={nome}
                radius={[4, 4, 0, 0]}
                isAnimationActive={animar}
                animationDuration={900}
                animationEasing="ease-out"
              >
                {dados.map((d) => (
                  <Cell key={d.data} fill={cor} fillOpacity={medida === "visualizacoes" && d.data === pico ? 1 : 0.82} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        )}
      </Palco>
      {medida === "visitantes" && (
        <p className="adm-ac-nota">Pessoas diferentes em cada dia. Não some os dias: a mesma pessoa pode ter voltado.</p>
      )}
    </>
  );
}

// ---------------------------------------------------------------- Semana a semana
export function GraficoSemanal({ semanal }: { semanal: DadosAcessos["semanal"] }) {
  const dados = semanal.map((s) => ({ ...s, rotulo: s.rotulo + (s.completa ? "" : "*") }));
  return (
    <>
      <Palco altura={280}>
        {(animar) => (
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={dados} margin={{ top: 16, right: 8, bottom: 0, left: -18 }} barGap={4}>
              <CartesianGrid vertical={false} stroke={CORES.linha} />
              <XAxis
                dataKey="rotulo"
                tick={{ ...EIXO, fontSize: 11 }}
                tickLine={false}
                axisLine={{ stroke: CORES.linha }}
                interval={0}
                tickFormatter={(r: string) => r.split("–")[0] + (r.endsWith("*") ? "*" : "")}
              />
              <YAxis tick={EIXO} tickLine={false} axisLine={false} allowDecimals={false} />
              <Tooltip
                cursor={{ fill: "rgba(57, 43, 250, 0.08)" }}
                content={({ active, payload }) => {
                  const d = active && payload?.[0]?.payload;
                  if (!d) return null;
                  return (
                    <Dica
                      titulo={`Semana ${d.rotulo}`}
                      linhas={[
                        { nome: "páginas visualizadas", valor: fmt(d.visualizacoes), cor: CORES.azul },
                        { nome: "visitantes", valor: fmt(d.visitantes), cor: CORES.laranja },
                      ]}
                    />
                  );
                }}
              />
              <Legend
                verticalAlign="top"
                align="right"
                iconType="circle"
                iconSize={9}
                wrapperStyle={{ fontSize: 12, color: CORES.tinta, paddingBottom: 8 }}
              />
              <Bar dataKey="visualizacoes" name="Páginas visualizadas" fill={CORES.azul} radius={[4, 4, 0, 0]} isAnimationActive={animar} animationDuration={900} />
              <Bar
                dataKey="visitantes"
                name="Visitantes"
                fill={CORES.laranja}
                radius={[4, 4, 0, 0]}
                isAnimationActive={animar}
                animationBegin={250}
                animationDuration={900}
              />
            </BarChart>
          </ResponsiveContainer>
        )}
      </Palco>
      <p className="adm-ac-nota">* Semana incompleta (o período começa numa quinta e termina numa quinta).</p>
    </>
  );
}

// ---------------------------------------------------------------- Páginas mais visitadas
export function GraficoPaginas({ paginas }: { paginas: Fatia[] }) {
  const altura = paginas.length * 34 + 20;
  return (
    <Palco altura={altura}>
      {(animar) => (
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={paginas} layout="vertical" margin={{ top: 0, right: 40, bottom: 0, left: 0 }} barCategoryGap="22%">
            <XAxis type="number" hide />
            <YAxis type="category" dataKey="nome" width={118} tick={{ fill: CORES.tinta, fontSize: 12 }} tickLine={false} axisLine={false} />
            <Tooltip
              cursor={{ fill: "rgba(57, 43, 250, 0.08)" }}
              content={({ active, payload }) => {
                const d = active && (payload?.[0]?.payload as Fatia | undefined);
                if (!d) return null;
                return (
                  <Dica
                    titulo={d.nome}
                    linhas={[
                      { nome: "visualizações", valor: `${fmt(d.valor)} (${fmt(d.pct, 1)}%)` },
                      { nome: "visitantes", valor: fmt(d.visitantes) },
                    ]}
                  />
                );
              }}
            />
            <Bar
              dataKey="valor"
              fill={CORES.azul}
              radius={[0, 4, 4, 0]}
              isAnimationActive={animar}
              animationDuration={1000}
              label={{ position: "right", fill: CORES.tinta, fontSize: 12, fontWeight: 700, formatter: (v: unknown) => fmt(Number(v)) }}
            />
          </BarChart>
        </ResponsiveContainer>
      )}
    </Palco>
  );
}
