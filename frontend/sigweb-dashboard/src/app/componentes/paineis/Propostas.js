"use client";

import { useEffect, useState } from 'react';
import { numeroBR } from '../../lib/formatar';

const CORES_CLASSE = {
  baixo: '#cdb9de',
  intermediário: '#9f7dbd',
  elevado: '#6f4796',
};
const COR_SEM_NOTA = '#c4c8c0';

/** Propostas de mitigação a partir do IVA por microbacia (analysis/19_iva_mindu.py) */
export default function Propostas({ sugestaoAtiva = null, aoEscolherSugestao = () => {} }) {
  const [resumo, setResumo] = useState(null);
  const [falhou, setFalhou] = useState(false);

  useEffect(() => {
    fetch('/data/iva_resumo.json')
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(r.status))))
      .then(setResumo)
      .catch(() => setFalhou(true));
  }, []);

  if (!resumo) return <p role="status" className="px-5 py-4">{falhou ? 'Não foi possível carregar o resultado.' : 'Carregando o resultado.'}</p>;

  const { unidades, classes, sugestoes, sensibilidade } = resumo;
  const maior = Math.max(1, ...Object.values(classes));
  const semNota = unidades.total - unidades.com_nota;

  return (
    <div className="px-5 py-4 overflow-y-auto space-y-5 flex-1">
      <p className="border-l-4 border-[#6f4796] bg-[#f3eef7] px-3 py-2">
        <b className="font-semibold">Resultado exploratório.</b> As diretrizes apresentadas constituem hipóteses técnicas para verificação em campo; não derivam do artigo de referência nem substituem projetos de engenharia.
      </p>

      <div>
        <h3 className="text-lg font-semibold">Índice de Vulnerabilidade Ambiental (IVA)</h3>
        <p className="mt-1">
          Integra déficit de cobertura vegetal (NDVI), proximidade à rede de drenagem e declividade do terreno. {numeroBR(unidades.com_nota)} das {numeroBR(unidades.total)} microbacias obtiveram classificação.
        </p>
        <p className="mt-1 font-semibold">Selecione uma microbacia no mapa para consultar seus indicadores e diretrizes de verificação em campo.</p>
      </div>

      <div className="space-y-2">
        <table className="w-full">
          <caption className="text-left text-suave pb-1">Distribuição de microbacias por classe</caption>
          <tbody>
            {Object.entries(classes).map(([nome, total]) => {
              const cor = CORES_CLASSE[nome] || COR_SEM_NOTA;
              return (
                <tr key={nome}>
                  <th scope="row" className="text-left font-medium py-1 pr-3 whitespace-nowrap capitalize">
                    <span className="inline-flex items-center gap-2">
                      <span
                        className="inline-block w-3 h-3 shrink-0 border border-[#6b6472]"
                        style={{ background: cor }}
                        aria-hidden="true"
                      />
                      {nome}
                    </span>
                  </th>
                  <td className="w-full">
                    {total > 0 && (
                      <span
                        className="block h-4 border border-[#6b6472]"
                        style={{ width: `${(100 * total) / maior}%`, background: cor }}
                      />
                    )}
                  </td>
                  <td className="text-right pl-3">{numeroBR(total)}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
        {semNota > 0 && (
          <p className="text-suave flex items-start gap-2">
            <span
              className="inline-block w-3 h-3 mt-1 shrink-0 border border-[#6b6472]"
              style={{ background: COR_SEM_NOTA }}
              aria-hidden="true"
            />
            <span>
              {numeroBR(semNota)} microbacias permanecem sem classificação por apresentarem área inferior a 1 ha ou cobertura válida de relevo e imagem abaixo de 80%.
            </span>
          </p>
        )}
      </div>

      <div className="space-y-2">
        <div className="flex items-baseline justify-between gap-2">
          <p className="text-suave">Diretrizes de mitigação sugeridas por microbacia</p>
          {sugestaoAtiva && (
            <button
              type="button"
              onClick={() => aoEscolherSugestao(null)}
              className="text-sm font-semibold text-[#3f1a63] underline cursor-pointer shrink-0"
            >
              Limpar destaque
            </button>
          )}
        </div>
        <p className="text-sm text-suave">Selecione uma diretriz para destacar as microbacias correspondentes no mapa.</p>
        <ul className="border-y border-borda divide-y divide-borda">
          {sugestoes.map((s) => {
            const ativa = sugestaoAtiva === s.texto;
            return (
              <li key={s.texto}>
                <button
                  type="button"
                  aria-pressed={ativa}
                  onClick={() => aoEscolherSugestao(ativa ? null : s.texto)}
                  className={`w-full text-left py-2 px-2 flex items-start justify-between gap-3 cursor-pointer transition-colors ${
                    ativa
                      ? 'border-l-4 border-[#6f4796] bg-[#ede4f4] text-[#3f1a63]'
                      : 'border-l-4 border-transparent hover:bg-[#f3eef7]'
                  }`}
                >
                  <span className={ativa ? 'font-semibold' : 'font-medium'}>
                    {s.texto}
                    {ativa && <span className="block text-sm font-normal text-[#3f1a63] mt-0.5">Destacadas no mapa — selecione novamente para exibir todas</span>}
                  </span>
                  <span className="text-right shrink-0 font-semibold">{numeroBR(s.unidades)}</span>
                </button>
              </li>
            );
          })}
        </ul>
      </div>
      <p className="text-suave">
        Cada microbacia é incluída quando o respectivo indicador situa-se no tercil superior da própria sub-bacia, configurando critério comparativo interno e não um limiar absoluto de gravidade.
      </p>

      <details className="border-t border-borda pt-3 text-suave">
        <summary className="cursor-pointer font-semibold text-texto">Método, dados e limitações</summary>
        <ul className="mt-2 list-disc pl-5 space-y-1">
          <li>Método: {resumo.referencia_metodo}. Os cálculos empregam os dados deste projeto, e não os valores publicados no artigo.</li>
          <li>O IVA resulta da média aritmética de três indicadores normalizados (0 a 1): fração da área com NDVI inferior a 0,30, fração situada a até 100 m da rede de drenagem e declividade média dividida por 45%.</li>
          <li>Adaptações em relação ao artigo: utilização de imagem Sentinel-2 (10 m) e emprego direto do modelo digital de elevação, sem interpolação de curvas de nível.</li>
          <li>Valores reduzidos de NDVI não equivalem necessariamente à impermeabilização do solo; a faixa de 100 m não delimita APP nem área inundável.</li>
          <li>A classificação permanece estável sob todas as ponderações testadas em {numeroBR(resumo.classe_estavel)} microbacias.</li>
          {sensibilidade.map((s) => (
            <li key={s.pesos}>Ponderação {s.pesos}: {s.mudanca_pct.toLocaleString('pt-BR')}% das microbacias alteram de classe.</li>
          ))}
          <li>O estudo não contempla análise pedológica nem recomendação de espécies vegetais.</li>
          {resumo.fontes.map((f) => <li key={f}>Fonte: {f}.</li>)}
        </ul>
      </details>
    </div>
  );
}
