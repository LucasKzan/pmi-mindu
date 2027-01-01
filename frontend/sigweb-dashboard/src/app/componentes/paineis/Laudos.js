"use client";

import { limparTextoSgb, plural } from '../../lib/formatar';

function Grau({ grau }) {
  return <b className={`font-semibold ${grau.toLowerCase().includes('muito') ? 'text-emerg' : 'text-alerta'}`}>Risco {grau.toLowerCase()}</b>;
}

/** Laudos dos setores de risco SGB/CPRM */
export default function Laudos({
  buscaTexto,
  setBuscaTexto,
  setorSelecionado,
  setSetorSelecionado,
  laudos,
  filtrando,
  focarSetorNoMapa,
}) {
  return (
    <div className="flex-1 flex flex-col overflow-hidden text-sm">
      <div className="px-5 py-3 border-b border-borda bg-campo">
        <input
          type="text"
          value={buscaTexto}
          onChange={(e) => setBuscaTexto(e.target.value)}
          aria-label="Buscar nos laudos"
          placeholder="Buscar rua, bairro ou palavra do laudo"
          className="placeholder-suave w-full px-3.5 py-2 text-sm border border-borda rounded focus:outline-none focus:border-acao font-medium"
        />
      </div>

      {setorSelecionado && (
        <div className="px-5 py-3 border-b border-borda shrink-0 max-h-[45%] overflow-y-auto space-y-1.5">
          <div className="flex justify-between items-start gap-3">
            <h3 className="font-semibold">{limparTextoSgb(setorSelecionado.local)}</h3>
            <button onClick={() => setSetorSelecionado(null)} className="underline cursor-pointer shrink-0">
              Fechar laudo
            </button>
          </div>
          <p className="text-sm">
            <Grau grau={setorSelecionado.grau_risco} />, {limparTextoSgb(setorSelecionado.bairro)}
          </p>
          <p className="text-sm">{limparTextoSgb(setorSelecionado.descricao)}</p>
          <p className="text-sm"><b className="font-semibold">Intervenção recomendada (SGB/CPRM):</b> {limparTextoSgb(setorSelecionado.intervencao)}</p>
        </div>
      )}

      <div className="flex-1 overflow-y-auto divide-y divide-borda">
        {laudos.length === 0 && (
          <p role="status" className="px-5 py-4">
            Nenhum laudo encontrado{filtrando && ' com os filtros ativos'}.{' '}
            {buscaTexto && (
              <button onClick={() => setBuscaTexto('')} className="underline cursor-pointer">
                Limpar busca
              </button>
            )}
          </p>
        )}
        {laudos.map((s) => (
          <button
            key={s.cod_setor}
            onClick={() => focarSetorNoMapa(s)}
            aria-pressed={setorSelecionado?.cod_setor === s.cod_setor}
            className={`block w-full text-left px-5 py-2.5 cursor-pointer hover:bg-realce border-l-4 ${
              setorSelecionado?.cod_setor === s.cod_setor ? 'bg-faixa border-acao' : 'border-transparent'
            }`}
          >
            <span className="font-semibold">{limparTextoSgb(s.local)}</span>
            <span className="block text-sm text-suave">
              <Grau grau={s.grau_risco} />, {s.tipologia.toLowerCase()}, {s.curso}
            </span>
            <span className="block text-sm text-suave">
              {plural(s.pessoas, 'pessoa', 'pessoas')} em {plural(s.edificacoes, 'edificação', 'edificações')}
            </span>
          </button>
        ))}
      </div>
    </div>
  );
}
