"use client";

/** Aviso fixo enquanto os valores exibidos são de um cenário simulado */
export default function FaixaSimulacao({ voltarAoTempoReal, descricaoCenario }) {
  return (
    <div role="status" className="bg-aviso text-texto px-4.5 py-1.5 shrink-0 flex flex-wrap items-center gap-x-3 gap-y-1">
      <span>
        <b className="font-semibold">Cenário simulado — não corresponde às condições observadas em tempo real:</b> {descricaoCenario}.
      </span>
      <button onClick={voltarAoTempoReal} className="bg-acao text-white px-3 py-0.5 rounded cursor-pointer hover:bg-topo">
        Retornar ao tempo real
      </button>
    </div>
  );
}
