import { comUnidade, handSimulado, numeroBR } from './formatar';

const escaparHtml = (valor) =>
  String(valor ?? '').replace(/[&<>"']/g, (c) => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;',
  })[c]);

/** Abre o boletim situacional para impressão em PDF */
export function emitirBoletimPDF({ resumo, situacao, setoresFiltrados, totaisFiltrados, emSimulacao, descricaoCenario }) {
  const dataHora = new Date().toLocaleString('pt-BR', { timeZone: 'America/Manaus' });
  const cotaAtual = comUnidade(situacao?.cota_rio_negro_m, 'm');
  const domAfetados = numeroBR(situacao?.domicilios_afetados_cota);
  const alertaStr = situacao?.nivel_alerta === 'ATENÇÃO / MONITORAMENTO (VERDE)'
    ? 'MONITORAMENTO (VERDE)'
    : (situacao?.nivel_alerta || 'SEM DADOS');
  const corAlerta = situacao?.cor_alerta || 'slate';

  // Determinar estilo dinâmico do badge conforme a severidade real do alerta
  const semAvaliacao = corAlerta === 'slate';
  let badgeBg = semAvaliacao ? '#e2e8f0' : '#ddefe0';
  let badgeColor = semAvaliacao ? '#334155' : '#17593a';
  let badgeBorder = semAvaliacao ? '#94a3b8' : '#8fbf9c';

  if (corAlerta === 'red' || alertaStr.includes('VERMELHO') || alertaStr.includes('MÁXIMO') || alertaStr.includes('TRANSBORDAMENTO')) {
    badgeBg = '#fee2e2';
    badgeColor = '#991b1b';
    badgeBorder = '#f87171';
  } else if (corAlerta === 'amber' || alertaStr.includes('LARANJA') || alertaStr.includes('AMARELO') || alertaStr.includes('ALERTA')) {
    badgeBg = '#fef3c7';
    badgeColor = '#92400e';
    badgeBorder = '#fcd34d';
  }
  const diagStr = situacao?.diagnostico_texto || 'Telemetria indisponível no momento da emissão deste boletim.';
  const setoresTop = setoresFiltrados.slice(0, 15);

  const win = window.open('', '_blank', 'width=960,height=800');
  if (!win) return;

  const linhasTabela = setoresTop
    .map(
      (s) => `
      <tr>
        <td><b>${escaparHtml(s.cod_setor)}</b></td>
        <td>${escaparHtml(s.local)}</td>
        <td>${escaparHtml(s.bairro)} (${escaparHtml(s.curso)})</td>
        <td style="text-align:center;">${escaparHtml(s.cota_m)}m</td>
        <td>${escaparHtml(s.tipologia_principal)}</td>
        <td><b>${escaparHtml(s.grau_risco)}</b></td>
        <td style="text-align:right; color:#a62b1f; font-weight:bold;">${escaparHtml(s.pessoas)}</td>
        <td style="text-align:right;">${escaparHtml(s.edificacoes)}</td>
      </tr>`
    )
    .join('');

  win.document.write(`
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
      <meta charset="UTF-8" />
      <title>Boletim Técnico Situacional — SIGWEB / PMI - MINDU</title>
      <style>
        body { font-family: Inter, 'Segoe UI', Arial, sans-serif; color: #123524; margin: 28px; font-size: 12px; line-height: 1.45; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
        .header { border-bottom: 3px solid #23754c; padding-bottom: 12px; margin-bottom: 18px; display: flex; justify-content: space-between; align-items: flex-end; }
        .title { font-size: 20px; font-weight: 800; color: #123524; margin: 0; }
        .subtitle { font-size: 11px; color: #2b533d; text-transform: uppercase; letter-spacing: 0.8px; margin-top: 3px; }
        .badge { background: ${badgeBg}; color: ${badgeColor}; padding: 6px 12px; border-radius: 6px; font-weight: 800; border: 1.5px solid ${badgeBorder}; font-size: 11.5px; letter-spacing: 0.5px; }
        .kpi-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-bottom: 18px; }
        .kpi { border: 1px solid #8fbf9c; border-radius: 8px; padding: 10px 12px; background: #edf7ee; }
        .kpi span { display: block; font-size: 10px; text-transform: uppercase; color: #2b533d; font-weight: 700; }
        .kpi strong { font-size: 17px; color: #123524; }
        .section-title { font-size: 13px; font-weight: 700; text-transform: uppercase; color: #123524; background: #ddefe0; border-left: 4px solid #23754c; padding: 6px 10px; border-radius: 4px; margin: 16px 0 10px 0; }
        .diag-box { border-left: 4px solid #23754c; background: #edf7ee; padding: 10px 14px; margin-bottom: 14px; border-radius: 0 6px 6px 0; }
        table { width: 100%; border-collapse: collapse; font-size: 11px; margin-top: 8px; }
        th { background: #23754c; color: #ffffff; text-align: left; padding: 6px 8px; }
        td { border-bottom: 1px solid #8fbf9c; padding: 6px 8px; }
        .footer { margin-top: 28px; padding-top: 10px; border-top: 2px solid #8fbf9c; font-size: 10.5px; color: #2b533d; display: flex; justify-content: space-between; }
      </style>
    </head>
    <body>
      ${emSimulacao ? `<div style="background:#f7a823; color:#123524; border:2px solid #754b00; padding:8px 12px; margin-bottom:14px; font-weight:800; text-align:center; text-transform:uppercase; -webkit-print-color-adjust:exact; print-color-adjust:exact;">Cenário simulado (${escaparHtml(descricaoCenario)}) — não representa a situação real</div>` : ''}
      <div class="header">
        <div>
          <h1 class="title">SIGWEB — BOLETIM HIDROLÓGICO E DE RISCO</h1>
          <div class="subtitle">Sub-Bacia Hidrográfica do Igarapé do Mindu (Manaus - AM)</div>
        </div>
        <div style="text-align:right;">
          <div class="badge">${escaparHtml(alertaStr)}</div>
          <div style="font-size:10px; color:#2b533d; margin-top:4px;">Emitido em: ${escaparHtml(dataHora)} (Manaus)</div>
        </div>
      </div>

      <div class="kpi-grid">
        <div class="kpi">
          <span>Cota do Rio Negro</span>
          <strong>${escaparHtml(cotaAtual)}</strong>
        </div>
        <div class="kpi">
          <span>Domicílios em terreno suscetível (${handSimulado(situacao) ? 'HAND simulado para teste' : 'HAND da ANA'})</span>
          <strong>${escaparHtml(domAfetados)} / ${escaparHtml(numeroBR(resumo?.total_domicilios_inundacao))}</strong>
        </div>
        <div class="kpi">
          <span>Setores SGB Filtrados</span>
          <strong>${escaparHtml(totaisFiltrados.setores)} de ${escaparHtml(resumo?.total_setores_risco ?? '—')} áreas</strong>
        </div>
        <div class="kpi">
          <span>Moradores em Risco (Filtro)</span>
          <strong style="color:#a62b1f;">${escaparHtml(totaisFiltrados.pessoas.toLocaleString('pt-BR'))} hab.</strong>
        </div>
      </div>

      <div class="section-title">1. Diagnóstico Hidrometeorológico ${emSimulacao ? 'do Cenário Simulado' : 'Atual'}</div>
      <div class="diag-box">
        ${escaparHtml(diagStr)}
      </div>

      <div class="section-title">2. Relação de Setores Críticos Mapeados (SGB/CPRM — Amostra Prioritária)</div>
      <table>
        <thead>
          <tr>
            <th>Setor</th>
            <th>Endereço / Local</th>
            <th>Bairro (Curso)</th>
            <th>Cota</th>
            <th>Tipologia</th>
            <th>Grau Risco</th>
            <th>Moradores</th>
            <th>Edif.</th>
          </tr>
        </thead>
        <tbody>
          ${linhasTabela}
        </tbody>
      </table>

      <div class="footer">
        <div>
          <b>Aviso:</b> boletim informativo gerado automaticamente, sem assinatura e sem valor de documento oficial, pela plataforma <b>SIGWEB (Sistema de Informações Geográficas e Monitoramento Inteligente da Bacia do Mindu — PMI-MINDU)</b>.
        </div>
        <div>
          Base Cartográfica: SGB/CPRM, ANA, IBGE Censo 2022 | EPSG:32720 / EPSG:4326
        </div>
      </div>

      <script>
        setTimeout(() => { window.print(); }, 450);
      </script>
    </body>
    </html>
  `);
  win.document.close();
}
