"use client";

import { getApiUrl } from '../../config';

/** Fila de moderação dos relatos */
export default function Fila({
  loading,
  filtroStatus,
  setFiltroStatus,
  busca,
  setBusca,
  sendToMap,
  moderarItem,
  aprovarLoteAltaConfiabilidade,
  kpis,
  relatosFiltrados,
}) {
  return (
    <div className="flex-1 flex flex-col overflow-hidden p-3.5 gap-2.5 text-xs">
      <div className="flex flex-wrap items-center justify-between gap-2 bg-slate-50 p-2 rounded-xl border border-slate-200">
        <div className="flex space-x-1">
          {[
            { id: 'PENDENTE', label: `Pendentes (${kpis.pendentes})` },
            { id: 'APROVADO', label: `Aprovados (${kpis.aprovados})` },
            { id: 'REJEITADO', label: `Rejeitados (${kpis.rejeitados})` },
            { id: 'ENCERRADO', label: `Encerrados (${kpis.encerrados})` },
            { id: 'TODOS', label: `Todos (${kpis.total})` },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setFiltroStatus(tab.id)}
              className={`px-2.5 py-1 rounded-lg text-[11px] font-bold transition-colors cursor-pointer ${
                filtroStatus === tab.id
                  ? 'bg-slate-900 text-white'
                  : 'bg-white text-slate-600 border border-slate-300 hover:bg-slate-100'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {kpis.altaConf > 0 && (
          <button
            onClick={aprovarLoteAltaConfiabilidade}
            className="bg-emerald-600 hover:bg-emerald-700 text-white font-bold px-2.5 py-1 rounded-lg text-[10px] shadow-sm flex items-center gap-1 cursor-pointer"
            title="Aprovar automaticamente todos os pendentes que caíram perto de setores oficiais SGB/CPRM"
          >
            <svg className="w-3 h-3" fill="none" stroke="currentColor" strokeWidth="2.4" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
            <span>Aprovar {kpis.altaConf} de Alta Conf.</span>
          </button>
        )}
      </div>

      <div className="relative">
        <svg className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
        </svg>
        <input
          type="text"
          value={busca}
          onChange={(e) => setBusca(e.target.value)}
          placeholder="Filtrar relatos por bairro, rua, palavra-chave ou ID..."
          className="w-full pl-8 pr-3 py-1.5 border border-slate-300 rounded-lg text-xs focus:outline-none focus:border-slate-800"
        />
      </div>

      <div className="flex-1 overflow-y-auto space-y-2.5 pr-1">
        {relatosFiltrados.map((r) => (
          <div
            key={r.id}
            className={`p-3 rounded-xl border transition-all ${
              r.status === 'PENDENTE'
                ? 'bg-amber-50/60 border-amber-300 shadow-xs'
                : r.status === 'APROVADO'
                ? 'bg-white border-emerald-300'
                : 'bg-slate-100 border-slate-300 opacity-75'
            }`}
          >
            <div className="flex justify-between items-start">
              <div>
                <span
                  className={`inline-block px-2 py-0.5 rounded text-[9px] font-extrabold uppercase mr-1.5 ${
                    r.status === 'PENDENTE'
                      ? 'bg-amber-400 text-slate-950'
                      : r.status === 'APROVADO'
                      ? 'bg-emerald-600 text-white'
                      : 'bg-slate-600 text-white'
                  }`}
                >
                  {r.status}
                </span>
                <span className="font-bold text-slate-900">
                  #{r.id} • {r.bairro}
                </span>
                <span className="text-[10px] text-slate-500 ml-1.5">
                  ({r.data})
                </span>
              </div>

              <button
                onClick={() =>
                  sendToMap({
                    type: 'ZOOM_SECTOR',
                    lat: r.lat,
                    lng: r.lng,
                  })
                }
                className="text-[10px] bg-blue-50 hover:bg-blue-100 text-blue-800 font-bold px-2.5 py-1 rounded-lg border border-blue-200 flex items-center gap-1 cursor-pointer"
              >
                <svg className="w-3 h-3" fill="none" stroke="currentColor" strokeWidth="2.2" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
                <span>Inspecionar</span>
              </button>
            </div>

            <div className="mt-1.5 text-[11px] font-bold text-red-700 flex items-center gap-1">
              <svg className="w-3.5 h-3.5 shrink-0" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
              </svg>
              <span>Severidade: {r.nivel_agua}</span>
            </div>

            <p className="mt-1 text-[11px] text-slate-800 bg-white p-2 rounded-lg border border-slate-200">
              &ldquo;{r.descricao}&rdquo;
            </p>

            {r.foto && String(r.foto).startsWith('/uploads/') && (
              <a href={getApiUrl(r.foto)} target="_blank" rel="noreferrer">
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img
                  src={getApiUrl(r.foto)}
                  alt={`Foto do relato #${r.id}`}
                  className="mt-1.5 w-full max-h-40 object-cover rounded-lg border border-slate-200"
                />
              </a>
            )}

            <div className="mt-1.5 text-[10px] font-mono bg-slate-900 text-emerald-300 px-2.5 py-1.5 rounded-lg flex items-center gap-1.5">
              <svg className="w-3.5 h-3.5 text-emerald-400 shrink-0" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
              </svg>
              <span><b>Parecer IA/SIG:</b> {r.score_veracidade}</span>
            </div>

            <div className="mt-2.5 pt-2 border-t border-slate-200 flex items-center justify-between">
              <span className="text-[10px] text-slate-500 font-mono">
                {Number(r.lat).toFixed(4)}, {Number(r.lng).toFixed(4)} • Tel: {r.telefone}
              </span>

              <div className="flex space-x-1.5">
                {r.status !== 'APROVADO' && (
                  <button
                    onClick={() => moderarItem(r.id, 'APROVADO', r.lat, r.lng)}
                    className="bg-emerald-600 hover:bg-emerald-700 text-white font-bold px-2.5 py-1 rounded-lg text-[11px] shadow-xs flex items-center gap-1 cursor-pointer"
                  >
                    <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" strokeWidth="2.4" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
                    </svg>
                    <span>Aprovar</span>
                  </button>
                )}
                {r.status === 'APROVADO' && (
                  <button
                    onClick={() => moderarItem(r.id, 'ENCERRADO', r.lat, r.lng)}
                    className="bg-sky-600 hover:bg-sky-700 text-white font-bold px-2.5 py-1 rounded-lg text-[11px] shadow-xs flex items-center gap-1 cursor-pointer"
                    title="Remove o pino do mapa e avisa o Canal que o alagamento acabou"
                  >
                    <span>🏁 Encerrar</span>
                  </button>
                )}
                {r.status !== 'REJEITADO' && (
                  <button
                    onClick={() => moderarItem(r.id, 'REJEITADO', r.lat, r.lng)}
                    className="bg-amber-600 hover:bg-amber-700 text-white font-bold px-2.5 py-1 rounded-lg text-[11px] shadow-xs flex items-center gap-1 cursor-pointer"
                  >
                    <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" strokeWidth="2.4" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
                    </svg>
                    <span>Rejeitar</span>
                  </button>
                )}
                <button
                  onClick={() => window.confirm(`Arquivar o relato #${r.id}?`) && moderarItem(r.id, 'EXCLUIR', r.lat, r.lng)}
                  className="bg-slate-200 hover:bg-red-600 text-slate-700 hover:text-white font-bold px-2 py-1 rounded-lg text-[11px] transition-colors flex items-center justify-center cursor-pointer"
                  title="Arquivar: sai do mapa e da fila, mas continua na exportação" aria-label="Arquivar relato"
                >
                  <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                  </svg>
                </button>
              </div>
            </div>
          </div>
        ))}

        {relatosFiltrados.length === 0 && (
          <div className="p-8 text-center text-slate-400 border border-dashed border-slate-300 rounded-xl">
            {loading
              ? 'Carregando fila de relatos...'
              : `Nenhum relato encontrado com o status "${filtroStatus}".`}
          </div>
        )}
      </div>
    </div>
  );
}
