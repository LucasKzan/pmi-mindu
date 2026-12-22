"use client";

import { handSimulado } from '../../lib/formatar';
import { contarPor } from '../../lib/totais';

/** Simulador de cota e chuva e filtros do mapa */
export default function Simulador({
  setores,
  filtroCurso,
  setFiltroCurso,
  filtroGrau,
  setFiltroGrau,
  filtroTipologia,
  setFiltroTipologia,
  filtroBairro,
  setFiltroBairro,
  cotaSimulada,
  chuvaSimulada,
  chuva24Simulada,
  simular,
  voltarAoTempoReal,
  limparFiltros,
  listaBairros,
  situacao,
  chuvaMedida,
  temFiltroAtivo,
}) {
  return (
    <div className="p-4 overflow-y-auto space-y-4 flex-1 text-sm">
      <div className="p-4 rounded-xl bg-[#081c15] text-white border border-[#1b4332] space-y-3.5 shadow-md">
        <div className="flex items-center justify-between">
          <span className="text-xs font-black uppercase tracking-wider text-[#93c02b]">
            🌊 1. Simulador de Cota &amp; Chuva Torrencial
          </span>
          <div className="flex items-center gap-1.5">
            <button
              onClick={() => {
                simular({ cota: 30.02, chuva: 50, chuva24: 60 }, 0);
              }}
              className="text-xs font-black bg-gradient-to-r from-red-600 to-amber-600 text-white px-2.5 py-1 rounded shadow-sm hover:brightness-110 cursor-pointer flex items-center gap-1"
              title="Modo Apresentação / Banca: pré-carrega de imediato o cenário recorde da grande cheia de 2021 (30,02 m) com uma chuva hipotética de 50 mm/h e 60 mm em 24 h"
            >
              <span>🏛️ Cheia Recorde 2021</span>
            </button>
            {(cotaSimulada !== null || chuvaSimulada !== null || chuva24Simulada !== null) && (
              <button
                onClick={() => {
                  voltarAoTempoReal();
                }}
                className="text-xs bg-[#589632] hover:bg-[#93c02b] text-white hover:text-slate-950 font-bold px-2.5 py-1 rounded cursor-pointer transition-colors"
              >
                Tempo Real
              </button>
            )}
          </div>
        </div>

        <div>
          <div className="flex justify-between text-sm mb-1.5 font-medium">
            <span className="text-slate-300">Nível do Rio Negro (Est. ANA 14990000):</span>
            <span className="font-black text-[#93c02b]">
              {cotaSimulada !== null
                ? `${cotaSimulada}m (Simulado)`
                : situacao?.cota_rio_negro_m != null ? `${situacao.cota_rio_negro_m}m (Real)` : 'indisponível'}
            </span>
          </div>
          <input
            type="range"
            min="15"
            max="35"
            step="0.01"
            value={
              cotaSimulada !== null
                ? cotaSimulada
                : situacao?.cota_rio_negro_m ?? 28
            }
            onChange={(e) => {
              simular({ cota: parseFloat(e.target.value) });
            }}
            className="w-full accent-blue-500 cursor-pointer h-2 bg-[#1b4332] rounded-lg"
          />
          <div className="flex justify-between text-xs text-emerald-200/80 font-medium mt-1">
            <span>15m (Vazante)</span>
            <span>27,5m (Alerta)</span>
            <span>30,02m (Cheia 2021)</span>
            <span>35m (Extremo)</span>
          </div>
          <p className="text-[11px] text-emerald-200/75 mt-1.5">
            {situacao?.modelo_hand?.corte_hand_ativo_m
              ? `Corte HAND ativo: ≤ ${situacao.modelo_hand.corte_hand_ativo_m}m — condicionante de jusante no Baixo Curso.`
              : 'Modelo HAND (limiar 10 ha) — condicionante de jusante no Baixo Curso.'}
            {handSimulado(situacao) && <b className="text-amber-300"> Valores do HAND simulados para teste.</b>}
          </p>
        </div>

        <div>
          <div className="flex justify-between text-sm mb-1.5 font-medium">
            <span className="text-slate-300">Chuva Torrencial na Bacia:</span>
            <span className="font-black text-amber-400">
              {chuvaSimulada !== null
                ? `${chuvaSimulada} mm/h`
                : chuvaMedida?.max_1h_mm != null ? `${chuvaMedida.max_1h_mm} mm/h (Medido)` : 'indisponível'}
            </span>
          </div>
          <input
            type="range"
            min="0"
            max="80"
            step="5"
            value={
              chuvaSimulada !== null
                ? chuvaSimulada
                : Math.round(chuvaMedida?.max_1h_mm || 0)
            }
            onChange={(e) => {
              simular({ chuva: parseFloat(e.target.value) });
            }}
            className="w-full accent-amber-500 cursor-pointer h-2 bg-[#1b4332] rounded-lg"
          />
          <div className="flex justify-between text-xs text-emerald-200/80 font-medium mt-1">
            <span>0 mm/h</span>
            <span>15 mm/h (Alerta)</span>
            <span>40 mm/h (Emergência)</span>
            <span>80 mm/h (Extremo)</span>
          </div>
        </div>

        <div>
          <div className="flex justify-between text-sm mb-1.5 font-medium">
            <label htmlFor="chuva-24h" className="text-slate-300">Chuva acumulada em 24 h:</label>
            <span className="font-black text-amber-400">
              {chuva24Simulada !== null
                ? `${chuva24Simulada} mm (Simulado)`
                : chuvaMedida?.max_24h_mm != null ? `${chuvaMedida.max_24h_mm} mm (Medido)` : 'indisponível'}
            </span>
          </div>
          <input
            id="chuva-24h"
            type="range"
            min="0"
            max="150"
            step="5"
            value={chuva24Simulada ?? Math.round(chuvaMedida?.max_24h_mm || 0)}
            onChange={(e) => {
              simular({ chuva24: parseFloat(e.target.value) });
            }}
            className="w-full accent-amber-500 cursor-pointer h-2 bg-[#1b4332] rounded-lg"
          />
          <div className="flex justify-between text-xs text-emerald-200/80 font-medium mt-1">
            <span>0 mm</span>
            <span>30 mm (Alerta)</span>
            <span>60 mm (Emergência)</span>
            <span>150 mm</span>
          </div>
          <p className="text-[11px] text-emerald-200/75 mt-1.5">
            Limiares de chuva são critério exploratório do projeto, não da Defesa Civil.
          </p>
        </div>
      </div>

      {/* Filtros Espaciais do Mapa */}
      <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-3.5 shadow-sm">
        <div className="flex items-center justify-between">
          <span className="font-black uppercase tracking-wider text-slate-800 text-xs">
            🔍 2. Filtrar Camadas do Mapa
          </span>
          {temFiltroAtivo && (
            <button
              onClick={limparFiltros}
              className="text-xs text-blue-600 font-bold hover:underline cursor-pointer"
            >
              Limpar Tudo
            </button>
          )}
        </div>

        <div className="space-y-3">
          <div>
            <label className="block font-bold text-slate-700 text-xs mb-1">
              Setor da Bacia:
            </label>
            <select
              value={filtroCurso}
              onChange={(e) => setFiltroCurso(e.target.value)}
              className="w-full bg-white border border-slate-300 rounded-lg px-3 py-2 text-sm font-medium text-slate-800 focus:outline-none focus:border-blue-600"
            >
              <option value="TODOS">Todos os Cursos (Bacia Inteira)</option>
              <option value="alto_curso">Alto Curso (Nascentes / Zona Leste-Norte)</option>
              <option value="medio_curso">Médio Curso (Corredor / Centro-Sul)</option>
              <option value="baixo_curso">Baixo Curso (Foz / Repiquete São Raimundo)</option>
            </select>
          </div>

          <div>
            <label className="block font-bold text-slate-700 text-xs mb-1">
              Grau de Risco (SGB/CPRM):
            </label>
            <select
              value={filtroGrau}
              onChange={(e) => setFiltroGrau(e.target.value)}
              className="w-full bg-white border border-slate-300 rounded-lg px-3 py-2 text-sm font-medium text-slate-800 focus:outline-none focus:border-blue-600"
            >
              <option value="TODOS">Grau de Risco: Todos ({setores?.length ?? '—'} setores)</option>
              <option value="Muito alto">🔴 Risco Muito Alto ({contarPor(setores, 'grau_risco', 'Muito alto')} setores)</option>
              <option value="Alto">🟠 Risco Alto ({contarPor(setores, 'grau_risco', 'Alto')} setores)</option>
            </select>
          </div>

          <div>
            <label className="block font-bold text-slate-700 text-xs mb-1">
              Tipologia do Processo:
            </label>
            <select
              value={filtroTipologia}
              onChange={(e) => setFiltroTipologia(e.target.value)}
              className="w-full bg-white border border-slate-300 rounded-lg px-3 py-2 text-sm font-medium text-slate-800 focus:outline-none focus:border-blue-600"
            >
              <option value="TODOS">Tipologia: Todas</option>
              <option value="Deslizamento">⛰️ Deslizamento ({contarPor(setores, 'tipologia_principal', 'Deslizamento')})</option>
              <option value="Enchente">🌊 Enchente ({contarPor(setores, 'tipologia_principal', 'Enchente')})</option>
              <option value="Alagamento">🌧️ Alagamento ({contarPor(setores, 'tipologia_principal', 'Alagamento')})</option>
              <option value="Erosão">🏜️ Erosão / Ravina ({contarPor(setores, 'tipologia_principal', 'Erosão')})</option>
              <option value="Inundação">💧 Inundação ({contarPor(setores, 'tipologia_principal', 'Inundação')})</option>
            </select>
          </div>

          <div>
            <label className="block font-bold text-slate-700 text-xs mb-1">
              Bairro Específico:
            </label>
            <select
              value={filtroBairro}
              onChange={(e) => setFiltroBairro(e.target.value)}
              className="w-full bg-white border border-slate-300 rounded-lg px-3 py-2 text-sm font-medium text-slate-800 focus:outline-none focus:border-blue-600"
            >
              <option value="TODOS">Bairro: Todos</option>
              {listaBairros.map((b) => (
                <option key={b} value={b}>
                  {b}
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>
    </div>
  );
}
