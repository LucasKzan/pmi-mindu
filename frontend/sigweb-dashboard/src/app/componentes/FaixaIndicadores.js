"use client";

import { comUnidade, handSimulado, numeroBR } from '../lib/formatar';

/** Indicadores do mapa e gaveta dos setores ativados */
export default function FaixaIndicadores({
  focusCard,
  setFocusCard,
  showSetoresAtivados,
  setShowSetoresAtivados,
  sendToMap,
  focarAlertas,
  handleCardClick,
  totaisFiltrados,
  situacao,
}) {
  return (
    <div className="bg-[#061812] border-b border-[#1b4332] px-2 md:px-3.5 py-2 [@media(max-height:800px)]:py-1 shrink-0 z-20 shadow-md">
      <div className="grid grid-cols-3 gap-1.5 md:gap-2.5">
        {/* CARD 1: PESSOAS EM RISCO (SGB/CPRM) */}
        <button
          onClick={() => handleCardClick('RISCO_CPRM')}
          title="Pessoas em Risco Alto/Muito Alto (CPRM/SGB): total de moradores sobre as poligonais de risco mapeadas pelo Serviço Geológico do Brasil na bacia. Clique para filtrar no mapa."
          className={`text-left px-2 md:px-3.5 py-2 [@media(max-height:800px)]:py-1 rounded-xl border transition-all flex items-center justify-between cursor-pointer ${
            focusCard === 'RISCO_CPRM'
              ? 'bg-rose-950/70 border-rose-500 ring-1 ring-rose-400/50 shadow-sm'
              : 'bg-[#0b241c] border-[#1b4332] hover:bg-[#113127] hover:border-rose-500/50'
          } border-l-4 border-l-[#d9381e]`}
        >
          <div>
            <span className="text-emerald-200/90 text-xs font-bold uppercase tracking-wider block">
              1. Pessoas em Risco (SGB)
            </span>
            <div className="text-lg font-extrabold text-rose-400 leading-tight mt-0.5">
              {totaisFiltrados.pessoas.toLocaleString('pt-BR')}{' '}
              <span className="text-xs font-semibold text-emerald-200/90">
                ({totaisFiltrados.setores} áreas)
              </span>
            </div>
          </div>
          <div className="max-md:hidden [@media(max-height:800px)]:hidden w-9 h-9 rounded-lg bg-rose-950/80 border border-rose-800/50 text-rose-400 flex items-center justify-center shrink-0">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" strokeWidth="2.2" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
          </div>
        </button>

        {/* CARD 2: SUSCETIBILIDADE HAND & CONTEXTO HIPSOMÉTRICO REAL */}
        <button
          onClick={() => handleCardClick('INUNDACAO')}
          title="Estimativa baseada no Modelo HAND (Height Above Nearest Drainage — corte relativo à drenagem) e no contexto hipsométrico real da bacia (5m a 115m; média 48,4m). Não representa superfície horizontal uniforme do Rio Negro."
          className={`text-left px-2 md:px-3.5 py-2 [@media(max-height:800px)]:py-1 rounded-xl border transition-all flex items-center justify-between cursor-pointer ${
            focusCard === 'INUNDACAO'
              ? 'bg-amber-950/70 border-amber-500 ring-1 ring-amber-400/50 shadow-sm'
              : 'bg-[#0b241c] border-[#1b4332] hover:bg-[#113127] hover:border-amber-500/50'
          } border-l-4 border-l-[#f39c12]`}
        >
          <div>
            <span className="text-emerald-200/90 text-xs font-bold uppercase tracking-wider block">
              2. Modelo HAND ({situacao?.modelo_hand?.corte_hand_ativo_m ? `≤ ${situacao.modelo_hand.corte_hand_ativo_m}m` : '—'})
            </span>
            <div className="text-lg font-extrabold text-amber-400 leading-tight mt-0.5">
              {numeroBR(situacao?.domicilios_afetados_cota)}{' '}
              <span className="text-xs font-semibold text-emerald-200/90 block sm:inline">
                {handSimulado(situacao) ? 'dom. • dado simulado para teste' : 'dom. estimados'}
              </span>
            </div>
          </div>
          <div className="max-md:hidden [@media(max-height:800px)]:hidden w-9 h-9 rounded-lg bg-amber-950/80 border border-amber-800/50 text-amber-400 flex items-center justify-center shrink-0">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" strokeWidth="2.2" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
            </svg>
          </div>
        </button>

        {/* CARD 3: SETORES SGB ATIVADOS COM GAVETA RETRÁTIL */}
        <button
          onClick={() => {
            const novoEstado = !showSetoresAtivados;
            setShowSetoresAtivados(novoEstado);
            if (novoEstado) {
              setFocusCard('CURSOS');
              focarAlertas();
            } else {
              setFocusCard('TODOS');
              sendToMap({ type: 'FOCUS_MODE', mode: 'TODOS' });
            }
          }}
          title="Clique para abrir a lista detalhada dos pontos afetados e navegar pelo mapa."
          className={`text-left px-2 md:px-3.5 py-2 [@media(max-height:800px)]:py-1 rounded-xl border transition-all flex items-center justify-between cursor-pointer ${
            showSetoresAtivados || focusCard === 'CURSOS'
              ? 'bg-emerald-950/80 border-[#93c02b] ring-1 ring-[#93c02b]/50 shadow-sm'
              : 'bg-[#0b241c] border-[#1b4332] hover:bg-[#113127] hover:border-[#93c02b]/50'
          } border-l-4 border-l-[#589632] relative`}
        >
          <div>
            <div className="flex items-center gap-1.5">
              <span className="text-emerald-200/90 text-xs font-bold uppercase tracking-wider block">
                3. <span className="max-md:hidden">Setores SGB </span>Ativados Agora
              </span>
              <span className={`text-xs px-1.5 py-0.5 font-black rounded-full transition-transform ${
                showSetoresAtivados ? 'bg-[#93c02b] text-slate-950 rotate-180' : 'bg-[#1b4332] text-[#93c02b]'
              }`}>
                ▼
              </span>
            </div>
            <div className="text-lg font-extrabold text-[#93c02b] leading-tight mt-0.5">
              {situacao?.setores_sgb_criticos_count ?? '—'}{' '}
              <span className="text-xs font-semibold text-emerald-200/90">
                ({numeroBR(situacao?.pessoas_expostas_momento)} hab.)
              </span>
            </div>
          </div>
          <div className={`max-md:hidden w-9 h-9 rounded-lg flex items-center justify-center shrink-0 transition-colors border ${
            showSetoresAtivados ? 'bg-[#589632] text-white border-[#93c02b]' : 'bg-[#081c15] text-[#93c02b] border-[#1b4332]'
          }`}>
            <svg className="w-4 h-4" fill="none" stroke="currentColor" strokeWidth="2.2" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
            </svg>
          </div>
        </button>
      </div>

      {/* ========================================================================= */}
      {/* ABA / GAVETA RETRÁTIL EXPANSÍVEL: PONTOS AFETADOS AGORA NA COTA VIGENTE   */}
      {/* ========================================================================= */}
      {showSetoresAtivados && (
        <div className="mt-2 pt-2 border-t border-[#1b4332] animate-in fade-in slide-in-from-top-2 duration-200">
          <div className="bg-[#081c15] text-white rounded-xl p-3.5 border border-[#1b4332] shadow-2xl">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2.5 pb-2.5 mb-2.5 border-b border-[#1b4332]">
              <div className="flex items-center gap-2.5">
                <span className="w-3 h-3 rounded-full bg-[#93c02b] animate-pulse shrink-0" />
                <div>
                  <h4 className="text-sm font-black text-white uppercase tracking-wider flex items-center gap-2 flex-wrap">
                    📍 Setores Ativados no Momento — Rio Negro: {comUnidade(situacao?.cota_rio_negro_m, 'm')}
                    <span className="bg-[#589632]/30 text-[#93c02b] border border-[#589632]/60 text-xs px-2.5 py-0.5 rounded-full font-bold">
                      {situacao?.todos_setores_criticos?.length || situacao?.top_setores_criticos?.length || 0} Setores Identificados
                    </span>
                  </h4>
                  <p className="text-xs text-emerald-200/90 font-medium mt-0.5">
                    Setores de risco do SGB/CPRM ativados pelos limiares de chuva e de nível do rio. Não é medição de alagamento. Clique em qualquer local para focar no mapa.
                  </p>
                </div>
              </div>
              <div className="flex items-center gap-2 shrink-0">
                <button
                  onClick={() => {
                    focarAlertas();
                  }}
                  className="px-3.5 py-1.5 bg-[#589632] hover:bg-[#93c02b] text-white hover:text-slate-950 rounded-lg font-black text-xs transition-colors flex items-center gap-1.5 cursor-pointer shadow-md border border-[#93c02b]/60"
                  title="Enquadrar todas as áreas críticas no mapa simultaneamente"
                >
                  <span>🎯</span> Enquadrar Todos
                </button>
                <button aria-label="Fechar lista de pontos afetados"
                  onClick={() => setShowSetoresAtivados(false)}
                  className="w-7 h-7 rounded-lg bg-[#1b4332] hover:bg-[#d9381e] text-emerald-200 hover:text-white flex items-center justify-center text-sm font-bold transition-colors cursor-pointer border border-[#589632]/50 shadow-sm"
                  title="Fechar painel de pontos afetados"
                >
                  ✕
                </button>
              </div>
            </div>

            {/* Lista dos Setores em Grid responsivo com cartões preenchendo proporcionalmente */}
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3 max-h-64 overflow-y-auto pr-1">
              {(situacao?.todos_setores_criticos || situacao?.top_setores_criticos || []).map((s, idx) => {
                const grauRisco = (s.grau_risco || '').toUpperCase();
                const isMuitoAlto = grauRisco.includes('MUITO ALTO');
                return (
                  <div
                    key={s.cod_setor || idx}
                    onClick={() => {
                      if (s.lat && s.lng) {
                        sendToMap({
                          type: 'ZOOM_SECTOR',
                          lat: s.lat,
                          lng: s.lng,
                          cod_setor: s.cod_setor,
                        });
                      }
                    }}
                    className="group bg-[#0b241c] hover:bg-[#133527] p-3 rounded-xl border border-[#1b4332] hover:border-[#93c02b] transition-all cursor-pointer flex flex-col justify-between shadow-md hover:shadow-lg"
                  >
                    <div className="flex items-start justify-between gap-2 mb-2">
                      <div className="min-w-0">
                        <span className="font-black text-white text-sm group-hover:text-[#93c02b] transition-colors block truncate" title={s.local}>
                          {s.local || 'Local não informado'}
                        </span>
                        <span className="text-xs text-emerald-200/80 font-medium">
                          {s.bairro || 'Manaus'} • <span className="text-white font-bold">{s.curso || 'Mindu'}</span>
                        </span>
                      </div>
                      <span
                        className={`text-xs px-2 py-0.5 rounded font-black uppercase shrink-0 ${
                          isMuitoAlto
                            ? 'bg-rose-500/25 text-rose-300 border border-rose-500/40'
                            : 'bg-amber-500/25 text-amber-300 border border-amber-500/40'
                        }`}
                      >
                        {s.grau_risco || 'Risco'}
                      </span>
                    </div>

                    <div className="grid grid-cols-3 gap-1.5 bg-[#081c15] p-2 rounded-lg border border-[#1b4332] my-1.5 text-center">
                      <div>
                        <span className="text-emerald-200/90 block text-xs font-semibold uppercase tracking-wider">Pessoas</span>
                        <strong className="text-cyan-300 font-black text-base">{Number(s.pessoas || 0).toLocaleString('pt-BR')}</strong>
                      </div>
                      <div>
                        <span className="text-emerald-200/90 block text-xs font-semibold uppercase tracking-wider">Edificações</span>
                        <strong className="text-white font-black text-base">{s.edificacoes || '-'}</strong>
                      </div>
                      <div>
                        <span className="text-emerald-200/90 block text-xs font-semibold uppercase tracking-wider">Cota Terreno</span>
                        <strong className="text-amber-400 font-black text-base">~{s.cota_m || 27}m</strong>
                      </div>
                    </div>

                    <div className="flex items-center justify-between text-xs pt-1.5 text-emerald-200/80 border-t border-[#1b4332]/60 mt-1">
                      <span className="truncate max-w-[65%] text-amber-300/90 font-medium" title={s.motivo_ativacao || s.tipologia_principal}>
                        ⚠️ {s.motivo_ativacao || s.tipologia_principal}
                      </span>
                      <span className="text-[#93c02b] group-hover:translate-x-0.5 font-bold transition-transform flex items-center gap-0.5 shrink-0 text-xs">
                        Ver no Mapa →
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
