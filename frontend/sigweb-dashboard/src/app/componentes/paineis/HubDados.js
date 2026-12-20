"use client";

import { numeroBR } from '../../lib/formatar';
/** Download de dados */
export default function HubDados({
  resumo,
  hubDataset,
  setHubDataset,
  hubCotaMax,
  setHubCotaMax,
  hubDiasHist,
  setHubDiasHist,
  hubPreview,
  loadingHub,
  getHubDownloadUrl,
}) {
  return (
    <div className="p-4 overflow-y-auto space-y-4 flex-1 text-sm">
      <div className="p-3.5 rounded-xl bg-slate-900 text-white border border-slate-700 shadow-md">
        <span className="text-xs font-black uppercase tracking-wider text-emerald-400 block mb-1">
          📦 IDE &amp; Hub de Extração Multi-Formato (On-the-Fly)
        </span>
        <p className="text-xs text-slate-300 leading-relaxed font-normal">
          Selecione a base oficial ou conector online externo abaixo para converter em memória e baixar nos formatos <b>.CSV (com latitude e longitude em WGS 84)</b>, <b>.GeoJSON</b>, <b>.Shapefile (.ZIP)</b>, <b>.GeoPackage (.GPKG)</b> ou <b>.KML</b>.
        </p>
      </div>

      <div className="space-y-3 bg-slate-50 p-3.5 rounded-xl border border-slate-200 shadow-xs">
        <div>
          <label className="block font-bold text-slate-700 text-xs mb-1.5">
            1. Escolha a Base de Dados ou Conector Online:
          </label>
          <select
            value={hubDataset}
            onChange={(e) => setHubDataset(e.target.value)}
            className="w-full bg-white border border-slate-300 rounded-lg px-3 py-2 text-sm font-semibold text-slate-800 focus:outline-none focus:border-blue-600"
          >
            <optgroup label="🌐 Conectores Externos (Consultados Online via API)">
              <option value="clima_hidrologia_online">
                🌧️ Série Histórica Climática &amp; Hidrológica (API Open-Meteo / ANA)
              </option>
              <option value="saude_infodengue_online">
                🏥 Vigilância Epidemiológica — Dengue &amp; Clima em Manaus (API InfoDengue Fiocruz)
              </option>
              <option value="equipamentos_osm_online">
                🏫 Escolas, Hospitais e UBSs na Bacia do Mindu (API OpenStreetMap Overpass)
              </option>
            </optgroup>
            <optgroup label="🗺️ Acervo Geoespacial Oficial da Bacia do Mindu">
              <option value="areas_risco_sgb">
                ⚠️ Polígonos e Laudos de Risco Geológico/Hidrológico (SGB/CPRM — {resumo?.total_setores_risco ?? '—'} áreas)
              </option>
              <option value="domicilios_inundacao">
                🏠 Pontos de Domicílios Afetados por Inundação + Cota Hipsométrica ({numeroBR(resumo?.total_domicilios_inundacao)} pts)
              </option>
              <option value="bairros_censo_2022">
                📊 Bairros do Censo 2022 (IBGE) na Bacia
              </option>
              <option value="bairros_mindu">
                🏘️ Limites de Bairros da Bacia + Contagem de Inundações (17 bairros)
              </option>
              <option value="rede_drenagem">
                💧 Rede de Drenagem Oficial do Igarapé do Mindu (968 trechos válidos / 175 km)
              </option>
              <option value="compartimentos_bacia">
                📐 Setores da Bacia (Alto Curso, Médio Curso, Baixo Curso)
              </option>
            </optgroup>
          </select>
        </div>

        {hubDataset === 'areas_risco_sgb' && (
          <div className="p-2.5 rounded-lg bg-amber-50 border border-amber-200 text-xs text-amber-900 leading-snug">
            <b>Nota Metodológica (SGB):</b> Os setores de risco (Revisita 2019) e a carta de suscetibilidade (2024, 1:95.000) são produtos técnicos distintos. Nenhum deles equivale automaticamente à delimitação de uma inundação observada em campo.
          </div>
        )}

        {hubDataset === 'clima_hidrologia_online' && (
          <div className="p-2.5 rounded-lg bg-sky-50 border border-sky-200 text-xs text-sky-900 leading-snug">
            <b>Nota Metodológica (Chuva &amp; Nível):</b> Séries pluviométricas (CEMADEN/INMET/Open-Meteo) e fluviométricas (ANA Est. 14990000 - Rio Negro) alimentam gráficos e indicadores; não constituem polígonos de inundação. Registros CEMADEN originais são em UTC.
          </div>
        )}

        {(hubDataset === 'domicilios_inundacao' || hubDataset === 'areas_risco_sgb') && (
          <div>
            <div className="flex justify-between text-xs mb-1.5">
              <span className="font-semibold text-slate-700">
                Filtrar por Cota Altimétrica Máxima (Hipsometria):
              </span>
              <span className="font-bold text-blue-700">Até {hubCotaMax}m de altitude</span>
            </div>
            <input
              type="range"
              min="15"
              max="115"
              step="1"
              value={hubCotaMax}
              onChange={(e) => setHubCotaMax(parseInt(e.target.value, 10))}
              className="w-full accent-blue-600 cursor-pointer h-2 bg-slate-200 rounded-lg"
            />
          </div>
        )}

        {hubDataset === 'clima_hidrologia_online' && (
          <div>
            <label className="block font-semibold text-slate-700 text-xs mb-1">
              Janela Histórica da Consulta Online:
            </label>
            <select
              value={hubDiasHist}
              onChange={(e) => setHubDiasHist(parseInt(e.target.value, 10))}
              className="w-full bg-white border border-slate-300 rounded-lg px-3 py-2 text-sm font-medium"
            >
              <option value={15}>Últimos 15 dias + 3 dias de previsão</option>
              <option value={30}>Últimos 30 dias + 3 dias de previsão</option>
              <option value={60}>Últimos 60 dias + 3 dias de previsão</option>
              <option value={90}>Últimos 90 dias (Trimestre completo)</option>
            </select>
          </div>
        )}
      </div>

      <div className="space-y-2.5">
        <span className="block font-bold text-slate-800 text-xs">
          2. Baixar Pacote Convertido em Tempo Real:
        </span>
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
          <a
            href={getHubDownloadUrl('csv')}
            target="_blank"
            rel="noreferrer"
            className="flex items-center justify-center bg-emerald-600 hover:bg-emerald-700 text-white font-bold py-2.5 px-3 rounded-lg shadow-sm transition-colors text-xs"
          >
            📊 .CSV (Excel)
          </a>
          <a
            href={getHubDownloadUrl('shp')}
            target="_blank"
            rel="noreferrer"
            className="flex items-center justify-center bg-[#589632] hover:bg-[#93c02b] text-white hover:text-slate-950 font-bold py-2.5 px-3 rounded-lg shadow-sm transition-colors border border-[#93c02b]/50 text-xs"
          >
            🗺️ .SHP (QGIS .zip)
          </a>
          <a
            href={getHubDownloadUrl('geojson')}
            target="_blank"
            rel="noreferrer"
            className="flex items-center justify-center bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-2.5 px-3 rounded-lg shadow-sm transition-colors text-xs"
          >
            🌐 .GeoJSON
          </a>
          <a
            href={getHubDownloadUrl('gpkg')}
            target="_blank"
            rel="noreferrer"
            className="flex items-center justify-center bg-slate-800 hover:bg-slate-900 text-white font-bold py-2.5 px-3 rounded-lg shadow-sm transition-colors text-xs"
          >
            🗄️ .GPKG (OGC)
          </a>
          <a
            href={getHubDownloadUrl('kml')}
            target="_blank"
            rel="noreferrer"
            className="flex items-center justify-center bg-amber-600 hover:bg-amber-700 text-white font-bold py-2.5 px-3 rounded-lg shadow-sm transition-colors col-span-2 sm:col-span-1 text-xs"
          >
            🌍 .KML (Earth)
          </a>
        </div>
      </div>

      <div className="border border-slate-200 rounded-xl overflow-hidden bg-white shadow-xs">
        <div className="px-3.5 py-2.5 bg-slate-100 border-b border-slate-200 flex justify-between items-center">
          <span className="font-bold text-slate-800 text-xs">
            3. Pré-visualização ({loadingHub ? 'Consultando...' : `${hubPreview?.total_registros || 0} registros`})
          </span>
          <span className="text-xs px-2.5 py-0.5 bg-white rounded border border-slate-300 text-slate-700 font-mono font-bold">
            {hubPreview?.tipo_geometria || 'Geo'} | {hubPreview?.crs || 'EPSG:4326'}
          </span>
        </div>

        {hubPreview?.amostra?.length > 0 ? (
          <div className="overflow-x-auto max-h-48">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="bg-slate-50 border-b border-slate-200 text-slate-700">
                  {hubPreview.colunas.slice(0, 5).map((col) => (
                    <th key={col} className="py-2 px-3 font-bold whitespace-nowrap">
                      {col}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {hubPreview.amostra.map((row, i) => (
                  <tr key={i} className="hover:bg-blue-50/40">
                    {hubPreview.colunas.slice(0, 5).map((col) => (
                      <td key={col} className="py-2 px-3 whitespace-nowrap max-w-[140px] truncate">
                        {String(row[col] ?? '')}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="p-4 text-center text-slate-400">
            {loadingHub ? 'Buscando e processando dados...' : hubPreview?.detail ? `⚠️ ${hubPreview.detail}` : 'Selecione um conjunto de dados acima.'}
          </div>
        )}
      </div>
    </div>
  );
}
