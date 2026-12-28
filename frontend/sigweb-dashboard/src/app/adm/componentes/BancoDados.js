"use client";

/** Exportação e arquivamento dos relatos */
export default function BancoDados({
  baixarRelatos,
  limparBancoRelatos,
  kpis,
}) {
  return (
    <div className="p-4 overflow-y-auto space-y-4 flex-1 text-xs">
      <div className="p-3.5 rounded bg-faixa text-texto border border-borda">
        <span className="text-xs font-semibold text-acao block mb-1">
          🗄️ Administração do Banco de Dados Comunitário (SQLite)
        </span>
        <p className="text-xs text-suave leading-relaxed">
          Exporte os registros de Ciência Cidadã para relatórios oficiais ou execute operações de limpeza de lotes no banco <code>sigweb_teste.db</code>.
        </p>
      </div>

      {/* Bloco de Exportação dos Relatos */}
      <div className="p-4 rounded bg-campo border border-borda space-y-3">
        <h4 className="font-semibold text-texto text-xs">
          📥 1. Exportar Base de Relatos Comunitários
        </h4>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
          <button
            type="button"
            onClick={() => baixarRelatos('csv', false)}
            className="flex items-center justify-center bg-acao hover:bg-topo text-white font-semibold py-2.5 px-3 rounded transition-colors cursor-pointer"
          >
            📊 Baixar Auditoria Completa (.CSV)
          </button>
          <button
            type="button"
            onClick={() => baixarRelatos('geojson', false)}
            className="flex items-center justify-center bg-acao hover:bg-topo text-white font-semibold py-2.5 px-3 rounded transition-colors cursor-pointer"
          >
            🌍 Baixar Tudo p/ QGIS (.GeoJSON)
          </button>
          <button
            type="button"
            onClick={() => baixarRelatos('csv', true)}
            className="flex items-center justify-center bg-acao hover:bg-topo text-white font-semibold py-2 px-3 rounded transition-colors cursor-pointer"
          >
            ✅ Apenas Focos Aprovados (.CSV)
          </button>
          <button
            type="button"
            onClick={() => baixarRelatos('geojson', true)}
            className="flex items-center justify-center bg-acao hover:bg-topo text-white font-semibold py-2 px-3 rounded transition-colors cursor-pointer"
          >
            🗺️ Apenas Focos Aprovados (.GeoJSON)
          </button>
        </div>
      </div>

      {/* Bloco de Manutenção / Expurgo do Banco */}
      <div className="p-4 rounded bg-campo border border-emerg space-y-3">
        <h4 className="font-semibold text-emerg text-xs">
          ⚠️ 2. Operações de Arquivamento de Relatos
        </h4>
        <p className="text-xs text-emerg">
          Utilize os controles abaixo após o encerramento de um evento chuvoso ou para descartar filas de teste:
        </p>
        <div className="space-y-2">
          <button
            onClick={() => limparBancoRelatos(true)}
            className="w-full py-2.5 px-4 rounded bg-alerta-fundo hover:bg-aviso text-texto font-semibold transition-colors cursor-pointer"
          >
            🧹 Arquivar Apenas Relatos PENDENTES ({kpis.pendentes} registros)
          </button>
          <button
            onClick={() => limparBancoRelatos(false)}
            className="w-full py-2.5 px-4 rounded bg-emerg hover:bg-emerg text-white font-semibold transition-colors cursor-pointer"
          >
            🗑️ Arquivar TODOS os Focos Comunitários do Mapa ({kpis.total} registros)
          </button>
        </div>
      </div>
    </div>
  );
}
