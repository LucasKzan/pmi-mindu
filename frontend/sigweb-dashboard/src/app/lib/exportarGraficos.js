/** Gera e baixa o infográfico em PNG */
export function exportarGraficosPNG({ analytics }) {
  if (!analytics) return;
  const canvas = document.createElement('canvas');
  const ctx = canvas.getContext('2d');
  const width = 1200;
  const height = 900;
  canvas.width = width;
  canvas.height = height;

  // Fundo
  ctx.fillStyle = '#0f172a';
  ctx.fillRect(0, 0, width, height);

  // Header do Gráfico
  ctx.fillStyle = '#38bdf8';
  ctx.font = 'bold 26px sans-serif';
  ctx.fillText('SIGWEB — Bacia Hidrográfica do Igarapé do Mindu', 40, 50);

  ctx.fillStyle = '#94a3b8';
  ctx.font = '15px sans-serif';
  ctx.fillText('Indicadores Oficiais de Risco Geológico, Supressão Vegetal (NDVI) e Saneamento Básico', 40, 78);

  // Linha divisória
  ctx.strokeStyle = '#334155';
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.moveTo(40, 95);
  ctx.lineTo(width - 40, 95);
  ctx.stroke();

  // Box 1: Tipologias de Risco
  ctx.fillStyle = '#1e293b';
  ctx.fillRect(40, 115, 540, 360);
  ctx.strokeStyle = '#475569';
  ctx.strokeRect(40, 115, 540, 360);

  ctx.fillStyle = '#f8fafc';
  ctx.font = 'bold 16px sans-serif';
  ctx.fillText('1. Pessoas Expostas por Tipologia (SGB/CPRM)', 60, 145);

  const tipos = analytics.graficos.por_tipologia.slice(0, 5);
  let yTipos = 185;
  tipos.forEach((t) => {
    ctx.fillStyle = '#cbd5e1';
    ctx.font = '13px sans-serif';
    ctx.fillText(`${t.tipologia_principal} (${t.setores} setores)`, 60, yTipos);

    ctx.fillStyle = '#ef4444';
    ctx.font = 'bold 13px sans-serif';
    ctx.fillText(`${t.pessoas.toLocaleString('pt-BR')} hab.`, 480, yTipos);

    const barWidth = Math.max(12, (t.pessoas / 18000) * 440);
    ctx.fillStyle = '#334155';
    ctx.fillRect(60, yTipos + 6, 440, 12);
    ctx.fillStyle = '#dc2626';
    ctx.fillRect(60, yTipos + 6, barWidth, 12);

    yTipos += 46;
  });

  // Box 2: Supressão Vegetal 1990-2022
  ctx.fillStyle = '#1e293b';
  ctx.fillRect(620, 115, 540, 360);
  ctx.strokeStyle = '#475569';
  ctx.strokeRect(620, 115, 540, 360);

  ctx.fillStyle = '#f8fafc';
  ctx.font = 'bold 16px sans-serif';
  ctx.fillText('2. Vegetação Densa & Solo Exposto (1990–2022)', 640, 145);
  ctx.font = '12px sans-serif';
  ctx.fillText('Parte de cada ano na soma dos 4 anos; não é % da bacia', 640, 164);

  const anos = [
    { ano: '1990', d: 37, s: 19, desc: 'Maior parcela de veg. densa' },
    { ano: '2000', d: 26, s: 14, desc: 'Expansão Médio Curso' },
    { ano: '2010', d: 18, s: 38, desc: 'Pico de Solo Exposto' },
    { ano: '2022', d: 19, s: 29, desc: 'Veg. densa: cerca de metade de 1990' },
  ];

  let yAnos = 185;
  anos.forEach((a) => {
    ctx.fillStyle = '#cbd5e1';
    ctx.font = 'bold 13px sans-serif';
    ctx.fillText(`${a.ano} — ${a.desc}`, 640, yAnos);

    ctx.fillStyle = '#10b981';
    ctx.fillRect(640, yAnos + 8, a.d * 4.5, 12);

    ctx.fillStyle = '#f59e0b';
    ctx.fillRect(640 + a.d * 4.5 + 4, yAnos + 8, a.s * 4.5, 12);

    ctx.fillStyle = '#94a3b8';
    ctx.font = '11px sans-serif';
    ctx.fillText(`Veg. Densa: ${a.d}% | Solo: ${a.s}%`, 920, yAnos + 18);

    yAnos += 50;
  });

  // Box 3: Domicílios Inundados por Bairro
  ctx.fillStyle = '#1e293b';
  ctx.fillRect(40, 495, 1120, 330);
  ctx.strokeStyle = '#475569';
  ctx.strokeRect(40, 495, 1120, 330);

  ctx.fillStyle = '#f8fafc';
  ctx.font = 'bold 16px sans-serif';
  ctx.fillText('3. Domicílios Impactados por Inundação na Bacia (Top Bairros IBGE/CPRM)', 60, 525);

  const bairros = analytics.graficos.bairros_inundacao.slice(0, 6);
  let yB = 565;
  bairros.forEach((b) => {
    ctx.fillStyle = '#cbd5e1';
    ctx.font = '13px sans-serif';
    ctx.fillText(`${b.NOME} (${b.ZONAS})`, 60, yB);

    ctx.fillStyle = '#f59e0b';
    ctx.font = 'bold 13px sans-serif';
    ctx.fillText(`${b.domicilios_inundacao.toLocaleString('pt-BR')} domicílios`, 300, yB);

    const bW = Math.max(15, (b.domicilios_inundacao / 6500) * 650);
    ctx.fillStyle = '#334155';
    ctx.fillRect(440, yB - 12, 650, 14);
    ctx.fillStyle = '#d97706';
    ctx.fillRect(440, yB - 12, bW, 14);

    yB += 40;
  });

  // Rodapé de Autoria
  ctx.fillStyle = '#64748b';
  ctx.font = '12px sans-serif';
  ctx.fillText('Fonte: IBGE 2022 | CPRM/SGB 2024 | Landsat/Copernicus — Autoria: Adrielly Amaral & Lucas Kzan', 40, 860);

  // Download do PNG
  const link = document.createElement('a');
  link.download = `SIGWEB_MINDU_GRAFICOS_CIENTIFICOS_${new Date().toISOString().slice(0, 10)}.png`;
  link.href = canvas.toDataURL('image/png');
  link.click();
}
