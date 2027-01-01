"use client";

import { horaDaLeitura } from '../../lib/formatar';
import Icone from '../Icone';

const SITUACOES = {
  no_ar: 'operacional',
  fora_do_ar: 'indisponível',
  sem_leitura_atual: 'sem leitura recente',
  com_problema: 'sem leitura confiável',
  em_validacao: 'em validação',
};

/** Situação de cada fonte, com hora da leitura e tipo do dado */
export default function Fontes({ fontes, nivelMindu, ana, rotuloStatus, carregando, atualizar }) {
  return (
    <div className="px-5 py-4 overflow-y-auto space-y-5 flex-1">
      {fontes ? (
        <ul className="divide-y divide-borda">
          {fontes.map((f) => (
            <li key={f.id} className="py-2.5 flex gap-3">
              <span className={f.situacao === 'no_ar' ? 'text-acao' : 'text-alerta'}>
                <Icone nome={f.situacao === 'no_ar' ? 'ok' : 'alerta'} className="w-5 h-5 mt-0.5" />
              </span>
              <div>
                <p className="font-semibold">{f.nome}</p>
                <p className="text-suave">
                  {f.tipo}, {SITUACOES[f.situacao] ?? f.situacao}
                  {f.ultima_leitura && `, leitura de ${horaDaLeitura(f.ultima_leitura)}`}
                </p>
                {f.id === 'cemaden_mindu' && nivelMindu?.texto && (
                  <p className="text-suave">{nivelMindu.texto} Não é incorporada aos cálculos operacionais.</p>
                )}
                {f.id === 'ana_rio_negro' && ana?.variacao_24h_m != null && (
                  <p className="text-suave">Variação em 24 h: {Math.round(ana.variacao_24h_m * 100)} cm.</p>
                )}
              </div>
            </li>
          ))}
        </ul>
      ) : (
        <p>Consultando fontes de monitoramento.</p>
      )}
      <p className="flex flex-wrap items-center gap-3">
        <button onClick={atualizar} disabled={carregando} className="border border-suave rounded px-3 py-1 cursor-pointer hover:bg-realce disabled:opacity-60">
          Atualizar leituras
        </button>
        <span className="text-suave">{rotuloStatus}</span>
      </p>
      <div className="space-y-2 text-suave">
        <p><b className="font-semibold text-texto">Alerta pluviométrico:</b> 15 mm em 1 h ou 30 mm em 24 h. Emergência: 40 mm em 1 h ou 60 mm em 24 h. Critérios exploratórios do projeto, distintos dos protocolos da Defesa Civil.</p>
        <p><b className="font-semibold text-texto">Rio Negro:</b> 27,50 m para inundação e 29,00 m para inundação severa, segundo cotas de referência do SGB para Manaus.</p>
        <p>Fontes sem resposta são indicadas como indisponíveis, sem substituição por valores fictícios.</p>
      </div>
    </div>
  );
}
