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
      <div className="p-3.5 rounded bg-faixa text-texto border border-borda">
        <span className="text-xs font-semibold text-acao block mb-1">
          🛡️ Inserção Oficial Direta — Defesa Civil / Administração
        </span>
        <p className="text-xs text-suave leading-relaxed">
          Use este formulário para registrar pontos confirmados por equipes de campo. Diferente do formulário público da sociedade, o ponto inserido aqui <b>entra diretamente como APROVADO (Pino Vermelho)</b> no mapa público.
        </p>
      </div>

      {msgSucesso && (
        <div className="p-3 rounded bg-faixa border border-borda text-acao font-semibold flex justify-between items-center">
          <span>{msgSucesso}</span>
          <button onClick={() => setMsgSucesso('')} className="text-acao">
            ✕
          </button>
        </div>
      )}

      <form onSubmit={cadastrarFocoOficialDireto} className="space-y-3 bg-campo p-4 rounded border border-borda">
        <div className="bg-campo p-3 rounded border border-borda space-y-2">
          <div className="flex items-center justify-between">
            <span className="font-semibold text-texto">
              1. Coordenada Exata da Ocorrência:
            </span>
            <button
              type="button"
              onClick={() => {
                setPickingPoint(true);
                sendToMap({ type: 'START_PICK_POINT' });
              }}
              className="bg-acao hover:bg-topo text-white font-semibold px-3 py-1.5 rounded text-xs cursor-pointer"
            >
              🎯 Marcar Ponto no Mapa ao Lado
            </button>
          </div>
          <div className="grid grid-cols-2 gap-2">
            <div>
              <label className="block text-xs font-semibold text-suave">Latitude:</label>
              <input
                type="number"
                step="0.0001"
                value={oficialLat}
                onChange={(e) => setOficialLat(e.target.value)}
                className="placeholder-suave w-full bg-campo border border-borda rounded px-2 py-1 font-mono"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-suave">Longitude:</label>
              <input
                type="number"
                step="0.0001"
                value={oficialLng}
                onChange={(e) => setOficialLng(e.target.value)}
                className="placeholder-suave w-full bg-campo border border-borda rounded px-2 py-1 font-mono"
              />
            </div>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-2.5">
          <div>
            <label className="block font-semibold text-texto mb-1">2. Bairro:</label>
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
              className="w-full bg-campo border border-borda rounded px-2.5 py-2 font-semibold"
            >
              {Object.keys(coordsPorBairro).map((b) => (
                <option key={b} value={b}>
                  {b}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block font-semibold text-texto mb-1">3. Tipo / Severidade:</label>
            <select
              value={oficialNivel}
              onChange={(e) => setOficialNivel(e.target.value)}
              className="w-full bg-campo border border-borda rounded px-2.5 py-2 font-medium"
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
          <label className="block font-semibold text-texto mb-1">
            4. Laudo Sumário da Equipe / Ponto de Referência:
          </label>
          <textarea
            rows={3}
            required
            value={oficialDesc}
            onChange={(e) => setOficialDesc(e.target.value)}
            placeholder="Ex: Equipe em campo constatou transbordamento na margem esquerda do Mindu próximo à ponte..."
            className="placeholder-suave w-full bg-campo border border-borda rounded p-2.5"
          />
        </div>

        <button
          type="submit"
          disabled={salvandoOficial}
          className="w-full py-2.5 rounded bg-acao hover:bg-topo text-white font-semibold transition-colors cursor-pointer"
        >
          {salvandoOficial ? 'Publicando...' : '✅ Publicar Foco Oficial Diretamente no Mapa'}
        </button>
      </form>
    </div>
  );
}
