"use client";

import { comUnidade, handSimulado, numeroBR } from '../../lib/formatar';
import { contarOpcao } from '../../lib/filtros';

function Controle({ id, nome, valor, real, unidade, min, max, passo, inicial, marcas, mudar }) {
  return (
    <div>
      <div className="flex justify-between gap-3">
        <label htmlFor={id}>{nome}</label>
        <output htmlFor={id} className="font-semibold">
          {valor !== null ? comUnidade(valor, unidade) : real == null ? 'indisponível' : `${comUnidade(real, unidade)}, medido`}
        </output>
      </div>
      <input
        id={id}
        type="range"
        min={min}
        max={max}
        step={passo}
        value={valor ?? real ?? inicial}
        onChange={(e) => mudar(parseFloat(e.target.value))}
        className="w-full accent-acao cursor-pointer my-1"
      />
      <p className="text-sm text-suave">{marcas}</p>
    </div>
  );
}

function Filtro({ nome, valor, mudar, children }) {
  return (
    <label className="block">
      {nome}
      <select value={valor} onChange={(e) => mudar(e.target.value)} className="mt-0.5 w-full bg-campo border border-suave rounded px-2.5 py-1.5">
        {children}
      </select>
    </label>
  );
}

/** Simulador de cota e chuva e filtros do mapa */
export default function Simulador({
  setores,
  filtros,
  filtroCurso,
  setFiltroCurso,
  filtroGrau,
  setFiltroGrau,
  filtroTipologia,
  setFiltroTipologia,
  filtroBairro,
  setFiltroBairro,
  cotaSimulada,
  chuvaSimulada,
  chuva24Simulada,
  simular,
  voltarAoTempoReal,
  limparFiltros,
  listaBairros,
  situacao,
  cotaMedida,
  chuvaMedida,
  temFiltroAtivo,
}) {
  const simulando = cotaSimulada !== null || chuvaSimulada !== null || chuva24Simulada !== null;
  const botao = 'border border-suave rounded px-3 py-1 cursor-pointer hover:bg-realce';
  const conta = (filtro, v, nome = v) => `${nome} (${contarOpcao(setores, filtros, filtro, v)})`;
  return (
    <div className="px-5 py-4 overflow-y-auto space-y-6 flex-1">
      <section className="space-y-4">
        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => simular({ cota: 30.02, chuva: 50, chuva24: 60 }, 0)}
            title="Nível máximo de 2021 (30,02 m) com chuva hipotética de 50 mm em 1 h e 60 mm em 24 h"
            className={botao}
          >
            Cheia de 2021 com chuva forte
          </button>
          {simulando && (
            <button onClick={voltarAoTempoReal} className={botao}>
              Retornar ao tempo real
            </button>
          )}
        </div>

        <Controle id="cota" nome="Nível do Rio Negro" valor={cotaSimulada} real={cotaMedida} unidade=" m" min="15" max="35" passo="0.01" inicial={28}
          marcas="Inundação a partir de 27,50 m. Máximo de 2021: 30,02 m." mudar={(cota) => simular({ cota })} />
        <Controle id="chuva-1h" nome="Chuva em 1 h" valor={chuvaSimulada} real={chuvaMedida?.max_1h_mm} unidade=" mm" min="0" max="80" passo="5" inicial={0}
          marcas="Alerta a partir de 15 mm. Emergência a partir de 40 mm." mudar={(chuva) => simular({ chuva })} />
        <Controle id="chuva-24h" nome="Chuva em 24 h" valor={chuva24Simulada} real={chuvaMedida?.max_24h_mm} unidade=" mm" min="0" max="150" passo="5" inicial={0}
          marcas="Alerta a partir de 30 mm. Emergência a partir de 60 mm." mudar={(chuva24) => simular({ chuva24 })} />

        {simulando && situacao && (
          <p className="border-l-4 border-acao pl-3" role="status">
            <b className="font-semibold">{numeroBR(situacao.setores_sgb_criticos_count)} setores</b> entrariam em atenção por precipitação, totalizando {numeroBR(situacao.pessoas_expostas_momento)} pessoas.
            {situacao.gatilhos_ativos?.includes('cota_rio_m') && ' O nível do rio excede a cota de inundação do SGB, porém não permite discriminar os setores atingidos.'}
          </p>
        )}
        <p className="text-sm text-suave">
          Os limiares pluviométricos adotados constituem critério exploratório do projeto, distinto dos protocolos da Defesa Civil.
          {handSimulado(situacao)
            ? ' Os valores do modelo HAND são simulados para fins de teste.'
            : ' O produto HAND da ANA identifica áreas topograficamente rebaixadas em relação à drenagem; não prevê o alagamento individual de edificações.'}
        </p>
      </section>

      <section className="space-y-3 border-t border-borda pt-4">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold">Filtrar setores no mapa</h3>
          {temFiltroAtivo && (
            <button onClick={limparFiltros} className="underline cursor-pointer">
              Limpar filtros
            </button>
          )}
        </div>
        <Filtro nome="Trecho da bacia" valor={filtroCurso} mudar={setFiltroCurso}>
          <option value="TODOS">Bacia inteira</option>
          <option value="alto_curso">Alto Curso</option>
          <option value="medio_curso">Médio Curso</option>
          <option value="baixo_curso">Baixo Curso</option>
        </Filtro>
        <Filtro nome="Grau de risco" valor={filtroGrau} mudar={setFiltroGrau}>
          <option value="TODOS">{conta('grau', 'TODOS', 'Todos')}</option>
          <option value="Muito alto">{conta('grau', 'Muito alto')}</option>
          <option value="Alto">{conta('grau', 'Alto')}</option>
        </Filtro>
        <Filtro nome="Tipo de processo" valor={filtroTipologia} mudar={setFiltroTipologia}>
          <option value="TODOS">Todos</option>
          {['Deslizamento', 'Enchente', 'Alagamento', 'Erosão', 'Inundação'].map((t) => (
            <option key={t} value={t}>{conta('tipologia', t)}</option>
          ))}
        </Filtro>
        <Filtro nome="Bairro" valor={filtroBairro} mudar={setFiltroBairro}>
          <option value="TODOS">Todos</option>
          {listaBairros.map((b) => (
            <option key={b} value={b}>{b}</option>
          ))}
        </Filtro>
      </section>
    </div>
  );
}
