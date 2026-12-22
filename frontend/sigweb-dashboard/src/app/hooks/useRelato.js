"use client";

import { useEffect, useState } from 'react';
import { getApiUrl } from '../config';
import { coordsPorBairro } from '../lib/bairros';

/**
 * Estado do formulário de relato. Fica fora do painel porque o painel
 * é fechado enquanto o ponto é marcado no mapa.
 */
export function useRelato({ enviarAoMapa, ouvirPonto, abrirFormulario, fecharPaineis, aoEnviar, noMapaLivre }) {
  const [pickingPointOnMap, setPickingPointOnMap] = useState(false);
  const [pontoMarcadoManualmente, setPontoMarcadoManualmente] = useState(false);
  const [relatoBairro, setRelatoBairro] = useState('');
  const [relatoNivel, setRelatoNivel] = useState('');
  const [relatoDesc, setRelatoDesc] = useState('');
  const [relatoTel, setRelatoTel] = useState('');
  const [relatoLat, setRelatoLat] = useState('');
  const [relatoLng, setRelatoLng] = useState('');
  const [enviandoRelato, setEnviandoRelato] = useState(false);
  const [feedbackCidadao, setFeedbackCidadao] = useState(null);
  const [usarCentroBairro, setUsarCentroBairro] = useState(false);
  const [erroRelato, setErroRelato] = useState('');

  // Sair do mapa (voltar do navegador, outro painel) encerra a marcação
  const [estavaNoMapa, setEstavaNoMapa] = useState(noMapaLivre);
  if (estavaNoMapa !== noMapaLivre) {
    setEstavaNoMapa(noMapaLivre);
    if (!noMapaLivre) setPickingPointOnMap(false);
  }

  useEffect(() => {
    if (!pickingPointOnMap) enviarAoMapa({ type: 'CANCEL_PICK_POINT' });
  }, [pickingPointOnMap, enviarAoMapa]);

  useEffect(
    () =>
      ouvirPonto((ponto) => {
        setRelatoLat(ponto.lat);
        setRelatoLng(ponto.lng);
        if (ponto.bairroDetectado) {
          setRelatoBairro(ponto.bairroDetectado.toUpperCase());
        }
        setPontoMarcadoManualmente(true);
        setUsarCentroBairro(false);
        setErroRelato('');
        setPickingPointOnMap(false);
        abrirFormulario();
      }),
    [ouvirPonto, abrirFormulario]
  );

  const ativarModoEscolherNoMapa = () => {
    // Recolhe o painel para deixar o mapa visível durante o clique
    fecharPaineis();
    setPickingPointOnMap(true);
    enviarAoMapa({ type: 'START_PICK_POINT' });
  };

  const cancelarMarcacao = () => {
    setPickingPointOnMap(false);
    abrirFormulario();
  };

  // Trocar o bairro só move a coordenada se a pessoa pediu o centro do bairro
  const escolherBairro = (bairro) => {
    setRelatoBairro(bairro);
    if (usarCentroBairro && coordsPorBairro[bairro]) {
      setRelatoLat(coordsPorBairro[bairro][0]);
      setRelatoLng(coordsPorBairro[bairro][1]);
    }
  };

  const confirmarCentroBairro = (marcado) => {
    setUsarCentroBairro(marcado);
    setErroRelato('');
    if (marcado && coordsPorBairro[relatoBairro]) {
      setRelatoLat(coordsPorBairro[relatoBairro][0]);
      setRelatoLng(coordsPorBairro[relatoBairro][1]);
    } else {
      setRelatoLat('');
      setRelatoLng('');
    }
  };

  // Coordenada digitada à mão vale como ponto informado
  const digitarCoordenada = (definir) => (valor) => {
    definir(valor);
    setPontoMarcadoManualmente(true);
    setUsarCentroBairro(false);
  };

  const enviarNovoRelato = async (e) => {
    e.preventDefault();
    if (!relatoDesc.trim()) return;
    setFeedbackCidadao(null);
    if (!pontoMarcadoManualmente && !usarCentroBairro) {
      setErroRelato('Marque o ponto no mapa ou confirme que o centro do bairro representa o local.');
      return;
    }
    const lat = parseFloat(relatoLat);
    const lng = parseFloat(relatoLng);
    if (!Number.isFinite(lat) || !Number.isFinite(lng)) {
      setErroRelato('Latitude e longitude precisam ser números.');
      return;
    }
    setErroRelato('');
    setEnviandoRelato(true);
    try {
      const resp = await fetch(getApiUrl('/api/webhook/relato'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          telefone_anonimizado: relatoTel.trim() || '0000',
          bairro_relatado: relatoBairro,
          nivel_agua_estimado: relatoNivel,
          descricao: relatoDesc.trim(),
          latitude: lat,
          longitude: lng,
        }),
      });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const dataResp = await resp.json();
      setRelatoDesc('');
      setRelatoBairro('');
      setRelatoNivel('');
      setRelatoLat('');
      setRelatoLng('');
      setPontoMarcadoManualmente(false);
      setUsarCentroBairro(false);
      aoEnviar();
      setFeedbackCidadao({
        protocolo: dataResp.id_relato,
        bairro: relatoBairro,
        score: dataResp.score_veracidade,
      });
      enviarAoMapa({
        type: 'RELOAD_RELATOS',
        incluirPendentes: false,
        lat,
        lng,
        customText: `⏳ Relato registrado (${relatoBairro}) e enviado para Curadoria ADM!`,
      });
    } catch (err) {
      console.warn('Erro ao enviar relato:', err?.message || err);
      setErroRelato('Não foi possível enviar o relato. Seu texto foi mantido: confira a conexão e tente de novo.');
    } finally {
      setEnviandoRelato(false);
    }
  };

  return {
    pickingPointOnMap,
    pontoMarcadoManualmente,
    relatoBairro,
    escolherBairro,
    usarCentroBairro,
    confirmarCentroBairro,
    erroRelato,
    relatoNivel,
    setRelatoNivel,
    relatoDesc,
    setRelatoDesc,
    relatoTel,
    setRelatoTel,
    relatoLat,
    setRelatoLat: digitarCoordenada(setRelatoLat),
    relatoLng,
    setRelatoLng: digitarCoordenada(setRelatoLng),
    enviandoRelato,
    feedbackCidadao,
    setFeedbackCidadao,
    ativarModoEscolherNoMapa,
    cancelarMarcacao,
    enviarNovoRelato,
  };
}
