"use client";

import { useEffect, useState } from 'react';
import { getApiUrl } from './config';

const DEMORA_MS = 6000;
const DEMORA_LONGA_MS = 60000;

/**
 * Faixa de aviso exibida quando o backend (API FastAPI) não responde ou demora a entregar os dados.
 * Verifica a cada 15 s com um endpoint leve (/api/saude).
 * esperando: a primeira leitura de chuva e nível do rio ainda não chegou.
 */
export default function BackendStatusBanner({ esperando }) {
  const [offline, setOffline] = useState(false);
  const [demora, setDemora] = useState(0);

  useEffect(() => {
    if (!esperando) return undefined;
    const avisos = [DEMORA_MS, DEMORA_LONGA_MS].map((ms) => setTimeout(() => setDemora(ms), ms));
    return () => {
      avisos.forEach(clearTimeout);
      setDemora(0);
    };
  }, [esperando]);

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

  if (!offline && !(esperando && demora)) return null;

  return (
    <div
      role="status"
      className="shrink-0 w-full bg-aviso text-texto text-sm font-medium px-4 py-1.5 text-center"
    >
      {demora >= DEMORA_LONGA_MS && esperando
        ? 'A resposta do servidor excedeu o tempo habitual. O mapa e os setores permanecem disponíveis para consulta.'
        : esperando
          ? 'Carregando dados pluviométricos e fluviométricos. No primeiro acesso, a inicialização do servidor pode levar até 1 minuto.'
          : 'Sem comunicação com o servidor. Nova tentativa de conexão em andamento.'}
    </div>
  );
}
