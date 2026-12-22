"use client";

import { useCallback, useEffect, useRef } from 'react';

/**
 * Conversa com o mapa (public/mapa_oficial.html) por postMessage.
 * Enquanto o mapa não avisa que carregou (MAP_READY), os comandos ficam em fila.
 */
export function useMapa({ aoEscolherEstacao } = {}) {
  const iframeRef = useRef(null);
  const prontoRef = useRef(false);
  const filaRef = useRef([]);
  const ouvinteDoPontoRef = useRef(null);

  const publicar = useCallback((msg) => {
    iframeRef.current?.contentWindow?.postMessage(msg, window.location.origin);
  }, []);

  const enviar = useCallback(
    (msg) => {
      if (prontoRef.current) publicar(msg);
      else filaRef.current.push(msg);
    },
    [publicar]
  );

  /** Registra quem recebe o ponto marcado no mapa; devolve a função que cancela o registro. */
  const ouvirPonto = useCallback((ouvinte) => {
    ouvinteDoPontoRef.current = ouvinte;
    return () => {
      ouvinteDoPontoRef.current = null;
    };
  }, []);

  useEffect(() => {
    const ouvir = (event) => {
      if (event.origin !== window.location.origin) return;
      if (!iframeRef.current || event.source !== iframeRef.current.contentWindow) return;
      if (event.data?.type === 'MAP_READY') {
        prontoRef.current = true;
        filaRef.current.splice(0).forEach(publicar);
      } else if (event.data?.type === 'MAP_CLICK_COORDS') {
        ouvinteDoPontoRef.current?.(event.data);
      } else if (event.data?.type === 'ESTACAO_CLICADA') {
        aoEscolherEstacao?.(event.data.id);
      }
    };
    window.addEventListener('message', ouvir);
    return () => window.removeEventListener('message', ouvir);
  }, [publicar, aoEscolherEstacao]);

  return { iframeRef, enviar, ouvirPonto };
}
