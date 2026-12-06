"use client";

import { useCallback, useEffect, useRef } from 'react';

/**
 * Conversa com o mapa (public/mapa_oficial.html) por postMessage.
 * Enquanto o mapa não avisa que carregou (MAP_READY), os comandos ficam em fila.
 */
export function useMapa(aoMarcarPonto) {
  const iframeRef = useRef(null);
  const prontoRef = useRef(false);
  const filaRef = useRef([]);
  const aoMarcarRef = useRef(aoMarcarPonto);

  useEffect(() => {
    aoMarcarRef.current = aoMarcarPonto;
  });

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

  useEffect(() => {
    const ouvir = (event) => {
      if (event.origin !== window.location.origin) return;
      if (!iframeRef.current || event.source !== iframeRef.current.contentWindow) return;
      if (event.data?.type === 'MAP_READY') {
        prontoRef.current = true;
        filaRef.current.splice(0).forEach(publicar);
      } else if (event.data?.type === 'MAP_CLICK_COORDS') {
        aoMarcarRef.current?.(event.data);
      }
    };
    window.addEventListener('message', ouvir);
    return () => window.removeEventListener('message', ouvir);
  }, [publicar]);

  return { iframeRef, enviar };
}
