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
        <b className="font-semibold">Resultado exploratório.</b> Não caracteriza o risco individual de edificações nem constitui previsão de deslizamento.
      </p>

      <div>
        <h3 className="text-lg font-semibold">Suscetibilidade a deslizamento</h3>
        <p className="mt-1">
          Avalia a suscetibilidade relativa das encostas a partir da morfometria do relevo e da cobertura do solo. Cada classe corresponde a um quintil da bacia (aproximadamente 20% da área); assim, a classe &ldquo;Muito alta&rdquo; expressa condição relativa ao conjunto da bacia.
        </p>
      </div>

      <table className="w-full">
        <caption className="text-left text-suave pb-1">Proporção da classe Muito Alta por compartimento</caption>
        <tbody>
          {trechos.map((t) => (
            <tr key={t.nome}>
              <th scope="row" className="text-left font-medium py-1 pr-3 whitespace-nowrap">{t.nome}</th>
              <td className="w-full">
                <span className="block h-4" style={{ width: `${(100 * t.pct) / maior}%`, background: COR_MUITO_ALTA }} />
              </td>
              <td className="text-right pl-3 whitespace-nowrap">{casas(t.pct, 0)}%</td>
              <td className="text-right pl-3 whitespace-nowrap text-suave">{casas(t.ha, 0)} ha</td>
            </tr>
          ))}
        </tbody>
      </table>

      <div>
        <h3 className="text-lg font-semibold">Concordância espacial com os setores de deslizamento do SGB</h3>
        <p className="mt-1">
          Verifica-se concordância espacial positiva: em {casas(100 * conferencia.auc, 0)}% das comparações entre uma célula situada em setor de deslizamento do SGB e uma externa, o índice é superior na célula do setor (ao acaso, corresponderia a 50%).
        </p>
        <p className="mt-1 text-suave">{auc(conferencia)}; {conferencia.setores_sgb} setores considerados.</p>
      </div>

      <details className="border-t border-borda pt-3 text-suave">
        <summary className="cursor-pointer font-semibold text-texto">Método, dados e limitações</summary>
        <ul className="mt-2 list-disc pl-5 space-y-1">
          <li>O índice corresponde à média aritmética simples (pesos iguais) de declividade, curvatura, amplitude altimétrica no entorno e cobertura do solo.</li>
          <li>Critério definido a priori: o tema é exibido somente se o limite inferior do intervalo de confiança de 95% da AUC for superior a 0,5.</li>
          <li>A conferência restringe-se às células com domicílio e mensura concordância com o mapeamento do SGB, ante a ausência de registros datados de deslizamentos para validação preditiva.</li>
          <li>O mapa exibe os 61 setores de deslizamento do SGB na bacia; um deles não abrange célula com domicílio e permanece fora do cálculo.</li>
          <li>Na análise de sensibilidade (remoção de um fator por vez), de {casas(Math.min(...mantidas), 0)}% a {casas(Math.max(...mantidas), 0)}% da classe &ldquo;Muito alta&rdquo; permanece inalterada.</li>
          <li>A resolução espacial da grade é de 30 m. Precipitação, pedologia e obras de contenção não integram o modelo.</li>
          {resumo.fontes.map((f) => <li key={f}>Fonte: {f}.</li>)}
        </ul>
      </details>
    </div>
  );
}
