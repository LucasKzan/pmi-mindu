// Permite "Adicionar à tela inicial" no celular e abrir sem a barra do navegador
export default function manifest() {
  return {
    name: 'SIGWEB PMI-Mindu',
    short_name: 'PMI-Mindu',
    description: 'Monitoramento hidrológico da sub-bacia do Igarapé do Mindu, Manaus/AM.',
    lang: 'pt-BR',
    start_url: '/',
    display: 'standalone',
    background_color: '#081c15',
    theme_color: '#081c15',
    icons: [
      { src: '/icones/icone-192.png', sizes: '192x192', type: 'image/png' },
      { src: '/icones/icone-512.png', sizes: '512x512', type: 'image/png' },
      { src: '/icones/icone-512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' },
    ],
  };
}
