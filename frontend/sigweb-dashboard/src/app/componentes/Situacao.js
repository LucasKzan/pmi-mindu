"use client";

import { useState } from 'react';
import { comUnidade, horaCurta, limparTextoSgb, numeroBR, plural } from '../lib/formatar';
import Icone from './Icone';

const NIVEIS = {
  red: ['Emergência', 'alerta', 'text-emerg'],
  amber: ['Alerta', 'alerta', 'text-alerta'],
  emerald: ['Monitoramento', 'ok', 'text-[#8ce0ae]'],
  slate: ['Dados incompletos', 'duvida', 'text-[#cfd8d3]'],
};
const MOSTRAR = 5;
const ELO = 'text-apoio text-[0.94rem] underline underline-offset-3 py-1.5 cursor-pointer hover:text-white';

const temAgua = (s) => /enchente|inunda|alaga/i.test(s.tipologia_principal);
const nomeCurto = (local) => local.split(' - ')[0].split('. ')[0];

/** Uma frase: por que a situação está neste nível */
function porque(situacao, chuva, emSimulacao) {
  if (emSimulacao) return 'Resultado do cenário simulado.';
  const g = situacao.gatilhos_ativos ?? [];
  if (g.includes('chuva_1h_mm')) return `Chuva forte em ${chuva?.estacao_1h}.`;
  if (g.includes('chuva_24h_mm')) return `Muita chuva em 24 h em ${chuva?.estacao_24h}.`;
  if (g.includes('cota_rio_m')) return 'Rio Negro acima da cota de inundação.';
  if (situacao.chuva_1h_mm == null) return 'Sem chuva medida agora. Defesa Civil: 199.';
  if (situacao.cota_rio_negro_m == null) return 'Sem o nível do Rio Negro agora. Defesa Civil: 199.';
  return 'Nenhum limiar atingido.';
}

const tendencia = (v) => (v == null ? '' : v >= 0.01 ? 'subindo' : v <= -0.01 ? 'descendo' : 'estável');

function Leitura({ nome, antes, valor, prevista }) {
  return (
    <div className="flex items-baseline gap-2 py-1">
      <dt className="flex-1 text-apoio">{nome}</dt>
      <dd className={`text-[1.4rem] leading-tight ${prevista ? 'text-[#cfe0f5]' : 'font-semibold'}`}>
        {antes && <small className="text-[0.94rem] font-medium text-apoio">{antes} </small>}
        {valor}
      </dd>
    </div>
  );
}

function Grupo({ grau, setores, setorAberto, abrirSetor, verLaudo }) {
  if (!setores.length) return null;
  return (
    <>
      <h3 className={`flex justify-between text-[0.94rem] font-semibold mt-3 mb-0.5 ${grau === 'Muito alto' ? 'text-emerg' : 'text-alerta'}`}>
        Risco {grau.toLowerCase()}
        <span className="text-apoio font-medium">pessoas</span>
      </h3>
      <ol className="-mx-4.5">
        {setores.map((s) => {
          const aberto = setorAberto === s.cod_setor;
          return (
            <li key={s.cod_setor} className={`border-l-4 ${aberto ? 'bg-folha border-marca' : 'border-transparent'}`}>
              <button
                onClick={() => abrirSetor(aberto ? null : s)}
                aria-expanded={aberto}
                className="w-full flex gap-3 pl-3.5 pr-4.5 py-1.5 text-left cursor-pointer hover:bg-folha"
              >
                <strong className={`flex-1 min-w-0 font-semibold ${aberto ? '' : 'truncate'}`}>{nomeCurto(limparTextoSgb(s.local))}</strong>
                <span>{numeroBR(s.pessoas)}</span>
              </button>
              {aberto && (
                <div className="pl-3.5 pr-4.5 pb-2.5 space-y-1">
                  <p className="text-apoio">
                    <span className="capitalize">{limparTextoSgb(s.bairro).toLowerCase()}</span>, {s.tipologia_principal.toLowerCase()}, {plural(s.edificacoes, 'edificação', 'edificações')}.
                  </p>
                  <p>{temAgua(s) ? 'Verificar bueiros e travessias do igarapé.' : 'Vistoriar encosta e moradias.'}</p>
                  <button onClick={() => verLaudo(s)} className={ELO}>
                    Ler o laudo do SGB
                  </button>
                </div>
              )}
            </li>
          );
        })}
      </ol>
    </>
  );
}

