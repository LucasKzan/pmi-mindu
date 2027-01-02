"use client";

import { useState } from 'react';
import { comUnidade, diaEHora, horaCurta, limparTextoSgb, numeroBR, plural } from '../lib/formatar';
import Icone from './Icone';

const NIVEIS = {
  red: ['Emergência', 'alerta', 'bg-emerg-fundo text-texto'],
  amber: ['Alerta', 'alerta', 'bg-alerta-fundo text-texto'],
  emerald: ['Monitoramento', 'ok', 'bg-topo text-topo-texto'],
  slate: ['Dados incompletos', 'duvida', 'bg-realce text-texto'],
};
const MOSTRAR = 5;
const ELO = 'text-suave text-[0.94rem] underline underline-offset-3 py-1.5 cursor-pointer hover:text-texto';

const temAgua = (s) => /enchente|inunda|alaga/i.test(s.tipologia_principal);
const nomeCurto = (local) => local.split(' - ')[0].split('. ')[0];

/** Uma frase: por que a situação está neste nível */
function porque(situacao, chuva, emSimulacao) {
  if (emSimulacao) return 'Resultado do cenário simulado.';
  const g = situacao.gatilhos_ativos ?? [];
  if (g.includes('chuva_1h_mm')) return `Precipitação intensa registrada em ${chuva?.estacao_1h}.`;
  if (g.includes('chuva_24h_mm')) return `Precipitação acumulada elevada (24 h) em ${chuva?.estacao_24h}.`;
  if (g.includes('cota_rio_m')) return 'Rio Negro acima da cota de inundação.';
  if (situacao.chuva_1h_mm == null) return 'Ausência de medição pluviométrica no momento. Emergências: Defesa Civil (199).';
  if (situacao.cota_rio_negro_m == null) return 'Ausência de leitura fluviométrica do Rio Negro no momento. Emergências: Defesa Civil (199).';
  return 'Nenhum limiar operacional de alerta foi atingido.';
}

const tendencia = (v) => (v == null ? '' : v >= 0.01 ? 'subindo' : v <= -0.01 ? 'descendo' : 'estável');

const SEM_DADO = 'sem dado agora';
const corDoValor = (v, limiar) => (!limiar || v == null || v < limiar.alerta ? '' : v >= limiar.emergencia ? 'text-emerg' : 'text-alerta');

// Trecho da régua do Porto de Manaus que cabe no desenho: da seca de 2024 (12,11 m) à cheia de 2021 (30,02 m)
const REGUA = { min: 12, max: 31, topo: 6, base: 226 };
const yDaCota = (m) => REGUA.base - ((Math.min(Math.max(m, REGUA.min), REGUA.max) - REGUA.min) / (REGUA.max - REGUA.min)) * (REGUA.base - REGUA.topo);

