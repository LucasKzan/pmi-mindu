"use client";

/** Aviso fixo enquanto os valores exibidos são de um cenário simulado */
export default function FaixaSimulacao({ voltarAoTempoReal, descricaoCenario }) {
  return (
    <div role="status" className="bg-white text-mata px-4.5 py-1.5 shrink-0 flex flex-wrap items-center gap-x-3 gap-y-1">
      <span>
        <b className="font-semibold">Cenário simulado, não é a situação real:</b> {descricaoCenario}.
      </span>
      <button onClick={voltarAoTempoReal} className="bg-mata text-white px-3 py-0.5 rounded cursor-pointer hover:bg-borda">
        Voltar ao tempo real
      </button>
    </div>
  );
}
