'use client';

import { useEffect, useState } from 'react';

function BadgeNatureza({ natureza }) {
  const n = (natureza || '').toLowerCase();
  if (n.includes('oficial')) {
    return (
      <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-100 text-emerald-800 border border-emerald-300">
        Oficial
      </span>
    );
  }
  if (n.includes('derivada')) {
    return (
      <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-sky-100 text-sky-800 border border-sky-300">
        Derivada da Pesquisa
      </span>
    );
  }
  return (
    <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-100 text-amber-900 border border-amber-300">
      Simulada para Teste
    </span>
  );
}

export function ModelagemHandTab() {
  const [dados, setDados] = useState(null);
  const [eventos, setEventos] = useState(null);
  const [cfgSel, setCfgSel] = useState('CFG-05-L2-H2');
  const [cenSel, setCenSel] = useState('CEN-REF');

  useEffect(() => {
    fetch('/data/modelagem_hand_e_prioridades.json')
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => setDados(d))
      .catch(() => {});
    fetch('/data/inventario_eventos_inundacao.json')
      .then((r) => (r.ok ? r.json() : null))
      .then((e) => setEventos(e))
      .catch(() => {});
  }, []);

  if (!dados) {
    return (
      <div className="text-xs text-slate-500 p-4 text-center">
        Carregando protocolo analítico HAND, Consistência C(x) e Matriz de Prioridades...
      </div>
    );
  }

  const combAtual =
    dados.matriz_27_combinacoes?.find(
      (m) => m.config_hand === cfgSel && m.cenario_ocupacao === cenSel
    ) || dados.matriz_27_combinacoes?.[0];

  const setoresOrdem = ['alto_curso', 'medio_curso', 'baixo_curso'];

  return (
    <div className="space-y-4 text-xs text-slate-800">
      {/* Aviso explícito de natureza dos dados (Seções 5.4, 5.6 e 5.9.1) */}
      <div className="p-3 rounded-xl bg-amber-50 border border-amber-300 space-y-1.5">
        <div className="flex items-center justify-between gap-2">
          <span className="font-extrabold text-amber-950 uppercase text-[11px]">
            🧪 Protocolo Analítico HAND & Cenários (Seções 5.6 e 5.7.1)
          </span>
          <BadgeNatureza natureza={dados.natureza_dados} />
        </div>
        <p className="text-[11px] text-amber-900 leading-relaxed">{dados.aviso_transparencia}</p>
        <p className="text-[11px] text-slate-700 bg-white/80 p-2 rounded-lg border border-amber-200">
          <b>Interpretação do HAND:</b> {dados.interpretacao_hand}
        </p>
      </div>

      {/* 1. Estabilidade das Prioridades Territoriais nas 27 Combinações (Seção 5.7.1) */}
      <div className="p-3 rounded-xl bg-white border border-slate-200 space-y-2">
        <div className="flex items-center justify-between">
          <h4 className="font-extrabold text-slate-900 uppercase text-[11px]">
            🏆 Estabilidade de Prioridades ({dados.total_combinacoes_matriz} Combinações: 9 HAND × 3 Cenários)
          </h4>
        </div>
        <p className="text-[11px] text-slate-600">
          Ordenações <b>estritamente separadas</b> sem combinação por pesos arbitrários, preservando empates e a denominação <b>área construída</b>.
        </p>
        <div className="overflow-x-auto">
          <table className="w-full text-[11px] border-collapse">
            <thead>
              <tr className="bg-slate-100 text-slate-700 border-b border-slate-200">
                <th className="p-1.5 text-left">Setor</th>
                <th className="p-1.5 text-left">Magnitude Absoluta (ha)</th>
                <th className="p-1.5 text-left">Exposição Relativa (%)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {setoresOrdem.map((cod) => {
                const ep = dados.estabilidade_prioridades?.[cod];
                if (!ep) return null;
                const absP = ep.magnitude_absoluta_ha;
                const relP = ep.exposicao_relativa_pct;
                return (
                  <tr key={cod}>
                    <td className="p-1.5 font-bold text-slate-900">{ep.setor}</td>
                    <td className="p-1.5">
                      <span
                        className={`inline-block px-1.5 py-0.5 rounded font-bold text-[10px] ${
                          absP.classificacao === 'Prioridade Persistente'
                            ? 'bg-rose-100 text-rose-800 border border-rose-300'
                            : 'bg-slate-100 text-slate-700'
                        }`}
                      >
                        {absP.classificacao}
                      </span>
                      <div className="text-[10px] text-slate-500 mt-0.5">
                        Posição [{absP.intervalo_posicoes[0]}º–{absP.intervalo_posicoes[1]}º] • 1º em {absP.proporcao_em_1_lugar_pct}%
                      </div>
                    </td>
                    <td className="p-1.5">
                      <span
                        className={`inline-block px-1.5 py-0.5 rounded font-bold text-[10px] ${
                          relP.classificacao === 'Prioridade Persistente'
                            ? 'bg-indigo-100 text-indigo-800 border border-indigo-300'
                            : 'bg-slate-100 text-slate-700'
                        }`}
                      >
                        {relP.classificacao}
                      </span>
                      <div className="text-[10px] text-slate-500 mt-0.5">
                        Posição [{relP.intervalo_posicoes[0]}º–{relP.intervalo_posicoes[1]}º] • 1º em {relP.proporcao_em_1_lugar_pct}%
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* 2. Explorador Interativo das 9 Configurações HAND × 3 Cenários */}
      <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 space-y-2.5">
        <h4 className="font-extrabold text-slate-900 uppercase text-[11px]">
          🎛️ Selecionar Configuração HAND e Cenário Exploratório
        </h4>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
          <div>
            <label className="block text-[10px] font-bold text-slate-600 mb-1">
              Configuração HAND (Limiar × Corte):
            </label>
            <select
              value={cfgSel}
              onChange={(e) => setCfgSel(e.target.value)}
              className="w-full bg-white border border-slate-300 rounded-lg px-2 py-1.5 text-[11px] font-semibold"
            >
              {dados.configuracoes_hand?.map((c) => (
                <option key={c.codigo} value={c.codigo}>
                  {c.codigo} — {c.limiar_drenagem} | Corte {c.corte_altura_hand_m}m {c.eh_referencia ? '(REF)' : ''}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-[10px] font-bold text-slate-600 mb-1">
              Cenário de Ocupação (Seção 5.6.4):
            </label>
            <select
              value={cenSel}
              onChange={(e) => setCenSel(e.target.value)}
              className="w-full bg-white border border-slate-300 rounded-lg px-2 py-1.5 text-[11px] font-semibold"
            >
              {dados.cenarios_exploratorios?.map((cen) => (
                <option key={cen.codigo} value={cen.codigo}>
                  {cen.nome}
                </option>
              ))}
            </select>
          </div>
        </div>

        {combAtual && (
          <div className="bg-white rounded-lg border border-slate-200 overflow-x-auto">
            <table className="w-full text-[11px] border-collapse">
              <thead>
                <tr className="bg-slate-100 text-slate-700 border-b border-slate-200">
                  <th className="p-1.5 text-left">Setor</th>
                  <th className="p-1.5 text-right">Área Const. Total (ha)</th>
                  <th className="p-1.5 text-right">Exposta HAND (ha)</th>
                  <th className="p-1.5 text-right">Relativa (%)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {setoresOrdem.map((cod) => {
                  const s = combAtual.setores?.[cod];
                  const nome = dados.setores_referencia?.[cod]?.nome || cod;
                  if (!s) return null;
                  return (
                    <tr key={cod}>
                      <td className="p-1.5 font-bold">{nome}</td>
                      <td className="p-1.5 text-right font-mono">{s.area_construida_total_ha}</td>
                      <td className="p-1.5 text-right font-mono font-bold text-rose-700">
                        {s.area_construida_suscetivel_ha} ({s.posicao_magnitude_absoluta}º)
                      </td>
                      <td className="p-1.5 text-right font-mono font-bold text-indigo-700">
                        {s.exposicao_relativa_pct}% ({s.posicao_exposicao_relativa}º)
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* 3. Consistência Espacial C(x) (Seção 5.6.3) */}
      <div className="p-3 rounded-xl bg-white border border-slate-200 space-y-2">
        <h4 className="font-extrabold text-slate-900 uppercase text-[11px]">
          🧭 Consistência Espacial C(x) = Σ Iₖ(x) / K (Seção 5.6.3)
        </h4>
        <p className="text-[11px] text-slate-600">
          Expressa apenas a proporção de concordância entre as 9 configurações admissíveis (<b>não</b> é probabilidade anual ou período de retorno).
        </p>
        <div className="grid grid-cols-3 gap-2">
          {setoresOrdem.map((cod) => {
            const cs = dados.consistencia_espacial_C?.[cod];
            if (!cs) return null;
            return (
              <div key={cod} className="p-2 rounded-lg bg-slate-50 border border-slate-200">
                <div className="font-bold text-slate-900 text-[11px]">{cs.setor}</div>
                <div className="text-[10px] text-slate-600 mt-1">
                  Min–Máx: <b>{cs.area_suscetivel_min_ha}–{cs.area_suscetivel_max_ha} ha</b>
                </div>
                <div className="text-[10px] text-slate-600">
                  Prop.: <b>{cs.proporcao_min_pct}%–{cs.proporcao_max_pct}%</b>
                </div>
                <div className="text-[10px] text-emerald-700 font-semibold mt-0.5">
                  IoU extremos: {cs.iou_extremos_min_max}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* 4. Regressão OLS A(t) e Evidências Independentes (Seções 5.6.2 e 5.6.4) */}
      <div className="p-3 rounded-xl bg-white border border-slate-200 space-y-2">
        <h4 className="font-extrabold text-slate-900 uppercase text-[11px]">
          📈 Regressão OLS A(t) = b₀ + b₁·t + ε e Evidências Independentes
        </h4>
        <div className="space-y-1.5">
          {setoresOrdem.map((cod) => {
            const reg = dados.regressoes_ols_area_construida?.[cod];
            if (!reg) return null;
            return (
              <div key={cod} className="p-2 rounded-lg bg-slate-50 border border-slate-200 text-[10.5px]">
                <div className="font-bold text-slate-800">
                  {dados.setores_referencia?.[cod]?.nome}: +{reg.coeficiente_b1_ha_ano} ha/ano • Proj. {reg.ano_projecao_tendencia}: {reg.area_projetada_5a_ha} ha
                </div>
                <div className="text-slate-600">
                  IC 95%: [{reg.intervalo_previsao_95_ha[0]}, {reg.intervalo_previsao_95_ha[1]}] ha | RMSE Validação Temporal: {reg.rmse_validacao_temporal_ha} ha | DW: {reg.durbin_watson_residuos}
                </div>
              </div>
            );
          })}
        </div>
        {dados.avaliacao_evidencias_independentes && (
          <div className="p-2.5 rounded-lg bg-indigo-50 border border-indigo-200 text-[10.5px] text-indigo-950 space-y-1">
            <div className="font-bold">
              Avaliação Independente (Seção 5.6.2): {dados.avaliacao_evidencias_independentes.pontos_na_area_indicada_hand_ref}/
              {dados.avaliacao_evidencias_independentes.total_eventos_avaliacao_independente} pontos de teste na área indicada (
              {dados.avaliacao_evidencias_independentes.proporcao_pontos_na_area_indicada_pct}%) • CSI poligonal:{' '}
              <code>{dados.avaliacao_evidencias_independentes.metricas_poligonais_exemplo_nulo?.csi}</code>
            </div>
            <p className="text-indigo-900/90 leading-relaxed">
              {dados.avaliacao_evidencias_independentes.limitacao_declarada}
            </p>
            {eventos?.eventos && (
              <div className="text-[10px] text-slate-600 pt-1">
                Inventário carregado: {eventos.eventos.length} registros controlados (extravasamento fluvial, alagamento pluvial e indeterminado).
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export function AtlasGovernancaTab() {
  const [catalogo, setCatalogo] = useState(null);
  const [linhagem, setLinhagem] = useState(null);
  const [wms, setWms] = useState(null);
  const [grupoFiltro, setGrupoFiltro] = useState('TODOS');
  const [subAba, setSubAba] = useState('ATLAS'); // 'ATLAS' | 'ISO' | 'WMS' | 'CUSTOS'

  useEffect(() => {
    fetch('/data/catalogo_metadados_iso19115.json')
      .then((r) => (r.ok ? r.json() : null))
      .then(setCatalogo)
      .catch(() => {});
    fetch('/data/tabela_linhagem.json')
      .then((r) => (r.ok ? r.json() : null))
      .then(setLinhagem)
      .catch(() => {});
    fetch('/data/servicos_wms_verificados.json')
      .then((r) => (r.ok ? r.json() : null))
      .then(setWms)
      .catch(() => {});
  }, []);

  const conjuntosFiltrados = (catalogo?.conjuntos || []).filter(
    (c) => grupoFiltro === 'TODOS' || c.grupo === grupoFiltro
  );

  return (
    <div className="space-y-3 text-xs text-slate-800">
      {/* Navegação interna */}
      <div className="grid grid-cols-4 gap-1 bg-slate-100 p-1 rounded-xl border border-slate-200 text-[10.5px] font-bold">
        {[
          { id: 'ATLAS', label: '📘 Atlas Educativo' },
          { id: 'ISO', label: '🗂️ Catálogo ISO' },
          { id: 'WMS', label: '🌐 WMS / OGC' },
          { id: 'CUSTOS', label: '💰 Custos & Gov.' },
        ].map((tab) => (
          <button
            key={tab.id}
            onClick={() => setSubAba(tab.id)}
            className={`py-1.5 px-1 rounded-lg transition-colors cursor-pointer ${
              subAba === tab.id ? 'bg-[#081c15] text-[#93c02b] shadow-xs' : 'text-slate-600 hover:bg-white'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* SUB-ABA 1: ATLAS EDUCATIVO (SEÇÕES 5.7.2 E 5.10) */}
      {subAba === 'ATLAS' && (
        <div className="space-y-3">
          <div className="p-3 rounded-xl bg-[#081c15] text-white border border-[#1b4332]">
            <h4 className="font-extrabold text-[#93c02b] uppercase text-[11px] mb-1">
              📘 Atlas Educativo — Suscetibilidade, Exposição e Incerteza
            </h4>
            <p className="text-[11px] text-emerald-100/90 leading-relaxed">
              Guia conceitual para apoiar gestores de recursos hídricos, planejamento urbano e pesquisadores na leitura crítica dos produtos do PMI-Mindu (Seções 5.7.2 e 5.10).
            </p>
          </div>

          <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200 space-y-1">
            <h5 className="font-extrabold text-emerald-950 text-[11.5px]">1. O que é Suscetibilidade (HAND)?</h5>
            <p className="text-[11px] text-emerald-900 leading-relaxed">
              É a predisposição física do terreno ao acúmulo ou extravasamento de água, estimada pela diferença de elevação até a drenagem mais próxima no caminho de escoamento (<i>Height Above the Nearest Drainage</i>). <b>Não significa</b> profundidade exata de lâmina d&apos;água, probabilidade anual nem período de retorno.
            </p>
          </div>

          <div className="p-3 rounded-xl bg-sky-50 border border-sky-200 space-y-1">
            <h5 className="font-extrabold text-sky-950 text-[11.5px]">2. O que é Exposição Territorial?</h5>
            <p className="text-[11px] text-sky-900 leading-relaxed">
              É a interseção entre a ocupação humana (<b>área construída</b>, domicílios ou setores censitários com unidade de contagem declarada) e a área indicada como suscetível. Avalia-se separadamente em <b>magnitude absoluta (ha)</b> e <b>exposição relativa (%)</b>, sem combinar critérios por pesos arbitrários e sem equiparar <i>área construída</i> a impermeabilização integral.
            </p>
          </div>

          <div className="p-3 rounded-xl bg-amber-50 border border-amber-200 space-y-1">
            <h5 className="font-extrabold text-amber-950 text-[11.5px]">3. Por que declarar Incertezas e Limitações?</h5>
            <p className="text-[11px] text-amber-900 leading-relaxed">
              Todo modelo carrega incertezas: resolução do MDE, ausência de cadastro de microdrenagem subterrânea, incompatibilidade entre o zero da régua do Rio Negro e o datum vertical do terreno, e ausência de modelagem hidráulica de remanso. Por isso o PMI-Mindu exibe a <b>consistência espacial C(x)</b> entre configurações e trata o nível do Rio Negro exclusivamente como condicionante de jusante do Baixo Curso.
            </p>
          </div>

          <div className="p-2.5 rounded-xl bg-slate-100 border border-slate-200 text-[10.5px] text-slate-700">
            <b>Escala de uso (Seção 5.7.1):</b> As prioridades entre Alto, Médio e Baixo Curso fornecem subsídios técnicos em escala intrabacia; <b>não</b> sustentam decisões por lote nem dimensionamento de obras hidráulicas.
          </div>
        </div>
      )}

      {/* SUB-ABA 2: CATÁLOGO ISO 19115-1 / 19157-1 E LINHAGEM (SEÇÃO 5.3) */}
      {subAba === 'ISO' && (
        <div className="space-y-3">
          <div className="p-2.5 rounded-xl bg-slate-50 border border-slate-200 flex flex-wrap items-center justify-between gap-2">
            <div>
              <div className="font-extrabold text-slate-900 text-[11px]">
                Inventário ISO 19115-1 / ISO 19157-1
              </div>
              <div className="text-[10px] text-slate-500">
                3 áreas: <code>data/raw/</code> • <code>data/processed/</code> • <code>data/products/</code>
              </div>
            </div>
            <select
              value={grupoFiltro}
              onChange={(e) => setGrupoFiltro(e.target.value)}
              className="bg-white border border-slate-300 rounded-lg px-2 py-1 text-[10.5px] font-semibold"
            >
              <option value="TODOS">Todos os 6 grupos ({catalogo?.conjuntos?.length || 0})</option>
              {(catalogo?.grupos || []).map((g) => (
                <option key={g} value={g}>
                  {g}
                </option>
              ))}
            </select>
          </div>

          <div className="space-y-2 max-h-[380px] overflow-y-auto pr-1">
            {conjuntosFiltrados.map((item) => (
              <div key={item.id} className="p-2.5 rounded-xl bg-white border border-slate-200 space-y-1">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <span className="text-[10px] font-mono text-slate-500">{item.id} • {item.grupo}</span>
                    <div className="font-bold text-slate-900 text-[11.5px]">{item.titulo}</div>
                  </div>
                  <BadgeNatureza natureza={item.natureza} />
                </div>
                <div className="text-[10.5px] text-slate-600 grid grid-cols-1 gap-0.5">
                  <div><b>Produtor:</b> {item.orgao_produtor}</div>
                  <div><b>SRC / Datum:</b> {item.src} | {item.datum_vertical}</div>
                  <div><b>Unidade de contagem:</b> {item.unidade_contagem}</div>
                  <div><b>Restrições (ISO 19157-1):</b> {item.qualidade_iso19157?.restricoes_uso}</div>
                  {item.auditoria_automatizada?.status && (
                    <div className="text-[10px] text-slate-500">
                      <b>Auditoria:</b> <code>{item.auditoria_automatizada.status}</code>
                      {typeof item.auditoria_automatizada.feicoes === 'number' &&
                        ` (${item.auditoria_automatizada.feicoes} feições, ${item.auditoria_automatizada.geometrias_invalidas} inválidas, ${item.auditoria_automatizada.duplicidades_geometricas} dup.)`}
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>

          {linhagem?.registros && (
            <div className="p-2.5 rounded-xl bg-slate-50 border border-slate-200 space-y-1.5">
              <div className="font-extrabold text-slate-800 text-[10.5px] uppercase">
                🔗 Tabela de Linhagem ({linhagem.registros.length} produtos finais)
              </div>
              <div className="space-y-1 text-[10px]">
                {linhagem.registros.map((r, i) => (
                  <div key={i} className="bg-white p-1.5 rounded border border-slate-200">
                    <div className="font-mono font-bold text-emerald-900">{r.produto_saida}</div>
                    <div className="text-slate-600">Rotina: <code>{r.rotina_script}</code></div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* SUB-ABA 3: SERVIÇOS REMOTOS WMS / GETCAPABILITIES (SEÇÃO 5.4) */}
      {subAba === 'WMS' && (
        <div className="space-y-2.5">
          <div className="p-2.5 rounded-xl bg-sky-50 border border-sky-200 text-[11px] text-sky-950">
            <b>Diretriz OGC (Seção 5.4):</b> Serviços WMS são consultados via <code>GetCapabilities</code> exclusivamente para <b>visualização e conferência</b>, não substituindo geometrias/atributos (WFS / OGC API – Features) para cálculos.
          </div>
          {(wms?.provedores || []).map((p) => (
            <div key={p.id} className="p-2.5 rounded-xl bg-white border border-slate-200 space-y-1">
              <div className="flex items-center justify-between gap-2">
                <div className="font-bold text-slate-900 text-[11px]">{p.nome}</div>
                <span
                  className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${
                    p.status === 'ONLINE'
                      ? 'bg-emerald-100 text-emerald-800 border border-emerald-300'
                      : 'bg-rose-100 text-rose-800 border border-rose-300'
                  }`}
                >
                  {p.status}
                </span>
              </div>
              <div className="text-[10px] text-slate-600">
                <div><b>Créditos:</b> {p.creditos}</div>
                <div><b>Tempo de resposta:</b> {p.tempo_resposta_ms} ms | <b>Camadas no GetCapabilities:</b> {p.total_camadas_capabilities}</div>
                {p.erro && <div className="text-rose-700 mt-0.5"><b>Registro de indisponibilidade:</b> {p.erro}</div>}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* SUB-ABA 4: CUSTOS, REPLICABILIDADE E PAPEL DO ANTIGRAVITY (SEÇÕES 5.7.2 E 5.8) */}
      {subAba === 'CUSTOS' && (
        <div className="space-y-2.5">
          <div className="p-3 rounded-xl bg-white border border-slate-200 space-y-1.5">
            <h4 className="font-extrabold text-slate-900 uppercase text-[11px]">
              💰 Estrutura de Custos — Estratégia de Baixo Custo (Seção 5.8)
            </h4>
            <p className="text-[11px] text-slate-600 leading-relaxed">
              A plataforma prioriza QGIS, Python, Leaflet e bases públicas, mas <b>não se atribui custo zero</b> apenas porque parte dos dados é pública. Discriminam-se despesas do protótipo e custos de futura manutenção institucional:
            </p>
            <table className="w-full text-[10.5px] border-collapse">
              <thead>
                <tr className="bg-slate-100 text-slate-700 border-b border-slate-200">
                  <th className="p-1.5 text-left">Componente</th>
                  <th className="p-1.5 text-left">Protótipo Local/Pesquisa</th>
                  <th className="p-1.5 text-left">Implantação Institucional</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                <tr>
                  <td className="p-1.5 font-semibold">Software SIG / Backend</td>
                  <td className="p-1.5">QGIS, Python, FastAPI, Leaflet (software livre)</td>
                  <td className="p-1.5">Hora técnica de manutenção e segurança</td>
                </tr>
                <tr>
                  <td className="p-1.5 font-semibold">Hospedagem & Domínio</td>
                  <td className="p-1.5">Camadas gratuitas (Vercel/Render) com hibernação</td>
                  <td className="p-1.5">Servidor dedicado / nuvem institucional + domínio (.gov/.org)</td>
                </tr>
                <tr>
                  <td className="p-1.5 font-semibold">Conectividade & IA</td>
                  <td className="p-1.5">Internet local + assistência de código (Antigravity)</td>
                  <td className="p-1.5">Link corporativo e eventuais cotas de APIs externas</td>
                </tr>
              </tbody>
            </table>
          </div>

          <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 space-y-1">
            <h5 className="font-extrabold text-slate-900 uppercase text-[10.5px]">
              🛠️ Registro Metodológico de Ferramentas (Seção 5.7.2)
            </h5>
            <p className="text-[11px] text-slate-700 leading-relaxed">
              O <b>Antigravity</b> é documentado como ferramenta de assistência à programação (estruturação de código, interfaces, rotinas e testes técnicos), com todas as alterações revisadas e verificadas por testes automatizados, <b>sem atribuir à ferramenta a realização automática das análises científicas</b>.
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
