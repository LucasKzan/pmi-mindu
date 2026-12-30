"use client";

import { useEffect, useRef } from 'react';

/** Relevo 3D com direção e acumulação de fluxo (public/relevo_3d.html). O iframe só existe com a aba aberta. */
export default function Relevo3D({ aoFechar }) {
  const iframeRef = useRef(null);

  // Com o foco dentro do iframe, o Esc não chega à página: ela avisa por mensagem
  useEffect(() => {
    const ouvir = (event) => {
      if (event.origin !== window.location.origin || event.source !== iframeRef.current?.contentWindow) return;
      if (event.data?.type === 'RELEVO3D_FECHAR') aoFechar();
    };
    window.addEventListener('message', ouvir);
    return () => window.removeEventListener('message', ouvir);
  }, [aoFechar]);

  return <iframe ref={iframeRef} src="/relevo_3d.html" title="Relevo 3D da sub-bacia do Mindu, com direção e acumulação de fluxo" className="flex-1 w-full border-0" />;
}
