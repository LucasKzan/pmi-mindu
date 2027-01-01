"use client";

import Icone from './Icone';
import { grupoDaTela } from '../lib/telas';

const ITENS = [
  ['MAPA', 'mapa', 'Situação'],
  ['SIMULADOR', 'simulador', 'Simulador'],
  ['GERAL', 'setores', 'Setores'],
  ['MODELOS', 'modelos', 'Modelos'],
  ['RELEVO3D', 'relevo3d', 'Relevo 3D'],
  ['DATAHUB', 'dados', 'Dados'],
];
const BOTAO =
  'grid justify-items-center gap-0.5 text-sm text-center leading-tight py-2.5 px-1.5 cursor-pointer hover:text-white border-transparent max-md:flex-1 max-md:py-1.5 max-md:px-0.5 max-md:text-xs max-md:border-t-3 md:border-l-4 md:border-r-4 md:border-r-transparent';

/** Navegação: à esquerda no computador, no rodapé no celular */
export default function Menu({ tela, irPara, guiaAberto, abrirGuia }) {
  const atual = grupoDaTela(tela);
  return (
    <nav
      aria-label="Telas"
      className="flex shrink-0 border-topo-ativo bg-topo md:w-21.5 md:flex-col md:border-r md:pt-1.5 max-md:order-last max-md:border-t"
    >
      {ITENS.map(([destino, icone, nome]) => (
        <button
          key={destino}
          onClick={() => irPara(destino)}
          aria-current={atual === destino ? 'page' : undefined}
          className={`${BOTAO} ${atual === destino ? 'text-white bg-topo-ativo max-md:border-t-realce! md:border-l-realce!' : 'text-topo-texto'}`}
        >
          <Icone nome={icone} className="w-6 h-6" />
          {nome}
        </button>
      ))}
      <button onClick={abrirGuia} aria-expanded={guiaAberto} className={`${BOTAO} text-topo-texto`}>
        <Icone nome="duvida" className="w-6 h-6" />
        Guia
      </button>
      <a href="/adm" className="mt-auto py-3 text-center text-sm text-topo-texto hover:text-white max-md:hidden" aria-label="Acesso restrito: painel ADM">
        ADM
      </a>
    </nav>
  );
}
