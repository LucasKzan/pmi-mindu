"use client";

import { useEffect, useState } from 'react';
import { getApiUrl } from '../config';

/**
 * Estado do formulário de relato. Fica fora do painel porque o painel
 * é fechado enquanto o ponto é marcado no mapa.
 */
export function useRelato({ enviarAoMapa, ouvirPonto, abrirFormulario, fecharPaineis, aoEnviar, noMapaLivre }) {
  const [pickingPointOnMap, setPickingPointOnMap] = useState(false);
  const [pontoMarcadoManualmente, setPontoMarcadoManualmente] = useState(false);
  const [relatoBairro, setRelatoBairro] = useState('CIDADE NOVA');
  const [relatoNivel, setRelatoNivel] = useState('Água no joelho (30cm a 60cm)');
  const [relatoDesc, setRelatoDesc] = useState('');
  const [relatoTel, setRelatoTel] = useState('');
  const [relatoLat, setRelatoLat] = useState(-3.0355);
  const [relatoLng, setRelatoLng] = useState(-59.9625);
  const [enviandoRelato, setEnviandoRelato] = useState(false);
  const [feedbackCidadao, setFeedbackCidadao] = useState(null);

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

  const enviarNovoRelato = async (e) => {
    e.preventDefault();
    if (!relatoDesc.trim()) return;
    setEnviandoRelato(true);
    setFeedbackCidadao(null);
    try {
      const resp = await fetch(getApiUrl('/api/webhook/relato'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          telefone_anonimizado: relatoTel.trim() || '0000',
          bairro_relatado: relatoBairro,
          nivel_agua_estimado: relatoNivel,
          descricao: relatoDesc.trim(),
          url_foto: 'https://imgur.com/relato_comunitario.jpg',
          latitude: parseFloat(relatoLat),
          longitude: parseFloat(relatoLng),
        }),
      });
      if (resp.ok) {
        const dataResp = await resp.json();
        setRelatoDesc('');
        setPontoMarcadoManualmente(false);
        aoEnviar();
        setFeedbackCidadao({
          protocolo: Math.floor(100000 + Math.random() * 900000),
          bairro: relatoBairro,
          score: dataResp.score_veracidade,
        });
        enviarAoMapa({
          type: 'RELOAD_RELATOS',
          incluirPendentes: false,
          lat: parseFloat(relatoLat),
          lng: parseFloat(relatoLng),
          customText: `⏳ Relato registrado (${relatoBairro}) e enviado para Curadoria ADM!`,
        });
      }
    } catch (err) {
      console.error('Erro ao enviar relato:', err);
    } finally {
      setEnviandoRelato(false);
    }
  };

  return {
    pickingPointOnMap,
    pontoMarcadoManualmente,
    relatoBairro,
    setRelatoBairro,
    relatoNivel,
    setRelatoNivel,
    relatoDesc,
    setRelatoDesc,
    relatoTel,
    setRelatoTel,
    relatoLat,
    setRelatoLat,
    relatoLng,
    setRelatoLng,
    enviandoRelato,
    feedbackCidadao,
    setFeedbackCidadao,
    ativarModoEscolherNoMapa,
    cancelarMarcacao,
    enviarNovoRelato,
  };
}