/** Coluna da direita: como está agora e onde olhar primeiro */
export default function Situacao({
  situacao,
  chuva,
  ana,
  meteo,
  ar,
  relatosCount,
  resumo,
  setores,
  setorAberto,
  abrirSetor,
  verLaudo,
  emSimulacao,
  falhou,
  rotuloStatus,
  abrir,
  emitirBoletim,
}) {
  const [todos, setTodos] = useState(false);
  const [nome, icone, cor] = NIVEIS[situacao?.cor_alerta] ?? [falhou ? 'Sem conexão' : 'Carregando', 'duvida', 'text-[#cfd8d3]'];
  const visiveis = todos ? setores : setores.slice(0, MOSTRAR);
  const doGrau = (grau) => visiveis.filter((s) => (s.grau_risco.toLowerCase() === 'muito alto') === (grau === 'Muito alto'));
  const comum = { setorAberto, abrirSetor, verLaudo };
  const situacaoAr = { red: 'Crítico', amber: 'Moderado', green: 'Bom' }[ar?.online ? ar.cor : ''];

  return (
    <aside className="md:w-[21.25rem] md:shrink-0 md:border-l md:overflow-y-auto bg-floresta border-borda [scrollbar-width:thin] scheme-dark">
      <section className="px-4.5 py-3.5">
        <h2 className="text-lg font-semibold text-apoio">Agora</h2>
        <p className={`flex items-center gap-2.5 text-[2rem] leading-tight font-bold mb-1 ${cor}`}>
          <Icone nome={icone} />
          {nome}
        </p>
        {situacao && (
          <>
            <p>{porque(situacao, chuva, emSimulacao)}</p>
            <dl className="mt-2">
              <Leitura nome="Chuva em 1 h" valor={comUnidade(situacao.chuva_1h_mm, ' mm')} />
              <Leitura nome="Chuva em 24 h" valor={comUnidade(situacao.chuva_24h_mm, ' mm')} />
              <Leitura nome="Rio Negro" antes={emSimulacao || situacao.cota_rio_negro_m == null ? '' : tendencia(ana?.variacao_24h_m)} valor={comUnidade(situacao.cota_rio_negro_m, ' m')} />
              <Leitura nome="Previsão para 24 h" valor={comUnidade(meteo?.previsao_24h_mm, ' mm')} prevista />
            </dl>
          </>
        )}
        <button onClick={() => abrir('FONTES')} className={ELO}>
          {falhou ? rotuloStatus : chuva?.ultima_leitura && !emSimulacao ? `Medido às ${horaCurta(chuva.ultima_leitura)}. Fontes` : 'Fontes e horários'}
        </button>
      </section>

      <section className="px-4.5 py-3.5 border-t border-borda">
        <h2 className="text-lg font-semibold text-apoio">Onde olhar primeiro</h2>
        {setores.length ? (
          <>
            <Grupo grau="Muito alto" setores={doGrau('Muito alto')} {...comum} />
            <Grupo grau="Alto" setores={doGrau('Alto')} {...comum} />
            {setores.length > MOSTRAR && (
              <button onClick={() => setTodos(!todos)} className={ELO}>
                {todos ? `Mostrar só os ${MOSTRAR} primeiros` : `Ver os ${setores.length} setores`}
              </button>
            )}
          </>
        ) : (
          <p className="text-apoio mt-1.5">{!situacao && !falhou
              ? 'Carregando.'
              : !situacao || situacao.cor_alerta === 'slate'
              ? 'Sem dados suficientes, não há lista.'
              : situacao.gatilhos_ativos?.includes('cota_rio_m')
                ? 'Nenhum setor em atenção por chuva. O nível do rio não indica quais setores seriam atingidos. Defesa Civil: 199.'
                : 'Nenhum setor em atenção por chuva.'}</p>
        )}
        {situacao?.referencia_cheia_2021 && (
          <p className="mt-3">
            Na cheia de 2021, com o rio em {comUnidade(situacao.referencia_cheia_2021.cota_cheia_m, ' m')}, a água alcançou parte da {situacao.referencia_cheia_2021.local}. É registro do passado, não previsão.{' '}
            <a href={situacao.referencia_cheia_2021.fonte_url} target="_blank" rel="noreferrer" className={ELO}>
              Mancha do SGB
            </a>
          </p>
        )}
      </section>

      {!setores.length && !emSimulacao && (
        <section className="px-4.5 py-3.5 border-t border-borda space-y-2.5">
          <h2 className="text-lg font-semibold text-apoio">Panorama da bacia</h2>

          <div className="space-y-0.5 text-[0.94rem]">
            <p className="font-semibold">Condições em Manaus</p>
            <p className="text-apoio">
              {meteo?.temperatura_c != null ? comUnidade(meteo.temperatura_c, ' °C') : situacao || falhou ? 'Temperatura indisponível' : 'Carregando temperatura'}
              {situacaoAr && ` · Ar: ${situacaoAr}${ar?.pm2_5 != null ? ` (PM2.5 ${comUnidade(ar.pm2_5, ' µg/m³')})` : ''}`}
              {' '}<small>(modelo)</small>
            </p>
          </div>

          <div className="space-y-0.5 text-[0.94rem]">
            <p className="font-semibold">Ciência cidadã</p>
            <p className="text-apoio">
              {relatosCount > 0
                ? plural(relatosCount, 'relato validado no mapa', 'relatos validados no mapa')
                : 'Nenhum relato ativo no mapa agora.'}
            </p>
            <button onClick={() => abrir('CIDADAO')} className={ELO}>
              Relatar alagamento
            </button>
          </div>

          <div className="space-y-0.5 text-[0.94rem]">
            <p className="font-semibold">Acervo de referência</p>
            <p className="text-apoio">
              64,85 km² · {resumo?.total_setores_risco ?? 79} setores SGB · 175,3 km de drenagem
            </p>
            <div className="flex gap-4">
              <button onClick={() => abrir('GERAL')} className={ELO}>
                Ver setores
              </button>
              <button onClick={() => abrir('DATAHUB')} className={ELO}>
                Baixar dados
              </button>
            </div>
          </div>
        </section>
      )}

      <div className="md:hidden px-4.5 pb-3.5 flex gap-5">
        <button onClick={() => abrir('TELEGRAM')} className={ELO}>Canal no Telegram</button>
        <button onClick={emitirBoletim} className={ELO}>Boletim em PDF</button>
      </div>
    </aside>
  );
}
