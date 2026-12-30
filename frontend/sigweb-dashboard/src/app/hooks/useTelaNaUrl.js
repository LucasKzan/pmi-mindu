"use client";

import { useCallback, useEffect, useSyncExternalStore } from 'react';

// Endereço (?tela=) de cada tela. 'MAPA' é a situação atual, sem painel.
const ENDERECOS = {
  MAPA: 'mapa',
  SIMULADOR: 'simulador',
  PROGNOSIS: 'prognostico',
  GRAFICOS: 'graficos',
  GERAL: 'laudos',
  MODELOS: 'modelos',
  DESLIZAMENTO: 'deslizamento',
  PROPOSTAS: 'propostas',
  RELEVO3D: 'relevo3d',
  VAZOES: 'vazoes',
  DATAHUB: 'dados',
  CIDADAO: 'relatar',
  TELEGRAM: 'telegram',
  FONTES: 'fontes',
};
const TELAS = Object.fromEntries(Object.entries(ENDERECOS).map(([tela, endereco]) => [endereco, tela]));
const EVENTO = 'sigweb:tela';

const assinar = (aoMudar) => {
  window.addEventListener('popstate', aoMudar);
  window.addEventListener(EVENTO, aoMudar);
  return () => {
    window.removeEventListener('popstate', aoMudar);
    window.removeEventListener(EVENTO, aoMudar);
  };
};

const lerTela = () => TELAS[new URLSearchParams(window.location.search).get('tela')] ?? 'MAPA';
const telaNoServidor = () => null;

/** Tela atual guardada no endereço: null só antes de o navegador assumir a página. "Voltar" do navegador funciona. */
export function useTelaNaUrl() {
  const tela = useSyncExternalStore(assinar, lerTela, telaNoServidor);

  const irPara = useCallback((destino) => {
    if (destino === lerTela()) return;
    const url = new URL(window.location.href);
    if (destino !== 'MAPA') url.searchParams.set('tela', ENDERECOS[destino]);
    else url.searchParams.delete('tela');
    window.history.pushState(null, '', url);
    window.dispatchEvent(new Event(EVENTO));
  }, []);

  // Endereço de tela que não existe abre o mapa: tira o valor errado da barra
  useEffect(() => {
    const url = new URL(window.location.href);
    const pedida = url.searchParams.get('tela');
    if (pedida === null || TELAS[pedida]) return;
    url.searchParams.delete('tela');
    window.history.replaceState(null, '', url);
  }, [tela]);

  return { tela, irPara };
}
