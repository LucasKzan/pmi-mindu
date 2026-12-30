"use client";

import { AO_LADO_DO_MAPA, LARGURA_TOTAL, TITULOS, abasDaTela } from '../lib/telas';
import Icone from './Icone';

/** Moldura dos painéis: coluna ao lado do mapa ou página por cima dele */
export default function Painel({ tela, irPara, aoFechar, children }) {
  const abas = abasDaTela(tela);
  const aoLado = AO_LADO_DO_MAPA.has(tela);
  return (
    <section
      aria-label={TITULOS[tela]}
      className={`bg-painel text-texto flex flex-col z-30 border-acao max-md:absolute max-md:inset-x-0 max-md:bottom-0 max-md:border-t-4 md:border-l-4 ${
        aoLado ? 'max-md:h-[62%] md:w-[26rem] md:shrink-0' : 'max-md:top-0 md:absolute md:inset-0'
      }`}
    >
      <div className={`flex flex-wrap items-center gap-x-5 gap-y-1 px-5 pt-3 pb-2 border-b border-borda shrink-0 ${aoLado ? '' : 'md:px-8'}`}>
        <h2 className="text-xl font-semibold mr-auto">{TITULOS[tela]}</h2>
        <button onClick={aoFechar} title="Voltar à situação (Esc)" className="flex items-center gap-1.5 border border-suave rounded px-3 py-0.5 cursor-pointer hover:bg-realce">
          <Icone nome="fechar" className="w-4 h-4" />
          Fechar
        </button>
        {abas && (
          <div className="flex flex-wrap gap-x-5 basis-full">
            {abas.map(([id, nome]) => (
              <button
                key={id}
                onClick={() => irPara(id)}
                aria-current={id === tela ? 'page' : undefined}
                className={`py-1 border-b-3 cursor-pointer ${id === tela ? 'border-acao font-semibold' : 'border-transparent text-suave hover:text-texto'}`}
              >
                {nome}
              </button>
            ))}
          </div>
        )}
      </div>
      <div className={`flex-1 min-h-0 flex flex-col ${aoLado || LARGURA_TOTAL.has(tela) ? '' : 'w-full max-w-5xl mx-auto'}`}>{children}</div>
    </section>
  );
}
