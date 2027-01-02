const DESENHOS = {
  mapa: 'M9 4 3 6v14l6-2 6 2 6-2V4l-6 2zM9 4v14M15 6v14',
  simulador: 'M5 4v6M5 14v6M12 4v2M12 10v10M19 4v9M19 17v3M3 12h4M10 8h4M17 15h4',
  setores: 'M4 20V10h4v10M10 20V4h4v16M16 20v-7h4v7',
  modelos: 'M12 3 3 8l9 5 9-5zM3 12l9 5 9-5M3 16l9 5 9-5',
  relevo3d: 'M3 19 9.5 7 14 14l2.5-3.5L21 19z',
  dados: 'M12 4v11M7 11l5 5 5-5M4 20h16',
  duvida: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18M9.5 9a2.5 2.5 0 1 1 3.5 2.3c-.7.4-1 .8-1 1.7M12 16.5v.01',
  ok: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18M8 12l3 3 5-6',
  alerta: 'M12 3 2 20h20zM12 10v4M12 17v.01',
  fechar: 'M6 6l12 12M18 6 6 18',
  artigo: 'M6 3h8l5 5v13H6zM14 3v5h5M9 13h7M9 17h7',
  busca: 'M21 21l-4.35-4.35M11 19a8 8 0 1 0 0-16 8 8 0 0 0 0 16',
};

/** Conjunto único de ícones da tela */
export default function Icone({ nome, className = 'w-[1.2em] h-[1.2em]' }) {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true" className={`shrink-0 ${className}`} fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d={DESENHOS[nome]} />
    </svg>
  );
}
