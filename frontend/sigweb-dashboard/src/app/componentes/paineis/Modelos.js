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
        <b className="font-semibold">Resultado exploratório.</b> Não caracteriza o risco individual de edificações nem constitui previsão de inundação.
      </p>

      <div>
        <h3 className="text-lg font-semibold">Exposição à inundação por setor censitário</h3>
        <p className="mt-1">
          <b className="font-semibold">{numeroBR(domicilios.expostos)}</b> de {numeroBR(domicilios.total)} domicílios da sub-bacia ({pct}%) situam-se na área de inundação registrada no levantamento.
        </p>
      </div>

      <table className="w-full">
        <caption className="text-left text-suave pb-1">Distribuição de setores por proporção de domicílios expostos</caption>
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
      <p className="text-suave">{setores.total - setores.analisados} setores possuem menos de {metodo.minimo_domicilios} domicílios e não têm percentual calculado.</p>

      <div>
        <h3 className="text-lg font-semibold">Autocorrelação espacial dos setores expostos</h3>
        <p className="mt-1">
          Na escala global da sub-bacia, verifica-se agrupamento espacial positivo: índice de Moran de {numeroBR(moran.indice)} (p = {moran.p.toLocaleString('pt-BR', { maximumFractionDigits: 4 })}), sendo zero o valor correspondente à aleatoriedade espacial.
        </p>
        <p className="mt-1">
          {significativos === 0
            ? 'Nenhum setor censitário apresentou significância estatística isolada após a correção para múltiplos testes (FDR). Por essa razão, o mapa exibe a proporção exposta, e não agrupamentos locais.'
            : `${significativos} setores censitários apresentaram significância estatística após a correção para múltiplos testes (FDR).`}
        </p>
      </div>

      <details className="border-t border-borda pt-3 text-suave">
        <summary className="cursor-pointer font-semibold text-texto">Método, dados e limitações</summary>
        <ul className="mt-2 list-disc pl-5 space-y-1">
          <li>Variável analisada: {resumo.variavel}.</li>
          <li>Matriz de vizinhança por {metodo.vizinhanca}, {numeroBR(metodo.permutacoes)} permutações e correção {metodo.correcao}.</li>
          <li>Os resultados dependem da delimitação da área de inundação do levantamento e do posicionamento georreferenciado de cada domicílio.</li>
          {resumo.fontes.map((f) => <li key={f}>Fonte: {f}.</li>)}
        </ul>
      </details>
    </div>
  );
}
