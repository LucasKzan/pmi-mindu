"use client";

import { useCallback, useEffect, useMemo, useState } from 'react';
import BackendStatusBanner from './BackendStatusBanner';
import BarraSuperior from './componentes/BarraSuperior';
import BuscaBairro from './componentes/BuscaBairro';
import FaixaAvisoInmet from './componentes/FaixaAvisoInmet';
import FaixaSimulacao from './componentes/FaixaSimulacao';
import GuiaRapido from './componentes/GuiaRapido';
import Indicadores from './componentes/Indicadores';
import LinhaDoTempo from './componentes/LinhaDoTempo';
import Menu from './componentes/Menu';
import Painel from './componentes/Painel';
import Situacao from './componentes/Situacao';
import Cidadao from './componentes/paineis/Cidadao';
import Fontes from './componentes/paineis/Fontes';
import Graficos from './componentes/paineis/Graficos';
import HubDados from './componentes/paineis/HubDados';
import Laudos from './componentes/paineis/Laudos';
import Deslizamento from './componentes/paineis/Deslizamento';
import Modelos from './componentes/paineis/Modelos';
import Prognostico from './componentes/paineis/Prognostico';
import Propostas from './componentes/paineis/Propostas';
import Relevo3D from './componentes/paineis/Relevo3D';
import Simulador from './componentes/paineis/Simulador';
import Telegram from './componentes/paineis/Telegram';
import Vazoes from './componentes/paineis/Vazoes';
import { getApiUrl } from './config';
import { useFontes } from './hooks/useFontes';
import { useHubDados } from './hooks/useHubDados';
import { useMapa } from './hooks/useMapa';
import { useRelato } from './hooks/useRelato';
import { useTelaNaUrl } from './hooks/useTelaNaUrl';
import { useTelemetria } from './hooks/useTelemetria';
import { coordsPorBairro } from './lib/bairros';
import { emitirBoletimPDF } from './lib/boletim';
import { estacoesNoMapa } from './lib/estacoes';
import { exportarGraficosPNG } from './lib/exportarGraficos';
import { buscarLaudos, filtrarSetores, temFiltro } from './lib/filtros';
import { AO_LADO_DO_MAPA, TITULOS, grupoDaTela } from './lib/telas';

