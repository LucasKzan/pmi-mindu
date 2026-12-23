"use client";

import { useState } from 'react';
import { coordsPorBairro } from '../lib/bairros';
import Icone from './Icone';

const BAIRROS = Object.keys(coordsPorBairro);

/** Busca de bairro flutuante sobre o mapa */
export default function BuscaBairro({ aoEscolher, aoLimpar }) {
  const [texto, setTexto] = useState('');
  const [escolhido, setEscolhido] = useState(null); // continua no campo enquanto o contorno está no mapa
  const [aberta, setAberta] = useState(false);
  const encontrados = texto === escolhido ? BAIRROS : BAIRROS.filter((b) => b.toLowerCase().includes(texto.toLowerCase()));

  const limpar = () => {
    setTexto('');
    setAberta(false);
    if (escolhido) aoLimpar();
    setEscolhido(null);
  };

  const escolher = (bairro) => {
    setTexto(bairro);
    setEscolhido(bairro);
    setAberta(false);
    aoEscolher(bairro);
  };

  return (
    <div
      className="absolute top-3 left-3 z-20 w-64 max-w-[calc(100%-9rem)]"
      onKeyDown={(e) => {
        if (e.key === 'Escape' && aberta) {
          e.stopPropagation();
          setAberta(false);
        }
      }}
    >
      <div className="relative">
        <div className="bg-white text-[#14231c] border border-[#24503d] rounded shadow-xs flex items-center">
          <input
            type="text"
            value={texto}
            onFocus={(e) => {
              e.target.select();
              setAberta(true);
            }}
            onChange={(e) => {
              setTexto(e.target.value);
              setAberta(true);
            }}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && encontrados.length > 0) escolher(encontrados[0]);
            }}
            placeholder="Buscar bairro na bacia"
            aria-label="Buscar bairro na Bacia do Mindu"
            className="w-full bg-transparent px-3 py-1.5 placeholder-slate-600 rounded"
          />
          {texto && (
            <button onClick={limpar} aria-label="Limpar busca" className="px-3 cursor-pointer">
              <Icone nome="fechar" className="w-4 h-4" />
            </button>
          )}
        </div>

        {aberta && (
          <>
            <div className="fixed inset-0 z-10" onClick={() => setAberta(false)} />
            <div className="absolute top-full left-0 right-0 mt-1 bg-white text-[#14231c] border border-[#24503d] rounded shadow-xs z-20 max-h-64 overflow-y-auto">
              {encontrados.map((b) => (
                <button
                  key={b}
                  onClick={() => escolher(b)}
                  className="block w-full px-3 py-1.5 text-left capitalize hover:bg-slate-200 cursor-pointer"
                >
                  {b.toLowerCase()}
                </button>
              ))}
              {encontrados.length === 0 && (
                <div className="px-3 py-1.5">Nenhum bairro encontrado.</div>
              )}
            </div>
          </>
        )}
      </div>
    </div>
  );
}
