"use client";

import { useCallback, useEffect, useState } from 'react';
import { getApiUrl } from '../config';

const INTERVALO_MS = 300000;
const buscar = (rota) => fetch(getApiUrl(rota)).then((r) => (r.ok ? r.json() : null)).catch(() => null);

/** Situação das fontes e chuva hora a hora, atualizadas a cada 5 minutos */
export function useFontes() {
  const [fontes, setFontes] = useState(null);
  const [series, setSeries] = useState([]);
  const [carregando, setCarregando] = useState(true);

  const atualizar = useCallback(async () => {
    try {
      await Promise.all([
        buscar('/api/fontes/status').then((d) => setFontes(d?.fontes ?? null)),
        buscar('/api/chuva/serie').then((d) => setSeries(d?.estacoes ?? [])),
      ]);
    } finally {
      setCarregando(false);
    }
  }, []);

  useEffect(() => {
    const primeira = setTimeout(atualizar, 0);
    const periodica = setInterval(atualizar, INTERVALO_MS);
    return () => {
      clearTimeout(primeira);
      clearInterval(periodica);
    };
  }, [atualizar]);

  return { fontes, series, carregando, atualizar };
}
