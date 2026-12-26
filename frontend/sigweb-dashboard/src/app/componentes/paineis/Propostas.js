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
        <b className="font-semibold">Resultado exploratório.</b> As sugestões são hipóteses do projeto para verificar em campo. Não vêm do artigo e não são projeto de obra.
      </p>

      <div>
        <h3 className="text-lg font-semibold">Índice de Vulnerabilidade Ambiental (IVA)</h3>
        <p className="mt-1">
          Junta pouca vegetação, proximidade do igarapé e declividade. {numeroBR(unidades.com_nota)} das {numeroBR(unidades.total)} microbacias têm nota.
        </p>
        <p className="mt-1 font-semibold">Toque em uma microbacia no mapa para ver o que verificar.</p>
      </div>

      <div className="space-y-2">
        <table className="w-full">
          <caption className="text-left text-slate-700 pb-1">Microbacias por classe</caption>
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
          <p className="text-slate-700 flex items-start gap-2">
            <span
              className="inline-block w-3 h-3 mt-1 shrink-0 border border-[#6b6472]"
              style={{ background: COR_SEM_NOTA }}
              aria-hidden="true"
            />
            <span>
              {numeroBR(semNota)} microbacias ficam sem nota por terem menos de 1 ha ou menos de 80% de cobertura válida de relevo e imagem.
            </span>
          </p>
        )}
      </div>

      <div className="space-y-2">
        <div className="flex items-baseline justify-between gap-2">
          <p className="text-slate-700">O que verificar, e em quantas microbacias</p>
          {sugestaoAtiva && (
            <button
              type="button"
              onClick={() => aoEscolherSugestao(null)}
              className="text-xs font-semibold text-[#3f1a63] underline cursor-pointer shrink-0"
            >
              Limpar destaque
            </button>
          )}
        </div>
        <p className="text-xs text-slate-600">Clique em uma sugestão para destacar as microbacias no mapa.</p>
        <ul className="border-y border-slate-200 divide-y divide-slate-200">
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
                    {ativa && <span className="block text-xs font-normal text-[#3f1a63] mt-0.5">Destacadas no mapa — clique novamente para mostrar todas</span>}
                  </span>
                  <span className="text-right shrink-0 font-semibold">{numeroBR(s.unidades)}</span>
                </button>
              </li>
            );
          })}
        </ul>
      </div>
      <p className="text-slate-700">
        Uma microbacia entra quando o componente está no terço mais alto da própria bacia. É uma comparação entre elas, não um limite de gravidade.
      </p>

      <details className="border-t border-slate-300 pt-3 text-slate-700">
        <summary className="cursor-pointer font-semibold text-black">Método, dados e limites</summary>
        <ul className="mt-2 list-disc pl-5 space-y-1">
          <li>Método: {resumo.referencia_metodo}. O cálculo usa os dados do projeto, não os valores publicados.</li>
          <li>IVA é a média de três partes de 0 a 1: área com NDVI abaixo de 0,30, área a até 100 m da drenagem e declividade dividida por 45%.</li>
          <li>Diferenças para o artigo: imagem Sentinel-2 (10 m) e relevo usado direto do modelo de elevação, sem curvas de nível.</li>
          <li>NDVI baixo não é o mesmo que solo impermeável. A faixa de 100 m não delimita APP nem área de inundação.</li>
          <li>A classe é a mesma com todos os pesos testados em {numeroBR(resumo.classe_estavel)} microbacias.</li>
          {sensibilidade.map((s) => (
            <li key={s.pesos}>Pesos {s.pesos}: {s.mudanca_pct.toLocaleString('pt-BR')}% das microbacias mudam de classe.</li>
          ))}
          <li>Não faz análise de solo nem indica espécies.</li>
          {resumo.fontes.map((f) => <li key={f}>Fonte: {f}.</li>)}
        </ul>
      </details>
    </div>
  );
}
