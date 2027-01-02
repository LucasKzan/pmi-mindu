"use client";

import { comUnidade } from '../lib/formatar';
import Icone from './Icone';

const ACAO = 'border border-topo-borda rounded px-3 py-1 whitespace-nowrap cursor-pointer hover:bg-topo-ativo';

/** Identificação, tempo, ações e saúde das fontes */
export default function BarraSuperior({ meteo, ar, fontes, relatosCount, temFiltroAtivo, limparFiltros, abrir, emitirBoletim }) {
  const noAr = fontes?.filter((f) => f.situacao === 'no_ar').length;
  const situacaoDoAr = { red: 'ar crítico', amber: 'ar moderado', green: 'ar bom' }[ar?.online ? ar.cor : ''];
  const resumoFontes = fontes ? `${noAr} de ${fontes.length} fontes operacionais` : 'Fontes';
  return (
    <header className="flex flex-wrap items-center gap-x-3 gap-y-1.5 px-4.5 py-2 min-h-13 bg-topo text-white border-b border-topo-ativo shrink-0">
      <strong className="text-xl font-bold mr-auto">SIGWEB Mindu</strong>
      {meteo?.temperatura_c != null && (
        <span className="text-topo-texto max-lg:hidden">
          {comUnidade(meteo.temperatura_c, ' °C')}
          {situacaoDoAr && `, ${situacaoDoAr}`} <small>(modelo)</small>
        </span>
      )}
      {temFiltroAtivo && (
        <button onClick={limparFiltros} className={ACAO}>
          Limpar filtros
        </button>
      )}
      <button onClick={() => abrir('TELEGRAM')} className={`${ACAO} max-md:hidden`}>
        Canal no Telegram
      </button>
      <button onClick={emitirBoletim} className={`${ACAO} max-md:hidden`}>
        Boletim em PDF
      </button>
      <button onClick={() => abrir('CIDADAO')} className="rounded px-3 py-1 whitespace-nowrap cursor-pointer font-semibold bg-white text-acao hover:bg-realce">
        Relatar alagamento{relatosCount > 0 && ` (${relatosCount})`}
      </button>
      <button onClick={() => abrir('FONTES')} title={resumoFontes} aria-label={resumoFontes} className="flex items-center gap-1 py-1 text-sm text-topo-texto whitespace-nowrap cursor-pointer hover:underline underline-offset-4">
        <Icone nome={fontes ? (noAr === fontes.length ? 'ok' : 'alerta') : 'duvida'} />
        {fontes ? `${noAr}/${fontes.length} fontes` : 'Fontes'}
      </button>
    </header>
  );
}
