"use client";

import { comUnidade, diaEHora, handSimulado } from '../../lib/formatar';

/** Diagnóstico atual e prognóstico */
export default function Prognostico({
  verNoMapa,
  focarAlertas,
  situacao,
  meteo,
  ana,
  nivelMindu,
  falhou,
}) {
  if (!situacao) return <p className="px-5 md:px-8 py-4">{falhou ? "Sem conexão com o servidor. Nova tentativa em instantes." : "Consultando as fontes."}</p>;

  return (
    <div className="px-5 md:px-8 py-4 overflow-y-auto space-y-4 flex-1 text-base">
      {/* Banner de Ação do Alerta no Mapa */}
      {situacao.setores_sgb_criticos_count > 0 && (
        <div className="p-3.5 rounded bg-white border border-slate-300 flex items-center justify-between gap-3">
          <div>
            <span className="font-semibold text-slate-700 text-sm block">
              Setores em atenção
            </span>
            <span className="text-sm text-slate-700 font-medium">
              Veja no mapa os setores críticos ativados pela cota e chuva em análise.
            </span>
          </div>
          <button
            onClick={() => verNoMapa(focarAlertas)}
            className="px-3 py-1.5 bg-[#24503d] hover:bg-mata text-white rounded font-semibold text-sm whitespace-nowrap transition-colors cursor-pointer shrink-0"
          >
            Ver no mapa
          </button>
        </div>
      )}

      <div className="pb-1">
        <div className="flex justify-between items-center mb-2">
          <span className="text-sm font-semibold text-slate-700">
            1. Diagnóstico Hidrológico Atual (Tempo Real)
          </span>
          <span className="text-sm text-slate-700 font-medium">
            {ana?.fonte_cota}
          </span>
        </div>
        <p className="text-sm text-slate-700 leading-relaxed font-normal">
          {situacao.diagnostico_texto}
        </p>
        <div className="grid grid-cols-3 gap-2.5 mt-3.5 pt-3 border-t border-slate-300 text-center">
          <div>
            <span className="block text-sm font-semibold text-slate-700">
              Rio Negro (Est. 14990000)
            </span>
            <span className="text-base font-semibold text-slate-700">
              {comUnidade(situacao?.cota_rio_negro_m, ' m')}
            </span>
            <span className="block text-sm text-slate-700">Porto de Manaus (ANA)</span>
          </div>
          <div>
            <span className="block text-sm font-semibold text-slate-700">
              Igarapé do Mindu (Local)
            </span>
            <span className="text-base font-semibold text-slate-700">sem leitura</span>
            <span className="block text-sm text-slate-700">{nivelMindu?.texto || 'Régua do CEMADEN indisponível.'}</span>
          </div>
          <div>
            <span className="block text-sm font-semibold text-slate-700">Área Suscetível (HAND)</span>
            <span className="text-base font-semibold text-slate-700">
              {comUnidade(situacao?.area_inundada_estimada_km2, ' km²')}
            </span>
            <span className="block text-sm text-slate-700">
              {situacao?.modelo_hand?.corte_hand_ativo_m
                ? `HAND da ANA, até ${situacao.modelo_hand.corte_hand_ativo_m} m`
                : 'HAND da ANA'}
            </span>
            {handSimulado(situacao) && (
              <span className="block text-sm font-semibold text-slate-700">Dado simulado para teste</span>
            )}
          </div>
        </div>

      </div>

      <div className="p-3.5 rounded bg-white border border-slate-300">
        <h4 className="text-sm font-semibold text-slate-700 mb-2.5">
          2. Previsão de Chuva em Manaus — 72h (modelo Open-Meteo)
        </h4>
        {meteo?.previsao_3_dias?.length > 0 ? (
          <div className="grid grid-cols-3 gap-2.5 text-center">
            {meteo.previsao_3_dias.map((d, i) => (
              <div key={d.data} className="bg-white p-2.5 rounded border border-slate-300">
                <div className="text-sm font-semibold text-slate-700">
                  {i === 0 ? 'Hoje' : i === 1 ? 'Amanhã' : diaEHora(`${d.data}T12:00-04:00`).split(',')[0]}
                </div>
                <div className="text-base font-semibold text-slate-700 mt-0.5">
                  {comUnidade(d.chuva_prevista_mm, ' mm')}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-sm text-slate-700">Previsão indisponível agora. A aba Fontes mostra o estado de cada fonte.</p>
        )}
      </div>

      <div className="space-y-3">
        <div className="flex justify-between items-center">
          <h4 className="text-sm font-semibold text-slate-700">
            3. Prognóstico de Impacto e Protocolo de Resposta
          </h4>
          <span className="text-sm font-semibold text-slate-700">
            Tendência 24h: {(situacao?.prognostico_24h?.tendencia || 'indisponível').toLowerCase()}
          </span>
        </div>

        {situacao?.prognostico_24h?.matriz_prognostica?.map((item, idx) => (
          <div
            key={idx}
            className="p-3.5 rounded border border-slate-300 bg-white hover:bg-white transition-colors"
          >
            <div className="font-semibold text-slate-700 text-sm">{item.compartimento}</div>
            <div className="text-sm text-slate-700 font-semibold mt-0.5">
              Fenômeno: {item.fenomeno}
            </div>
            <p className="text-sm text-slate-700 mt-1 leading-relaxed">{item.impacto_previsto}</p>
            <div className="mt-2 pt-2 border-t border-slate-300 text-sm text-slate-700 font-medium">
              <b>Diretriz Defesa Civil:</b> {item.acao_defesa_civil}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
