"use client";

const TITULOS = {
  SIMULADOR: ['🌊', 'Simulador Exploratório & Filtros Espaciais'],
  PROGNOSIS: ['⚡', 'Condicionantes Hidrometeorológicos & Prognóstico'],
  GRAFICOS: ['📊', 'Gráficos: Risco SGB, Uso do Solo & Saneamento'],
  GERAL: ['📋', 'Laudos Técnicos SGB/CPRM'],
  DATAHUB: ['📦', 'Hub de Extração de Dados (.CSV, .SHP, .GeoJSON, .KML)'],
  CIDADAO: ['📱', 'Portal do Cidadão — Reportar Foco no Mapa'],
  TELEGRAM: ['✈️', 'Canal de Alertas no Telegram — Sem Cadastro'],
};

/** Moldura dos painéis: gaveta ao lado do mapa ou página por cima dele */
export default function Painel({ tela, comoGaveta, complemento, aoFechar, children }) {
  const [icone, titulo] = TITULOS[tela] ?? ['', ''];
  return (
    <div
      className={
        comoGaveta
          ? 'absolute top-3 right-3 bottom-3 w-[94vw] sm:w-[460px] md:w-[500px] bg-white/98 backdrop-blur-md rounded-2xl shadow-2xl border border-slate-300 z-30 flex flex-col overflow-hidden animate-drawer-in'
          : 'absolute inset-0 bg-[#061812] z-30 p-3 sm:p-6 overflow-y-auto flex justify-center items-start'
      }
    >
      <div
        className={
          comoGaveta
            ? 'flex flex-col h-full w-full overflow-hidden'
            : 'w-full max-w-5xl bg-white rounded-2xl shadow-2xl border border-[#1b4332] flex flex-col overflow-hidden my-auto max-h-full'
        }
      >
        <div className="px-4 py-3 bg-[#081c15] text-white border-b border-[#1b4332] flex items-center justify-between shrink-0 gap-2">
          <div className="flex items-center space-x-2">
            <span className="text-base" aria-hidden="true">{icone}</span>
            <h2 className="text-sm font-black uppercase tracking-wider text-emerald-100">
              {titulo}
              {complemento ? ` (${complemento})` : ''}
            </h2>
          </div>
          <button
            onClick={aoFechar}
            className="bg-[#1b4332] hover:bg-[#d9381e] text-white px-3 py-1.5 rounded-lg text-xs font-bold transition-colors cursor-pointer border border-[#589632]/50 shadow-sm shrink-0"
            title="Fechar painel e voltar ao mapa limpo (Esc)"
          >
            ✕ Fechar
          </button>
        </div>
        {children}
      </div>
    </div>
  );
}
