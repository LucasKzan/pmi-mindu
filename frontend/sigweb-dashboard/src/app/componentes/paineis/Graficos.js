"use client";

/** Gráficos de risco, uso do solo e saneamento */
export default function Graficos({
  analytics,
  filtroCurso,
  setFiltroCurso,
  filtroTipologia,
  setFiltroTipologia,
  filtroBairro,
  setFiltroBairro,
  verNoMapa,
  exportarGraficosPNG,
  temFiltroAtivo,
}) {
  return (
    <div id="painel-graficos-exportavel" className="p-4 overflow-y-auto space-y-5 flex-1 bg-white text-sm">
      {/* Cabeçalho de Ações e Exportação em Imagem */}
      <div className="flex items-center justify-between pb-3 border-b border-slate-200">
        <div>
          <span className="text-xs font-bold uppercase tracking-wider text-indigo-700 block">
            Painel Científico &amp; Estatístico
          </span>
          <h4 className="text-sm font-black uppercase text-slate-900">
            Bacia Hidrográfica do Mindu
          </h4>
        </div>
        {temFiltroAtivo && (
          <button
            onClick={() => verNoMapa()}
            className="ml-auto mr-2 px-3 py-1.5 bg-emerald-700 hover:bg-emerald-800 text-white rounded-lg font-bold text-xs shadow-xs transition-colors cursor-pointer"
          >
            🎯 Ver filtro no mapa
          </button>
        )}
        <button
          onClick={exportarGraficosPNG}
          className="px-3 py-1.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg font-bold text-xs flex items-center gap-1.5 shadow-xs transition-colors cursor-pointer"
          title="Exportar infográfico completo em imagem PNG para anexar diretamente no artigo ou apresentação"
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
          </svg>
          <span>Baixar PNG</span>
        </button>
      </div>

      <div>
        <h4 className="text-sm font-bold uppercase text-slate-800 mb-2">
          Pessoas em Risco por Tipologia (SGB/CPRM)
        </h4>
        <div className="space-y-2.5">
          {analytics.graficos.por_tipologia
            .sort((a, b) => b.pessoas - a.pessoas)
            .map((item) => {
              const pct = Math.round((item.pessoas / analytics.resumo.total_pessoas_risco) * 100);
              return (
                <div
                  key={item.tipologia_principal}
                  onClick={() =>
                    setFiltroTipologia(
                      filtroTipologia === item.tipologia_principal
                        ? 'TODOS'
                        : item.tipologia_principal
                    )
                  }
                  className="cursor-pointer group"
                >
                  <div className="flex justify-between text-xs mb-1 font-medium">
                    <span className="text-slate-700 group-hover:text-blue-600 font-semibold">
                      {item.tipologia_principal} ({item.setores} setores)
                    </span>
                    <span className="font-bold text-slate-900">
                      {item.pessoas.toLocaleString('pt-BR')} hab. ({pct}%)
                    </span>
                  </div>
                  <div className="w-full bg-slate-100 h-2.5 rounded-full overflow-hidden">
                    <div
                      className="bg-red-500 h-full rounded-full transition-all"
                      style={{ width: `${Math.max(pct, 4)}%` }}
                    />
                  </div>
                </div>
              );
            })}
        </div>
      </div>

      <div className="pt-3 border-t border-slate-100">
        <h4 className="text-sm font-bold uppercase text-slate-800 mb-2">
          Distribuição por Setor da Bacia
        </h4>
        <div className="grid grid-cols-3 gap-2 text-center">
          {analytics.graficos.por_curso.map((c) => (
            <div
              key={c.codigo_curso}
              onClick={() =>
                setFiltroCurso(filtroCurso === c.codigo_curso ? 'TODOS' : c.codigo_curso)
              }
              className={`p-2.5 rounded-lg border cursor-pointer transition-all ${
                filtroCurso === c.codigo_curso
                  ? 'bg-blue-50 border-blue-500'
                  : 'bg-slate-50 border-slate-200 hover:border-blue-300'
              }`}
            >
              <div className="text-xs font-bold text-slate-800">{c.curso}</div>
              <div className="text-xl font-black text-red-600 mt-0.5">
                {c.pessoas.toLocaleString('pt-BR')}
              </div>
              <div className="text-xs text-slate-500 font-medium">
                moradores ({c.setores} áreas)
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="pt-3 border-t border-slate-100">
        <h4 className="text-sm font-bold uppercase text-slate-800 mb-2">
          Top Bairros — Domicílios Afetados por Inundação
        </h4>
        <div className="space-y-2.5">
          {analytics.graficos.bairros_inundacao.slice(0, 8).map((b) => {
            const pct = Math.round((b.domicilios_inundacao / 6440) * 100);
            return (
              <div
                key={b.NOME}
                onClick={() =>
                  setFiltroBairro(filtroBairro === b.NOME ? 'TODOS' : b.NOME)
                }
                className="cursor-pointer group"
              >
                <div className="flex justify-between text-xs mb-1 font-medium">
                  <span className="text-slate-700 group-hover:text-blue-600 font-semibold">
                    {b.NOME} <span className="text-xs text-slate-400 font-normal">({b.ZONAS})</span>
                  </span>
                  <span className="font-bold text-amber-700">
                    {b.domicilios_inundacao.toLocaleString('pt-BR')} dom.
                  </span>
                </div>
                <div className="w-full bg-slate-100 h-2.5 rounded-full overflow-hidden">
                  <div
                    className="bg-amber-500 h-full rounded-full"
                    style={{ width: `${Math.max(pct, 3)}%` }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* BLOCO OFICIAL 1: SÉRIE HISTÓRICA DE SUPRESSÃO VEGETAL E SOLO EXPOSTO (1990-2022) */}
      <div className="pt-4 border-t-2 border-slate-200 space-y-3">
        <div>
          <span className="text-xs font-black uppercase tracking-wider text-emerald-800 block">
            Série Multitemporal Oficial (Landsat 5/9 &amp; Copernicus DEM — SIRGAS 2000)
          </span>
          <h4 className="text-sm font-black uppercase text-slate-900">
            Supressão da Vegetação &amp; Solo Exposto na BH Mindu (1990–2022)
          </h4>
          <p className="text-xs text-slate-600 mt-1 leading-relaxed">
            Síntese exploratória da evolução da cobertura vegetal e da <b>área construída</b> na bacia (nota Seção 5.5: a classe <i>área construída</i> é preservada conforme observação espectral, sem equiparação automática à impermeabilização integral; valores definitivos serão consolidados após validação da matriz de confusão no GEE):
          </p>
        </div>

        <div className="bg-slate-50 p-3.5 rounded-xl border border-slate-200 space-y-3 text-xs">
          {[
            {
              ano: '1990',
              densa: 37,
              esparsa: 16,
              solo: 19,
              nota: 'Maior cobertura florestal ripária (Pré-boom Zona Leste)',
            },
            {
              ano: '2000',
              densa: 26,
              esparsa: 36,
              solo: 14,
              nota: 'Fragmentação no Médio Curso (Novos loteamentos/ocupações)',
            },
            {
              ano: '2010',
              densa: 18,
              esparsa: 29,
              solo: 38,
              nota: 'Pico crítico de exposição do solo (38%) e antropização do canal',
            },
            {
              ano: '2022',
              densa: 19,
              esparsa: 19,
              solo: 29,
              nota: 'Adensamento consolidado; 81% da mata densa original perdida',
            },
          ].map((row) => (
            <div key={row.ano} className="bg-white p-3 rounded-lg border border-slate-200">
              <div className="flex justify-between items-center mb-2">
                <span className="font-black text-slate-900 text-sm">
                  Década de {row.ano}
                </span>
                <span className="text-xs text-slate-500 italic">{row.nota}</span>
              </div>
              <div className="space-y-2">
                <div>
                  <div className="flex justify-between text-xs mb-1 font-semibold">
                    <span className="text-emerald-800">
                      🌳 Vegetação Densa (Gráfico 01)
                    </span>
                    <span className="font-bold text-emerald-700">{row.densa}%</span>
                  </div>
                  <div className="w-full bg-slate-100 h-2 rounded-full overflow-hidden">
                    <div
                      className="bg-emerald-600 h-full rounded-full"
                      style={{ width: `${row.densa}%` }}
                    />
                  </div>
                </div>

                <div>
                  <div className="flex justify-between text-xs mb-1 font-semibold">
                    <span className="text-amber-800">
                      🌿 Vegetação Esparsa (Gráfico 02)
                    </span>
                    <span className="font-bold text-amber-700">{row.esparsa}%</span>
                  </div>
                  <div className="w-full bg-slate-100 h-2 rounded-full overflow-hidden">
                    <div
                      className="bg-amber-500 h-full rounded-full"
                      style={{ width: `${row.esparsa}%` }}
                    />
                  </div>
                </div>

                <div>
                  <div className="flex justify-between text-xs mb-1 font-semibold">
                    <span className="text-red-800">
                      🏜️ Solo Exposto / Antropizado (Gráfico 03)
                    </span>
                    <span className="font-bold text-red-700">{row.solo}%</span>
                  </div>
                  <div className="w-full bg-slate-100 h-2 rounded-full overflow-hidden">
                    <div
                      className="bg-red-600 h-full rounded-full"
                      style={{ width: `${row.solo}%` }}
                    />
                  </div>
                </div>
              </div>
            </div>
          ))}

          <div className="text-xs text-slate-500 pt-1.5 border-t border-slate-200 leading-normal">
            <b>Fonte Oficial Auditada:</b> SEMMAS (2019); Vidal, B. (2022 — CREA-AM 0420865525); Vilhena, F. da S. (UFAM, 2023) — <i>Estudo Técnico Projeto Viva Mindu (2024), p. 49–55</i>.
          </div>
        </div>
      </div>

      {/* BLOCO OFICIAL 2: DÉFICIT DE SANEAMENTO BÁSICO NA BACIA DO MINDU */}
      <div className="pt-4 border-t-2 border-slate-200 space-y-3">
        <div>
          <span className="text-xs font-black uppercase tracking-wider text-blue-800 block">
            Infraestrutura Sanitária &amp; Poluição Hídrica Oficial
          </span>
          <h4 className="text-sm font-black uppercase text-slate-900">
            Indicadores de Água e Esgoto na Bacia do Mindu
          </h4>
        </div>

        <div className="grid grid-cols-2 gap-2.5 text-center text-xs">
          <div className="p-3 rounded-xl bg-red-50 border border-red-200">
            <span className="text-xs font-bold uppercase text-red-800 block">
              Coleta Formal de Esgoto
            </span>
            <span className="text-2xl font-black text-red-600">20%</span>
            <span className="block text-xs text-slate-600 mt-1">
              80% sem rede formal (fossas / despejo no igarapé)
            </span>
          </div>

          <div className="p-3 rounded-xl bg-amber-50 border border-amber-200">
            <span className="text-xs font-bold uppercase text-amber-900 block">
              Eficiência ETE Timbiras
            </span>
            <span className="text-2xl font-black text-amber-700">50%</span>
            <span className="block text-xs text-slate-600 mt-1">
              Trata apenas metade do volume coletado na Cidade Nova
            </span>
          </div>

          <div className="p-3 rounded-xl bg-blue-50 border border-blue-200">
            <span className="text-xs font-bold uppercase text-blue-900 block">
              Água Potável Contínua
            </span>
            <span className="text-2xl font-black text-blue-700">70%</span>
            <span className="block text-xs text-slate-600 mt-1">
              20% a 30% com déficit em ocupações irregulares
            </span>
          </div>

          <div className="p-3 rounded-xl bg-slate-100 border border-slate-300">
            <span className="text-xs font-bold uppercase text-slate-700 block">
              Perdas na Rede de Água
            </span>
            <span className="text-2xl font-black text-slate-800">Até 50%</span>
            <span className="block text-xs text-slate-600 mt-1">
              Vazamentos, ligações informais e submedição
            </span>
          </div>
        </div>

        <div className="text-xs text-slate-500 bg-slate-50 p-2.5 rounded-lg border border-slate-200 leading-normal">
          <b>Fonte Oficial Auditada:</b> IBGE (Estudos de Impacto Ambiental: BH Mindu, 2021); Águas de Manaus &amp; PROAMA (2022 — ETA Ponta das Lajes 7.200 m³/h + PROAMA 5.500 m³/h); Prefeitura de Manaus (Relatório Técnico ETE Timbiras, 2021); Souza et al. (2020) — <i>Projeto Viva Mindu (2024), p. 14–18</i>.
        </div>
      </div>
    </div>
  );
}
