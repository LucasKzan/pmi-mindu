"use client";

import { useEffect, useState } from 'react';
import { getApiUrl } from '../config';

/** Seleção, pré-visualização e link de download do Hub de Dados */
export function useHubDados({ ativo, filtroCurso, filtroBairro, filtroGrau, filtroTipologia }) {
  const [hubDataset, setHubDataset] = useState('areas_risco_sgb');
  const [hubCotaMax, setHubCotaMax] = useState(115);
  const [hubDiasHist, setHubDiasHist] = useState(30);
  // Guarda a consulta a que a resposta pertence: "carregando" é só a consulta atual ainda não respondida
  const [resultado, setResultado] = useState({ consulta: null, dados: null });

  const parametros = () =>
    new URLSearchParams({
      dataset: hubDataset,
      curso: filtroCurso,
      bairro: filtroBairro,
      grau_risco: filtroGrau,
      tipologia: filtroTipologia,
      cota_max_m: hubCotaMax,
      dias_historico: hubDiasHist,
    }).toString();
  const consulta = parametros();

  useEffect(() => {
    if (!ativo) return;
    const ctrl = new AbortController();
    fetch(getApiUrl(`/api/hub/preview?${consulta}`), { signal: ctrl.signal })
      .then((r) => r.json()) // em caso de erro, o corpo traz o motivo em "detail"
      .then((d) => setResultado({ consulta, dados: d }))
      .catch(() => {
        if (!ctrl.signal.aborted) setResultado((r) => ({ consulta, dados: r.dados }));
      });
    return () => ctrl.abort();
  }, [ativo, consulta]);

  const hubPreview = resultado.dados;
  const loadingHub = ativo && resultado.consulta !== consulta;

  const getHubDownloadUrl = (formato) => getApiUrl(`/api/hub/download?${consulta}&formato=${formato}`);

  return {
    hubDataset,
    setHubDataset,
    hubCotaMax,
    setHubCotaMax,
    hubDiasHist,
    setHubDiasHist,
    hubPreview,
    loadingHub,
    getHubDownloadUrl,
  };
}
