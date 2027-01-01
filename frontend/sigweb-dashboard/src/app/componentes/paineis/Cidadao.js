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
    <div className="px-5 md:px-8 py-4 overflow-y-auto space-y-4 flex-1 text-base">
      <div className="pb-1">
        <span className="text-sm font-semibold text-texto block mb-1">
          Em situação de emergência, acione a Defesa Civil (199).
        </span>
        <p className="text-sm text-suave leading-relaxed font-normal">
          Informe a localização da ocorrência de alagamento ou situação de risco. O registro somente é exibido no mapa público após curadoria técnica.
        </p>
      </div>

      {feedbackCidadao && (
        <div className="p-3.5 rounded bg-campo border border-borda text-suave space-y-1.5">
          <div className="flex justify-between items-center">
            <span className="font-semibold text-sm">
              Relato Recebido!{feedbackCidadao.protocolo ? ` Protocolo #${feedbackCidadao.protocolo}` : ''}
            </span>
            <button aria-label="Fechar aviso"
              onClick={() => setFeedbackCidadao(null)}
              className="text-acao font-semibold text-sm px-1"
            >
              Fechar
            </button>
          </div>
          <p className="text-sm">
            Seu alerta no bairro <b>{feedbackCidadao.bairro}</b> entrou na fila de análise técnica.
          </p>
          <p className="text-sm bg-campo px-2.5 py-1 rounded border border-borda font-semibold">
            Pré-Triagem SIG: {feedbackCidadao.score}
          </p>
        </div>
      )}

      <form onSubmit={enviarNovoRelato} className="space-y-3.5 bg-campo p-4 rounded border border-borda">
        <div className="bg-campo p-3.5 rounded border border-borda space-y-2.5">
          <div className="flex items-center justify-between">
            <div>
              <span className="font-semibold text-texto block text-sm">
                1. Marcar Ponto Exato no Mapa:
              </span>
              <span className="text-sm text-suave">
                Ao acionar esta opção, o painel será recolhido para seleção precisa do ponto no mapa.
              </span>
            </div>
            <button
              type="button"
              onClick={ativarModoEscolherNoMapa}
              className="bg-acao hover:bg-topo text-white font-semibold px-3.5 py-2 rounded text-sm transition-colors cursor-pointer shrink-0"
            >
              Marcar no Mapa
            </button>
          </div>

          <div className="grid grid-cols-3 gap-2.5 pt-1">
            <div>
              <label className="block text-sm font-semibold text-texto mb-0.5">Latitude:</label>
              <input
                type="number"
                step="0.0001"
                value={relatoLat}
                onChange={(e) => setRelatoLat(e.target.value)}
                className="w-full bg-campo border border-borda rounded px-2.5 py-1.5 text-sm font-medium"
              />
            </div>
            <div>
              <label className="block text-sm font-semibold text-texto mb-0.5">Longitude:</label>
              <input
                type="number"
                step="0.0001"
                value={relatoLng}
                onChange={(e) => setRelatoLng(e.target.value)}
                className="w-full bg-campo border border-borda rounded px-2.5 py-1.5 text-sm font-medium"
              />
            </div>
            <div>
              <label className="block text-sm font-semibold text-texto mb-0.5">Final Tel (Opc.):</label>
              <input
                type="text"
                maxLength={4}
                placeholder="Ex: 9821"
                value={relatoTel}
                onChange={(e) => setRelatoTel(e.target.value)}
                className="placeholder-suave w-full bg-campo border border-borda rounded px-2.5 py-1.5 text-sm font-medium"
              />
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <div>
            <label className="block font-semibold text-texto mb-1 text-sm">
              2. Bairro Detectado / Informado:
            </label>
            <select
              required
              value={relatoBairro}
              onChange={(e) => escolherBairro(e.target.value)}
              className="w-full bg-campo border border-borda rounded px-3 py-2 text-sm font-semibold text-texto"
            >
              <option value="" disabled>Escolha o bairro</option>
              {relatoBairro && !coordsPorBairro[relatoBairro] && <option value={relatoBairro}>{relatoBairro}</option>}
              {Object.keys(coordsPorBairro).map((b) => (
                <option key={b} value={b}>
                  {b}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block font-semibold text-texto mb-1 text-sm">
              3. Severidade / Nível da Água:
            </label>
            <select
              required
              value={relatoNivel}
              onChange={(e) => setRelatoNivel(e.target.value)}
              className="w-full bg-campo border border-borda rounded px-3 py-2 text-sm font-medium text-suave"
            >
              <option value="" disabled>Escolha o nível</option>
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
                Risco de Deslizamento / Barranco
              </option>
            </select>
          </div>
        </div>

        <div>
          <label className="block font-semibold text-texto mb-1 text-sm">
            4. Descrição da Ocorrência (Rua, ponto de referência e situação):
          </label>
          <textarea
            rows={3}
            required
            value={relatoDesc}
            onChange={(e) => setRelatoDesc(e.target.value)}
            placeholder="Ex: O igarapé transbordou próximo à ponte e a água já invadiu 4 residências..."
            className="placeholder-suave w-full bg-campo border border-borda rounded p-3 text-sm text-suave focus:outline-none focus:border-acao"
          />
        </div>

        {pontoMarcadoManualmente ? (
          <p className="text-sm font-semibold text-texto">Ponto informado: {relatoLat}, {relatoLng}</p>
        ) : (
          <label className="flex items-start gap-2 text-sm text-suave cursor-pointer">
            <input
              type="checkbox"
              checked={usarCentroBairro}
              disabled={!coordsPorBairro[relatoBairro]}
              onChange={(e) => confirmarCentroBairro(e.target.checked)}
              className="mt-0.5"
            />
            <span>Não marquei no mapa: usar o centro do bairro {relatoBairro && <b>{relatoBairro}</b>} como local aproximado.</span>
          </label>
        )}

        {erroRelato && (
          <p role="alert" className="text-sm font-semibold text-texto bg-campo border border-borda rounded px-3 py-2">
            {erroRelato}
          </p>
        )}

        <p className="text-[11px] leading-snug text-suave">
          <b>Privacidade:</b> são armazenadas as coordenadas, o bairro, a severidade, a descrição e, opcionalmente, os 4 dígitos finais do telefone. Após aprovação técnica, a ocorrência é publicada no mapa público sem identificação telefônica. Decorrido 1 ano, a descrição e os dígitos são descartados, mantendo-se apenas a localização aproximada. Recomenda-se não inserir nomes, telefones ou números de residência na descrição.
        </p>

        <button
          type="submit"
          disabled={enviandoRelato}
          className="w-full py-3 rounded bg-acao hover:bg-topo text-white font-semibold text-sm transition-colors cursor-pointer"
        >
          {enviandoRelato ? 'Enviando...' : 'Enviar relato'}
        </button>
      </form>
    </div>
  );
}
