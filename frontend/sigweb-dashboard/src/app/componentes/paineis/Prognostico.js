"use client";

import { comUnidade, handSimulado } from '../../lib/formatar';

/** Diagnóstico atual e prognóstico */
export default function Prognostico({
  verNoMapa,
  focarAlertas,
  situacao,
  meteo,
  ana,
  nivelMindu,
}) {
  return (
    <div className="p-4 overflow-y-auto space-y-4 flex-1 text-sm">
      {/* Banner de Ação do Alerta no Mapa */}
      {situacao && situacao.cor_alerta !== 'slate' && (
        <div className="p-3.5 rounded-xl bg-amber-50 border border-amber-300 flex items-center justify-between gap-3 shadow-xs">
          <div>
            <span className="font-black text-amber-950 uppercase text-xs block">
              🚨 Áreas em Alerta
            </span>
            <span className="text-xs text-amber-900 font-medium">
              Veja no mapa os setores críticos ativados pela cota e chuva em análise.
            </span>
          </div>
          <button
            onClick={() => verNoMapa(focarAlertas)}
            className="px-3 py-1.5 bg-amber-600 hover:bg-amber-700 text-white rounded-lg font-bold text-xs whitespace-nowrap transition-colors cursor-pointer shadow-xs shrink-0"
          >
            🎯 Ver no Mapa
          </button>
        </div>
      )}

      <div className="p-4 rounded-xl bg-[#081c15] text-white border border-[#1b4332] shadow-md">
        <div className="flex justify-between items-center mb-2">
          <span className="text-xs font-black uppercase tracking-wider text-[#93c02b]">
            1. Diagnóstico Hidrológico Atual (Tempo Real)
          </span>
          <span className="text-xs text-emerald-200/80 font-medium">
            {ana?.fonte_cota?.slice(0, 38)}...
          </span>
        </div>
        <p className="text-sm text-slate-100 leading-relaxed font-normal">
          {situacao
            ? situacao.diagnostico_texto
            : 'Carregando diagnóstico hidrometeorológico da Bacia do Mindu...'}
        </p>
        <div className="grid grid-cols-3 gap-2.5 mt-3.5 pt-3 border-t border-[#1b4332] text-center">
          <div>
            <span className="block text-xs font-bold text-emerald-200/80 uppercase">
              Rio Negro (Est. 14990000)
            </span>
            <span className="text-base font-black text-cyan-300">
              {comUnidade(situacao?.cota_rio_negro_m, ' m')}
            </span>
            <span className="block text-xs text-emerald-200/90">Porto de Manaus (ANA)</span>
          </div>
          <div>
            <span className="block text-xs font-bold text-emerald-200/80 uppercase">
              Igarapé do Mindu (Local)
            </span>
            <span className="text-base font-black text-amber-400">sem leitura</span>
            <span className="block text-xs text-amber-200">{nivelMindu?.texto || 'Régua do CEMADEN indisponível.'}</span>
          </div>
          <div>
            <span className="block text-xs font-bold text-emerald-200/80 uppercase">Área Suscetível (HAND)</span>
            <span className="text-base font-black text-rose-400">
              {comUnidade(situacao?.area_inundada_estimada_km2, ' km²')}
            </span>
            <span className="block text-xs text-emerald-200/90">
              {situacao?.modelo_hand?.corte_hand_ativo_m
                ? `Corte HAND ≤ ${situacao.modelo_hand.corte_hand_ativo_m}m`
                : 'Modelo HAND (limiar 10 ha)'}
            </span>
            {handSimulado(situacao) && (
              <span className="block text-xs font-bold text-amber-300">Dado simulado para teste</span>
            )}
          </div>
        </div>

      </div>

      {meteo?.previsao_3_dias?.length > 0 && (
        <div className="p-3.5 rounded-xl bg-blue-50/80 border border-blue-200 shadow-sm">
          <h4 className="text-xs font-black uppercase text-blue-900 mb-2.5">
            2. Previsão de Chuva em Manaus — 72h (modelo Open-Meteo)
          </h4>
          <div className="grid grid-cols-3 gap-2.5 text-center">
            {meteo.previsao_3_dias.map((d, i) => (
              <div key={d.data} className="bg-white p-2.5 rounded-lg border border-blue-100 shadow-xs">
                <div className="text-xs font-bold text-slate-600">
                  {i === 0 ? 'Hoje' : i === 1 ? 'Amanhã' : d.data}
                </div>
                <div className="text-base font-black text-blue-700 mt-0.5">
                  {comUnidade(d.chuva_prevista_mm, ' mm')}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="space-y-3">
        <div className="flex justify-between items-center">
          <h4 className="text-xs font-black uppercase text-slate-800">
            3. Prognóstico de Impacto e Protocolo de Resposta
          </h4>
          <span className="text-xs font-bold text-red-600">
            Tendência 24h: {situacao?.prognostico_24h?.tendencia || 'INDISPONÍVEL'}
          </span>
        </div>

        {situacao?.prognostico_24h?.matriz_prognostica?.map((item, idx) => (
          <div
            key={idx}
            className="p-3.5 rounded-xl border border-slate-200 bg-slate-50 hover:bg-white transition-colors shadow-xs"
          >
            <div className="font-black text-slate-900 text-sm">{item.compartimento}</div>
            <div className="text-xs text-amber-800 font-bold mt-0.5">
              Fenômeno: {item.fenomeno}
            </div>
            <p className="text-xs text-slate-700 mt-1 leading-relaxed">{item.impacto_previsto}</p>
            <div className="mt-2 pt-2 border-t border-slate-200 text-xs text-emerald-900 font-medium">
              🛡️ <b>Diretriz Defesa Civil:</b> {item.acao_defesa_civil}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
