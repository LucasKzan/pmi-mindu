"use client";

/** Aviso fixo enquanto os valores exibidos são de um cenário simulado */
export default function FaixaSimulacao({
  voltarAoTempoReal,
  descricaoCenario,
}) {
  return (
    <div role="status" className="bg-amber-400 text-slate-950 px-3 py-1.5 shrink-0 z-30 flex flex-wrap items-center justify-center gap-x-3 gap-y-1 text-xs font-bold">
      <span className="uppercase tracking-wider font-black">⚠️ Cenário simulado</span>
      <span>{descricaoCenario}. Não é a situação real.</span>
      <button
        onClick={voltarAoTempoReal}
        className="bg-slate-950 text-white px-2.5 py-1 rounded-md cursor-pointer hover:bg-slate-800"
      >
        Voltar ao tempo real
      </button>
    </div>
  );
}
