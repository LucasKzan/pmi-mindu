"use client";

/** Exportação e arquivamento dos relatos */
export default function BancoDados({
  baixarRelatos,
  limparBancoRelatos,
  kpis,
}) {
  return (
    <div className="p-4 overflow-y-auto space-y-4 flex-1 text-xs">
      <div className="p-3.5 rounded-xl bg-slate-900 text-white border border-slate-700">
        <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-400 block mb-1">
          🗄️ Administração do Banco de Dados Comunitário (SQLite)
        </span>
        <p className="text-[11px] text-slate-300 leading-relaxed">
          Exporte os registros de Ciência Cidadã para relatórios oficiais ou execute operações de limpeza de lotes no banco <code>sigweb_teste.db</code>.
        </p>
      </div>

      {/* Bloco de Exportação dos Relatos */}
      <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-3">
        <h4 className="font-bold text-slate-800 text-xs uppercase">
          📥 1. Exportar Base de Relatos Comunitários
        </h4>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
          <button
            type="button"
            onClick={() => baixarRelatos('csv', false)}
            className="flex items-center justify-center bg-emerald-600 hover:bg-emerald-700 text-white font-bold py-2.5 px-3 rounded-lg shadow-sm transition-colors cursor-pointer"
          >
            📊 Baixar Auditoria Completa (.CSV)
          </button>
          <button
            type="button"
            onClick={() => baixarRelatos('geojson', false)}
            className="flex items-center justify-center bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-2.5 px-3 rounded-lg shadow-sm transition-colors cursor-pointer"
          >
            🌍 Baixar Tudo p/ QGIS (.GeoJSON)
          </button>
          <button
            type="button"
            onClick={() => baixarRelatos('csv', true)}
            className="flex items-center justify-center bg-slate-800 hover:bg-slate-900 text-white font-bold py-2 px-3 rounded-lg transition-colors cursor-pointer"
          >
            ✅ Apenas Focos Aprovados (.CSV)
          </button>
          <button
            type="button"
            onClick={() => baixarRelatos('geojson', true)}
            className="flex items-center justify-center bg-slate-800 hover:bg-slate-900 text-white font-bold py-2 px-3 rounded-lg transition-colors cursor-pointer"
          >
            🗺️ Apenas Focos Aprovados (.GeoJSON)
          </button>
        </div>
      </div>

      {/* Bloco de Manutenção / Expurgo do Banco */}
      <div className="p-4 rounded-xl bg-red-50/70 border border-red-200 space-y-3">
        <h4 className="font-bold text-red-900 text-xs uppercase">
          ⚠️ 2. Operações de Arquivamento de Relatos
        </h4>
        <p className="text-[11px] text-red-800">
          Utilize os controles abaixo após o encerramento de um evento chuvoso ou para descartar filas de teste:
        </p>
        <div className="space-y-2">
          <button
            onClick={() => limparBancoRelatos(true)}
            className="w-full py-2.5 px-4 rounded-lg bg-amber-500 hover:bg-amber-600 text-slate-950 font-extrabold shadow-sm transition-colors cursor-pointer"
          >
            🧹 Arquivar Apenas Relatos PENDENTES ({kpis.pendentes} registros)
          </button>
          <button
            onClick={() => limparBancoRelatos(false)}
            className="w-full py-2.5 px-4 rounded-lg bg-red-600 hover:bg-red-700 text-white font-bold shadow-sm transition-colors cursor-pointer"
          >
            🗑️ Arquivar TODOS os Focos Comunitários do Mapa ({kpis.total} registros)
          </button>
        </div>
      </div>
    </div>
  );
}
