"use client";

/** Relatos por dia e por bairro no período */
export default function Historico({
  historico,
  histDias,
  setHistDias,
  baixarRelatos,
}) {
  return (
    <div className="p-4 overflow-y-auto space-y-3 flex-1 text-xs">
      <div className="flex items-center justify-between">
        <h4 className="font-semibold text-texto text-xs">📈 Histórico de Relatos</h4>
        <div className="flex gap-1">
          {[7, 30, 90].map((d) => (
            <button
              key={d}
              onClick={() => setHistDias(d)}
              className={`px-2.5 py-1 rounded text-xs font-semibold cursor-pointer ${
                histDias === d
                  ? 'bg-acao text-white'
                  : 'bg-campo text-suave border border-borda hover:bg-realce'
              }`}
            >
              {d} dias
            </button>
          ))}
        </div>
      </div>

      {historico && (
        <>
          <div className="grid grid-cols-3 gap-2">
            <div className="p-2.5 rounded bg-campo border border-borda text-center">
              <div className="text-lg font-semibold text-texto">{historico.total}</div>
              <div className="text-xs text-suave font-semibold">Relatos</div>
            </div>
            <div className="p-2.5 rounded bg-faixa border border-borda text-center">
              <div className="text-lg font-semibold text-acao">{historico.por_status?.APROVADO || 0}</div>
              <div className="text-xs text-suave font-semibold">Aprovados</div>
            </div>
            <div className="p-2.5 rounded bg-faixa border border-borda text-center">
              <div className="text-lg font-semibold text-acao">{historico.disparos_telegram}</div>
              <div className="text-xs text-suave font-semibold">Disparos TG</div>
            </div>
          </div>

          <div className="p-3 rounded bg-campo border border-borda">
            <span className="text-xs font-semibold text-suave block mb-2">Relatos por dia</span>
            <div className="flex items-end gap-px h-24">
              {historico.por_dia.map((p) => {
                const max = Math.max(1, ...historico.por_dia.map((x) => x.total));
                return (
                  <div
                    key={p.dia}
                    title={`${p.dia}: ${p.total}`}
                    className="flex-1 bg-acao hover:bg-topo rounded-t-sm min-h-[2px]"
                    style={{ height: `${Math.max(2, (p.total / max) * 100)}%`, opacity: p.total ? 1 : 0.25 }}
                  />
                );
              })}
            </div>
            <div className="flex justify-between text-xs text-suave mt-1">
              <span>{historico.por_dia[0]?.dia}</span>
              <span>{historico.por_dia[historico.por_dia.length - 1]?.dia}</span>
            </div>
          </div>

          <div className="p-3 rounded bg-campo border border-borda space-y-1.5">
            <span className="text-xs font-semibold text-suave block">Bairros com mais relatos</span>
            {historico.por_bairro.length === 0 && (
              <span className="text-suave">Sem relatos no período.</span>
            )}
            {historico.por_bairro.map((b) => (
              <div key={b.bairro} className="flex items-center gap-2">
                <span className="w-40 truncate text-xs font-semibold text-texto">{b.bairro}</span>
                <div className="flex-1 bg-faixa rounded h-2.5">
                  <div
                    className="bg-acao h-2.5 rounded"
                    style={{ width: `${(b.total / historico.por_bairro[0].total) * 100}%` }}
                  />
                </div>
                <span className="text-xs font-semibold text-texto w-6 text-right">{b.total}</span>
              </div>
            ))}
          </div>

          <div className="flex gap-2">
            <button
              type="button"
              onClick={() => baixarRelatos('csv', false)}
              className="px-3 py-1.5 rounded bg-acao text-white font-semibold text-xs hover:bg-topo cursor-pointer"
            >
              ⬇ Exportar relatos (CSV)
            </button>
            <button
              type="button"
              onClick={() => baixarRelatos('geojson', false)}
              className="px-3 py-1.5 rounded bg-campo border border-borda text-texto font-semibold text-xs hover:bg-realce cursor-pointer"
            >
              ⬇ GeoJSON
            </button>
          </div>
        </>
      )}
    </div>
  );
}
