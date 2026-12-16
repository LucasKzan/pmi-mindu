"use client";

import { coordsPorBairro } from '../../lib/bairros';

/** Formulário de relato do cidadão */
export default function Cidadao({
  pontoMarcadoManualmente,
  relatoBairro,
  escolherBairro,
  usarCentroBairro,
  confirmarCentroBairro,
  erroRelato,
  relatoNivel,
  setRelatoNivel,
  relatoDesc,
  setRelatoDesc,
  relatoTel,
  setRelatoTel,
  relatoLat,
  setRelatoLat,
  relatoLng,
  setRelatoLng,
  enviandoRelato,
  feedbackCidadao,
  setFeedbackCidadao,
  ativarModoEscolherNoMapa,
  enviarNovoRelato,
}) {
  return (
    <div className="p-4 overflow-y-auto space-y-4 flex-1 text-sm">
      <div className="p-3.5 rounded-xl bg-red-950 text-white border border-red-800 shadow-md">
        <span className="text-xs font-black uppercase tracking-wider text-red-300 block mb-1">
          📱 Portal Público de Ciência Cidadã — Bacia do Mindu
        </span>
        <p className="text-xs text-red-100 leading-relaxed font-normal">
          Informe pontos de alagamento ou risco na sua rua. Todo relato passa por <b>Triagem Geoespacial Automática + Curadoria ADM</b> antes de ser publicado no Mapa Oficial.
        </p>
      </div>

      {feedbackCidadao && (
        <div className="p-3.5 rounded-xl bg-emerald-50 border border-emerald-300 text-emerald-900 space-y-1.5 shadow-xs">
          <div className="flex justify-between items-center">
            <span className="font-black text-sm">
              ✅ Relato Recebido!{feedbackCidadao.protocolo ? ` Protocolo #${feedbackCidadao.protocolo}` : ''}
            </span>
            <button aria-label="Fechar aviso"
              onClick={() => setFeedbackCidadao(null)}
              className="text-emerald-700 font-bold text-xs px-1"
            >
              ✕
            </button>
          </div>
          <p className="text-xs">
            Seu alerta no bairro <b>{feedbackCidadao.bairro}</b> entrou na fila de análise técnica.
          </p>
          <p className="text-xs font-mono bg-white px-2.5 py-1 rounded border border-emerald-200 font-bold">
            🤖 Pré-Triagem SIG: {feedbackCidadao.score}
          </p>
        </div>
      )}

      <form onSubmit={enviarNovoRelato} className="space-y-3.5 bg-slate-50 p-4 rounded-xl border border-slate-200 shadow-xs">
        <div className="bg-white p-3.5 rounded-lg border border-blue-200 space-y-2.5">
          <div className="flex items-center justify-between">
            <div>
              <span className="font-bold text-slate-800 block text-xs">
                1. Marcar Ponto Exato no Mapa:
              </span>
              <span className="text-xs text-slate-500">
                Ao clicar, esta janela recolhe para você clicar na rua exata.
              </span>
            </div>
            <button
              type="button"
              onClick={ativarModoEscolherNoMapa}
              className="bg-blue-600 hover:bg-blue-700 text-white font-bold px-3.5 py-2 rounded-lg text-xs shadow-sm transition-colors cursor-pointer shrink-0"
            >
              🎯 Marcar no Mapa
            </button>
          </div>

          <div className="grid grid-cols-3 gap-2.5 pt-1">
            <div>
              <label className="block text-xs font-bold text-slate-600 mb-0.5">Latitude:</label>
              <input
                type="number"
                step="0.0001"
                value={relatoLat}
                onChange={(e) => setRelatoLat(e.target.value)}
                className="w-full bg-slate-50 border border-slate-300 rounded px-2.5 py-1.5 font-mono text-xs font-medium"
              />
            </div>
            <div>
              <label className="block text-xs font-bold text-slate-600 mb-0.5">Longitude:</label>
              <input
                type="number"
                step="0.0001"
                value={relatoLng}
                onChange={(e) => setRelatoLng(e.target.value)}
                className="w-full bg-slate-50 border border-slate-300 rounded px-2.5 py-1.5 font-mono text-xs font-medium"
              />
            </div>
            <div>
              <label className="block text-xs font-bold text-slate-600 mb-0.5">Final Tel (Opc.):</label>
              <input
                type="text"
                maxLength={4}
                placeholder="Ex: 9821"
                value={relatoTel}
                onChange={(e) => setRelatoTel(e.target.value)}
                className="w-full bg-white border border-slate-300 rounded px-2.5 py-1.5 text-xs font-medium"
              />
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <div>
            <label className="block font-bold text-slate-700 mb-1 text-xs">
              2. Bairro Detectado / Informado:
            </label>
            <select
              value={relatoBairro}
              onChange={(e) => escolherBairro(e.target.value)}
              className="w-full bg-white border border-slate-300 rounded-lg px-3 py-2 text-sm font-semibold text-slate-800"
            >
              {Object.keys(coordsPorBairro).map((b) => (
                <option key={b} value={b}>
                  {b}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block font-bold text-slate-700 mb-1 text-xs">
              3. Severidade / Nível da Água:
            </label>
            <select
              value={relatoNivel}
              onChange={(e) => setRelatoNivel(e.target.value)}
              className="w-full bg-white border border-slate-300 rounded-lg px-3 py-2 text-sm font-medium text-slate-800"
            >
              <option value="Lâmina na rua / Tornozelo (até 15cm)">
                Lâmina na rua / Tornozelo (até 15cm)
              </option>
              <option value="Água no joelho (30cm a 60cm)">
                Água no joelho (30cm a 60cm)
              </option>
              <option value="Água na cintura / Invadiu residência (1m)">
                Água na cintura / Invadiu casa (~1m)
              </option>
              <option value="Submersão severa / Palafita atingida (>1,5m)">
                Submersão severa / Palafita (&gt;1,5m)
              </option>
              <option value="Risco de Deslizamento / Trinca no Barranco">
                ⛰️ Risco de Deslizamento / Barranco
              </option>
            </select>
          </div>
        </div>

        <div>
          <label className="block font-bold text-slate-700 mb-1 text-xs">
            4. Descrição da Ocorrência (Rua, ponto de referência e situação):
          </label>
          <textarea
            rows={3}
            required
            value={relatoDesc}
            onChange={(e) => setRelatoDesc(e.target.value)}
            placeholder="Ex: O igarapé transbordou próximo à ponte e a água já invadiu 4 residências..."
            className="w-full bg-white border border-slate-300 rounded-lg p-3 text-sm text-slate-800 focus:outline-none focus:border-red-600"
          />
        </div>

        {pontoMarcadoManualmente ? (
          <p className="text-xs font-bold text-emerald-800">✓ Ponto informado: {relatoLat}, {relatoLng}</p>
        ) : (
          <label className="flex items-start gap-2 text-xs text-slate-700 cursor-pointer">
            <input
              type="checkbox"
              checked={usarCentroBairro}
              onChange={(e) => confirmarCentroBairro(e.target.checked)}
              className="mt-0.5"
            />
            <span>Não marquei no mapa: usar o centro do bairro <b>{relatoBairro}</b> como local aproximado.</span>
          </label>
        )}

        {erroRelato && (
          <p role="alert" className="text-xs font-bold text-red-800 bg-red-50 border border-red-300 rounded-lg px-3 py-2">
            {erroRelato}
          </p>
        )}

        <p className="text-[11px] leading-snug text-slate-600">
          <b>Privacidade:</b> guardamos o local, o bairro, o nível da água, a descrição e, se informados, os 4 dígitos
          do telefone. Depois de aprovado, o relato aparece no mapa público (sem o telefone). Após 1 ano, apagamos a
          descrição e os dígitos e deixamos só o local aproximado. Não escreva nomes, telefones nem o número de
          casas na descrição.
        </p>

        <button
          type="submit"
          disabled={enviandoRelato}
          className="w-full py-3 rounded-lg bg-red-600 hover:bg-red-700 text-white font-bold text-sm shadow-sm transition-colors cursor-pointer"
        >
          {enviandoRelato ? 'Enviando...' : '📨 Enviar Relato para Triagem Técnica'}
        </button>
      </form>
    </div>
  );
}
