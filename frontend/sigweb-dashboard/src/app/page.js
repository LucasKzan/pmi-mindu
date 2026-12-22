"use client";

import { useCallback, useEffect, useMemo, useState } from 'react';
import BackendStatusBanner from './BackendStatusBanner';
import BuscaBairro from './componentes/BuscaBairro';
import Cabecalho from './componentes/Cabecalho';
import DockNavegacao from './componentes/DockNavegacao';
import FaixaIndicadores from './componentes/FaixaIndicadores';
import FaixaSimulacao from './componentes/FaixaSimulacao';
import GuiaRapido from './componentes/GuiaRapido';
import Painel from './componentes/Painel';
import TelaInicial from './componentes/TelaInicial';
import Cidadao from './componentes/paineis/Cidadao';
import Graficos from './componentes/paineis/Graficos';
import HubDados from './componentes/paineis/HubDados';
import Laudos from './componentes/paineis/Laudos';
import Prognostico from './componentes/paineis/Prognostico';
import Simulador from './componentes/paineis/Simulador';
import Telegram from './componentes/paineis/Telegram';
import { getApiUrl } from './config';
import { useHubDados } from './hooks/useHubDados';
import { useMapa } from './hooks/useMapa';
import { useRelato } from './hooks/useRelato';
import { useTelaNaUrl } from './hooks/useTelaNaUrl';
import { useTelemetria } from './hooks/useTelemetria';
import { coordsPorBairro } from './lib/bairros';
import { emitirBoletimPDF } from './lib/boletim';
import { exportarGraficosPNG } from './lib/exportarGraficos';

