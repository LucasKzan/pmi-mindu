"use client";

import { useEffect, useState } from 'react';
import { numeroBR } from '../../lib/formatar';

/** Propostas de mitigação a partir do IVA por microbacia (analysis/19_iva_mindu.py) */
export default function Propostas() {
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

      <table className="w-full">
        <caption className="text-left text-slate-700 pb-1">Microbacias por classe</caption>
        <tbody>
          {Object.entries(classes).map(([nome, total]) => (
            <tr key={nome}>
              <th scope="row" className="text-left font-medium py-1 capitalize">{nome}</th>
              <td className="text-right">{numeroBR(total)}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <table className="w-full">
        <caption className="text-left text-slate-700 pb-1">O que verificar, e em quantas microbacias</caption>
        <tbody>
          {sugestoes.map((s) => (
            <tr key={s.texto} className="border-t border-slate-200">
              <th scope="row" className="text-left font-medium py-1 pr-3">{s.texto}</th>
              <td className="text-right align-top py-1">{numeroBR(s.unidades)}</td>
            </tr>
          ))}
        </tbody>
      </table>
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
