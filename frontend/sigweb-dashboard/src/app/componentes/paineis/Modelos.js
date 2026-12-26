"use client";

import { useEffect, useState } from 'react';
import { numeroBR } from '../../lib/formatar';

const CORES = ['#f3eef7', '#cdb9de', '#9f7dbd', '#6f4796', '#3f1a63'];

/** Modelos exploratórios: hoje, a exposição à inundação por setor do censo */
export default function Modelos() {
  const [resumo, setResumo] = useState(null);
  const [falhou, setFalhou] = useState(false);

  useEffect(() => {
    fetch('/data/agrupamentos_resumo.json')
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(r.status))))
      .then(setResumo)
      .catch(() => setFalhou(true));
  }, []);

  if (!resumo) return <p role="status" className="px-5 py-4">{falhou ? 'Não foi possível carregar o resultado.' : 'Carregando o resultado.'}</p>;

  const { domicilios, setores, faixas, metodo, moran_global: moran, classes } = resumo;
  const pct = ((100 * domicilios.expostos) / domicilios.total).toLocaleString('pt-BR', { maximumFractionDigits: 1 });
  const maior = Math.max(...faixas.map((f) => f.setores));
  const significativos = (classes['concentração alta']?.setores ?? 0) + (classes['concentração baixa']?.setores ?? 0);

  return (
    <div className="px-5 py-4 overflow-y-auto space-y-5 flex-1">
      <p className="border-l-4 border-[#6f4796] bg-[#f3eef7] px-3 py-2">
        <b className="font-semibold">Resultado exploratório.</b> Não indica o risco de uma casa nem prevê inundação.
      </p>

      <div>
        <h3 className="text-lg font-semibold">Exposição à inundação por setor do censo</h3>
        <p className="mt-1">
          <b className="font-semibold">{numeroBR(domicilios.expostos)}</b> de {numeroBR(domicilios.total)} domicílios da bacia ({pct}%) estão na área de inundação do levantamento.
        </p>
      </div>

      <table className="w-full">
        <caption className="text-left text-slate-700 pb-1">Setores por parcela de domicílios expostos</caption>
        <tbody>
          {faixas.map((f, i) => (
            <tr key={f.nome}>
              <th scope="row" className="text-left font-medium py-1 pr-3 whitespace-nowrap">{f.nome}</th>
              <td className="w-full">
                <span className="block h-4 border border-[#6b6472]" style={{ width: `${(100 * f.setores) / maior}%`, background: CORES[i] }} />
              </td>
              <td className="text-right pl-3">{numeroBR(f.setores)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="text-slate-700">{setores.total - setores.analisados} setores têm menos de {metodo.minimo_domicilios} domicílios e ficam sem porcentagem.</p>

      <div>
        <h3 className="text-lg font-semibold">Os setores expostos ficam juntos?</h3>
        <p className="mt-1">
          Na bacia inteira, sim: o índice de Moran é {numeroBR(moran.indice)} (p = {moran.p.toLocaleString('pt-BR', { maximumFractionDigits: 4 })}). Zero seria uma distribuição ao acaso.
        </p>
        <p className="mt-1">
          {significativos === 0
            ? 'Nenhum setor, sozinho, é estatisticamente significativo depois da correção para testes múltiplos. Por isso o mapa mostra a parcela exposta, e não focos.'
            : `${significativos} setores são estatisticamente significativos depois da correção para testes múltiplos.`}
        </p>
      </div>

      <details className="border-t border-slate-300 pt-3 text-slate-700">
        <summary className="cursor-pointer font-semibold text-black">Método, dados e limites</summary>
        <ul className="mt-2 list-disc pl-5 space-y-1">
          <li>Exposição: {resumo.variavel}.</li>
          <li>Vizinhança por {metodo.vizinhanca}, {numeroBR(metodo.permutacoes)} permutações e correção {metodo.correcao}.</li>
          <li>O resultado depende da área de inundação do levantamento e da posição do ponto de cada domicílio.</li>
          {resumo.fontes.map((f) => <li key={f}>Fonte: {f}.</li>)}
        </ul>
      </details>
    </div>
  );
}