export default function Dashboard() {
  const [analytics, setAnalytics] = useState(null);

  // A tela vem do endereço: null = introdução, 'MAPA' = mapa livre, demais = painel aberto
  const { tela, irPara } = useTelaNaUrl();
  const showIntroPortal = tela === null;
  const activeTab = tela === 'MAPA' ? null : tela;
  const [focusCard, setFocusCard] = useState('TODOS');
  const [showHelpModal, setShowHelpModal] = useState(false);
  const [showSetoresAtivados, setShowSetoresAtivados] = useState(false);

  // Filtros sincronizados com o mapa, os gráficos e a tabela
  const [filtroCurso, setFiltroCurso] = useState('TODOS');
  const [filtroGrau, setFiltroGrau] = useState('TODOS');
  const [filtroTipologia, setFiltroTipologia] = useState('TODOS');
  const [filtroBairro, setFiltroBairro] = useState('TODOS');
  const [buscaTexto, setBuscaTexto] = useState('');
  const [setorSelecionado, setSetorSelecionado] = useState(null);

  // Ciência cidadã e canal público
  const [relatosCount, setRelatosCount] = useState(0);
  const [telegramInfo, setTelegramInfo] = useState({
    bot_configurado: false,
    link_canal: 'https://t.me/alertasigweb',
    historico: [],
  });

  const { iframeRef, enviar: sendToMap, ouvirPonto } = useMapa();

  const {
    telemetria,
    cotaSimulada,
    chuvaSimulada,
    chuva24Simulada,
    carregando: loadingTelemetria,
    emSimulacao,
    aoVivo,
    rotuloStatus,
    atualizar: atualizarTelemetria,
    simular,
    voltarAoTempoReal,
  } = useTelemetria(sendToMap);

  const carregarContagemRelatosPublicos = () => {
    fetch(getApiUrl('/api/mapa/relatos?incluir_pendentes=false'))
      .then((r) => r.json())
      .then((d) => {
        if (d?.features) {
          setRelatosCount(d.features.length);
        }
      })
      .catch(() => {});
  };

  const carregarStatusTelegramPublico = () => {
    fetch(getApiUrl('/api/telegram/status'))
      .then((r) => r.json())
      .then((d) => {
        if (d) {
          setTelegramInfo({
            bot_configurado: Boolean(d.bot_configurado),
            link_canal: d.link_canal || 'https://t.me/alertasigweb',
            historico: d.historico || [],
          });
        }
      })
      .catch(() => {});
  };

  const abrirFormulario = useCallback(() => irPara('CIDADAO'), [irPara]);
  const fecharPaineis = useCallback(() => irPara('MAPA'), [irPara]);

  const relato = useRelato({
    enviarAoMapa: sendToMap,
    ouvirPonto,
    abrirFormulario,
    fecharPaineis,
    aoEnviar: carregarContagemRelatosPublicos,
    noMapaLivre: tela === 'MAPA',
  });
  const { pickingPointOnMap } = relato;

  const hub = useHubDados({
    ativo: activeTab === 'DATAHUB',
    filtroCurso,
    filtroBairro,
    filtroGrau,
    filtroTipologia,
  });

  // O mapa é criado na primeira vez que se sai da tela inicial e depois fica montado
  const [mapaIniciado, setMapaIniciado] = useState(false);
  if (!showIntroPortal && !mapaIniciado) setMapaIniciado(true);

  // Painéis que abrem como gaveta, com o mapa visível ao lado
  const gavetaAberta = activeTab === 'SIMULADOR' || activeTab === 'GERAL';
  const ehGaveta = gavetaAberta || pickingPointOnMap;
  const mapaVisivel = !showIntroPortal && (activeTab === null || ehGaveta);

  useEffect(() => {
    carregarContagemRelatosPublicos();
    carregarStatusTelegramPublico();
    fetch('/data/dashboard_analytics.json')
      .then((res) => res.json())
      .then((data) => setAnalytics(data))
      .catch((err) => console.warn('Dados analíticos locais não carregados:', err));
  }, []);

  // O mapa desloca a legenda e o seletor de camadas quando há gaveta à direita
  useEffect(() => {
    sendToMap({ type: 'DRAWER_STATE', isOpen: gavetaAberta });
  }, [gavetaAberta, sendToMap]);

  useEffect(() => {
    if (activeTab === 'TELEGRAM') carregarStatusTelegramPublico();
  }, [activeTab]);

  useEffect(() => {
    sendToMap({
      type: 'APPLY_FILTERS',
      filters: {
        curso: filtroCurso,
        grauRisco: filtroGrau,
        tipologia: filtroTipologia,
        bairro: filtroBairro,
      },
    });
  }, [filtroCurso, filtroGrau, filtroTipologia, filtroBairro, sendToMap]);

  // Esc fecha, nesta ordem: guia, marcação de ponto, painel
  useEffect(() => {
    const aoTeclar = (e) => {
      if (e.key !== 'Escape') return;
      if (showHelpModal) setShowHelpModal(false);
      else if (pickingPointOnMap) relato.cancelarMarcacao();
      else if (activeTab) fecharPaineis();
    };
    window.addEventListener('keydown', aoTeclar);
    return () => window.removeEventListener('keydown', aoTeclar);
  });

  const situacao = telemetria?.analise_situacional;
  const meteo = telemetria?.telemetria_tempo_real?.meteorologia_manaus;
  const ana = telemetria?.telemetria_tempo_real?.ana_hidrologia;
  const chuvaMedida = telemetria?.telemetria_tempo_real?.chuva_medida;
  const nivelMindu = telemetria?.telemetria_tempo_real?.nivel_mindu;
  const arQueimadas = telemetria?.telemetria_tempo_real?.qualidade_ar_queimadas;

  const setoresFiltrados = useMemo(() => {
    if (!analytics?.setores_risco) return [];
    return analytics.setores_risco.filter((s) => {
      if (filtroCurso !== 'TODOS' && s.codigo_curso !== filtroCurso) return false;
      if (filtroGrau !== 'TODOS' && s.grau_risco.toLowerCase() !== filtroGrau.toLowerCase()) return false;
      if (filtroTipologia !== 'TODOS' && s.tipologia_principal.toLowerCase() !== filtroTipologia.toLowerCase()) return false;
      if (filtroBairro !== 'TODOS' && s.bairro !== filtroBairro) return false;
      if (buscaTexto.trim() !== '') {
        const q = buscaTexto.toLowerCase();
        const match =
          s.local.toLowerCase().includes(q) ||
          s.bairro.toLowerCase().includes(q) ||
          s.cod_setor.toLowerCase().includes(q) ||
          s.descricao.toLowerCase().includes(q);
        if (!match) return false;
      }
      return true;
    });
  }, [analytics, filtroCurso, filtroGrau, filtroTipologia, filtroBairro, buscaTexto]);

  const totaisFiltrados = useMemo(() => {
    const pessoas = setoresFiltrados.reduce((acc, s) => acc + s.pessoas, 0);
    const edificacoes = setoresFiltrados.reduce((acc, s) => acc + s.edificacoes, 0);
    return {
      setores: setoresFiltrados.length,
      pessoas,
      edificacoes,
    };
  }, [setoresFiltrados]);

  const listaBairros = useMemo(() => {
    if (!analytics?.setores_risco) return [];
    const setB = new Set(analytics.setores_risco.map((s) => s.bairro).filter(Boolean));
    return Array.from(setB).sort();
  }, [analytics]);

  const descricaoCenario = [
    cotaSimulada !== null ? `cota de ${cotaSimulada.toLocaleString('pt-BR')} m` : null,
    chuvaSimulada !== null ? `chuva de ${chuvaSimulada} mm/h` : null,
    chuva24Simulada !== null ? `${chuva24Simulada} mm em 24 h` : null,
  ].filter(Boolean).join(', ') || 'valores informados no simulador';

  const temFiltroAtivo =
    filtroCurso !== 'TODOS' ||
    filtroGrau !== 'TODOS' ||
    filtroTipologia !== 'TODOS' ||
    filtroBairro !== 'TODOS' ||
    focusCard !== 'TODOS' ||
    cotaSimulada !== null ||
    chuvaSimulada !== null ||
    chuva24Simulada !== null;

  const toggleDrawer = (destino) => irPara(activeTab === destino ? 'MAPA' : destino);

  // Fecha o painel para mostrar no mapa o resultado de uma ação
  const verNoMapa = (acao) => {
    fecharPaineis();
    acao?.();
  };

  // Só destaca áreas no mapa quando há avaliação válida
  const focarAlertas = () => {
    if (!situacao || situacao.cor_alerta === 'slate') return;
    sendToMap({
      type: 'FOCUS_ALERT_AREAS',
      codigosCriticos: situacao.codigos_setores_criticos || [],
      nivelAlerta: situacao.nivel_alerta,
    });
  };

  const handleCardClick = (mode) => {
    const nextMode = focusCard === mode ? 'TODOS' : mode;
    setFocusCard(nextMode);
    sendToMap({ type: 'FOCUS_MODE', mode: nextMode });
  };

  const limparFiltros = () => {
    setFiltroCurso('TODOS');
    setFiltroGrau('TODOS');
    setFiltroTipologia('TODOS');
    setFiltroBairro('TODOS');
    setBuscaTexto('');
    setFocusCard('TODOS');
    voltarAoTempoReal();
    sendToMap({ type: 'FOCUS_MODE', mode: 'TODOS' });
  };

  const focarSetorNoMapa = (setor) => {
    setSetorSelecionado(setor);
    sendToMap({ type: 'ZOOM_SECTOR', lat: setor.lat, lng: setor.lng, cod_setor: setor.cod_setor });
  };

  const navegarParaBairro = (nomeBairro) => {
    const coords = coordsPorBairro[nomeBairro];
    if (!coords) return;
    setFiltroBairro(nomeBairro);
    sendToMap({ type: 'ZOOM_BAIRRO', nome: nomeBairro, lat: coords[0], lng: coords[1] });
  };

  return (
    <div className="flex flex-col h-screen w-full bg-slate-100 text-slate-800 overflow-hidden">
      <BackendStatusBanner />

      <Cabecalho
        activeTab={activeTab}
        abrirPainel={irPara}
        showIntroPortal={showIntroPortal}
        irParaInicio={() => irPara(null)}
        relatosCount={relatosCount}
        loadingTelemetria={loadingTelemetria}
        emSimulacao={emSimulacao}
        aoVivo={aoVivo}
        rotuloStatus={rotuloStatus}
        atualizarTelemetria={atualizarTelemetria}
        toggleDrawer={toggleDrawer}
        focarAlertas={focarAlertas}
        emitirBoletimPDF={() =>
          emitirBoletimPDF({ resumo: analytics?.resumo, situacao, setoresFiltrados, totaisFiltrados, emSimulacao, descricaoCenario })
        }
        limparFiltros={limparFiltros}
        situacao={situacao}
        meteo={meteo}
        chuvaMedida={chuvaMedida}
        arQueimadas={arQueimadas}
        temFiltroAtivo={temFiltroAtivo}
      />

      {emSimulacao && (
        <FaixaSimulacao voltarAoTempoReal={voltarAoTempoReal} descricaoCenario={descricaoCenario} />
      )}

      {mapaVisivel && (
        <FaixaIndicadores
          focusCard={focusCard}
          setFocusCard={setFocusCard}
          showSetoresAtivados={showSetoresAtivados}
          setShowSetoresAtivados={setShowSetoresAtivados}
          sendToMap={sendToMap}
          focarAlertas={focarAlertas}
          handleCardClick={handleCardClick}
          totaisFiltrados={totaisFiltrados}
          situacao={situacao}
        />
      )}

      <main className="flex-1 relative w-full overflow-hidden">
        {showIntroPortal && <TelaInicial abrirTela={irPara} />}

        {mapaIniciado && (
          <iframe
            ref={iframeRef}
            src={`/mapa_oficial.html?apiUrl=${encodeURIComponent(getApiUrl())}`}
            className="w-full h-full border-0"
            title="Mapa Oficial da Sub-Bacia do Mindu"
          />
        )}

        <BuscaBairro aoEscolher={navegarParaBairro} />

        {pickingPointOnMap && (
          <div className="absolute top-3 left-1/2 -translate-x-1/2 z-30 bg-slate-950/95 text-white px-5 py-2.5 rounded-full shadow-2xl border-2 border-amber-400 flex items-center space-x-3 animate-bounce">
            <span className="text-sm font-bold text-amber-300">🎯 Clique exatamente sobre a rua alagada no mapa!</span>
            <button
              onClick={relato.cancelarMarcacao}
              className="bg-slate-800 hover:bg-red-600 text-white text-xs font-bold px-2.5 py-1 rounded-full cursor-pointer"
            >
              Cancelar
            </button>
          </div>
        )}

        <DockNavegacao
          activeTab={activeTab}
          abrirGuia={() => setShowHelpModal(true)}
          relatosCount={relatosCount}
          telegramInfo={telegramInfo}
          toggleDrawer={toggleDrawer}
          totaisFiltrados={totaisFiltrados}
          temFiltroAtivo={temFiltroAtivo}
        />

        {activeTab && (
          <Painel
            tela={activeTab}
            comoGaveta={ehGaveta}
            complemento={activeTab === 'GERAL' ? `${totaisFiltrados.setores} áreas` : null}
            aoFechar={fecharPaineis}
          >
            {activeTab === 'SIMULADOR' && (
              <Simulador
                setores={analytics?.setores_risco}
                filtroCurso={filtroCurso}
                setFiltroCurso={setFiltroCurso}
                filtroGrau={filtroGrau}
                setFiltroGrau={setFiltroGrau}
                filtroTipologia={filtroTipologia}
                setFiltroTipologia={setFiltroTipologia}
                filtroBairro={filtroBairro}
                setFiltroBairro={setFiltroBairro}
                cotaSimulada={cotaSimulada}
                chuvaSimulada={chuvaSimulada}
                chuva24Simulada={chuva24Simulada}
                simular={simular}
                voltarAoTempoReal={voltarAoTempoReal}
                limparFiltros={limparFiltros}
                listaBairros={listaBairros}
                situacao={situacao}
                chuvaMedida={chuvaMedida}
                temFiltroAtivo={temFiltroAtivo}
              />
            )}

            {activeTab === 'PROGNOSIS' && (
              <Prognostico verNoMapa={verNoMapa} focarAlertas={focarAlertas} situacao={situacao} meteo={meteo} ana={ana} nivelMindu={nivelMindu} />
            )}

            {activeTab === 'GRAFICOS' && analytics && (
              <Graficos
                analytics={analytics}
                filtroCurso={filtroCurso}
                setFiltroCurso={setFiltroCurso}
                filtroTipologia={filtroTipologia}
                setFiltroTipologia={setFiltroTipologia}
                filtroBairro={filtroBairro}
                setFiltroBairro={setFiltroBairro}
                verNoMapa={verNoMapa}
                exportarGraficosPNG={() => exportarGraficosPNG({ analytics })}
                temFiltroAtivo={temFiltroAtivo}
              />
            )}

            {activeTab === 'GERAL' && (
              <Laudos
                buscaTexto={buscaTexto}
                setBuscaTexto={setBuscaTexto}
                setorSelecionado={setorSelecionado}
                setSetorSelecionado={setSetorSelecionado}
                setoresFiltrados={setoresFiltrados}
                focarSetorNoMapa={focarSetorNoMapa}
              />
            )}

            {activeTab === 'DATAHUB' && <HubDados resumo={analytics?.resumo} {...hub} />}

            {activeTab === 'CIDADAO' && <Cidadao {...relato} />}

            {activeTab === 'TELEGRAM' && (
              <Telegram telegramInfo={telegramInfo} carregarStatusTelegramPublico={carregarStatusTelegramPublico} />
            )}
          </Painel>
        )}
      </main>

      {showHelpModal && <GuiaRapido aoFechar={() => setShowHelpModal(false)} />}
    </div>
  );
}
