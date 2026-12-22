"use client";

import { useEffect, useState } from 'react';
import { getApiUrl } from './config';

/**
 * Faixa de aviso exibida quando o backend (API FastAPI) não responde.
 * Verifica a cada 15 s com um endpoint leve (/api/saude).
 */
export default function BackendStatusBanner() {
  const [offline, setOffline] = useState(false);

  useEffect(() => {
    let ativo = true;
    const verificar = async () => {
      const ctrl = new AbortController();
      const timer = setTimeout(() => ctrl.abort(), 4000);
      try {
        const r = await fetch(getApiUrl('/api/saude'), { signal: ctrl.signal, cache: 'no-store' });
        if (ativo) setOffline(r.status >= 500); // 404 = API de versão anterior, ainda no ar
      } catch {
        if (ativo) setOffline(true);
      } finally {
        clearTimeout(timer);
      }
    };
    verificar();
    const id = setInterval(verificar, 15000);
    return () => {
      ativo = false;
      clearInterval(id);
    };
  }, []);

  if (!offline) return null;

  return (
    <div
      role="alert"
      className="shrink-0 w-full bg-white text-slate-900 text-sm font-medium px-4 py-1.5 text-center"
    >
      Conectando ao servidor. Na primeira visita isso pode levar até 1 minuto.
    </div>
  );
}
