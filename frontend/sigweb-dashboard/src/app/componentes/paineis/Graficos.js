"use client";

const ANOS = [1990, 2000, 2010, 2022];
const COBERTURA = [
  ['Vegetação densa', '#1f7a4d', [37, 26, 18, 19]],
  ['Vegetação esparsa', '#b8860b', [16, 36, 29, 19]],
  ['Solo exposto', '#7a4fb5', [19, 14, 38, 29]],
];

/** Cobertura do solo de 1990 a 2022, em % da bacia, com a tabela dos mesmos valores */
function SerieDeCobertura() {
  const x = (ano) => 44 + ((ano - 1990) / 32) * 540;
  const y = (v) => 190 - v * 4.2;
  return (
    <figure className="space-y-3">
      <svg viewBox="0 0 600 220" className="w-full" role="img" aria-label="Linhas da cobertura do solo de 1990 a 2022; valores na tabela a seguir">
        {[0, 10, 20, 30, 40].map((v) => (
          <g key={v}>
            <path d={`M44,${y(v)}H584`} stroke="#d5ddd7" />
            <text x="36" y={y(v) + 4} textAnchor="end" fontSize="13" fill="#475569">{v}%</text>
          </g>
        ))}
        {ANOS.map((a) => (
          <text key={a} x={x(a)} y="212" textAnchor="middle" fontSize="13" fill="#475569">{a}</text>
        ))}
        {COBERTURA.map(([nome, cor, valores]) => (
          <g key={nome}>
            <polyline points={valores.map((v, i) => `${x(ANOS[i])},${y(v)}`).join(' ')} fill="none" stroke={cor} strokeWidth="2.5" />
            {valores.map((v, i) => (
              <circle key={ANOS[i]} cx={x(ANOS[i])} cy={y(v)} r="5" fill={cor} stroke="#fff" strokeWidth="2">
                <title>{`${nome}, ${ANOS[i]}: ${v}%`}</title>
              </circle>
            ))}
          </g>
        ))}
      </svg>
      <table className="w-full text-right">
        <thead>
          <tr className="border-b border-slate-300">
            <th className="text-left font-semibold py-1">% da bacia</th>
            {ANOS.map((a) => <th key={a} className="font-semibold">{a}</th>)}
          </tr>
        </thead>
        <tbody>
          {COBERTURA.map(([nome, cor, valores]) => (
            <tr key={nome} className="border-b border-slate-300">
              <th className="text-left font-medium py-1">
                <i className="inline-block w-3 h-3 mr-2 rounded-full" style={{ background: cor }} />
                {nome}
              </th>
              {valores.map((v, i) => <td key={ANOS[i]}>{v}%</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </figure>
  );
}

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
    <div id="painel-graficos-exportavel" className="px-5 md:px-8 py-4 overflow-y-auto space-y-5 flex-1 text-base">
      {/* Cabeçalho de Ações e Exportação em Imagem */}
      <div className="flex items-center justify-between pb-3 border-b border-slate-300">
        <div>
          <span className="text-sm font-semibold text-slate-700 block">
            Painel Científico &amp; Estatístico
          </span>
          <h4 className="text-sm font-semibold text-slate-700">
            Bacia Hidrográfica do Mindu
          </h4>
        </div>
        {temFiltroAtivo && (
          <button
            onClick={() => verNoMapa()}
            className="ml-auto mr-2 px-3 py-1.5 bg-[#24503d] hover:bg-mata text-white rounded font-semibold text-sm transition-colors cursor-pointer"
          >
            Ver filtro no mapa
          </button>
        )}
        <button
          onClick={exportarGraficosPNG}
          className="px-3 py-1.5 bg-[#24503d] hover:bg-mata text-white rounded font-semibold text-sm flex items-center gap-1.5 transition-colors cursor-pointer"
          title="Exportar infográfico completo em imagem PNG para anexar diretamente no artigo ou apresentação"
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
          </svg>
          <span>Baixar PNG</span>
        </button>
      </div>

      <div>
        <h4 className="text-sm font-semibold text-slate-700 mb-2">
          Pessoas em Risco por Tipologia (SGB/CPRM)
        </h4>
        <div className="space-y-2.5">
          {[...analytics.graficos.por_tipologia]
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
                  <div className="flex justify-between text-sm mb-1 font-medium">
                    <span className="text-slate-700 group-hover:text-blue-600 font-semibold">
                      {item.tipologia_principal} ({item.setores} setores)
                    </span>
                    <span className="font-semibold text-slate-700">
                      {item.pessoas.toLocaleString('pt-BR')} hab. ({pct}%)
                    </span>
                  </div>
                  <div className="w-full bg-slate-100 h-2.5 rounded-full overflow-hidden">
                    <div
                      className="bg-[#2f6b1f] h-full rounded-full transition-all"
                      style={{ width: `${Math.max(pct, 4)}%` }}
                    />
                  </div>
                </div>
              );
            })}
        </div>
      </div>

      <div className="pt-3 border-t border-slate-100">
        <h4 className="text-sm font-semibold text-slate-700 mb-2">
          Distribuição por Setor da Bacia
        </h4>
        <div className="grid grid-cols-3 gap-2 text-center">
          {analytics.graficos.por_curso.map((c) => (
            <div
              key={c.codigo_curso}
              onClick={() =>
                setFiltroCurso(filtroCurso === c.codigo_curso ? 'TODOS' : c.codigo_curso)
              }
              className={`p-2.5 rounded border cursor-pointer transition-all ${
                filtroCurso === c.codigo_curso
                  ? 'bg-white border-slate-300'
                  : 'bg-white border-slate-300 hover:border-slate-300'
              }`}
            >
              <div className="text-sm font-semibold text-slate-700">{c.curso}</div>
              <div className="text-xl font-semibold text-slate-700 mt-0.5">
                {c.pessoas.toLocaleString('pt-BR')}
              </div>
              <div className="text-sm text-slate-700 font-medium">
                moradores ({c.setores} áreas)
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="pt-3 border-t border-slate-100">
        <h4 className="text-sm font-semibold text-slate-700 mb-2">
          Top Bairros — Domicílios Afetados por Inundação
        </h4>
        <div className="space-y-2.5">
          {analytics.graficos.bairros_inundacao.slice(0, 8).map((b) => {
            const pct = Math.round((b.domicilios_inundacao / analytics.graficos.bairros_inundacao[0].domicilios_inundacao) * 100);
            return (
              <div
                key={b.NOME}
                onClick={() =>
                  setFiltroBairro(filtroBairro === b.NOME ? 'TODOS' : b.NOME)
                }
                className="cursor-pointer group"
              >
                <div className="flex justify-between text-sm mb-1 font-medium">
                  <span className="text-slate-700 group-hover:text-blue-600 font-semibold">
                    {b.NOME} <span className="text-sm text-slate-400 font-normal">({b.ZONAS})</span>
                  </span>
                  <span className="font-semibold text-slate-700">
                    {b.domicilios_inundacao.toLocaleString('pt-BR')} dom.
                  </span>
                </div>
                <div className="w-full bg-slate-100 h-2.5 rounded-full overflow-hidden">
                  <div
                    className="bg-[#2f6b1f] h-full rounded-full"
                    style={{ width: `${Math.max(pct, 3)}%` }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* BLOCO OFICIAL 1: SÉRIE HISTÓRICA DE SUPRESSÃO VEGETAL E SOLO EXPOSTO (1990-2022) */}
      <div className="pt-4 border-t-2 border-slate-300 space-y-3">
        <div>
          <span className="text-sm font-semibold text-slate-700 block">
            Série Multitemporal Oficial (Landsat 5/9 &amp; Copernicus DEM — SIRGAS 2000)
          </span>
          <h4 className="text-sm font-semibold text-slate-700">
            Supressão da Vegetação &amp; Solo Exposto na BH Mindu (1990–2022)
          </h4>
          <p className="text-sm text-slate-700 mt-1 leading-relaxed">
            Síntese exploratória da evolução da cobertura vegetal e da <b>área construída</b> na bacia (nota Seção 5.5: a classe <i>área construída</i> é preservada conforme observação espectral, sem equiparação automática à impermeabilização integral; valores definitivos serão consolidados após validação da matriz de confusão no GEE):
          </p>
        </div>

        <div className="bg-white p-3.5 rounded border border-slate-300 space-y-3 text-sm">
          <SerieDeCobertura />

          <div className="text-sm text-slate-700 pt-1.5 border-t border-slate-300 leading-normal">
            <b>Fonte Oficial Auditada:</b> SEMMAS (2019); Vidal, B. (2022 — CREA-AM 0420865525); Vilhena, F. da S. (UFAM, 2023) — <i>Estudo Técnico Projeto Viva Mindu (2024), p. 49–55</i>.
          </div>
        </div>
      </div>

      {/* BLOCO OFICIAL 2: DÉFICIT DE SANEAMENTO BÁSICO NA BACIA DO MINDU */}
      <div className="pt-4 border-t-2 border-slate-300 space-y-3">
        <div>
          <span className="text-sm font-semibold text-slate-700 block">
            Infraestrutura Sanitária &amp; Poluição Hídrica Oficial
          </span>
          <h4 className="text-sm font-semibold text-slate-700">
            Indicadores de Água e Esgoto na Bacia do Mindu
          </h4>
        </div>

        <div className="grid grid-cols-2 gap-2.5 text-center text-sm">
          <div className="p-3 rounded bg-white border border-slate-300">
            <span className="text-sm font-semibold text-slate-700 block">
              Coleta Formal de Esgoto
            </span>
            <span className="text-2xl font-semibold text-slate-700">20%</span>
            <span className="block text-sm text-slate-700 mt-1">
              80% sem rede formal (fossas / despejo no igarapé)
            </span>
          </div>

          <div className="p-3 rounded bg-white border border-slate-300">
            <span className="text-sm font-semibold text-slate-700 block">
              Eficiência ETE Timbiras
            </span>
            <span className="text-2xl font-semibold text-slate-700">50%</span>
            <span className="block text-sm text-slate-700 mt-1">
              Trata apenas metade do volume coletado na Cidade Nova
            </span>
          </div>

          <div className="p-3 rounded bg-white border border-slate-300">
            <span className="text-sm font-semibold text-slate-700 block">
              Água Potável Contínua
            </span>
            <span className="text-2xl font-semibold text-slate-700">70%</span>
            <span className="block text-sm text-slate-700 mt-1">
              20% a 30% com déficit em ocupações irregulares
            </span>
          </div>

          <div className="p-3 rounded bg-slate-100 border border-slate-300">
            <span className="text-sm font-semibold text-slate-700 block">
              Perdas na Rede de Água
            </span>
            <span className="text-2xl font-semibold text-slate-700">Até 50%</span>
            <span className="block text-sm text-slate-700 mt-1">
              Vazamentos, ligações informais e submedição
            </span>
          </div>
        </div>

        <div className="text-sm text-slate-700 bg-white p-2.5 rounded border border-slate-300 leading-normal">
          <b>Fonte Oficial Auditada:</b> IBGE (Estudos de Impacto Ambiental: BH Mindu, 2021); Águas de Manaus &amp; PROAMA (2022 — ETA Ponta das Lajes 7.200 m³/h + PROAMA 5.500 m³/h); Prefeitura de Manaus (Relatório Técnico ETE Timbiras, 2021); Souza et al. (2020) — <i>Projeto Viva Mindu (2024), p. 14–18</i>.
        </div>
      </div>
    </div>
  );
}
