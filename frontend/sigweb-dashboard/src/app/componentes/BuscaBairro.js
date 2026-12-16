"use client";

import { useState } from 'react';
import { coordsPorBairro } from '../lib/bairros';

const BAIRROS = Object.keys(coordsPorBairro);

/** Busca de bairro flutuante sobre o mapa */
export default function BuscaBairro({ aoEscolher }) {
  const [texto, setTexto] = useState('');
  const [aberta, setAberta] = useState(false);
  const encontrados = BAIRROS.filter((b) => b.toLowerCase().includes(texto.toLowerCase()));

  const limpar = () => {
    setTexto('');
    setAberta(false);
  };

  const escolher = (bairro) => {
    limpar();
    aoEscolher(bairro);
  };

  return (
    <div
      className="absolute top-2.5 left-3 sm:left-1/2 sm:-translate-x-1/2 z-25 w-[calc(100%-5rem)] sm:w-[280px] md:w-[320px]"
      onKeyDown={(e) => {
        if (e.key === 'Escape' && aberta) {
          e.stopPropagation();
          setAberta(false);
        }
      }}
    >
      <div className="relative">
        <div className="bg-[#081c15]/85 hover:bg-[#081c15]/95 backdrop-blur-md text-white rounded-full border border-[#1b4332] hover:border-[#589632] shadow-xl px-3.5 py-2 flex items-center gap-2.5 transition-all focus-within:bg-[#081c15] focus-within:border-[#93c02b] focus-within:ring-2 focus-within:ring-[#93c02b]/30">
          <svg className="w-4 h-4 text-[#93c02b] shrink-0" fill="none" stroke="currentColor" strokeWidth="2.2" viewBox="0 0 24 24" aria-hidden="true">
            <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
          <input
            type="text"
            value={texto}
            onFocus={() => setAberta(true)}
            onChange={(e) => {
              setTexto(e.target.value);
              setAberta(true);
            }}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && encontrados.length > 0) escolher(encontrados[0]);
            }}
            placeholder="Buscar bairro na Bacia do Mindu..."
            aria-label="Buscar bairro na Bacia do Mindu"
            className="w-full bg-transparent text-xs text-white placeholder-slate-400 focus:outline-none font-semibold"
          />
          {texto ? (
            <button onClick={limpar} aria-label="Limpar busca" className="text-slate-400 hover:text-white text-xs px-1.5 font-bold">
              ✕
            </button>
          ) : (
            <span className="text-xs text-emerald-200/90 font-mono font-bold px-2 py-0.5 rounded-full bg-[#1b4332] border border-[#589632]/50 shrink-0">
              {BAIRROS.length} Bairros
            </span>
          )}
        </div>

        {aberta && (
          <>
            <div className="fixed inset-0 z-10" onClick={() => setAberta(false)} />
            <div className="absolute top-full left-0 right-0 mt-1 bg-slate-950/90 backdrop-blur-md rounded-xl border border-slate-700/70 shadow-2xl z-20 max-h-64 overflow-y-auto divide-y divide-slate-800/60 p-1 animate-palette-in">
              {encontrados.map((b) => (
                <button
                  key={b}
                  onClick={() => escolher(b)}
                  className="w-full px-3 py-2 flex items-center justify-between text-left hover:bg-slate-800/80 rounded-lg transition-colors group cursor-pointer"
                >
                  <div className="flex items-center gap-2.5">
                    <div className="w-5 h-5 rounded bg-[#589632]/25 text-[#93c02b] flex items-center justify-center shrink-0">
                      <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24" aria-hidden="true">
                        <path strokeLinecap="round" strokeLinejoin="round" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                      </svg>
                    </div>
                    <span className="text-xs font-bold text-slate-100 group-hover:text-[#93c02b]">{b}</span>
                  </div>
                  <span className="text-xs text-slate-400 group-hover:text-[#93c02b] font-bold">Ir ↵</span>
                </button>
              ))}
              {encontrados.length === 0 && (
                <div className="p-3 text-center text-slate-400 text-xs font-medium">Nenhum bairro encontrado.</div>
              )}
            </div>
          </>
        )}
      </div>
    </div>
  );
}