/** O nível do Rio Negro na régua, com as cotas de inundação do SGB */
function ReguaDoRio({ cota, limiar, sentido }) {
  const y = cota == null ? null : yDaCota(cota);
  // O número acompanha a água, mas para antes de encostar nos nomes das cotas
  const yTexto = y == null ? 120 : Math.min(Math.max(y, 86), 200);
  const marcas = limiar ? [[limiar.emergencia, 'severa', 'emerg'], [limiar.alerta, 'inundação', 'alerta']] : [];
  const cores = { emerg: ['stroke-emerg', 'fill-emerg'], alerta: ['stroke-alerta', 'fill-alerta'] };
  return (
    <svg
      viewBox="0 0 150 232"
      role="img"
      aria-label={`Rio Negro: ${cota == null ? SEM_DADO : comUnidade(cota, ' m')}${sentido && `, ${sentido}`}.${limiar ? ` Inundação a partir de ${comUnidade(limiar.alerta, ' m')}, severa a partir de ${comUnidade(limiar.emergencia, ' m')}.` : ''}`}
      className="w-[9.375rem] h-[14.5rem] shrink-0"
    >
      <rect x="1" y={REGUA.topo} width="40" height={REGUA.base - REGUA.topo} className="fill-campo" />
      {y != null && <rect x="1" y={y} width="40" height={REGUA.base - y} className="fill-chuva" />}
      {Array.from({ length: REGUA.max - REGUA.min - 1 }, (_, i) => REGUA.min + 1 + i).map((m) => {
        const naAgua = y != null && yDaCota(m) > y;
        return (
          <g key={m}>
            <path d={`M1 ${yDaCota(m)}h${m % 5 ? 7 : 13}`} className={naAgua ? 'stroke-campo' : 'stroke-suave'} />
            {m % 5 === 0 && (y == null || Math.abs(yDaCota(m) - y) > 7) && (
              <text x="18" y={yDaCota(m) + 4} fontSize="12" className={naAgua ? 'fill-campo' : 'fill-suave'}>{m}</text>
            )}
          </g>
        );
      })}
      <rect x="1" y={REGUA.topo} width="40" height={REGUA.base - REGUA.topo} fill="none" className="stroke-borda" />
      {marcas.map(([m, nome, cor]) => (
        <g key={nome}>
          <path d={`M1 ${yDaCota(m)}h40`} strokeWidth="6" className="stroke-campo" />
          <path d={`M1 ${yDaCota(m)}h47`} strokeWidth="2" className={cores[cor][0]} />
          <text x="51" y={yDaCota(m) + (cor === 'emerg' ? 1 : 8)} fontSize="13" fontWeight="600" className={cores[cor][1]}>
            {numeroBR(m)} {nome}
          </text>
        </g>
      ))}
      {y != null && <path d={`M41 ${y}L50 ${yTexto}`} strokeWidth="2" className="stroke-chuva" />}
      <text x="54" y={yTexto + 8} fontSize={y == null ? 14 : 22} fontWeight={y == null ? 400 : 700} className={y == null ? 'fill-suave' : 'fill-texto'}>
        {y == null ? 'sem dado' : comUnidade(cota, ' m')}
      </text>
      {sentido && <text x="54" y={yTexto + 25} fontSize="14" className="fill-suave">{sentido}</text>}
    </svg>
  );
}

/** Quanto falta para a cota de inundação, ou quanto já passou dela */
function distancia(cota, limiar) {
  if (cota == null || !limiar) return '';
  const severa = cota >= limiar.emergencia;
  const d = Math.round((cota - (severa ? limiar.emergencia : limiar.alerta)) * 100) / 100;
  const nome = severa ? 'inundação severa' : 'inundação';
  return d === 0 ? `Na cota de ${nome}` : `${comUnidade(Math.abs(d), ' m')} ${d < 0 ? 'abaixo' : 'acima'} da cota de ${nome}`;
}

/** Chuva medida: a barra vai de zero ao limiar de emergência, com um traço no de alerta */
function Chuva({ nome, valor, limiar }) {
  return (
    <div>
      <dt className="text-[0.94rem] text-suave">{nome}</dt>
      <dd>
        {valor == null ? <span className="text-suave">{SEM_DADO}</span> : <b className={`text-[1.4rem] leading-tight font-semibold ${corDoValor(valor, limiar)}`}>{comUnidade(valor, ' mm')}</b>}
        {limiar && valor != null && (
          <span aria-hidden="true" className="relative block h-2 my-1 bg-realce">
            <span className="absolute inset-y-0 left-0 bg-chuva" style={{ width: `${Math.min(100, (valor / limiar.emergencia) * 100)}%` }} />
            <span className="absolute -inset-y-0.5 w-0.5 bg-alerta ring-1 ring-campo" style={{ left: `${(limiar.alerta / limiar.emergencia) * 100}%` }} />
          </span>
        )}
        {limiar && <small className="block text-sm text-suave">alerta em {comUnidade(limiar.alerta, ' mm')}</small>}
      </dd>
    </div>
  );
}

function Linha({ nome, className = '', children }) {
  return (
    <div className={`flex items-baseline justify-between gap-3 py-0.5 ${className}`}>
      <dt className="text-suave">{nome}</dt>
      <dd className="font-semibold text-right">{children}</dd>
    </div>
  );
}

