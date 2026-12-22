"use client";

import { comUnidade, horaDaLeitura } from '../lib/formatar';

/** Barra superior: identidade, telemetria e ações principais */
export default function Cabecalho({
  activeTab,
  abrirPainel,
  showIntroPortal,
  irParaInicio,
  relatosCount,
  loadingTelemetria,
  emSimulacao,
  aoVivo,
  rotuloStatus,
  atualizarTelemetria,
  toggleDrawer,
  focarAlertas,
  emitirBoletimPDF,
  limparFiltros,
  situacao,
  meteo,
  chuvaMedida,
  arQueimadas,
  temFiltroAtivo,
}) {
  return (
    <header className="min-h-14 py-2 flex-wrap gap-x-3 gap-y-1.5 bg-[#081c15] text-white border-b border-[#1b4332] flex items-center justify-between px-4 shrink-0 z-30 shadow-lg relative">
      {/* Linha superior de destaque em Verde QGIS */}
      <div className="absolute top-0 left-0 right-0 h-[2px] bg-gradient-to-r from-[#589632] via-[#93c02b] to-[#00a88f]" />

      {/* Identidade Institucional à Esquerda */}
      <div className="flex items-center gap-3 shrink-0">
        <div
          className="flex items-center cursor-help"
          title="PMI - MINDU"
        >
          <div className="leading-none whitespace-nowrap">
            <span className="text-base font-extrabold tracking-tight text-white">
              PMI <span className="text-[#93c02b]">- MINDU</span>
            </span>
          </div>
        </div>
        <button
          onClick={irParaInicio}
          title="Voltar para a tela inicial de introdução do SIGWEB"
          className="ml-2 px-2.5 py-1 rounded-md bg-[#0e2c22] hover:bg-[#163f31] text-emerald-200 hover:text-[#93c02b] border border-[#1b4332] text-xs font-bold transition-colors cursor-pointer whitespace-nowrap"
        >
          Início
        </button>
      </div>

      {/* Painel Central Unificado de Telemetria (Estilo Painel QGIS Hidrológico) */}
      <div className="hidden md:flex order-last w-full justify-start lg:justify-center overflow-x-auto 2xl:order-none 2xl:w-auto items-center h-9 shrink-0 bg-[#0b241c] border border-[#1b4332] rounded-lg divide-x divide-[#1b4332] text-xs shadow-inner whitespace-nowrap">
        {/* Estágio Operacional (Clicável para Diagnóstico + Destaque no Mapa) */}
        {situacao && (
          <button
            onClick={() => {
              abrirPainel('PROGNOSIS');
              focarAlertas();
            }}
            className="flex items-center gap-2 px-3.5 h-full cursor-pointer hover:bg-[#133527] transition-colors group text-left"
            title={`Clique para ver o laudo detalhado e destacar no mapa os ${situacao.setores_sgb_criticos_count ?? '—'} setores sob ${situacao.nivel_alerta}.`}
          >
            <span
              className={`w-2.5 h-2.5 rounded-full ${
                situacao.cor_alerta === 'red'
                  ? 'bg-red-500 animate-ping'
                  : situacao.cor_alerta === 'amber'
                  ? 'bg-amber-400'
                  : situacao.cor_alerta === 'slate'
                  ? 'bg-slate-400'
                  : 'bg-[#93c02b]'
              }`}
            />
            <span
              className={`font-extrabold tracking-wide uppercase text-xs group-hover:underline ${
                situacao.cor_alerta === 'red'
                  ? 'text-red-400'
                  : situacao.cor_alerta === 'amber'
                  ? 'text-amber-300'
                  : situacao.cor_alerta === 'slate'
                  ? 'text-slate-300'
                  : 'text-[#93c02b]'
              }`}
            >
              {situacao.nivel_alerta === 'ATENÇÃO / MONITORAMENTO (VERDE)'
                ? 'MONITORAMENTO (VERDE)'
                : situacao.nivel_alerta}
            </span>
          </button>
        )}

        {/* Meteorologia Manaus */}
        <div
          className="flex items-center gap-2 px-3.5 h-full text-emerald-100 font-semibold cursor-help hover:bg-[#133527] transition-colors text-xs"
          title="Condições do tempo em Manaus (Open-Meteo, modelo de previsão): temperatura do ar (°C) e umidade relativa (%)."
        >
          <svg className="w-4 h-4 text-cyan-400 shrink-0" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" d="M3 15a4 4 0 004 4h9a5 5 0 10-.1-9.999 5.002 5.002 0 10-9.78 2.096A4.001 4.001 0 003 15z" />
          </svg>
          <span>
            {meteo?.online
              ? `${comUnidade(meteo.temperatura_c, '°C')} • ${comUnidade(meteo.umidade_pct, '%')}`
              : 'Meteorologia indisponível'}
          </span>
        </div>

        {/* Chuva medida nos pluviômetros da bacia */}
        <div
          className="flex items-center gap-1.5 px-3 h-full text-cyan-100 font-semibold cursor-help hover:bg-[#133527] transition-colors text-xs whitespace-nowrap"
          title={
            chuvaMedida?.online
              ? `Maior chuva medida em 1 hora nos pluviômetros do CEMADEN na bacia (${chuvaMedida.estacao_1h}). Última leitura: ${horaDaLeitura(chuvaMedida.ultima_leitura)}.`
              : 'Nenhum pluviômetro do CEMADEN na bacia com leitura nas últimas 2 horas.'
          }
        >
          <span>Chuva 1 h: {comUnidade(chuvaMedida?.max_1h_mm, ' mm')}</span>
        </div>

        {/* Cota Rio Negro (Estação 14990000) */}
        <div
          className="flex items-center gap-1.5 px-3 h-full text-cyan-300 font-bold cursor-help hover:bg-[#133527] transition-colors text-xs whitespace-nowrap"
          title="Nível medido no Rio Negro — Estação ANA 14990000 (Porto de Manaus). Não representa régua instalada dentro do Igarapé do Mindu; atua como condicionante de jusante (remanso no Baixo Curso). Alerta a partir de 27,50m."
        >
          <svg className="w-4 h-4 text-cyan-400 shrink-0" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
          </svg>
          <span>Rio Negro: {comUnidade(situacao?.cota_rio_negro_m, 'm')}</span>
        </div>

        {/* Qualidade do Ar / Monitoramento de Queimadas e Fumaça */}
        <div
          className="flex items-center gap-1.5 px-3.5 h-full cursor-help hover:bg-[#133527] transition-colors text-xs font-semibold"
          title={`Qualidade do Ar e Fumaça (Copernicus / Open-Meteo & NASA FIRMS): PM2.5: ${arQueimadas?.pm2_5 ?? '—'} µg/m³ | PM10: ${arQueimadas?.pm10 ?? '—'} µg/m³ | CO: ${arQueimadas?.monoxido_carbono_co ?? '—'} µg/m³. Indicador de qualidade do ar (material particulado PM2.5/PM10 e monóxido de carbono).`}
        >
          <span
            className={`w-2 h-2 rounded-full ${
              arQueimadas?.cor === 'red'
                ? 'bg-red-500 animate-ping'
                : arQueimadas?.cor === 'amber'
                ? 'bg-amber-400'
                : arQueimadas?.cor === 'green'
                ? 'bg-[#93c02b]'
                : 'bg-slate-400'
            }`}
          />
          <span
            className={
              arQueimadas?.cor === 'red'
                ? 'text-red-400 font-bold'
                : arQueimadas?.cor === 'amber'
                ? 'text-amber-300 font-bold'
                : 'text-emerald-100'
            }
          >
            💨 Ar: {arQueimadas?.online ? `${arQueimadas.cor === 'red' ? 'Crítico (Fumaça)' : arQueimadas.cor === 'amber' ? 'Moderado' : 'Bom'} (${arQueimadas.pm2_5} µg)` : 'indisponível'}
          </span>
        </div>

        {/* Feedback Ao Vivo (Live Status Indicator + Botão de Recarregar Manual) */}
        <button
          onClick={() => atualizarTelemetria()}
          disabled={loadingTelemetria}
          className="flex items-center gap-1.5 px-3 h-full text-emerald-200 hover:text-[#93c02b] hover:bg-[#133527] transition-all cursor-pointer group text-xs"
          title="Clique para forçar uma nova sincronização com a ANA e Open-Meteo agora."
        >
          <span className="relative flex h-2.5 w-2.5">
            {aoVivo && <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-[#93c02b] opacity-75"></span>}
            <span className={`relative inline-flex rounded-full h-2.5 w-2.5 ${aoVivo ? 'bg-[#589632]' : emSimulacao ? 'bg-amber-400' : 'bg-slate-400'}`}></span>
          </span>
          <span className="font-semibold tracking-tight group-hover:text-[#93c02b] text-emerald-100">
            {rotuloStatus}
          </span>
          <svg
            className={`w-3.5 h-3.5 text-emerald-300 group-hover:text-[#93c02b] transition-transform ${
              loadingTelemetria ? 'animate-spin text-[#93c02b]' : 'group-hover:rotate-180 duration-500'
            }`}
            fill="none"
            stroke="currentColor"
            strokeWidth="2.2"
            viewBox="0 0 24 24"
          >
            <path strokeLinecap="round" strokeLinejoin="round" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
          </svg>
        </button>
      </div>

      {/* Grupo de Ações Padronizadas à Direita */}
      <div className="flex items-center gap-2">
        {temFiltroAtivo && (
          <button
            onClick={limparFiltros}
            className="h-8 px-3 rounded-lg bg-[#0e2c22] hover:bg-[#163f31] text-[#93c02b] border border-[#589632]/50 text-xs font-bold flex items-center gap-1.5 transition-colors cursor-pointer"
            title="Restaurar visualização padrão do mapa e desmarcar filtros ativos"
          >
            <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
            </svg>
            <span className="hidden md:inline">Limpar</span>
          </button>
        )}

        {/* Botão 1: Canal de Alertas no Telegram */}
        <button
          onClick={() => toggleDrawer('TELEGRAM')}
          className={`h-8 px-2.5 sm:px-3 rounded-lg font-bold text-xs flex items-center gap-1.5 border transition-all cursor-pointer whitespace-nowrap ${
            activeTab === 'TELEGRAM'
              ? 'bg-[#00a88f] text-slate-950 border-white shadow-md'
              : 'bg-[#00a88f]/20 hover:bg-[#00a88f]/30 text-teal-200 border-[#00a88f]/40'
          }`}
          title="Canal Público do Telegram (@alertasigweb): clique para abrir o QR Code e link direto para receber alertas sonoros imediatos de alagamento no celular sem precisar de cadastro."
        >
          <svg className="w-3.5 h-3.5 shrink-0" fill="currentColor" viewBox="0 0 24 24">
            <path d="M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z" />
          </svg>
          <span className="hidden sm:inline">Canal Telegram</span>
          <span className="sm:hidden">Telegram</span>
        </button>

        {/* Botão 2: Reportar Alagamento (Destaque Principal) */}
        <button
          onClick={() => toggleDrawer('CIDADAO')}
          className={`h-8 px-2.5 sm:px-3.5 rounded-lg font-bold text-xs flex items-center gap-1.5 border transition-all cursor-pointer shadow-sm ${
            activeTab === 'CIDADAO'
              ? 'bg-rose-500 text-white border-rose-300 ring-2 ring-rose-400/50'
              : 'bg-[#d9381e] hover:bg-rose-600 text-white border-[#d9381e]'
          }`}
          title="Ciência Cidadã (Reportar Alagamento): clique para abrir o formulário e informar o ponto de inundação na sua rua, marcado no mapa. Os relatos passam por triagem geoespacial e curadoria antes de ir ao mapa."
        >
          <svg className="w-4 h-4 shrink-0" fill="none" stroke="currentColor" strokeWidth="2.2" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
          </svg>
          <span className="hidden sm:inline">Reportar Alagamento</span>
          <span className="sm:hidden">Reportar</span>
          <span className="ml-0.5 px-1.5 py-0.5 bg-black/30 rounded text-xs font-black">
            {relatosCount}
          </span>
        </button>

        {/* Botão 3: Emitir Boletim PDF (apenas quando o mapa estiver aberto) */}
        {!showIntroPortal && (
          <button
            onClick={emitirBoletimPDF}
            title="Emitir Boletim Situacional Oficial em PDF: compila laudo técnico instantâneo com telemetria, cotas, previsão hidrometeorológica e histórico para Defesa Civil e imprensa."
            className="h-8 px-2.5 sm:px-3 rounded-lg bg-[#0e2c22] hover:bg-[#163f31] text-emerald-100 border border-[#1b4332] font-bold text-xs flex items-center gap-1.5 transition-colors cursor-pointer whitespace-nowrap"
          >
            <svg className="w-3.5 h-3.5 text-[#93c02b] shrink-0" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
            </svg>
            <span>PDF</span>
          </button>
        )}
      </div>
    </header>
  );
}
