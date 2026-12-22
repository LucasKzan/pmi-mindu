"use client";

import { useEffect, useRef, useState } from 'react';
import { diaEHora, numeroBR } from '../lib/formatar';

const HORA_MS = 3600000;
const MEDIDAS = 72;
const TOTAL = 96;
const BASE = 20;
const ESQUERDA = 64;

const horaCheia = (iso) => Math.floor(new Date(iso).getTime() / HORA_MS);

/** Chuva hora a hora: 72 h medidas (cor cheia) e 24 h previstas (hachura) */
export default function LinhaDoTempo({ series, previsao, estacao, escolherEstacao, agora }) {
  const svgRef = useRef(null);
  const [tamanho, setTamanho] = useState([900, 120]);
  const [indice, setIndice] = useState(null);

  useEffect(() => {
    const observador = new ResizeObserver(([e]) => setTamanho([Math.max(320, e.contentRect.width), e.contentRect.height || 120]));
    observador.observe(svgRef.current);
    return () => observador.disconnect();
  }, []);

  const serie = series.find((s) => s.id === estacao) ?? series[0];
  const primeira = agora ? horaCheia(agora) - (MEDIDAS - 1) : null;
  const medidas = Array(MEDIDAS).fill(null);
  const previstas = Array(TOTAL - MEDIDAS).fill(null);
  if (primeira !== null) {
    serie?.serie.forEach(({ hora, mm }) => {
      const i = horaCheia(hora) - primeira;
      if (i >= 0 && i < MEDIDAS) medidas[i] = mm;
    });
    previsao?.forEach(({ hora, mm }) => {
      const i = horaCheia(hora) - primeira - MEDIDAS;
      if (i >= 0 && i < previstas.length) previstas[i] = mm;
    });
  }
  const valores = [...medidas, ...previstas];

  const [w, h] = tamanho;
  const passo = (w - ESQUERDA) / TOTAL;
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
    setIndice(i >= 0 && i < TOTAL ? i : null);
  };
  const dica = indice !== null && primeira !== null && {
    valor: valores[indice],
    prevista: indice >= MEDIDAS,
    hora: diaEHora(new Date((primeira + indice) * HORA_MS)),
  };
  const total = medidas.reduce((a, v) => a + (v ?? 0), 0);

  return (
    <div className="relative border-t border-borda px-4.5 pt-2 pb-1.5 shrink-0">
      <div className="flex flex-wrap items-baseline gap-x-5 gap-y-1">
        <h2 className="text-lg font-semibold text-apoio">
          Chuva por hora
          {serie && (
            <>
              {' em '}
              <select
                aria-label="Pluviômetro"
                value={serie.id}
                onChange={(e) => escolherEstacao(Number(e.target.value))}
                className="bg-mata text-white border-b border-borda cursor-pointer"
              >
                {series.map((s) => (
                  <option key={s.id} value={s.id}>{s.nome}</option>
                ))}
              </select>
            </>
          )}
        </h2>
        <span className="flex items-center gap-2 text-[0.94rem] text-apoio">
          <i className="w-3.5 h-3.5 bg-agua" /> Medida (CEMADEN)
        </span>
        <span className="flex items-center gap-2 text-[0.94rem] text-apoio">
          <svg width="14" height="14" aria-hidden="true"><rect width="14" height="14" fill="url(#prevista)" stroke="#3987e5" /></svg> Prevista (modelo Open-Meteo)
        </span>
      </div>
      <svg
        ref={svgRef}
        role="img"
        aria-label={`Chuva por hora. ${serie ? `${serie.nome}: ${numeroBR(Math.round(total * 10) / 10)} mm medidos em 72 horas.` : 'Sem medição do CEMADEN.'}`}
        viewBox={`0 0 ${w} ${h}`}
        className="block w-full h-[clamp(6.2rem,14vh,8.8rem)]"
        onPointerMove={apontar}
        onPointerLeave={() => setIndice(null)}
      >
        <defs>
          <pattern id="prevista" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
            <rect width="6" height="6" fill="#10305a" />
            <path d="M0,0V6" stroke="#8dbbf0" strokeWidth="2.5" />
          </pattern>
        </defs>
        <g className="fill-apoio text-sm">
          {grade.map((v) => (
            <g key={v}>
              <path d={`M${ESQUERDA},${y(v)}H${w}`} stroke="#1d4031" />
              <text x="0" y={y(v) + 5}>{v} mm</text>
            </g>
          ))}
          <text x={x(0)} y={h - 3}>há 3 dias</text>
          <text x={x(24)} y={h - 3} textAnchor="middle">há 2 dias</text>
          <text x={x(48)} y={h - 3} textAnchor="middle">há 1 dia</text>
          <text x={x(TOTAL)} y={h - 3} textAnchor="end">em 24 h</text>
        </g>
        {valores.map((v, i) =>
          v > 0 ? <path key={i} d={barra(v, i)} fill={i < MEDIDAS ? '#3987e5' : 'url(#prevista)'} stroke={i < MEDIDAS ? undefined : '#3987e5'} /> : null
        )}
        {!serie && (
          <text x={x(MEDIDAS / 2)} y={h / 2} textAnchor="middle" className="fill-[#cfd8d3] text-lg">Sem medição do CEMADEN</text>
        )}
        <path d={`M${ESQUERDA},${base}H${w}`} stroke="#4b7562" />
        <path d={`M${x(MEDIDAS)},0V${base}`} stroke="#fff" strokeWidth="2" />
        <text x={x(MEDIDAS)} y={h - 3} textAnchor="middle" className="fill-white font-semibold">agora</text>
      </svg>
      {dica && (
        <div
          className="absolute top-9 pointer-events-none -translate-x-1/2 bg-white text-mata rounded px-2.5 py-1 whitespace-nowrap"
          style={{ left: `clamp(7rem, ${(x(indice + 0.5) / w) * 100}%, calc(100% - 7rem))` }}
        >
          <b className="font-semibold">{dica.valor === null ? 'sem dado' : `${numeroBR(dica.valor)} mm`}</b>
          {dica.valor !== null && (dica.prevista ? ' previstos' : ' medidos')}, {dica.hora}
        </div>
      )}
    </div>
  );
}