export default function Dashboard() {
  const [analytics, setAnalytics] = useState(null);

  // A tela vem do endereço: 'MAPA' = situação atual, demais = painel aberto (null só antes de hidratar)
  const { tela, irPara } = useTelaNaUrl();
  const activeTab = tela === 'MAPA' ? null : tela;
  const [foco, setFoco] = useState('TODOS');
  const [setorAberto, setSetorAberto] = useState(null);
  const [estacao, setEstacao] = useState(null);
  const [sugestaoIva, setSugestaoIva] = useState(null);
  const [guiaAba, setGuiaAba] = useState(null);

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

  const { iframeRef, enviar: sendToMap, ouvirPonto } = useMapa({ aoEscolherEstacao: setEstacao });
  const { fontes, series, carregando: carregandoFontes, atualizar: atualizarFontes } = useFontes();

  const {
    telemetria,
    ultimaDoRio,
    cotaSimulada,
    chuvaSimulada,
    chuva24Simulada,
    carregando: loadingTelemetria,
    emSimulacao,
    falhou,
    agora,
    rotuloStatus,
    atualizar: atualizarTelemetria,
    simular,
    voltarAoTempoReal,
  } = useTelemetria();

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

  useEffect(() => {
    carregarContagemRelatosPublicos();
    carregarStatusTelegramPublico();
    fetch('/data/dashboard_analytics.json')
      .then((res) => res.json())
      .then((data) => setAnalytics(data))
      .catch((err) => console.warn('Dados analíticos locais não carregados:', err));
  }, []);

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
      if (guiaAba) setGuiaAba(null);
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
  const estacaoDoGrafico = estacao ?? chuvaMedida?.estacoes?.find((e) => e.nome === chuvaMedida.estacao_24h)?.id;
  const nivelMindu = telemetria?.telemetria_tempo_real?.nivel_mindu;
  const arQueimadas = telemetria?.telemetria_tempo_real?.qualidade_ar_queimadas;

  // O servidor decide quais setores estão em atenção e em que ordem
  const setoresEmAtencao = useMemo(() => {
    if (!analytics?.setores_risco || !situacao || situacao.cor_alerta === 'slate') return [];
    const porCodigo = new Map(analytics.setores_risco.map((s) => [s.cod_setor, s]));
    return situacao.codigos_setores_criticos.map((c) => porCodigo.get(c)).filter(Boolean);
  }, [analytics, situacao]);

  useEffect(() => {
    sendToMap({
      type: 'SITUACAO',
      criticos: setoresEmAtencao.map((s) => s.cod_setor),
      // Em simulação, a chuva medida sai do mapa para não se misturar com o cenário
      estacoes: emSimulacao ? [] : estacoesNoMapa(chuvaMedida?.estacoes),
    });
  }, [setoresEmAtencao, chuvaMedida, emSimulacao, sendToMap]);

  const filtros = useMemo(
    () => ({ curso: filtroCurso, grau: filtroGrau, tipologia: filtroTipologia, bairro: filtroBairro }),
    [filtroCurso, filtroGrau, filtroTipologia, filtroBairro]
  );
  const setoresFiltrados = useMemo(() => filtrarSetores(analytics?.setores_risco, filtros), [analytics, filtros]);
  const laudos = useMemo(() => buscarLaudos(setoresFiltrados, buscaTexto), [setoresFiltrados, buscaTexto]);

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

  const filtrando = temFiltro(filtros);

  // Fecha o painel para mostrar no mapa o resultado de uma ação
  const verNoMapa = (acao) => {
    fecharPaineis();
    acao?.();
  };

  const mudarFoco = (modo) => {
    setFoco(modo);
    sendToMap({ type: 'FOCUS_MODE', mode: modo });
  };

  const limparFiltros = () => {
    setFiltroCurso('TODOS');
    setFiltroGrau('TODOS');
    setFiltroTipologia('TODOS');
    setFiltroBairro('TODOS');
  };

  const abrirSetor = (setor) => {
    setSetorAberto(setor?.cod_setor ?? null);
    sendToMap(setor ? { type: 'ZOOM_SECTOR', lat: setor.lat, lng: setor.lng, cod_setor: setor.cod_setor } : { type: 'VER_BACIA' });
  };

  // Ao sair de Setores, por qualquer caminho, o mapa deixa o setor escolhido e volta à bacia
  const [grupoAnterior, setGrupoAnterior] = useState(null);
  const grupo = tela && grupoDaTela(tela);
  if (grupo !== grupoAnterior) {
    setGrupoAnterior(grupo);
    if (grupoAnterior === 'GERAL') {
      setSetorSelecionado(null);
      setSetorAberto(null);
    }
  }
  useEffect(() => {
    if (grupo !== 'GERAL') return undefined;
    return () => sendToMap({ type: 'VER_BACIA' });
  }, [grupo, sendToMap]);

  // Trocar de tela devolve o enquadramento. Relatar fica de fora: a pessoa aproxima o mapa para marcar a rua
  const telaDoMapa = grupo === 'CIDADAO' ? 'MAPA' : grupo;
  useEffect(() => {
    if (telaDoMapa) sendToMap({ type: 'REENQUADRAR' });
  }, [telaDoMapa, sendToMap]);

  // A camada do modelo só existe no mapa enquanto a tela Modelos está aberta
  useEffect(() => {
    const tema = { MODELOS: 'exposicao', DESLIZAMENTO: 'deslizamento', PROPOSTAS: 'iva' }[activeTab];
    if (!tema) return undefined;
    sendToMap({ type: 'MODELO', tema });
    return () => sendToMap({ type: 'MODELO', tema: null });
  }, [activeTab, sendToMap]);

  // Destaque das microbacias por sugestão na aba Propostas
  useEffect(() => {
    if (activeTab !== 'PROPOSTAS') return undefined;
    sendToMap({ type: 'DESTACAR_IVA', sugestao: sugestaoIva });
    return undefined;
  }, [activeTab, sugestaoIva, sendToMap]);

  // Limpa o destaque ao sair da aba Propostas
  const [abaAnterior, setAbaAnterior] = useState(null);
  if (activeTab !== abaAnterior) {
    setAbaAnterior(activeTab);
    if (abaAnterior === 'PROPOSTAS' && sugestaoIva !== null) setSugestaoIva(null);
  }

  // Nome da tela na aba do navegador
  useEffect(() => {
    document.title = activeTab ? `${TITULOS[activeTab]} | SIGWEB Mindu` : 'SIGWEB Mindu: situação da bacia (Manaus/AM)';
  }, [activeTab]);

  const focarSetorNoMapa = (setor) => {
    setSetorSelecionado(setor);
    sendToMap({ type: 'ZOOM_SECTOR', lat: setor.lat, lng: setor.lng, cod_setor: setor.cod_setor });
  };

  const verLaudo = (setor) => {
    setSetorSelecionado(setor);
    irPara('GERAL');
  };

  const navegarParaBairro = (nomeBairro) => {
    const coords = coordsPorBairro[nomeBairro];
    if (!coords) return;
    sendToMap({ type: 'ZOOM_BAIRRO', nome: nomeBairro, lat: coords[0], lng: coords[1] });
  };

  const emitirBoletim = () =>
    emitirBoletimPDF({ resumo: analytics?.resumo, situacao, setoresFiltrados, totaisFiltrados, emSimulacao, descricaoCenario });

  return (
    <div className="flex flex-col h-dvh w-full bg-painel text-texto font-medium tabular-nums overflow-hidden">
      <BackendStatusBanner esperando={!telemetria && !falhou} />

      <BarraSuperior
        meteo={meteo}
        ar={arQueimadas}
        fontes={fontes}
        relatosCount={relatosCount}
        temFiltroAtivo={filtrando}
        limparFiltros={limparFiltros}
        abrir={irPara}
        emitirBoletim={emitirBoletim}
      />
      <FaixaAvisoInmet avisos={telemetria?.telemetria_tempo_real?.avisos_inmet?.avisos} />
      {emSimulacao && <FaixaSimulacao voltarAoTempoReal={voltarAoTempoReal} descricaoCenario={descricaoCenario} />}

      <div className="flex-1 min-h-0 flex max-md:flex-col">
        <Menu tela={tela} irPara={irPara} guiaAberto={Boolean(guiaAba)} abrirGuia={() => setGuiaAba('referencias')} />

        <main className="relative flex-1 min-w-0 min-h-0 flex">
          <div className="flex-1 min-w-0 flex max-md:block max-md:overflow-y-auto">
            <div className="flex-1 min-w-0 flex flex-col">
              <Indicadores totais={totaisFiltrados} filtrando={filtrando} situacao={situacao} falhou={falhou} foco={foco} aoFocar={(modo) => mudarFoco(foco === modo ? 'TODOS' : modo)} />
              <div className="relative flex-1 min-h-0 max-md:flex-none max-md:h-[52dvh]">
                {tela !== null && (
                  <iframe
                    ref={iframeRef}
                    src={`/mapa_oficial.html?apiUrl=${encodeURIComponent(getApiUrl())}`}
                    className="absolute inset-0 w-full h-full border-0"
                    title="Mapa da sub-bacia do Mindu"
                  />
                )}
                <BuscaBairro setores={analytics?.setores_risco} aoEscolher={navegarParaBairro} aoLimpar={() => sendToMap({ type: 'LIMPAR_BAIRRO' })} />
                {pickingPointOnMap && (
                  <div role="status" className="absolute top-3 left-1/2 -translate-x-1/2 z-20 bg-campo text-texto px-4 py-2 rounded border-2 border-acao flex items-center gap-3">
                    Selecione no mapa o ponto exato da ocorrência.
                    <button onClick={relato.cancelarMarcacao} className="border border-acao rounded px-3 cursor-pointer hover:bg-realce">
                      Cancelar
                    </button>
                  </div>
                )}
              </div>
              <LinhaDoTempo series={series} previsao={meteo?.previsao_horaria} carregandoPrevisao={!telemetria && !falhou} estacao={estacaoDoGrafico} escolherEstacao={setEstacao} agora={agora} carregando={carregandoFontes} />
            </div>

            {!AO_LADO_DO_MAPA.has(tela) && (
              <Situacao
                situacao={situacao}
                chuva={chuvaMedida}
                ana={ana}
                ultimaDoRio={ultimaDoRio}
                meteo={meteo}
                ar={arQueimadas}
                relatosCount={relatosCount}
                resumo={analytics?.resumo}
                setores={setoresEmAtencao}
                setorAberto={setorAberto}
                abrirSetor={abrirSetor}
                verLaudo={verLaudo}
                emSimulacao={emSimulacao}
                falhou={falhou}
                rotuloStatus={rotuloStatus}
                abrir={irPara}
                abrirReferencias={() => setGuiaAba('referencias')}
                emitirBoletim={emitirBoletim}
              />
            )}
          </div>

        {activeTab && (
          <Painel tela={activeTab} irPara={irPara} aoFechar={fecharPaineis}>
            {activeTab === 'FONTES' && (
              <Fontes
                fontes={fontes}
                nivelMindu={nivelMindu}
                ana={ana}
                rotuloStatus={rotuloStatus}
                carregando={loadingTelemetria}
                atualizar={() => {
                  atualizarTelemetria();
                  atualizarFontes();
                }}
              />
            )}

            {activeTab === 'SIMULADOR' && (
              <Simulador
                setores={analytics?.setores_risco}
                filtros={filtros}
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
                cotaMedida={ana?.cota_rio_negro_m}
                chuvaMedida={chuvaMedida}
                temFiltroAtivo={filtrando}
              />
            )}

            {activeTab === 'PROGNOSIS' && (
              <Prognostico verNoMapa={verNoMapa} focarAlertas={() => mudarFoco('ATENCAO')} situacao={situacao} meteo={meteo} ana={ana} nivelMindu={nivelMindu} falhou={falhou} />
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
                temFiltroAtivo={filtrando}
              />
            )}

            {activeTab === 'GERAL' && (
              <Laudos
                buscaTexto={buscaTexto}
                setBuscaTexto={setBuscaTexto}
                setorSelecionado={setorSelecionado}
                setSetorSelecionado={setSetorSelecionado}
                laudos={laudos}
                filtrando={filtrando}
                focarSetorNoMapa={focarSetorNoMapa}
              />
            )}

            {activeTab === 'MODELOS' && <Modelos />}

            {activeTab === 'DESLIZAMENTO' && <Deslizamento />}

            {activeTab === 'PROPOSTAS' && <Propostas sugestaoAtiva={sugestaoIva} aoEscolherSugestao={setSugestaoIva} />}

            {activeTab === 'RELEVO3D' && <Relevo3D aoFechar={fecharPaineis} />}

            {activeTab === 'VAZOES' && <Vazoes />}

            {activeTab === 'DATAHUB' && <HubDados resumo={analytics?.resumo} {...hub} />}

            {activeTab === 'CIDADAO' && <Cidadao {...relato} />}

            {activeTab === 'TELEGRAM' && (
              <Telegram telegramInfo={telegramInfo} carregarStatusTelegramPublico={carregarStatusTelegramPublico} />
            )}
          </Painel>
        )}
        </main>
      </div>

      {guiaAba && <GuiaRapido key={guiaAba} abaInicial={guiaAba} aoFechar={() => setGuiaAba(null)} />}
    </div>
  );
}
