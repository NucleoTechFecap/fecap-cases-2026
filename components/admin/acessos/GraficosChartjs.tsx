"use client";

import {
  ArcElement,
  BarElement,
  CategoryScale,
  Chart as ChartJS,
  type ChartOptions,
  Legend,
  LinearScale,
  Tooltip,
  type TooltipOptions,
} from "chart.js";
import { useEffect, useState } from "react";
import { Bar, Doughnut } from "react-chartjs-2";
import type { Fatia } from "@/lib/analytics/acessos";
import { CORES, SERIES, fmt, fonteDoPainel, useMovimentoReduzido, useVisivel } from "./animacao";

ChartJS.register(ArcElement, BarElement, CategoryScale, LinearScale, Tooltip, Legend);

/** Aplica a fonte e as cores do painel uma vez, antes do primeiro gráfico. */
function useTemaChartjs() {
  const [pronto, setPronto] = useState(false);
  useEffect(() => {
    ChartJS.defaults.font.family = fonteDoPainel();
    ChartJS.defaults.font.size = 12;
    ChartJS.defaults.color = CORES.apagado;
    setPronto(true);
  }, []);
  return pronto;
}

const DICA: Partial<TooltipOptions<"bar" | "doughnut">> = {
  backgroundColor: CORES.tinta,
  titleColor: "#fff",
  bodyColor: "#fff",
  padding: 10,
  cornerRadius: 8,
  displayColors: false,
  titleFont: { weight: 700 },
};

/** Monta o gráfico só quando ele aparece na tela, para a animação acontecer à vista. */
function Palco({ altura, rotulo, children }: { altura: number; rotulo: string; children: (animar: boolean) => React.ReactNode }) {
  const [ref, visivel] = useVisivel<HTMLDivElement>();
  const reduzido = useMovimentoReduzido();
  const pronto = useTemaChartjs();
  return (
    <div ref={ref} className="adm-ac-palco" style={{ height: altura }} role="img" aria-label={rotulo}>
      {visivel && pronto && children(!reduzido)}
    </div>
  );
}

/** Barras surgem uma depois da outra. */
const animacaoEmCascata = (animar: boolean, passo = 35): ChartOptions<"bar">["animation"] =>
  animar
    ? {
        duration: 850,
        easing: "easeOutQuart",
        delay: (ctx) => (ctx.type === "data" && ctx.mode === "default" ? ctx.dataIndex * passo : 0),
      }
    : false;

// ---------------------------------------------------------------- Horário das visitas
export function GraficoHorarios({ porHora }: { porHora: number[] }) {
  const max = Math.max(...porHora);
  const rotulos = porHora.map((_, h) => `${String(h).padStart(2, "0")}h`);
  return (
    <Palco altura={260} rotulo="Páginas visualizadas por hora do dia">
      {(animar) => (
        <Bar
          data={{
            labels: rotulos,
            datasets: [
              {
                label: "Páginas visualizadas",
                data: porHora,
                backgroundColor: porHora.map((v) => (v === max ? CORES.laranja : CORES.azul)),
                borderRadius: 4,
                borderSkipped: "start",
                maxBarThickness: 22,
              },
            ],
          }}
          options={{
            maintainAspectRatio: false,
            animation: animacaoEmCascata(animar, 30),
            plugins: {
              legend: { display: false },
              tooltip: { ...DICA, callbacks: { title: (i) => `Das ${i[0].label}`, label: (i) => `${fmt(i.parsed.y)} páginas visualizadas` } },
            },
            scales: {
              x: { grid: { display: false }, ticks: { autoSkip: true, maxRotation: 0, autoSkipPadding: 8 } },
              y: { grid: { color: CORES.linha }, border: { display: false }, ticks: { precision: 0 } },
            },
          }}
        />
      )}
    </Palco>
  );
}

// ---------------------------------------------------------------- De onde vieram
export function GraficoOrigens({ origens }: { origens: Fatia[] }) {
  return (
    <Palco altura={origens.length * 44 + 20} rotulo="De onde vieram os visitantes">
      {(animar) => (
        <Bar
          data={{
            labels: origens.map((o) => o.nome),
            datasets: [
              {
                label: "Páginas visualizadas",
                data: origens.map((o) => o.valor),
                backgroundColor: origens.map((_, i) => (i === 0 ? CORES.marinho : CORES.azul)),
                borderRadius: 4,
                borderSkipped: "start",
                barPercentage: 0.75,
              },
            ],
          }}
          options={{
            indexAxis: "y",
            maintainAspectRatio: false,
            animation: animacaoEmCascata(animar, 90),
            layout: { padding: { right: 8 } },
            plugins: {
              legend: { display: false },
              tooltip: {
                ...DICA,
                callbacks: { label: (i) => `${fmt(i.parsed.x)} páginas visualizadas (${fmt(origens[i.dataIndex].pct, 1)}%)` },
              },
            },
            scales: {
              x: { grid: { color: CORES.linha }, border: { display: false }, ticks: { precision: 0 } },
              y: { grid: { display: false }, ticks: { color: CORES.tinta, font: { weight: 600 } } },
            },
          }}
        />
      )}
    </Palco>
  );
}

// ---------------------------------------------------------------- Aparelhos
export function GraficoAparelhos({ aparelhos }: { aparelhos: Fatia[] }) {
  const principal = aparelhos[0];
  return (
    <div className="adm-ac-rosca">
      <Palco altura={240} rotulo="Aparelhos usados para acessar o site">
        {(animar) => (
          <Doughnut
            data={{
              labels: aparelhos.map((a) => a.nome),
              datasets: [
                {
                  data: aparelhos.map((a) => a.valor),
                  backgroundColor: aparelhos.map((_, i) => SERIES[i % SERIES.length]),
                  borderColor: "#fff",
                  borderWidth: 3,
                  hoverOffset: 8,
                },
              ],
            }}
            options={{
              maintainAspectRatio: false,
              cutout: "64%",
              animation: animar ? { animateRotate: true, animateScale: true, duration: 1100, easing: "easeOutQuart" } : false,
              plugins: {
                legend: { display: false },
                tooltip: {
                  ...DICA,
                  callbacks: { label: (i) => `${fmt(Number(i.raw))} páginas visualizadas (${fmt(aparelhos[i.dataIndex].pct, 1)}%)` },
                },
              },
            }}
          />
        )}
      </Palco>
      {principal && (
        <p className="adm-ac-rosca-centro" aria-hidden="true">
          <strong>{fmt(principal.pct, 0)}%</strong>
          <span>{principal.nome.toLowerCase()}</span>
        </p>
      )}
      <ul className="adm-ac-legenda">
        {aparelhos.map((a, i) => (
          <li key={a.nome}>
            <i style={{ background: SERIES[i % SERIES.length] }} aria-hidden="true" />
            <span>{a.nome}</span>
            <strong>{fmt(a.pct, 1)}%</strong>
          </li>
        ))}
      </ul>
    </div>
  );
}
