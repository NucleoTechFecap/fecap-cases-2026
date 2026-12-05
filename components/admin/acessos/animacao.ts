"use client";

import { useEffect, useRef, useState } from "react";

/** Paleta do site (globals.css). A ordem das séries é fixa: azul, laranja, verde, ocre. */
export const CORES = {
  azul: "#392bfa",
  laranja: "#ff4b23",
  verde: "#0f8a6a",
  ocre: "#c98a00",
  marinho: "#073775",
  tinta: "#062f68",
  limao: "#c8ff00",
  apagado: "#5b6b85",
  linha: "#e3ded2",
} as const;

export const SERIES = [CORES.azul, CORES.laranja, CORES.verde, CORES.ocre] as const;

export const fmt = (n: number | null | undefined, casas = 0) =>
  n === null || n === undefined ? "—" : n.toLocaleString("pt-BR", { maximumFractionDigits: casas, minimumFractionDigits: 0 });

/** "2026-11-05" → "05/11" (ou "05/11/2026" com ano). */
export const dataBR = (iso: string, ano = false) => {
  const [a, m, d] = iso.slice(0, 10).split("-");
  return ano ? `${d}/${m}/${a}` : `${d}/${m}`;
};

/** true quando a pessoa pediu ao sistema para reduzir animações. */
export function useMovimentoReduzido() {
  const [reduzido, setReduzido] = useState(false);
  useEffect(() => {
    const mq = window.matchMedia("(prefers-reduced-motion: reduce)");
    setReduzido(mq.matches);
    const mudar = () => setReduzido(mq.matches);
    mq.addEventListener("change", mudar);
    return () => mq.removeEventListener("change", mudar);
  }, []);
  return reduzido;
}

/** Fica true (uma vez) quando o elemento entra na tela: os gráficos só animam quando aparecem. */
export function useVisivel<T extends Element>(margem = "0px 0px -12% 0px") {
  const ref = useRef<T>(null);
  const [visivel, setVisivel] = useState(false);
  useEffect(() => {
    const el = ref.current;
    if (!el || visivel) return;
    if (!("IntersectionObserver" in window)) {
      setVisivel(true);
      return;
    }
    const obs = new IntersectionObserver(
      (entradas) => {
        if (entradas.some((e) => e.isIntersecting)) {
          setVisivel(true);
          obs.disconnect();
        }
      },
      { rootMargin: margem },
    );
    obs.observe(el);
    return () => obs.disconnect();
  }, [margem, visivel]);
  return [ref, visivel] as const;
}

/** Fonte de texto do painel, para os gráficos em canvas (Chart.js) usarem a mesma. */
export function fonteDoPainel() {
  if (typeof document === "undefined") return "system-ui, sans-serif";
  const alvo = document.querySelector(".adm-shell") ?? document.body;
  return getComputedStyle(alvo).fontFamily || "system-ui, sans-serif";
}
