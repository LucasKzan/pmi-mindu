import { IBM_Plex_Sans } from "next/font/google";
import "./globals.css";

const ibmPlexSans = IBM_Plex_Sans({ subsets: ["latin"], weight: ["400", "500", "600", "700"], variable: "--font-ibm-plex-sans" });

export const metadata = {
  title: "SIGWEB Mindu: situação da bacia (Manaus/AM)",
  description:
    "Sistema de Informações Geográficas e Monitoramento Hidrológico em Tempo Real da Sub-Bacia do Igarapé do Mindu — Manaus/AM.",
  icons: { icon: '/icones/icone-192.png', apple: '/icones/icone-192.png' },
};

export const viewport = { themeColor: '#0b241b' };

export default function RootLayout({ children }) {
  return (
    <html
      lang="pt-BR"
      className={`${ibmPlexSans.variable} h-full antialiased font-sans`}
    >
      <body className="min-h-full flex flex-col">{children}</body>
    </html>
  );
}