function Grupo({ grau, setores, setorAberto, abrirSetor, verLaudo }) {
  if (!setores.length) return null;
  return (
    <>
      <h3 className={`flex justify-between text-[0.94rem] font-semibold mt-3 mb-0.5 ${grau === 'Muito alto' ? 'text-emerg' : 'text-alerta'}`}>
        Risco {grau.toLowerCase()}
        <span className="text-suave font-medium">pessoas</span>
      </h3>
      <ol className="-mx-4.5">
        {setores.map((s) => {
          const aberto = setorAberto === s.cod_setor;
          return (
            <li key={s.cod_setor} className={`border-l-4 ${aberto ? 'bg-realce border-acao' : 'border-transparent'}`}>
              <button
                onClick={() => abrirSetor(aberto ? null : s)}
                aria-expanded={aberto}
                className="w-full flex gap-3 pl-3.5 pr-4.5 py-1.5 text-left cursor-pointer hover:bg-realce"
              >
                <strong className={`flex-1 min-w-0 font-semibold ${aberto ? '' : 'truncate'}`}>{nomeCurto(limparTextoSgb(s.local))}</strong>
                <span>{numeroBR(s.pessoas)}</span>
              </button>
              {aberto && (
                <div className="pl-3.5 pr-4.5 pb-2.5 space-y-1">
                  <p className="text-suave">
                    <span className="capitalize">{limparTextoSgb(s.bairro).toLowerCase()}</span>, {s.tipologia_principal.toLowerCase()}, {plural(s.edificacoes, 'edificação', 'edificações')}.
                  </p>
                  <p>{temAgua(s) ? 'Verificar bueiros e travessias do igarapé.' : 'Vistoriar encosta e moradias.'}</p>
                  <button onClick={() => verLaudo(s)} className={ELO}>
                    Consultar laudo técnico (SGB)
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
  ultimaDoRio,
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
  abrirReferencias,
  emitirBoletim,
}) {
  const [todos, setTodos] = useState(false);
  const [nome, icone, cor] = NIVEIS[situacao?.cor_alerta] ?? [falhou ? 'Sem conexão' : 'Carregando', 'duvida', 'bg-realce text-texto'];
  const limiares = situacao?.limiares;
  const visiveis = todos ? setores : setores.slice(0, MOSTRAR);
  const doGrau = (grau) => visiveis.filter((s) => (s.grau_risco.toLowerCase() === 'muito alto') === (grau === 'Muito alto'));
  const comum = { setorAberto, abrirSetor, verLaudo };
  const situacaoAr = { red: 'Crítico', amber: 'Moderado', green: 'Bom' }[ar?.online ? ar.cor : ''];

  return (
    <aside className="md:w-[21.25rem] md:shrink-0 md:border-l md:overflow-y-auto bg-painel border-borda [scrollbar-width:thin]">
      <section className={`px-4.5 py-3.5 ${cor}`}>
        <h2 className="text-[0.94rem] font-medium">Situação Atual</h2>
        <p className="flex items-center gap-2.5 text-[1.75rem] leading-tight font-bold">
          <Icone nome={icone} />
          {nome}
        </p>
        {situacao && <p className="mt-1">{porque(situacao, chuva, emSimulacao)}</p>}
      </section>

      <section className="px-4.5 py-3.5">
        {situacao && (
          <>
            <div className="flex gap-3">
              <ReguaDoRio cota={situacao.cota_rio_negro_m} limiar={limiares?.cota_rio_m} sentido={emSimulacao || situacao.cota_rio_negro_m == null ? '' : tendencia(ana?.variacao_24h_m)} />
              <div className="flex-1 min-w-0 flex flex-col justify-between gap-3">
                <div>
                  <h3 className="font-semibold">Rio Negro</h3>
                  <p className="text-sm text-suave">{distancia(situacao.cota_rio_negro_m, limiares?.cota_rio_m)}</p>
                  {situacao.cota_rio_negro_m == null && ultimaDoRio && !emSimulacao && (
                    <p className="text-xs text-suave">
                      Última: {comUnidade(ultimaDoRio.cota_m, ' m')}, em {diaEHora(ultimaDoRio.data_leitura)}. ANA fora do ar.
                    </p>
                  )}
                </div>
                <dl className="space-y-2.5">
                  <Chuva nome="Chuva em 1 h" valor={situacao.chuva_1h_mm} limiar={limiares?.chuva_1h_mm} />
                  <Chuva nome="Chuva em 24 h" valor={situacao.chuva_24h_mm} limiar={limiares?.chuva_24h_mm} />
                </dl>
              </div>
            </div>
            <dl className="mt-2.5">
              <Linha nome="Previsão para 24 h">
                {meteo?.previsao_24h_mm == null ? <span className="font-normal text-suave">{SEM_DADO}</span> : <span className="text-chuva">{comUnidade(meteo.previsao_24h_mm, ' mm')}</span>}
              </Linha>
            </dl>
            {limiares && <p className="mt-1 text-sm text-suave">Cotas do rio: SGB. Limiares de chuva: critério exploratório do projeto.</p>}
          </>
        )}
        <button onClick={() => abrir('FONTES')} className={ELO}>
          {falhou ? rotuloStatus : chuva?.ultima_leitura && !emSimulacao ? `Chuva medida às ${horaCurta(chuva.ultima_leitura)}. Fontes` : 'Fontes e horários de atualização'}
        </button>
      </section>

      <section className="px-4.5 py-3.5 border-t border-borda">
        <h2 className="text-lg font-semibold text-suave">Setores Prioritários em Atenção</h2>
        {setores.length ? (
          <>
            <Grupo grau="Muito alto" setores={doGrau('Muito alto')} {...comum} />
            <Grupo grau="Alto" setores={doGrau('Alto')} {...comum} />
            {setores.length > MOSTRAR && (
              <button onClick={() => setTodos(!todos)} className={ELO}>
                {todos ? `Exibir apenas os ${MOSTRAR} primeiros` : `Exibir todos os ${setores.length} setores`}
              </button>
            )}
          </>
        ) : (
          <p className="text-suave mt-1.5">{!situacao && !falhou
              ? 'Carregando informações.'
              : !situacao || situacao.cor_alerta === 'slate'
              ? 'Dados insuficientes para elencar setores prioritários.'
              : situacao.gatilhos_ativos?.includes('cota_rio_m')
                ? 'Nenhum setor em atenção por precipitação. A cota do rio não permite identificar os setores atingidos. Emergências: Defesa Civil (199).'
                : 'Nenhum setor em atenção por precipitação.'}</p>
        )}
        {situacao?.referencia_cheia_2021 && (
          <p className="mt-3">
            Na cheia histórica de 2021, com o rio em {comUnidade(situacao.referencia_cheia_2021.cota_cheia_m, ' m')}, a água alcançou parte da {situacao.referencia_cheia_2021.local}. Trata-se de registro pretérito, não de previsão.{' '}
            <a href={situacao.referencia_cheia_2021.fonte_url} target="_blank" rel="noreferrer" className={ELO}>
              Mancha do SGB
            </a>
          </p>
        )}
      </section>

      {!setores.length && !emSimulacao && (
        <section className="px-4.5 py-3.5 border-t border-borda">
          <h2 className="text-lg font-semibold text-suave mb-1">Panorama da bacia</h2>
          {/* Em tela larga a barra superior já mostra temperatura e ar; sem temperatura ela não mostra nenhum dos dois */}
          <dl>
            {meteo?.temperatura_c != null && <Linha nome="Temperatura (modelo)" className="lg:hidden">{comUnidade(meteo.temperatura_c, ' °C')}</Linha>}
            {situacaoAr && (
              <Linha nome="Ar (modelo)" className={meteo?.temperatura_c != null ? 'lg:hidden' : ''}>
                {situacaoAr}
                {ar.pm2_5 != null && <small className="block text-sm font-normal text-suave whitespace-nowrap">PM2.5: {comUnidade(ar.pm2_5, ' µg/m³')}</small>}
              </Linha>
            )}
            <Linha nome="Relatos no mapa">{numeroBR(relatosCount)}</Linha>
            <Linha nome="Setores de risco (SGB)">{resumo?.total_setores_risco ?? 79}</Linha>
            <Linha nome="Área da bacia">64,85 km²</Linha>
            <Linha nome="Drenagem">175,3 km</Linha>
          </dl>
          <button onClick={() => abrir('CIDADAO')} className="md:hidden w-full mt-2.5 py-2 rounded bg-acao text-topo-texto font-semibold cursor-pointer hover:bg-topo">
            Relatar alagamento
          </button>
          <div className="flex flex-wrap gap-x-4 gap-y-0 mt-1">
            <button onClick={() => abrir('GERAL')} className={ELO}>
              Ver setores
            </button>
            <button onClick={() => abrir('DATAHUB')} className={ELO}>
              Baixar dados
            </button>
            {abrirReferencias && (
              <button onClick={abrirReferencias} className={ELO}>
                Referências científicas
              </button>
            )}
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
