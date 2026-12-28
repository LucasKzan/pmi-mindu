"use client";

import { useEffect, useMemo, useRef, useState } from 'react';
import { coordsPorBairro } from '../lib/bairros';
import { formatarNomeBairro, normalizarBusca, plural } from '../lib/formatar';
import Icone from './Icone';

const BAIRROS = Object.keys(coordsPorBairro);

/** Busca de bairro flutuante sobre o mapa */
export default function BuscaBairro({ setores, aoEscolher, aoLimpar }) {
  const [texto, setTexto] = useState('');
  const [escolhido, setEscolhido] = useState(null); // continua no campo enquanto o contorno está no mapa
  const [aberta, setAberta] = useState(false);
  const [ativo, setAtivo] = useState(-1);
  const itemRefs = useRef([]);

  const contagemPorBairro = useMemo(() => {
    const mapa = new Map();
    if (!Array.isArray(setores)) return mapa;
    for (const s of setores) {
      const chave = normalizarBusca(s?.bairro);
      if (!chave) continue;
      mapa.set(chave, (mapa.get(chave) || 0) + 1);
    }
    return mapa;
  }, [setores]);

  const termoNormalizado = normalizarBusca(texto);
  const textoEhEscolhido = escolhido !== null && texto === formatarNomeBairro(escolhido);
  const encontrados = textoEhEscolhido
    ? BAIRROS
    : BAIRROS.filter((b) => normalizarBusca(b).includes(termoNormalizado));

  useEffect(() => {
    if (!aberta || ativo < 0) return;
    itemRefs.current[ativo]?.scrollIntoView({ block: 'nearest' });
  }, [ativo, aberta]);

  const limpar = () => {
    setTexto('');
    setAberta(false);
    setAtivo(-1);
    if (escolhido) aoLimpar();
    setEscolhido(null);
  };

  const escolher = (bairro) => {
    setTexto(formatarNomeBairro(bairro));
    setEscolhido(bairro);
    setAberta(false);
    setAtivo(-1);
    aoEscolher(bairro);
  };

  const aoTeclar = (e) => {
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      if (!aberta) {
        setAberta(true);
        setAtivo(encontrados.length > 0 ? 0 : -1);
        return;
      }
      if (encontrados.length > 0) {
        setAtivo((prev) => (prev + 1) % encontrados.length);
      }
      return;
    }
    if (e.key === 'ArrowUp') {
      e.preventDefault();
      if (!aberta) {
        setAberta(true);
        setAtivo(encontrados.length > 0 ? encontrados.length - 1 : -1);
        return;
      }
      if (encontrados.length > 0) {
        setAtivo((prev) => (prev <= 0 ? encontrados.length - 1 : prev - 1));
      }
      return;
    }
    if (e.key === 'Enter' && encontrados.length > 0) {
      e.preventDefault();
      escolher(encontrados[ativo >= 0 ? ativo : 0]);
      return;
    }
    if (e.key === 'Escape' && aberta) {
      e.stopPropagation();
      setAberta(false);
      setAtivo(-1);
    }
  };

  return (
    <div
      className="absolute top-3 left-3 z-20 w-72 max-w-[calc(100%-8rem)]"
      onKeyDown={aoTeclar}
    >
      <div className="relative">
        <div className="bg-painel text-texto border border-borda rounded-lg shadow-lg flex items-center focus-within:border-acao focus-within:ring-2 focus-within:ring-acao/35 transition-colors">
          <Icone nome="busca" className="w-4 h-4 text-acao ml-3" />
          <input
            type="text"
            role="combobox"
            aria-expanded={aberta}
            aria-controls="lista-bairros-mindu"
            aria-autocomplete="list"
            value={texto}
            onFocus={(e) => {
              e.target.select();
              setAberta(true);
              setAtivo(-1);
            }}
            onChange={(e) => {
              setTexto(e.target.value);
              setAberta(true);
              setAtivo(0);
            }}
            placeholder="Buscar bairro na bacia"
            aria-label="Buscar bairro na Bacia do Mindu"
            className="w-full bg-transparent px-2.5 py-2 text-sm text-texto placeholder-suave rounded-lg outline-none"
          />
          {texto && (
            <button
              type="button"
              onClick={limpar}
              aria-label="Limpar busca"
              className="px-2.5 py-2 text-suave hover:text-texto cursor-pointer transition-colors"
            >
              <Icone nome="fechar" className="w-4 h-4" />
            </button>
          )}
        </div>

        {aberta && (
          <>
            <div className="fixed inset-0 z-10" onClick={() => setAberta(false)} />
            <div
              id="lista-bairros-mindu"
              role="listbox"
              aria-label="Bairros da bacia do Mindu"
              className="absolute top-full left-0 right-0 mt-1.5 bg-painel text-texto border border-borda rounded-lg shadow-2xl z-20 max-h-64 overflow-y-auto divide-y divide-borda/50 [scrollbar-width:thin]"
            >
              {encontrados.map((b, idx) => {
                const qtd = contagemPorBairro.get(normalizarBusca(b)) || 0;
                const selecionado = idx === ativo || b === escolhido;
                return (
                  <button
                    key={b}
                    type="button"
                    role="option"
                    aria-selected={selecionado}
                    ref={(el) => {
                      itemRefs.current[idx] = el;
                    }}
                    onMouseEnter={() => setAtivo(idx)}
                    onClick={() => escolher(b)}
                    className={`w-full px-3 py-2 text-left text-sm flex items-center justify-between gap-2 cursor-pointer transition-colors border-l-2 ${
                      idx === ativo
                        ? 'bg-realce border-acao text-texto'
                        : b === escolhido
                          ? 'bg-realce/70 border-acao/70 text-texto'
                          : 'border-transparent hover:bg-realce hover:border-acao'
                    }`}
                  >
                    <span className="truncate font-medium">{formatarNomeBairro(b)}</span>
                    {qtd > 0 && (
                      <span className="text-xs text-suave shrink-0">
                        {plural(qtd, 'setor', 'setores')}
                      </span>
                    )}
                  </button>
                );
              })}
              {encontrados.length === 0 && (
                <p className="px-3 py-2.5 text-sm text-suave">
                  Nenhum bairro encontrado.
                </p>
              )}
            </div>
          </>
        )}
      </div>
    </div>
  );
}
