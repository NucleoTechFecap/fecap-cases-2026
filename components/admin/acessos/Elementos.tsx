"use client";

import { useEffect, useState } from "react";
import type { DadosAcessos } from "@/lib/analytics/acessos";
import { dataBR, fmt, useMovimentoReduzido, useVisivel } from "./animacao";

// ---------------------------------------------------------------- Número que conta até o valor
function Contador({ valor, casas = 0, animar }: { valor: number; casas?: number; animar: boolean }) {
  const [atual, setAtual] = useState(animar ? 0 : valor);
  useEffect(() => {
    if (!animar) {
      setAtual(valor);
      return;
    }
    let quadro = 0;
    const inicio = performance.now();
    const duracao = 1200;
    const passo = (agora: number) => {
      const t = Math.min(1, (agora - inicio) / duracao);
      setAtual(valor * (1 - Math.pow(1 - t, 3)));
      if (t < 1) quadro = requestAnimationFrame(passo);
    };
    quadro = requestAnimationFrame(passo);
    return () => cancelAnimationFrame(quadro);
  }, [valor, animar]);
  const fator = 10 ** casas;
  return <>{fmt(Math.round(atual * fator) / fator, casas)}</>;
}

export type Indicador = { rotulo: string; valor: number; casas?: number; texto?: string; detalhe: string };

export function Indicadores({ itens }: { itens: Indicador[] }) {
  const [ref, visivel] = useVisivel<HTMLUListElement>("0px");
  const reduzido = useMovimentoReduzido();
  return (
    <ul className="adm-ac-kpis" ref={ref} data-visivel={visivel}>
      {itens.map((it, i) => (
        <li key={it.rotulo} style={{ "--atraso": `${i * 90}ms` } as React.CSSProperties}>
          <strong>{it.texto ?? (visivel ? <Contador valor={it.valor} casas={it.casas} animar={!reduzido} /> : "0")}</strong>
          <span>{it.rotulo}</span>
          <small>{it.detalhe}</small>
        </li>
      ))}
    </ul>
  );
}

// ---------------------------------------------------------------- Mapa de calor (dia da semana × hora)
export function MapaCalor({ mapa }: { mapa: DadosAcessos["mapaCalor"] }) {
  const [ref, visivel] = useVisivel<HTMLDivElement>();
  const max = Math.max(1, ...mapa.valores.flat());
  return (
    <div className="adm-ac-calor" ref={ref} data-visivel={visivel}>
      <div className="adm-ac-calor-grade" role="table" aria-label="Páginas visualizadas por dia da semana e hora">
        {mapa.dias.map((dia, i) => (
          <div className="adm-ac-calor-linha" role="row" key={dia}>
            <span role="rowheader">{dia}</span>
            {mapa.valores[i].map((v, h) => (
              <i
                role="cell"
                key={h}
                title={`${dia}, ${String(h).padStart(2, "0")}h: ${v} ${v === 1 ? "página visualizada" : "páginas visualizadas"}`}
                aria-label={`${dia} ${h}h: ${v}`}
                style={
                  {
                    "--forca": v === 0 ? 0 : 0.12 + 0.88 * (v / max),
                    "--atraso": `${(h + i * 2) * 14}ms`,
                  } as React.CSSProperties
                }
              />
            ))}
          </div>
        ))}
        <div className="adm-ac-calor-horas" aria-hidden="true">
          <span />
          {Array.from({ length: 24 }, (_, h) => (
            <b key={h}>{h % 3 === 0 ? `${String(h).padStart(2, "0")}h` : ""}</b>
          ))}
        </div>
      </div>
      <p className="adm-ac-nota">Quanto mais escuro, mais visitas naquele dia e horário (horário de Brasília). Passe o mouse para ver o número.</p>
    </div>
  );
}

// ---------------------------------------------------------------- Lista com barras (artigos, países)
export type ItemBarra = { nome: string; valor: number; detalhe?: string; href?: string };

export function ListaBarras({ itens, cor = "azul", unidade }: { itens: ItemBarra[]; cor?: "azul" | "laranja"; unidade: string }) {
  const [ref, visivel] = useVisivel<HTMLOListElement>();
  const max = Math.max(1, ...itens.map((i) => i.valor));
  return (
    <ol className="adm-ac-lista" data-cor={cor} data-visivel={visivel} ref={ref}>
      {itens.map((it, i) => {
        const nome = it.href ? (
          <a href={it.href} target="_blank" rel="noopener">
            {it.nome}
          </a>
        ) : (
          it.nome
        );
        return (
          <li key={it.nome} style={{ "--largura": `${(it.valor / max) * 100}%`, "--atraso": `${i * 70}ms` } as React.CSSProperties}>
            <p>
              <span>{nome}</span>
              <strong>
                {fmt(it.valor)} <small>{it.valor === 1 ? unidade.replace(/s$/, "").replace(/õe$/, "ão") : unidade}</small>
              </strong>
            </p>
            <i aria-hidden="true" />
            {it.detalhe && <small>{it.detalhe}</small>}
          </li>
        );
      })}
    </ol>
  );
}

// ---------------------------------------------------------------- Fases do evento
export function Fases({ fases }: { fases: DadosAcessos["fases"] }) {
  const [ref, visivel] = useVisivel<HTMLOListElement>();
  return (
    <ol className="adm-ac-fases" ref={ref} data-visivel={visivel}>
      {fases.map((f, i) => {
        const pct = f.dias ? (f.diasComDados / f.dias) * 100 : 0;
        return (
          <li key={f.nome} data-vazia={f.diasComDados === 0} style={{ "--largura": `${pct}%`, "--atraso": `${i * 120}ms` } as React.CSSProperties}>
            <p>
              <strong>{f.nome}</strong>
              <span>
                {dataBR(f.inicio)} a {dataBR(f.fim)}
              </span>
            </p>
            <i aria-hidden="true" />
            <small>
              {f.diasComDados === 0
                ? "Números já apagados pela ferramenta (ela guarda só 31 dias)"
                : `${f.diasComDados} de ${f.dias} dias com números · ${fmt(f.visualizacoes)} páginas visualizadas`}
            </small>
          </li>
        );
      })}
    </ol>
  );
}
