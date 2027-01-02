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
        <span className="text-sm font-semibold text-texto block mb-1">
          Seleção de base de dados e formato
        </span>
        <p>Os arquivos são gerados sob demanda em sistema de referência WGS 84.</p>
      </div>

      <div className="space-y-3 bg-campo p-3.5 rounded border border-borda">
        <div>
          <label className="block font-semibold text-texto text-sm mb-1.5">
            1. Escolha a Base de Dados ou Conector Online:
          </label>
          <select
            value={hubDataset}
            onChange={(e) => setHubDataset(e.target.value)}
            className="w-full bg-campo border border-borda rounded px-3 py-2 text-sm font-semibold text-texto focus:outline-none focus:border-acao"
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
          <div className="p-2.5 rounded bg-campo border border-borda text-sm text-suave leading-snug space-y-1">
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
          <div className="p-2.5 rounded bg-campo border border-borda text-sm text-suave leading-snug">
            <b>Nota Metodológica (SGB):</b> Os setores de risco (mapeamento de 2025) e a carta de suscetibilidade (2024, 1:95.000) são produtos técnicos distintos. Nenhum deles equivale automaticamente à delimitação de uma inundação observada em campo.
          </div>
        )}

        {hubDataset === 'clima_hidrologia_online' && (
          <div className="p-2.5 rounded bg-campo border border-borda text-sm text-suave leading-snug">
            <b>Nota Metodológica (Chuva &amp; Nível):</b> Valores estimados pelo modelo Open-Meteo para Manaus. Não são medição de pluviômetro nem indicam área inundada.
          </div>
        )}

        {(hubDataset === 'domicilios_inundacao' || hubDataset === 'areas_risco_sgb') && (
          <div>
            <div className="flex justify-between text-sm mb-1.5">
              <span className="font-semibold text-texto">
                Filtrar por Cota Altimétrica Máxima (Hipsometria):
              </span>
              <span className="font-semibold text-texto">Até {hubCotaMax}m de altitude</span>
            </div>
            <input
              type="range"
              min="15"
              max="115"
              step="1"
              value={hubCotaMax}
              onChange={(e) => setHubCotaMax(parseInt(e.target.value, 10))}
              className="w-full accent-acao cursor-pointer h-2 bg-faixa rounded"
            />
          </div>
        )}

        {hubDataset === 'clima_hidrologia_online' && (
          <div>
            <label className="block font-semibold text-texto text-sm mb-1">
              Janela Histórica da Consulta Online:
            </label>
            <select
              value={hubDiasHist}
              onChange={(e) => setHubDiasHist(parseInt(e.target.value, 10))}
              className="w-full bg-campo border border-borda rounded px-3 py-2 text-sm font-medium"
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
        <span className="block font-semibold text-texto text-sm">
          2. Baixar Pacote Convertido em Tempo Real:
        </span>
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
          <a
            href={getHubDownloadUrl('csv')}
            target="_blank"
            rel="noreferrer"
            className="flex items-center justify-center bg-acao hover:bg-topo text-white font-semibold py-2.5 px-3 rounded transition-colors text-sm"
          >
            .CSV (Excel)
          </a>
          <a
            href={getHubDownloadUrl('shp')}
            target="_blank"
            rel="noreferrer"
            className="flex items-center justify-center bg-acao hover:bg-topo text-white font-semibold py-2.5 px-3 rounded transition-colors text-sm"
          >
            .SHP (QGIS .zip)
          </a>
          <a
            href={getHubDownloadUrl('geojson')}
            target="_blank"
            rel="noreferrer"
            className="flex items-center justify-center bg-acao hover:bg-topo text-white font-semibold py-2.5 px-3 rounded transition-colors text-sm"
          >
            .GeoJSON
          </a>
          <a
            href={getHubDownloadUrl('gpkg')}
            target="_blank"
            rel="noreferrer"
            className="flex items-center justify-center bg-acao hover:bg-topo text-white font-semibold py-2.5 px-3 rounded transition-colors text-sm"
          >
            .GPKG (OGC)
          </a>
          <a
            href={getHubDownloadUrl('kml')}
            target="_blank"
            rel="noreferrer"
            className="flex items-center justify-center bg-acao hover:bg-topo text-white font-semibold py-2.5 px-3 rounded transition-colors col-span-2 sm:col-span-1 text-sm"
          >
            .KML (Earth)
          </a>
        </div>
      </div>

      <div className="border border-borda rounded overflow-hidden bg-campo">
        <div className="px-3.5 py-2.5 bg-faixa border-b border-borda flex justify-between items-center">
          <span className="font-semibold text-texto text-sm">
            3. Pré-visualização ({loadingHub ? 'Consultando...' : `${hubPreview?.total_registros || 0} registros`})
          </span>
          <span className="text-sm px-2.5 py-0.5 bg-campo rounded border border-borda text-texto font-semibold">
            {hubPreview?.tipo_geometria || 'Geo'} | {hubPreview?.crs || 'EPSG:4326'}
          </span>
        </div>

        {hubPreview?.amostra?.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-sm">
              <thead>
                <tr className="bg-campo border-b border-borda text-suave">
                  {hubPreview.colunas.slice(0, 5).map((col) => (
                    <th key={col} className="py-2 px-3 font-semibold whitespace-nowrap">
                      {col}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-borda">
                {hubPreview.amostra.map((row, i) => (
                  <tr key={i} className="hover:bg-faixa">
                    {hubPreview.colunas.slice(0, 5).map((col) => (
                      <td key={col} className="py-2 px-3 align-top min-w-28 max-w-72 wrap-break-word">
                        {String(row[col] ?? '')}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="p-4 text-center text-suave">
            {loadingHub ? 'Buscando e processando dados...' : hubPreview?.detail ? `${hubPreview.detail}` : 'Selecione um conjunto de dados acima.'}
          </div>
        )}
      </div>

      <section aria-labelledby="titulo-plugin" className="bg-campo p-3.5 rounded border border-borda space-y-3">
        <div>
          <h3 id="titulo-plugin" className="font-semibold text-texto">Integração com QGIS (Plugin SIGWEB Mindu)</h3>
          <p className="text-sm text-suave mt-1">
            O complemento SIGWEB Mindu calcula a altura acima da drenagem (HAND) para qualquer sub-bacia, contabiliza domicílios contidos em uma mancha e carrega as camadas temáticas do Mindu.
          </p>
        </div>
        <p className="text-sm text-suave p-2.5 rounded border border-borda">
          <b>Versão experimental, em avaliação.</b> O algoritmo do plugin é autônomo e resulta em área suscetível superior à adotada nesta plataforma (HAND da ANA). Não substitui os alertas oficiais da Defesa Civil (199).
        </p>
        <a
          href="/downloads/sigweb_mindu.zip"
          download
          className="inline-flex items-center justify-center bg-acao hover:bg-topo text-white font-semibold py-2.5 px-4 rounded transition-colors text-sm"
        >
          Baixar complemento (.zip, 0,7 MB)
        </a>
        <p className="text-sm text-suave">
          No QGIS 3.44 ou superior, acesse <b>Complementos &gt; Gerenciar e Instalar Complementos &gt; Instalar a partir do ZIP</b> e selecione o arquivo.
        </p>
      </section>
    </div>
  );
}
