import { Barlow } from "next/font/google";
import "./globals.css";

const barlow = Barlow({ subsets: ["latin"], weight: ["400", "500", "600", "700"], variable: "--font-barlow" });

export const metadata = {
  title: "SIGWEB Mindu: situação da bacia (Manaus/AM)",
  description:
    "Sistema de Informações Geográficas e Monitoramento Hidrológico em Tempo Real da Sub-Bacia do Igarapé do Mindu — Manaus/AM.",
  icons: { icon: '/icones/icone-192.png', apple: '/icones/icone-192.png' },
};

export const viewport = { themeColor: '#081c15' };

export default function RootLayout({ children }) {
  return (
    <html
      lang="pt-BR"
      className={`${barlow.variable} h-full antialiased font-sans`}
    >
      <body className="min-h-full flex flex-col">{children}</body>
    </html>
  );
}
