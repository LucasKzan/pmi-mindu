"use client";

import { useState } from 'react';
import { BASES_E_NORMAS, ESTUDOS_MINDU, PUBLICACOES_AUTORA, REFERENCIAS_METODO } from '../lib/referencias';
import Icone from './Icone';

const TOPICOS = [
  ['Situação', 'Apresenta o panorama atual da sub-bacia e os setores prioritários em atenção. A seleção de um setor direciona o mapa ao polígono correspondente; os indicadores superiores alternam os destaques cartográficos.'],
  ['Critério de priorização', 'Integra os setores do SGB cujo limiar pluviométrico foi atingido, considerando a maior precipitação registrada na sub-bacia. A cota do Rio Negro é exibida como referência de jusante (cotas do SGB), sem associar setores específicos. A ordenação prioriza o grau de risco e, em seguida, a população estimada — critério exploratório do projeto.'],
  ['Chuva por hora', 'As barras sólidas indicam precipitação medida pelo CEMADEN; as barras hachuradas representam previsão de modelo numérico. A estação pluviométrica pode ser selecionada no cabeçalho do gráfico ou no mapa (posições aproximadas).'],
  ['Simulador', 'Permite ajustar a cota do Rio Negro e a precipitação para avaliar quais setores entrariam em atenção. Uma faixa superior identifica continuamente o caráter simulado do cenário.'],
  ['Modelos', 'Reúne quatro módulos exploratórios: Exposição (proporção de domicílios em área de inundação por setor censitário), Deslizamento (suscetibilidade relativa das encostas em cinco classes), Propostas (Índice de Vulnerabilidade Ambiental por microbacia) e Vazões (teste experimental HEC-HMS sem calibração). Não substituem avaliação de risco individual nem previsão oficial.'],
  ['Relevo 3D', 'Representa tridimensionalmente o escoamento superficial preferencial (direção e acumulação de fluxo sobre o modelo ANADEM 30 m). Não constitui simulação de inundação nem estimativa de profundidade.'],
  ['Dados', 'Disponibiliza a extração das bases cartográficas e dos três modelos exploratórios em CSV, GeoJSON, Shapefile, GeoPackage ou KML, acompanhados de metadados de origem, data de cálculo e natureza do dado.'],
  ['Registro de ocorrência', 'Permite indicar a localização no mapa e descrever a situação observada. A publicação ocorre exclusivamente após curadoria técnica; o envio de fotografias é realizado pelo bot no Telegram.'],
];

