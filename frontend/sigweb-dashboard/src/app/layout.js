import "./globals.css";

export const metadata = {
  title: "SIGWEB | Monitoramento Hidrológico — Bacia do Mindu (Manaus/AM)",
  description:
    "Sistema de Informações Geográficas e Monitoramento Hidrológico em Tempo Real da Sub-Bacia do Igarapé do Mindu — Manaus/AM.",
  icons: { icon: '/icones/icone-192.png', apple: '/icones/icone-192.png' },
};

export const viewport = { themeColor: '#081c15' };

export default function RootLayout({ children }) {
  return (
    <html
      lang="pt-BR"
      className="h-full antialiased font-sans"
    >
      <body className="min-h-full flex flex-col">{children}</body>
    </html>
  );
}
