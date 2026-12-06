"use client";

/** Laudos dos setores de risco SGB/CPRM */
export default function Laudos({
  buscaTexto,
  setBuscaTexto,
  setorSelecionado,
  setSetorSelecionado,
  setoresFiltrados,
  focarSetorNoMapa,
}) {
  return (
    <div className="flex-1 flex flex-col overflow-hidden text-sm">
      <div className="p-3 border-b border-gray-200 bg-white shadow-xs">
        <input
          type="text"
          value={buscaTexto}
          onChange={(e) => setBuscaTexto(e.target.value)}
          placeholder="🔎 Buscar rua, bairro, cota ou palavra-chave no laudo..."
          className="w-full px-3.5 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:border-blue-600 font-medium"
        />
      </div>

      {setorSelecionado && (
        <div className="p-3.5 bg-slate-900 text-white border-b border-slate-700 text-xs shrink-0 shadow-md">
          <div className="flex justify-between items-start">
            <div>
              <span className="px-2 py-0.5 rounded bg-red-600 text-xs font-black uppercase mr-2">
                {setorSelecionado.grau_risco}
              </span>
              <span className="font-bold text-blue-300 text-sm">
                {setorSelecionado.local} ({setorSelecionado.bairro} — Cota {setorSelecionado.cota_m}m)
              </span>
            </div>
            <button aria-label="Fechar laudo"
              onClick={() => setSetorSelecionado(null)}
              className="text-slate-400 hover:text-white text-xs px-1 font-bold"
            >
              ✕
            </button>
          </div>
          <p className="text-xs text-slate-200 mt-2 leading-relaxed">
            <b>Laudo SGB/CPRM:</b> {setorSelecionado.descricao}
          </p>
          <p className="text-xs text-emerald-300 mt-1.5 leading-relaxed">
            <b>Ação Recomendada:</b> {setorSelecionado.intervencao}
          </p>
        </div>
      )}

      <div className="flex-1 overflow-y-auto divide-y divide-gray-100">
        {setoresFiltrados.map((s) => (
          <div
            key={s.cod_setor}
            onClick={() => focarSetorNoMapa(s)}
            className={`p-3.5 cursor-pointer transition-colors hover:bg-blue-50/60 ${
              setorSelecionado?.cod_setor === s.cod_setor
                ? 'bg-blue-50 border-l-4 border-l-blue-600'
                : ''
            }`}
          >
            <div className="flex justify-between items-start">
              <div className="font-bold text-sm text-slate-900">{s.local}</div>
              <div className="flex items-center space-x-1.5 shrink-0 ml-2">
                <span className="text-xs px-2 py-0.5 rounded bg-slate-100 text-slate-800 font-bold border border-slate-300">
                  ⛰️ Cota {s.cota_m}m
                </span>
                <span
                  className={`text-xs px-2 py-0.5 rounded-full font-black ${
                    s.grau_risco.toLowerCase().includes('muito')
                      ? 'bg-red-100 text-red-800 border border-red-300'
                      : 'bg-orange-100 text-orange-800 border border-orange-300'
                  }`}
                >
                  {s.grau_risco}
                </span>
              </div>
            </div>
            <div className="flex items-center justify-between text-xs text-slate-600 mt-1.5">
              <span>
                📍 <b>{s.bairro}</b> ({s.curso}) •{' '}
                <span className="text-amber-800 font-semibold">{s.tipologia}</span>
              </span>
              <span className="font-bold text-red-600">
                {s.pessoas} pessoas ({s.edificacoes} edif.)
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
