"use client";

/** Menu lateral, créditos e botão de ajuda */
export default function DockNavegacao({
  activeTab,
  abrirGuia,
  relatosCount,
  telegramInfo,
  toggleDrawer,
  totaisFiltrados,
  temFiltroAtivo,
}) {
  return (
    <>
      <div className="absolute left-3 top-1/2 -translate-y-1/2 z-20 bg-[#081c15]/92 backdrop-blur-md p-1.5 rounded-2xl border border-[#1b4332] shadow-2xl flex flex-col items-center gap-2 [@media(max-height:700px)]:gap-1">
        {[
          {
            id: 'SIMULADOR',
            label: 'Simulador & Filtros',
            badge: temFiltroAtivo ? '!' : null,
            badgeColor: 'bg-[#f39c12] text-slate-950',
            activeClass: 'bg-[#589632] text-white border-[#93c02b]',
            svg: (
              <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" d="M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4m6 6v10m6-2a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4" />
              </svg>
            ),
          },
          {
            id: 'PROGNOSIS',
            label: 'Diagnóstico & Previsão 72h',
            badge: null,
            badgeColor: '',
            activeClass: 'bg-[#f39c12] text-slate-950 border-amber-300',
            svg: (
              <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
            ),
          },
          {
            id: 'GRAFICOS',
            label: 'Gráficos, Desmatamento & Esgoto',
            badge: null,
            badgeColor: '',
            activeClass: 'bg-[#00a88f] text-white border-teal-300',
            svg: (
              <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
              </svg>
            ),
          },
          {
            id: 'GERAL',
            label: 'Laudos de Risco SGB/CPRM',
            badge: totaisFiltrados.setores,
            badgeColor: 'bg-[#2f6b1f] text-white',
            activeClass: 'bg-[#589632] text-white border-[#93c02b]',
            svg: (
              <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
            ),
          },
          {
            id: 'DATAHUB',
            label: 'Baixar Dados (.SHP / .CSV / .KML)',
            badge: null,
            badgeColor: '',
            activeClass: 'bg-[#1b4332] text-[#93c02b] border-[#589632]',
            svg: (
              <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
              </svg>
            ),
          },
          {
            id: 'CIDADAO',
            label: 'Reportar Alagamento no Mapa',
            badge: relatosCount > 0 ? relatosCount : null,
            badgeColor: 'bg-[#d9381e] text-white',
            activeClass: 'bg-[#d9381e] text-white border-rose-300',
            svg: (
              <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                <path strokeLinecap="round" strokeLinejoin="round" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
              </svg>
            ),
          },
          {
            id: 'TELEGRAM',
            label: 'Canal de Alertas no Telegram (QR Code)',
            badge: telegramInfo.historico.length > 0 ? telegramInfo.historico.length : null,
            badgeColor: 'bg-[#00a88f] text-slate-950',
            activeClass: 'bg-[#00a88f] text-white border-teal-300',
            svg: (
              <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
              </svg>
            ),
          },
        ].map((btn) => {
          const isOpen = activeTab === btn.id;
          return (
            <button
              key={btn.id}
              onClick={() => toggleDrawer(btn.id)}
              aria-label={btn.label}
              aria-pressed={isOpen}
              className={`group relative w-11 h-11 [@media(max-height:700px)]:w-9 [@media(max-height:700px)]:h-9 max-sm:w-9 max-sm:h-9 flex items-center justify-center rounded-xl border transition-all cursor-pointer ${
                isOpen
                  ? `${btn.activeClass} shadow-lg scale-105`
                  : 'bg-[#0b241c]/90 text-emerald-200/80 border-[#1b4332] hover:bg-[#133527] hover:text-[#93c02b] hover:border-[#589632]'
              }`}
            >
              {btn.svg}

              {/* Badge compacto no canto superior direito do botão */}
              {btn.badge !== null && (
                <span
                  className={`absolute -top-1.5 -right-1.5 min-w-[18px] h-[18px] px-1 flex items-center justify-center text-xs font-extrabold rounded-full shadow border border-slate-950 ${btn.badgeColor}`}
                >
                  {btn.badge}
                </span>
              )}

              {/* Tooltip flutuante externo (não deforma a largura dos botões!) */}
              <span aria-hidden="true" className={`pointer-events-none absolute left-14 px-2.5 py-1.5 rounded-lg bg-slate-950 text-white text-xs font-semibold whitespace-nowrap transition-opacity shadow-xl border border-slate-700 z-50 group-hover:opacity-100 group-focus-visible:opacity-100 ${isOpen ? 'opacity-100' : 'opacity-0'}`}>
                {btn.label}
              </span>
            </button>
          );
        })}
      </div>

      {/* CONJUNTO INFERIOR ESQUERDO: PÍLULA DE DIREITOS AUTORAIS + BOTÃO DE AJUDA (?) SEPARADO AO LADO */}
      <div className="absolute bottom-2.5 left-3 z-20 flex items-center gap-2">
        {/* 1. Pílula dos Direitos Autorais + Versão + Cadeado ADM (🔒) */}
        <div className="bg-[#081c15]/90 backdrop-blur-md text-emerald-100 px-3.5 py-1.5 rounded-full border border-[#1b4332] shadow-xl flex items-center space-x-2.5 text-xs">
          <span className="font-semibold text-emerald-100 max-sm:hidden">
            © Adrielly Amaral &amp; Lucas Kzan
          </span>
          <span className="text-[#1b4332] max-sm:hidden">|</span>
          <span className="text-emerald-400 font-bold">
            v2.0
          </span>
          <a
            href="/adm"
            title="Acesso Restrito: Sala de Curadoria ADM"
            aria-label="Acesso restrito: painel ADM"
            className="text-emerald-400/80 hover:text-amber-300 transition-colors"
          >
            🔒
          </a>
        </div>

        {/* 2. Botão Independente de Ajuda (?) Destacado Logo Depois */}
        <button
          onClick={abrirGuia}
          title="Dúvidas de navegação? Clique para abrir o Guia Rápido de Ajuda."
          aria-label="Abrir o guia rápido de ajuda"
          className="w-8 h-8 rounded-full bg-[#589632] hover:bg-[#93c02b] text-white hover:text-slate-950 font-black text-sm flex items-center justify-center shadow-lg border border-[#93c02b]/60 transition-all hover:scale-110 active:scale-95 cursor-pointer"
        >
          ?
        </button>
      </div>
    </>
  );
}
