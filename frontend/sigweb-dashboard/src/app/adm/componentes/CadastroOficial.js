"use client";

/** Publicação direta de um alerta oficial */
export default function CadastroOficial({
  setPickingPoint,
  pontoManual,
  oficialBairro,
  setOficialBairro,
  oficialNivel,
  setOficialNivel,
  oficialDesc,
  setOficialDesc,
  oficialLat,
  setOficialLat,
  oficialLng,
  setOficialLng,
  salvandoOficial,
  msgSucesso,
  setMsgSucesso,
  coordsPorBairro,
  sendToMap,
  cadastrarFocoOficialDireto,
}) {
  return (
    <div className="p-4 overflow-y-auto space-y-4 flex-1 text-xs">
      <div className="p-3.5 rounded-xl bg-blue-950 text-white border border-blue-800">
        <span className="text-[10px] font-bold uppercase tracking-wider text-blue-300 block mb-1">
          🛡️ Inserção Oficial Direta — Defesa Civil / Administração
        </span>
        <p className="text-[11px] text-blue-100 leading-relaxed">
          Use este formulário para registrar pontos confirmados por equipes de campo. Diferente do formulário público da sociedade, o ponto inserido aqui <b>entra diretamente como APROVADO (Pino Vermelho)</b> no mapa público.
        </p>
      </div>

      {msgSucesso && (
        <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-300 text-emerald-900 font-bold flex justify-between items-center">
          <span>{msgSucesso}</span>
          <button onClick={() => setMsgSucesso('')} className="text-emerald-700">
            ✕
          </button>
        </div>
      )}

      <form onSubmit={cadastrarFocoOficialDireto} className="space-y-3 bg-slate-50 p-4 rounded-xl border border-slate-200">
        <div className="bg-white p-3 rounded-lg border border-blue-200 space-y-2">
          <div className="flex items-center justify-between">
            <span className="font-bold text-slate-800">
              1. Coordenada Exata da Ocorrência:
            </span>
            <button
              type="button"
              onClick={() => {
                setPickingPoint(true);
                sendToMap({ type: 'START_PICK_POINT' });
              }}
              className="bg-blue-600 hover:bg-blue-700 text-white font-bold px-3 py-1.5 rounded-lg text-[11px] cursor-pointer"
            >
              🎯 Marcar Ponto no Mapa ao Lado
            </button>
          </div>
          <div className="grid grid-cols-2 gap-2">
            <div>
              <label className="block text-[10px] font-bold text-slate-500">Latitude:</label>
              <input
                type="number"
                step="0.0001"
                value={oficialLat}
                onChange={(e) => setOficialLat(e.target.value)}
                className="w-full bg-slate-50 border border-slate-300 rounded px-2 py-1 font-mono"
              />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-500">Longitude:</label>
              <input
                type="number"
                step="0.0001"
                value={oficialLng}
                onChange={(e) => setOficialLng(e.target.value)}
                className="w-full bg-slate-50 border border-slate-300 rounded px-2 py-1 font-mono"
              />
            </div>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-2.5">
          <div>
            <label className="block font-bold text-slate-700 mb-1">2. Bairro:</label>
            <select
              value={oficialBairro}
              onChange={(e) => {
                const b = e.target.value;
                setOficialBairro(b);
                if (!pontoManual && coordsPorBairro[b]) {
                  setOficialLat(coordsPorBairro[b][0]);
                  setOficialLng(coordsPorBairro[b][1]);
                }
              }}
              className="w-full bg-white border border-slate-300 rounded-lg px-2.5 py-2 font-semibold"
            >
              {Object.keys(coordsPorBairro).map((b) => (
                <option key={b} value={b}>
                  {b}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block font-bold text-slate-700 mb-1">3. Tipo / Severidade:</label>
            <select
              value={oficialNivel}
              onChange={(e) => setOficialNivel(e.target.value)}
              className="w-full bg-white border border-slate-300 rounded-lg px-2.5 py-2 font-medium"
            >
              <option value="Água na cintura / Invadiu residência (1m)">
                🌊 Inundação Severa (~1m)
              </option>
              <option value="Submersão severa / Palafita atingida (>1,5m)">
                🚨 Submersão Crítica (&gt;1,5m)
              </option>
              <option value="Risco de Deslizamento / Trinca no Barranco">
                ⛰️ Interdição por Risco de Deslizamento
              </option>
              <option value="Água no joelho (30cm a 60cm)">
                🌧️ Via Alagada / Trânsito Interrompido
              </option>
            </select>
          </div>
        </div>

        <div>
          <label className="block font-bold text-slate-700 mb-1">
            4. Laudo Sumário da Equipe / Ponto de Referência:
          </label>
          <textarea
            rows={3}
            required
            value={oficialDesc}
            onChange={(e) => setOficialDesc(e.target.value)}
            placeholder="Ex: Equipe em campo constatou transbordamento na margem esquerda do Mindu próximo à ponte..."
            className="w-full bg-white border border-slate-300 rounded-lg p-2.5"
          />
        </div>

        <button
          type="submit"
          disabled={salvandoOficial}
          className="w-full py-2.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white font-bold shadow-sm transition-colors cursor-pointer"
        >
          {salvandoOficial ? 'Publicando...' : '✅ Publicar Foco Oficial Diretamente no Mapa'}
        </button>
      </form>
    </div>
  );
}
