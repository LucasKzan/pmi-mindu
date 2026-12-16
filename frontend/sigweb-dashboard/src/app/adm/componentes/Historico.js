"use client";

/** Relatos por dia e por bairro no período */
export default function Historico({
  relatos,
  historico,
  histDias,
  setHistDias,
  baixarRelatos,
}) {
  return (
    <div className="p-4 overflow-y-auto space-y-3 flex-1 text-xs">
      <div className="flex items-center justify-between">
        <h4 className="font-extrabold text-slate-800 uppercase text-[11px]">📈 Histórico de Relatos</h4>
        <div className="flex gap-1">
          {[7, 30, 90].map((d) => (
            <button
              key={d}
              onClick={() => setHistDias(d)}
              className={`px-2.5 py-1 rounded-lg text-[11px] font-bold cursor-pointer ${
                histDias === d
                  ? 'bg-slate-900 text-white'
                  : 'bg-white text-slate-600 border border-slate-300 hover:bg-slate-100'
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
            <div className="p-2.5 rounded-xl bg-slate-50 border border-slate-200 text-center">
              <div className="text-lg font-extrabold text-slate-900">{historico.total}</div>
              <div className="text-[10px] text-slate-500 uppercase font-bold">Relatos</div>
            </div>
            <div className="p-2.5 rounded-xl bg-emerald-50 border border-emerald-200 text-center">
              <div className="text-lg font-extrabold text-emerald-700">{historico.por_status?.APROVADO || 0}</div>
              <div className="text-[10px] text-slate-500 uppercase font-bold">Aprovados</div>
            </div>
            <div className="p-2.5 rounded-xl bg-sky-50 border border-sky-200 text-center">
              <div className="text-lg font-extrabold text-sky-700">{historico.disparos_telegram}</div>
              <div className="text-[10px] text-slate-500 uppercase font-bold">Disparos TG</div>
            </div>
          </div>

          <div className="p-3 rounded-xl bg-white border border-slate-200">
            <span className="text-[10px] font-bold text-slate-600 uppercase block mb-2">Relatos por dia</span>
            <div className="flex items-end gap-px h-24">
              {historico.por_dia.map((p) => {
                const max = Math.max(1, ...historico.por_dia.map((x) => x.total));
                return (
                  <div
                    key={p.dia}
                    title={`${p.dia}: ${p.total}`}
                    className="flex-1 bg-blue-500 hover:bg-blue-700 rounded-t-sm min-h-[2px]"
                    style={{ height: `${Math.max(2, (p.total / max) * 100)}%`, opacity: p.total ? 1 : 0.25 }}
                  />
                );
              })}
            </div>
            <div className="flex justify-between text-[9px] text-slate-400 mt-1">
              <span>{historico.por_dia[0]?.dia}</span>
              <span>{historico.por_dia[historico.por_dia.length - 1]?.dia}</span>
            </div>
          </div>

          <div className="p-3 rounded-xl bg-white border border-slate-200 space-y-1.5">
            <span className="text-[10px] font-bold text-slate-600 uppercase block">Bairros com mais relatos</span>
            {historico.por_bairro.length === 0 && (
              <span className="text-slate-400">Sem relatos no período.</span>
            )}
            {historico.por_bairro.map((b) => (
              <div key={b.bairro} className="flex items-center gap-2">
                <span className="w-40 truncate text-[11px] font-semibold text-slate-700">{b.bairro}</span>
                <div className="flex-1 bg-slate-100 rounded h-2.5">
                  <div
                    className="bg-red-500 h-2.5 rounded"
                    style={{ width: `${(b.total / historico.por_bairro[0].total) * 100}%` }}
                  />
                </div>
                <span className="text-[11px] font-bold text-slate-800 w-6 text-right">{b.total}</span>
              </div>
            ))}
          </div>

          <div className="flex gap-2">
            <button
              type="button"
              onClick={() => baixarRelatos('csv', false)}
              className="px-3 py-1.5 rounded-lg bg-slate-900 text-white font-bold text-[11px] hover:bg-slate-700 cursor-pointer"
            >
              ⬇ Exportar relatos (CSV)
            </button>
            <button
              type="button"
              onClick={() => baixarRelatos('geojson', false)}
              className="px-3 py-1.5 rounded-lg bg-white border border-slate-300 text-slate-700 font-bold text-[11px] hover:bg-slate-100 cursor-pointer"
            >
              ⬇ GeoJSON
            </button>
          </div>
        </>
      )}
    </div>
  );
}