function ListaReferencias({ titulo, subtitulo, itens }) {
  return (
    <section className="space-y-2.5">
      <div>
        <h3 className="text-base font-semibold text-texto">{titulo}</h3>
        {subtitulo && <p className="text-sm text-suave">{subtitulo}</p>}
      </div>
      <ul className="space-y-2.5">
        {itens.map((item) => (
          <li key={item.id} className="bg-campo border border-borda rounded px-3.5 py-2.5 text-sm space-y-1">
            <p className="text-texto leading-relaxed">{item.citacao}</p>
            {(item.aplicacao || item.url) && (
              <p className="text-suave flex flex-wrap items-baseline gap-x-3 gap-y-1">
                {item.aplicacao && <span>{item.aplicacao}</span>}
                {item.url && (
                  <a
                    href={item.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="font-semibold text-acao underline underline-offset-2 hover:text-topo shrink-0"
                  >
                    {item.rotuloLink || 'Acessar fonte'} ↗
                  </a>
                )}
              </p>
            )}
          </li>
        ))}
      </ul>
    </section>
  );
}

/** Modal de documentação integrada: Guia de Uso e Embasamento Científico / Publicações */
export default function GuiaRapido({ aoFechar, abaInicial = 'guia' }) {
  const [aba, setAba] = useState(abaInicial);

  return (
    <div className="fixed inset-0 z-50 bg-black/60 flex items-center justify-center p-4" onClick={aoFechar}>
      <div
        role="dialog"
        aria-modal="true"
        aria-label="Guia e Embasamento Científico"
        className="w-full max-w-3xl max-h-[90dvh] flex flex-col bg-painel text-texto border-l-4 border-acao rounded-r shadow-2xl overflow-hidden"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="px-6 pt-5 pb-0 border-b border-borda shrink-0">
          <div className="flex items-center justify-between gap-4">
            <div>
              <h2 className="text-xl font-semibold">Guia &amp; Embasamento Científico</h2>
              <p className="text-sm text-suave">Documentação operacional, produção científica e referenciais do SIGWEB Mindu</p>
            </div>
            <button autoFocus onClick={aoFechar} className="flex items-center gap-1.5 border border-suave rounded px-3 py-1 cursor-pointer hover:bg-realce shrink-0">
              <Icone nome="fechar" className="w-4 h-4" />
              Fechar
            </button>
          </div>

          <div role="tablist" aria-label="Seções do Guia" className="flex flex-wrap gap-6 mt-3">
            {[
              ['referencias', 'Embasamento Científico'],
              ['guia', 'Guia de Uso'],
            ].map(([id, rotulo]) => {
              const ativa = aba === id;
              return (
                <button
                  key={id}
                  id={`tab-${id}`}
                  type="button"
                  role="tab"
                  aria-selected={ativa}
                  aria-controls={`painel-${id}`}
                  onClick={() => setAba(id)}
                  className={`pb-2 border-b-3 text-sm cursor-pointer transition-colors ${
                    ativa ? 'border-acao text-texto font-semibold' : 'border-transparent text-suave hover:text-texto'
                  }`}
                >
                  {rotulo}
                </button>
              );
            })}
          </div>
        </div>

        <div className="flex-1 overflow-y-auto px-6 py-5 [scrollbar-width:thin]">
          {aba === 'referencias' ? (
            <div id="painel-referencias" role="tabpanel" aria-labelledby="tab-referencias" className="space-y-6">
              <section aria-labelledby="titulo-producao-autoral" className="space-y-2.5">
                <div>
                  <h3 id="titulo-producao-autoral" className="text-base font-semibold text-texto">
                    Produção Científica dos Autores
                  </h3>
                  <p className="text-sm text-suave">
                    Publicações vinculadas diretamente à pesquisa e aplicadas à arquitetura analítica desta plataforma.
                  </p>
                </div>

                {PUBLICACOES_AUTORA.map((pub) => (
                  <article key={pub.id} className="bg-campo border-2 border-acao rounded px-4 py-3.5 space-y-2">
                    <span className="inline-block bg-acao text-white text-xs font-semibold px-2.5 py-0.5 rounded">
                      {pub.selo}
                    </span>
                    <div className="flex items-start gap-3">
                      {pub.url && (
                        <a
                          href={pub.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          title="Ler o artigo"
                          aria-label="Ler o artigo, abre em nova aba"
                          className="shrink-0 flex flex-col items-center gap-0.5 rounded border border-acao px-2.5 py-2 text-xs font-semibold text-acao hover:bg-realce"
                        >
                          <Icone nome="artigo" className="w-8 h-8" />
                          Ler
                        </a>
                      )}
                      <p className="text-sm font-medium text-texto leading-relaxed">{pub.citacao}</p>
                    </div>
                    <p className="text-sm text-suave leading-relaxed">
                      <b className="font-semibold text-texto">Reconhecimento:</b> {pub.premiacao}
                    </p>
                    <p className="text-sm text-suave leading-relaxed">
                      <b className="font-semibold text-texto">Aplicação no SIGWEB:</b> {pub.contribuicao}
                    </p>
                    {pub.url && (
                      <a
                        href={pub.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-1 text-sm font-semibold text-acao underline underline-offset-2 hover:text-topo"
                      >
                        {pub.rotuloLink || 'Acessar publicação'} ↗
                      </a>
                    )}
                  </article>
                ))}
              </section>

              <ListaReferencias
                titulo="Fundamentação Metodológica"
                subtitulo="Artigos revisados por pares e manuais técnicos que embasam o HAND, o relevo e a modelagem exploratória."
                itens={REFERENCIAS_METODO}
              />

              <ListaReferencias
                titulo="Estudos sobre a Sub-Bacia do Mindu e Referências Aplicadas"
                subtitulo="Pesquisas regionais, diagnósticos municipais e dissertações correlatas."
                itens={ESTUDOS_MINDU}
              />

              <ListaReferencias
                titulo="Bases Oficiais e Normas Técnicas"
                subtitulo="Órgãos produtores, acervos geoespaciais e padrões internacionais adotados."
                itens={BASES_E_NORMAS}
              />
            </div>
          ) : (
            <div id="painel-guia" role="tabpanel" aria-labelledby="tab-guia" className="space-y-4">
              <p className="text-sm bg-campo border border-borda rounded px-3.5 py-2.5 text-suave">
                Consulte os artigos científicos, o artigo premiado no TCE-AM e as normas técnicas na aba{' '}
                <button
                  type="button"
                  onClick={() => setAba('referencias')}
                  className="font-semibold text-acao underline underline-offset-2 cursor-pointer hover:text-topo"
                >
                  Embasamento Científico
                </button>.
              </p>
              <dl className="space-y-3">
                {TOPICOS.map(([titulo, texto]) => (
                  <div key={titulo}>
                    <dt className="font-semibold">{titulo}</dt>
                    <dd className="text-suave text-sm leading-relaxed">{texto}</dd>
                  </div>
                ))}
              </dl>
            </div>
          )}
        </div>

        <div className="px-6 py-3 border-t border-borda bg-faixa shrink-0 flex flex-wrap items-center justify-between gap-2 text-sm text-suave">
          <span>Ferramenta de apoio à decisão e à pesquisa. Alertas oficiais: Defesa Civil (199).</span>
          <span>SIGWEB 2.0 · Adrielly Amaral &amp; Lucas Kzan</span>
        </div>
      </div>
    </div>
  );
}
