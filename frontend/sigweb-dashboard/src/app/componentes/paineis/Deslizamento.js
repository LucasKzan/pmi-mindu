"use client";

import { useEffect, useState } from 'react';

const TRECHOS = ['Alto Curso', 'Médio Curso', 'Baixo Curso'];
const COR_MUITO_ALTA = '#4d2a0c';
const casas = (v, n) => v.toLocaleString('pt-BR', { minimumFractionDigits: n, maximumFractionDigits: n });
const auc = ({ auc: valor, ic95 }) => `AUC ${casas(valor, 3)}; intervalo de 95%: ${casas(ic95[0], 3)} a ${casas(ic95[1], 3)}`;

/** Suscetibilidade relativa a deslizamento (analysis/17_suscetibilidade_encostas.py) */
export default function Deslizamento() {
  const [resumo, setResumo] = useState(null);
  const [falhou, setFalhou] = useState(false);

  useEffect(() => {
    fetch('/data/deslizamento_resumo.json')
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(r.status))))
      .then(setResumo)
      .catch(() => setFalhou(true));
  }, []);

  if (!resumo) return <p role="status" className="px-5 py-4">{falhou ? 'Não foi possível carregar o resultado.' : 'Carregando o resultado.'}</p>;

  const { conferencia } = resumo;
  const trechos = TRECHOS.map((nome) => {
    const classes = resumo.areas_ha[nome];
    const total = Object.values(classes).reduce((soma, v) => soma + v, 0);
    return { nome, ha: classes['Muito alta'], pct: (100 * classes['Muito alta']) / total };
  });
  const maior = Math.max(...trechos.map((t) => t.pct));
  const mantidas = Object.values(resumo.sensibilidade).map((s) => s.muito_alta_mantida_pct);

  return (
    <div className="px-5 py-4 overflow-y-auto space-y-5 flex-1">
      <p className="border-l-4 border-[#8a5528] bg-[#f6eee3] px-3 py-2">
        <b className="font-semibold">Resultado exploratório.</b> Não indica o risco de uma casa nem prevê deslizamento.
      </p>

      <div>
        <h3 className="text-lg font-semibold">Suscetibilidade a deslizamento</h3>
        <p className="mt-1">
          Compara as encostas entre si, pela forma do relevo e pela cobertura do solo. Cada classe reúne cerca de um quinto da bacia: “muito alta” quer dizer alta em relação ao resto da bacia.
        </p>
      </div>

      <table className="w-full">
        <caption className="text-left text-slate-700 pb-1">Parte de cada trecho na classe muito alta</caption>
        <tbody>
          {trechos.map((t) => (
            <tr key={t.nome}>
              <th scope="row" className="text-left font-medium py-1 pr-3 whitespace-nowrap">{t.nome}</th>
              <td className="w-full">
                <span className="block h-4" style={{ width: `${(100 * t.pct) / maior}%`, background: COR_MUITO_ALTA }} />
              </td>
              <td className="text-right pl-3 whitespace-nowrap">{casas(t.pct, 0)}%</td>
              <td className="text-right pl-3 whitespace-nowrap text-slate-700">{casas(t.ha, 0)} ha</td>
            </tr>
          ))}
        </tbody>
      </table>

      <div>
        <h3 className="text-lg font-semibold">Combina com os setores do SGB?</h3>
        <p className="mt-1">
          Sim. Entre um local dentro de um setor de deslizamento do SGB e um fora, o índice é maior no de dentro em {casas(100 * conferencia.auc, 0)}% das comparações. Ao acaso, seriam 50%.
        </p>
        <p className="mt-1 text-slate-700">{auc(conferencia)}; {conferencia.setores_sgb} setores.</p>
      </div>

      <details className="border-t border-slate-300 pt-3 text-slate-700">
        <summary className="cursor-pointer font-semibold text-black">Método, dados e limites</summary>
        <ul className="mt-2 list-disc pl-5 space-y-1">
          <li>O índice é a média, com pesos iguais, de declividade, curvatura, diferença de altura no entorno e cobertura do solo.</li>
          <li>Regra definida antes do cálculo: o tema só é mostrado se todo o intervalo de 95% da AUC ficar acima de 0,5.</li>
          <li>A conferência usa só locais com domicílio e mede concordância com o SGB. Não há registro datado de deslizamentos para testar previsão.</li>
          <li>O mapa mostra os 61 setores de deslizamento do SGB na bacia. Um deles não tem local com domicílio e fica fora da conferência.</li>
          <li>Sem um dos quatro fatores, de {casas(Math.min(...mantidas), 0)}% a {casas(Math.max(...mantidas), 0)}% da classe muito alta continua a mesma.</li>
          <li>Cada quadrado do mapa tem cerca de 30 m. Chuva, tipo de solo e obras de contenção não entram.</li>
          {resumo.fontes.map((f) => <li key={f}>Fonte: {f}.</li>)}
        </ul>
      </details>
    </div>
  );
}
