"use client";

import { useEffect, useState } from 'react';
import { numeroBR } from '../../lib/formatar';

const GRUPOS = [['A', '#1f6f9f', 'infiltra mais'], ['B', '#b3541e', 'infiltra menos']];

/** Vazões de pico do HEC-HMS, em teste e sem calibração (analysis/22_hec_hms_teste.py) */
export default function Vazoes() {
  const [dados, setDados] = useState(null);
  const [falhou, setFalhou] = useState(false);
  const [local, setLocal] = useState('J_km12');

  useEffect(() => {
    fetch('/data/hec_hms_teste.json')
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(r.status))))
      .then(setDados)
      .catch(() => setFalhou(true));
  }, []);

  if (!dados) return <p role="status" className="px-5 py-4">{falhou ? 'Não foi possível carregar o resultado.' : 'Carregando o resultado.'}</p>;

  const maior = Math.max(...dados.faixas.flatMap((f) => GRUPOS.map(([g]) => f.pico_m3s[local][g][1])));
  const inteiro = (v) => numeroBR(Math.round(v));

  return (
    <div className="px-5 py-4 overflow-y-auto space-y-5 flex-1">
      <p className="border-l-4 border-[#b45309] bg-[#fdf0d5] px-3 py-2">
        <b className="font-semibold">Teste, sem calibração.</b> Não é previsão nem mancha de inundação. Os parâmetros ainda podem mudar. Não use para decidir.
      </p>

      <div>
        <h3 className="text-lg font-semibold">Vazão de pico por tempo de retorno</h3>
        <p className="mt-1">Quanta água passaria no canal, no pico, em uma chuva intensa de 5 a 7 horas sobre toda a bacia.</p>
      </div>

      <label className="block">
        <span className="font-semibold">Ponto do canal</span>
        <select value={local} onChange={(e) => setLocal(e.target.value)} className="mt-1 block w-full border border-borda bg-white px-2 py-2">
          {Object.entries(dados.locais).map(([id, nome]) => <option key={id} value={id}>{nome}</option>)}
        </select>
      </label>

      <table className="w-full">
        <caption className="text-left text-suave pb-2">Faixa entre as simulações, em m³/s</caption>
        <tbody>
          {dados.faixas.map((f) => GRUPOS.map(([g, cor], k) => {
            const [min, max] = f.pico_m3s[local][g];
            return (
              <tr key={`${f.tempo_de_retorno_anos}${g}`} className={k === 0 ? 'border-t border-borda' : ''}>
                {k === 0 && <th scope="rowgroup" rowSpan={2} className="text-left font-semibold pr-3 whitespace-nowrap">{f.tempo_de_retorno_anos} anos</th>}
                <th scope="row" className="font-medium pr-2 py-1">{g}</th>
                <td className="w-full">
                  <span className="block h-3" style={{ marginLeft: `${(100 * min) / maior}%`, width: `${(100 * (max - min)) / maior}%`, background: cor }} />
                </td>
                <td className="text-right pl-3 whitespace-nowrap">{inteiro(min)} a {inteiro(max)}</td>
              </tr>
            );
          }))}
        </tbody>
      </table>

      <ul className="space-y-1">
        {GRUPOS.map(([g, cor, texto]) => (
          <li key={g} className="flex items-center gap-2">
            <span className="inline-block w-3 h-3 shrink-0" style={{ background: cor }} aria-hidden="true" />
            Grupo de solo {g}: {texto}
          </li>
        ))}
      </ul>
      <p className="text-suave">
        O mapa de solos não informa o tipo de solo em 78,8% da bacia. Por isso o teste usa dois grupos. Tempo de retorno de 25 anos significa 4% de chance em qualquer ano.
      </p>

      <details className="border-t border-borda pt-3 text-suave">
        <summary className="cursor-pointer font-semibold text-texto">Método, dados e limites</summary>
        <ul className="mt-2 list-disc pl-5 space-y-1">
          <li>Programa: {dados.programa}, rodado fora do site. São {dados.rodadas.length} simulações.</li>
          <li>Chuva: {dados.hipoteses.chuva}.</li>
          <li>Perdas: {dados.hipoteses.perdas}.</li>
          <li>Hidrograma: {dados.hipoteses.hidrograma}. Tempo de concentração da bacia de 5 h e de 7,1 h.</li>
          <li>Canal: {dados.hipoteses.canal}. Por isso o pico pode estar alto demais.</li>
          <li>
            Referência: <a className="underline" href="https://attena.ufpe.br/handle/123456789/72130" target="_blank" rel="noopener noreferrer">dissertação de Malinconico (UFPE, 2026)</a>, na bacia do rio Tejipió, no Recife. Ela usa 25, 50 e 100 anos. O de 10 anos foi acrescentado aqui.
          </li>
          <li>Sem vazão medida em cheia, não há como dizer o tamanho do erro.</li>
        </ul>
      </details>
    </div>
  );
}
