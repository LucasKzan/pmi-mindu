"use client";

import { useCallback, useSyncExternalStore } from 'react';

// Endereço (?tela=) de cada tela. 'MAPA' é o mapa sem painel.
const ENDERECOS = {
  MAPA: 'mapa',
  SIMULADOR: 'simulador',
  PROGNOSIS: 'prognostico',
  GRAFICOS: 'graficos',
  GERAL: 'laudos',
  DATAHUB: 'dados',
  CIDADAO: 'relatar',
  TELEGRAM: 'telegram',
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

const lerTela = () => TELAS[new URLSearchParams(window.location.search).get('tela')] ?? null;
const telaNoServidor = () => null;

/** Tela atual guardada no endereço: null é a tela inicial. "Voltar" do navegador funciona. */
export function useTelaNaUrl() {
  const tela = useSyncExternalStore(assinar, lerTela, telaNoServidor);

  const irPara = useCallback((destino) => {
    if (destino === lerTela()) return;
    const url = new URL(window.location.href);
    if (destino) url.searchParams.set('tela', ENDERECOS[destino]);
    else url.searchParams.delete('tela');
    window.history.pushState(null, '', url);
    window.dispatchEvent(new Event(EVENTO));
  }, []);

  return { tela, irPara };
}
