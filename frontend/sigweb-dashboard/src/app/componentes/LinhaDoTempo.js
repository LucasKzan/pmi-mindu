"use client";

import { useEffect, useRef, useState } from 'react';
import { diaEHora, numeroBR } from '../lib/formatar';

const HORA_MS = 3600000;
const BASE = 24;
const ESQUERDA = 64;

const horaCheia = (iso) => Math.floor(new Date(iso).getTime() / HORA_MS);

/** Chuva hora a hora: 24 h ou 72 h medidas (cor cheia) e 24 h previstas (hachura) */
export default function LinhaDoTempo({ series, previsao, estacao, escolherEstacao, agora, carregando = false, carregandoPrevisao = false }) {
  const svgRef = useRef(null);
  const [tamanho, setTamanho] = useState([900, 120]);
  const [indice, setIndice] = useState(null);
  const [janelaHoras, setJanelaHoras] = useState(72);

  useEffect(() => {
    const observador = new ResizeObserver(([e]) => setTamanho([Math.max(320, e.contentRect.width), e.contentRect.height || 120]));
    observador.observe(svgRef.current);
    return () => observador.disconnect();
  }, []);

  const medidasN = janelaHoras;
  const totalN = medidasN + 24;

  const serie = series.find((s) => s.id === estacao) ?? series[0];
  const primeira = agora ? horaCheia(agora) - (medidasN - 1) : null;
  const medidas = Array(medidasN).fill(null);
  const previstas = Array(totalN - medidasN).fill(null);
  if (primeira !== null) {
    serie?.serie.forEach(({ hora, mm }) => {
      const i = horaCheia(hora) - primeira;
      if (i >= 0 && i < medidasN) medidas[i] = mm;
    });
    previsao?.forEach(({ hora, mm }) => {
      const i = horaCheia(hora) - primeira - medidasN;
      if (i >= 0 && i < previstas.length) previstas[i] = mm;
    });
  }
  const semPrevisao = previstas.every((v) => v === null);
  const valores = [...medidas, ...previstas];

  const [w, h] = tamanho;
  const passo = (w - ESQUERDA) / totalN;
  const topo = Math.max(10, ...valores) * 1.15;
  const base = h - BASE;
  const y = (v) => base - (v / topo) * (base - 12);
  const intervalo = topo > 45 ? 20 : topo > 18 ? 10 : 5;
  const grade = [];
  for (let v = intervalo; v < topo; v += intervalo) grade.push(v);
  const x = (i) => ESQUERDA + i * passo;
  const canto = Math.min(3, (passo - 2) / 2);
  const barra = (v, i) => {
    const alto = Math.min(y(v) + canto, base);
    return `M${x(i) + 1},${base}V${alto}q0,-${canto} ${canto},-${canto}H${x(i + 1) - 1 - canto}q${canto},0 ${canto},${canto}V${base}z`;
  };

  const apontar = (ev) => {
    const q = svgRef.current.getBoundingClientRect();
    const i = Math.floor((((ev.clientX - q.left) / q.width) * w - ESQUERDA) / passo);
    setIndice(i >= 0 && i < totalN ? i : null);
  };
  const dica = indice !== null && primeira !== null && {
    valor: valores[indice],
    prevista: indice >= medidasN,
    hora: diaEHora(new Date((primeira + indice) * HORA_MS)),
  };
  const total = medidas.reduce((a, v) => a + (v ?? 0), 0);

  return (
    <div className="relative bg-faixa border-t border-borda px-4.5 pt-2 pb-1.5 shrink-0">
      <div className="flex flex-wrap items-center gap-x-5 gap-y-1">
        <h2 className="text-lg font-semibold text-suave">
          Chuva por hora
          {serie && (
            <>
              {' em '}
              <select
                aria-label="Pluviômetro"
                value={serie.id}
                onChange={(e) => escolherEstacao(Number(e.target.value))}
                className="bg-faixa text-texto border-b border-borda cursor-pointer"
              >
                {series.map((s) => (
                  <option key={s.id} value={s.id}>{s.nome}</option>
                ))}
              </select>
            </>
          )}
        </h2>
        <div role="group" aria-label="Janela de chuva medida" className="flex items-center gap-1 text-sm">
          {[24, 72].map((hJanela) => (
            <button
              key={hJanela}
              type="button"
              onClick={() => {
                setIndice(null);
                setJanelaHoras(hJanela);
              }}
              aria-pressed={janelaHoras === hJanela}
              className={`px-2 py-0.5 rounded border cursor-pointer transition-colors ${
                janelaHoras === hJanela
                  ? 'bg-realce text-texto border-acao font-semibold'
                  : 'border-borda text-suave hover:text-texto hover:bg-realce'
              }`}
            >
              {hJanela} h
            </button>
          ))}
        </div>
        <span className="flex items-center gap-2 text-[0.94rem] text-suave">
          <i className="w-3.5 h-3.5 bg-chuva" /> Medida (CEMADEN)
        </span>
        <span className="flex items-center gap-2 text-[0.94rem] text-suave">
          <svg width="14" height="14" aria-hidden="true"><rect width="14" height="14" fill="url(#prevista)" stroke="var(--color-chuva)" /></svg> Prevista (modelo Open-Meteo)
        </span>
      </div>
      <svg
        ref={svgRef}
        role="img"
        aria-label={`Chuva por hora. ${serie ? `${serie.nome}: ${numeroBR(Math.round(total * 10) / 10)} mm medidos em ${medidasN} horas.` : carregando ? 'Carregando medições do CEMADEN.' : 'Sem medição do CEMADEN.'}`}
        viewBox={`0 0 ${w} ${h}`}
        className="block w-full h-[clamp(6.2rem,14vh,8.8rem)]"
        onPointerMove={apontar}
        onPointerLeave={() => setIndice(null)}
      >
        <defs>
          <pattern id="prevista" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
            <rect width="6" height="6" fill="var(--color-painel)" />
            <path d="M0,0V6" stroke="var(--color-chuva)" strokeWidth="2.5" />
          </pattern>
        </defs>
        <g className="fill-suave text-sm">
          {grade.map((v) => (
            <g key={v}>
              <path d={`M${ESQUERDA},${y(v)}H${w}`} stroke="var(--color-borda)" />
              <text x="0" y={y(v) + 5}>{v} mm</text>
            </g>
          ))}
          {janelaHoras === 24 ? (
            <>
              <text x={x(0)} y={h - 6}>há 24 h</text>
              {w >= 420 && <text x={x(12)} y={h - 6} textAnchor="middle">há 12 h</text>}
            </>
          ) : (
            <>
              <text x={x(0)} y={h - 6}>há 3 dias</text>
              {w >= 520 && <text x={x(24)} y={h - 6} textAnchor="middle">há 2 dias</text>}
              {w >= 420 && <text x={x(48)} y={h - 6} textAnchor="middle">há 1 dia</text>}
            </>
          )}
          <text x={x(totalN)} y={h - 6} textAnchor="end">em 24 h</text>
        </g>
        {valores.map((v, i) =>
          v > 0 ? <path key={i} d={barra(v, i)} fill={i < medidasN ? 'var(--color-chuva)' : 'url(#prevista)'} stroke={i < medidasN ? undefined : 'var(--color-chuva)'} /> : null
        )}
        {!serie && (
          <text x={x(medidasN / 2)} y={h / 2} textAnchor="middle" className="fill-suave text-lg">
            {carregando ? 'Carregando medições do CEMADEN...' : 'Sem medição do CEMADEN'}
          </text>
        )}
        {semPrevisao && (
          <text textAnchor="middle" className="fill-suave text-sm">
            <tspan x={x(medidasN + 12)} y={h / 2 - 8}>{carregandoPrevisao ? 'Carregando' : 'Sem'}</tspan>
            <tspan x={x(medidasN + 12)} y={h / 2 + 10}>previsão</tspan>
          </text>
        )}
        <path d={`M${ESQUERDA},${base}H${w}`} stroke="var(--color-suave)" />
        <path d={`M${x(medidasN)},0V${base}`} stroke="var(--color-texto)" strokeWidth="2" />
        <text x={x(medidasN)} y={h - 6} textAnchor="middle" className="fill-texto font-semibold">agora</text>
      </svg>
      {dica && (
        <div
          className="absolute top-9 pointer-events-none -translate-x-1/2 bg-campo text-texto border border-borda rounded px-2.5 py-1 whitespace-nowrap"
          style={{ left: `clamp(7rem, ${(x(indice + 0.5) / w) * 100}%, calc(100% - 7rem))` }}
        >
          <b className="font-semibold">{dica.valor === null ? 'sem dado' : `${numeroBR(dica.valor)} mm`}</b>
          {dica.valor !== null && (dica.prevista ? ' previstos' : ' medidos')}, {dica.hora}
        </div>
      )}
    </div>
  );
}
