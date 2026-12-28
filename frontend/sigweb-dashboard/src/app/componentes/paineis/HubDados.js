"use client";

import { numeroBR } from '../../lib/formatar';

// O que a pessoa precisa saber antes de usar cada base dos modelos
const MODELOS = {
  exposicao_setores:
    'Parcela de domicílios em área de inundação em cada setor do censo. Setores com menos de 20 domicílios ficam sem porcentagem.',
  suscetibilidade_deslizamento:
    'Compara as encostas dentro da bacia, em 5 classes. “Muito alta” quer dizer alta em relação ao resto da bacia.',
  iva_microbacias:
    'Índice de 0 a 1 por microbacia: pouca vegetação, proximidade do igarapé e declividade. As que não têm dado suficiente ficam sem nota.',
};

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
  const origem = hubPreview?.dataset === hubDataset ? hubPreview.amostra?.[0] : null;

  return (
    <div className="px-5 md:px-8 py-4 overflow-y-auto space-y-4 flex-1 text-base">
      <div className="pb-1">
        <span className="text-sm font-semibold text-slate-700 block mb-1">
          Escolha a base e o formato
        </span>
        <p>Cada arquivo é gerado na hora, com as coordenadas em WGS 84.</p>
      </div>

      <div className="space-y-3 bg-white p-3.5 rounded border border-slate-300">
        <div>
          <label className="block font-semibold text-slate-700 text-sm mb-1.5">
            1. Escolha a Base de Dados ou Conector Online:
          </label>
          <select
            value={hubDataset}
            onChange={(e) => setHubDataset(e.target.value)}
            className="w-full bg-white border border-slate-300 rounded px-3 py-2 text-sm font-semibold text-slate-700 focus:outline-none focus:border-blue-600"
          >
            <optgroup label="Conectores Externos (Consultados Online via API)">
              <option value="clima_hidrologia_online">
                Série de Chuva e Temperatura (modelo Open-Meteo)
              </option>
              <option value="saude_infodengue_online">
                Vigilância Epidemiológica — Dengue &amp; Clima em Manaus (API InfoDengue Fiocruz)
              </option>
              <option value="equipamentos_osm_online">
                Escolas, Hospitais e UBSs na Bacia do Mindu (API OpenStreetMap Overpass)
              </option>
            </optgroup>
            <optgroup label="Acervo Geoespacial Oficial da Bacia do Mindu">
              <option value="areas_risco_sgb">
                Polígonos e Laudos de Risco Geológico/Hidrológico (SGB/CPRM — {resumo?.total_setores_risco ?? '—'} áreas)
              </option>
              <option value="domicilios_inundacao">
                Domicílios em área de inundação, com a cota do terreno ({numeroBR(resumo?.total_domicilios_inundacao)} pts)
              </option>
              <option value="bairros_censo_2022">
                Bairros do Censo 2022 (IBGE) na Bacia
              </option>
              <option value="bairros_mindu">
                Limites de Bairros da Bacia + Contagem de Inundações (17 bairros)
              </option>
              <option value="rede_drenagem">
                Rede de Drenagem do Igarapé do Mindu, extraída do MDE ALOS PALSAR (968 trechos válidos / 175 km)
              </option>
              <option value="compartimentos_bacia">
                Setores da Bacia (Alto Curso, Médio Curso, Baixo Curso)
              </option>
            </optgroup>
            <optgroup label="Modelos (Resultado Exploratório)">
              <option value="exposicao_setores">Exposição à inundação por setor do censo</option>
              <option value="suscetibilidade_deslizamento">Suscetibilidade a deslizamento, em 5 classes</option>
              <option value="iva_microbacias">Índice de Vulnerabilidade Ambiental (IVA) por microbacia</option>
            </optgroup>
          </select>
        </div>

        {MODELOS[hubDataset] && (
          <div className="p-2.5 rounded bg-white border border-slate-300 text-sm text-slate-700 leading-snug space-y-1">
            <p><b>Resultado exploratório.</b> {MODELOS[hubDataset]} Não indica o risco de uma casa nem é previsão.</p>
            {origem?.fonte && (
              <p>
                <b>Fonte:</b> {origem.fonte}. <b>Calculado em:</b>{' '}
                {new Date(origem.gerado_em_utc).toLocaleDateString('pt-BR', { timeZone: 'America/Manaus' })}.
              </p>
            )}
          </div>
        )}

        {hubDataset === 'areas_risco_sgb' && (
          <div className="p-2.5 rounded bg-white border border-slate-300 text-sm text-slate-700 leading-snug">
            <b>Nota Metodológica (SGB):</b> Os setores de risco (Revisita 2019) e a carta de suscetibilidade (2024, 1:95.000) são produtos técnicos distintos. Nenhum deles equivale automaticamente à delimitação de uma inundação observada em campo.
          </div>
        )}

        {hubDataset === 'clima_hidrologia_online' && (
          <div className="p-2.5 rounded bg-white border border-slate-300 text-sm text-slate-700 leading-snug">
            <b>Nota Metodológica (Chuva &amp; Nível):</b> Valores estimados pelo modelo Open-Meteo para Manaus. Não são medição de pluviômetro nem indicam área inundada.
          </div>
        )}

        {(hubDataset === 'domicilios_inundacao' || hubDataset === 'areas_risco_sgb') && (
          <div>
            <div className="flex justify-between text-sm mb-1.5">
              <span className="font-semibold text-slate-700">
                Filtrar por Cota Altimétrica Máxima (Hipsometria):
              </span>
              <span className="font-semibold text-slate-700">Até {hubCotaMax}m de altitude</span>
            </div>
            <input
              type="range"
              min="15"
              max="115"
              step="1"
              value={hubCotaMax}
              onChange={(e) => setHubCotaMax(parseInt(e.target.value, 10))}
              className="w-full accent-[#2f6b1f] cursor-pointer h-2 bg-slate-200 rounded"
            />
          </div>
        )}

        {hubDataset === 'clima_hidrologia_online' && (
          <div>
            <label className="block font-semibold text-slate-700 text-sm mb-1">
              Janela Histórica da Consulta Online:
            </label>
            <select
              value={hubDiasHist}
              onChange={(e) => setHubDiasHist(parseInt(e.target.value, 10))}
              className="w-full bg-white border border-slate-300 rounded px-3 py-2 text-sm font-medium"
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
        <span className="block font-semibold text-slate-700 text-sm">
          2. Baixar Pacote Convertido em Tempo Real:
        </span>
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
          <a
            href={getHubDownloadUrl('csv')}
            target="_blank"
            rel="noreferrer"
            className="flex items-center justify-center bg-[#24503d] hover:bg-mata text-white font-semibold py-2.5 px-3 rounded transition-colors text-sm"
          >
            .CSV (Excel)
          </a>
          <a
            href={getHubDownloadUrl('shp')}
            target="_blank"
            rel="noreferrer"
            className="flex items-center justify-center bg-[#24503d] hover:bg-mata text-white font-semibold py-2.5 px-3 rounded transition-colors border border-[#93c02b]/50 text-sm"
          >
            .SHP (QGIS .zip)
          </a>
          <a
            href={getHubDownloadUrl('geojson')}
            target="_blank"
            rel="noreferrer"
            className="flex items-center justify-center bg-[#24503d] hover:bg-mata text-white font-semibold py-2.5 px-3 rounded transition-colors text-sm"
          >
            .GeoJSON
          </a>
          <a
            href={getHubDownloadUrl('gpkg')}
            target="_blank"
            rel="noreferrer"
            className="flex items-center justify-center bg-[#24503d] hover:bg-mata text-white font-semibold py-2.5 px-3 rounded transition-colors text-sm"
          >
            .GPKG (OGC)
          </a>
          <a
            href={getHubDownloadUrl('kml')}
            target="_blank"
            rel="noreferrer"
            className="flex items-center justify-center bg-[#24503d] hover:bg-mata text-white font-semibold py-2.5 px-3 rounded transition-colors col-span-2 sm:col-span-1 text-sm"
          >
            .KML (Earth)
          </a>
        </div>
      </div>

      <div className="border border-slate-300 rounded overflow-hidden bg-white">
        <div className="px-3.5 py-2.5 bg-slate-100 border-b border-slate-300 flex justify-between items-center">
          <span className="font-semibold text-slate-700 text-sm">
            3. Pré-visualização ({loadingHub ? 'Consultando...' : `${hubPreview?.total_registros || 0} registros`})
          </span>
          <span className="text-sm px-2.5 py-0.5 bg-white rounded border border-slate-300 text-slate-700 font-semibold">
            {hubPreview?.tipo_geometria || 'Geo'} | {hubPreview?.crs || 'EPSG:4326'}
          </span>
        </div>

        {hubPreview?.amostra?.length > 0 ? (
          <div className="overflow-x-auto max-h-48">
            <table className="w-full text-left border-collapse text-sm">
              <thead>
                <tr className="bg-white border-b border-slate-300 text-slate-700">
                  {hubPreview.colunas.slice(0, 5).map((col) => (
                    <th key={col} className="py-2 px-3 font-semibold whitespace-nowrap">
                      {col}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {hubPreview.amostra.map((row, i) => (
                  <tr key={i} className="hover:bg-white">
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
            {loadingHub ? 'Buscando e processando dados...' : hubPreview?.detail ? `${hubPreview.detail}` : 'Selecione um conjunto de dados acima.'}
          </div>
        )}
      </div>

      <section aria-labelledby="titulo-plugin" className="bg-white p-3.5 rounded border border-slate-300 space-y-3">
        <div>
          <h3 id="titulo-plugin" className="font-semibold text-slate-700">Usa o QGIS?</h3>
          <p className="text-sm text-slate-700 mt-1">
            O plugin SIGWEB Mindu calcula a altura acima da drenagem (HAND) de qualquer bacia, conta os domicílios
            dentro de uma mancha e abre as camadas do Mindu.
          </p>
        </div>
        <p className="text-sm text-slate-700 p-2.5 rounded border border-slate-300">
          <b>Versão de teste, em avaliação.</b> O cálculo do plugin é próprio e dá uma área maior que a deste site, que
          usa o HAND da ANA. Não substitui os alertas da Defesa Civil (199).
        </p>
        <a
          href="/downloads/sigweb_mindu.zip"
          download
          className="inline-flex items-center justify-center bg-[#24503d] hover:bg-mata text-white font-semibold py-2.5 px-4 rounded transition-colors text-sm"
        >
          Baixar o plugin (.zip, 0,7 MB)
        </a>
        <p className="text-sm text-slate-700">
          No QGIS 3.44 ou mais novo, abra <b>Complementos &gt; Gerenciar e Instalar Complementos &gt; Instalar a partir do ZIP</b> e
          escolha o arquivo.
        </p>
      </section>
    </div>
  );
}
