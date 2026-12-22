"use client";

import { useCallback, useEffect, useRef, useState } from 'react';
import { getApiUrl } from '../config';

const INTERVALO_MS = 300000;
const ATRASO_CONTROLE_MS = 250;
const SEM_SIMULACAO = { cota: null, chuva: null, chuva24: null };
const simulando = (s) => Object.values(s).some((v) => v !== null);

const horaCurta = (d) => d.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });

const tempoDesde = (data, agora) => {
  const seg = Math.floor((agora - data) / 1000);
  if (seg < 45) return 'Agora';
  if (seg < 90) return 'há 1 min';
  return `há ${Math.floor(seg / 60)} min`;
};

/**
 * Telemetria em tempo real e cenários simulados.
 * Só a consulta mais recente vale: a anterior é cancelada.
 */
export function useTelemetria(enviarAoMapa) {
  const [telemetria, setTelemetria] = useState(null);
  const [simulacao, setSimulacao] = useState(SEM_SIMULACAO);
  const [carregando, setCarregando] = useState(false);
  const [falhou, setFalhou] = useState(false);
  const [ultimaOk, setUltimaOk] = useState(null);
  const [agora, setAgora] = useState(null);

  // O temporizador lê a simulação daqui, e não de um estado congelado na criação
  const simulacaoRef = useRef(SEM_SIMULACAO);
  const consultaRef = useRef(null);
  const atrasoRef = useRef(null);

  const consultar = useCallback(async () => {
    consultaRef.current?.abort();
    const ctrl = new AbortController();
    consultaRef.current = ctrl;
    const { cota, chuva, chuva24 } = simulacaoRef.current;
    const params = new URLSearchParams();
    if (cota !== null) params.append('simular_cota_m', cota);
    if (chuva !== null) params.append('simular_chuva_mm_h', chuva);
    if (chuva24 !== null) params.append('simular_chuva_24h_mm', chuva24);
    setCarregando(true);
    try {
      const resp = await fetch(getApiUrl(`/api/hidrologia/tempo-real?${params.toString()}`), { signal: ctrl.signal });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const dados = await resp.json();
      if (ctrl.signal.aborted) return;
      setTelemetria(dados);
      setFalhou(false);
      setUltimaOk(new Date());
      setAgora(new Date());
      const analise = dados.analise_situacional;
      if (dados.modo_simulacao) {
        enviarAoMapa({
          type: 'SIMULATE_COTA',
          codigosCriticos: analise.codigos_setores_criticos,
          reset: false,
        });
      }
    } catch (err) {
      if (ctrl.signal.aborted) return;
      console.warn('API de telemetria indisponível no momento:', err?.message || err);
      setFalhou(true);
    }
    setCarregando(false);
  }, [enviarAoMapa]);

  const simular = useCallback(
    (mudanca, atraso = ATRASO_CONTROLE_MS) => {
      simulacaoRef.current = { ...simulacaoRef.current, ...mudanca };
      setSimulacao(simulacaoRef.current);
      consultaRef.current?.abort(); // o cenário mudou: a resposta pendente não vale mais
      clearTimeout(atrasoRef.current);
      atrasoRef.current = setTimeout(consultar, atraso);
    },
    [consultar]
  );

  const voltarAoTempoReal = useCallback(() => {
    simular(SEM_SIMULACAO, 0);
    enviarAoMapa({ type: 'SIMULATE_COTA', reset: true });
  }, [simular, enviarAoMapa]);

  useEffect(() => {
    const primeira = setTimeout(consultar, 0);
    const periodica = setInterval(() => {
      if (!simulando(simulacaoRef.current)) consultar();
    }, INTERVALO_MS);
    const relogio = setInterval(() => setAgora(new Date()), 15000);
    return () => {
      clearTimeout(primeira);
      clearTimeout(atrasoRef.current);
      clearInterval(periodica);
      clearInterval(relogio);
      consultaRef.current?.abort();
    };
  }, [consultar]);

  const emSimulacao =
    simulando(simulacao) || Boolean(telemetria?.modo_simulacao);
  const aoVivo = !emSimulacao && !falhou && ultimaOk !== null;

  let rotuloStatus = 'Conectando...';
  if (carregando) rotuloStatus = 'Sincronizando...';
  else if (falhou) rotuloStatus = ultimaOk ? `Sem atualização desde ${horaCurta(ultimaOk)}` : 'Sem conexão';
  else if (emSimulacao) rotuloStatus = 'Simulação';
  else if (ultimaOk) rotuloStatus = `Ao Vivo • ${tempoDesde(ultimaOk, agora ?? ultimaOk)}`;

  return {
    telemetria,
    cotaSimulada: simulacao.cota,
    chuvaSimulada: simulacao.chuva,
    chuva24Simulada: simulacao.chuva24,
    carregando,
    falhou,
    emSimulacao,
    aoVivo,
    rotuloStatus,
    atualizar: consultar,
    simular,
    voltarAoTempoReal,
  };
}
