"use client";

import { useState } from 'react';
import { coordsPorBairro } from '../lib/bairros';
import Icone from './Icone';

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
      className="absolute top-3 left-14 max-md:left-3 z-20 w-64 max-w-[calc(100%-9rem)]"
      onKeyDown={(e) => {
        if (e.key === 'Escape' && aberta) {
          e.stopPropagation();
          setAberta(false);
        }
      }}
    >
      <div className="relative">
        <div className="bg-white text-mata border border-[#70766a] rounded flex items-center">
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
            <div className="absolute top-full left-0 right-0 mt-1 bg-white text-mata border border-[#70766a] rounded z-20 max-h-64 overflow-y-auto">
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
