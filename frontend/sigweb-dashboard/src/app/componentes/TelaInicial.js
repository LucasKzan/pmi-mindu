"use client";

/** Tela de introdução com os módulos */
export default function TelaInicial({
  setActiveTab,
  setShowIntroPortal,
}) {
  return (
    <div className="absolute inset-0 z-40 bg-[#061812]/92 backdrop-blur-md flex items-center justify-center p-4 sm:p-6 overflow-y-auto">
      <div className="max-w-5xl w-full space-y-6 my-auto">
        <div className="text-center space-y-2.5">
          <span className="inline-block px-3 py-1 rounded-full bg-[#133527] border border-[#589632]/50 text-[#93c02b] text-xs font-extrabold uppercase tracking-widest">
            Plataforma de Monitoramento Inteligente • Sub-Bacia do Mindu (64,85 km²)
          </span>
          <h1 className="text-2xl sm:text-4xl font-black text-white tracking-tight">
            SIGWEB <span className="text-[#93c02b]">PMI-Mindu</span>
          </h1>
          <p className="text-sm sm:text-base text-emerald-100/80 max-w-2xl mx-auto leading-relaxed">
            Sistema integrado de cartografia, telemetria hidrometeorológica, áreas de risco e ciência cidadã em Manaus-AM. Escolha abaixo o módulo de interesse para iniciar sua navegação:
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3.5">
          {[
            {
              titulo: 'Mapa Interativo & Camadas',
              desc: 'Visualize a bacia, drenagem oficial, setores Alto/Médio/Baixo Curso, bairros e áreas de risco SGB.',
              acao: () => {
                setShowIntroPortal(false);
                setActiveTab(null);
              },
              cor: 'hover:border-[#93c02b]',
              icone: (
                <svg className="w-6 h-6 text-[#93c02b]" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7" />
                </svg>
              ),
            },
            {
              titulo: 'Telemetria & Prognóstico',
              desc: 'Acompanhe o nível do Rio Negro (Estação ANA 14990000), chuva local e previsão para 72h.',
              acao: () => {
                setShowIntroPortal(false);
                setActiveTab('PROGNOSIS');
              },
              cor: 'hover:border-cyan-400',
              icone: (
                <svg className="w-6 h-6 text-cyan-400" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
              ),
            },
            {
              titulo: 'Simulador de Cenários',
              desc: 'Simule elevação de cota e intensidade de chuva para observar os setores ativados no mapa.',
              acao: () => {
                setShowIntroPortal(false);
                setActiveTab('SIMULADOR');
              },
              cor: 'hover:border-amber-400',
              icone: (
                <svg className="w-6 h-6 text-amber-400" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4m6 6v10m6-2a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4" />
                </svg>
              ),
            },
            {
              titulo: 'Estatísticas & Setores',
              desc: 'Explore gráficos por setor (Alto, Médio e Baixo Curso), bairros atingidos e séries históricas.',
              acao: () => {
                setShowIntroPortal(false);
                setActiveTab('GRAFICOS');
              },
              cor: 'hover:border-emerald-400',
              icone: (
                <svg className="w-6 h-6 text-emerald-400" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                </svg>
              ),
            },
            {
              titulo: 'Hub de Dados (Download)',
              desc: 'Baixe camadas recortadas do Mindu em CSV (com Latitude/Longitude), GeoJSON, GPKG, SHP ou KML.',
              acao: () => {
                setShowIntroPortal(false);
                setActiveTab('DATAHUB');
              },
              cor: 'hover:border-sky-400',
              icone: (
                <svg className="w-6 h-6 text-sky-400" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                </svg>
              ),
            },
            {
              titulo: 'Ciência Cidadã & Alertas',
              desc: 'Reporte alagamentos em campo e acesse o canal oficial de alertas no Telegram (@alertasigweb).',
              acao: () => {
                setShowIntroPortal(false);
                setActiveTab('CIDADAO');
              },
              cor: 'hover:border-rose-400',
              icone: (
                <svg className="w-6 h-6 text-rose-400" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                </svg>
              ),
            },
          ].map((card) => (
            <button
              key={card.titulo}
              onClick={card.acao}
              className={`text-left p-4 rounded-2xl bg-[#0b241c]/95 border border-[#1b4332] ${card.cor} hover:bg-[#113127] transition-all cursor-pointer shadow-lg group`}
            >
              <div className="flex items-center gap-3 mb-2">
                <div className="w-10 h-10 rounded-xl bg-[#081c15] border border-[#1b4332] flex items-center justify-center shrink-0 group-hover:scale-105 transition-transform">
                  {card.icone}
                </div>
                <h3 className="text-sm font-extrabold text-white group-hover:text-[#93c02b] transition-colors">
                  {card.titulo}
                </h3>
              </div>
              <p className="text-xs text-emerald-100/75 leading-relaxed">
                {card.desc}
              </p>
            </button>
          ))}
        </div>

        <div className="flex justify-center pt-1">
          <button
            onClick={() => {
              setShowIntroPortal(false);
              setActiveTab(null);
            }}
            className="px-6 py-2.5 rounded-xl bg-[#589632] hover:bg-[#93c02b] text-white hover:text-slate-950 font-black text-sm transition-colors cursor-pointer shadow-xl"
          >
            Explorar Mapa Completo →
          </button>
        </div>
      </div>
    </div>
  );
}
