"use client";

import { useState } from 'react';

/** Guia rápido em três passos */
export default function GuiaRapido({ aoFechar }) {
  const [helpStep, setHelpStep] = useState(1);

  return (
    <div
      className="fixed inset-0 z-50 bg-slate-950/70 backdrop-blur-xs flex items-center justify-center p-4 animate-palette-in"
      onClick={() => aoFechar()}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-label="Como usar o SIGWEB Mindu"
        className="w-full max-w-md bg-slate-900 text-white rounded-2xl border border-slate-700 shadow-2xl overflow-hidden"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Topo do Modal */}
        <div className="px-5 py-3.5 bg-slate-950 border-b border-slate-800 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="w-6 h-6 rounded-full bg-blue-600/30 text-blue-400 font-bold text-xs flex items-center justify-center">
              ?
            </span>
            <span className="text-xs font-bold uppercase tracking-wider text-slate-200">
              Como usar o SIGWEB Mindu
            </span>
          </div>
          <button
            autoFocus
            onClick={() => aoFechar()}
            className="text-slate-400 hover:text-white text-xs px-2 py-1 rounded bg-slate-800 hover:bg-slate-700"
          >
            ✕ Fechar
          </button>
        </div>

        {/* Conteúdo dos 3 Passos */}
        <div className="p-5 space-y-4 text-sm">
          {helpStep === 1 && (
            <div className="space-y-3">
              <div className="w-10 h-10 rounded-xl bg-blue-500/20 text-blue-400 flex items-center justify-center text-lg">
                🌊
              </div>
              <h4 className="text-base font-bold text-white">
                1. Telemetria e Nível do Rio Negro
              </h4>
              <p className="text-slate-200 leading-relaxed font-normal">
                No topo do site, você acompanha a <b>Cota em Tempo Real</b> do Rio Negro (Estação ANA Porto de Manaus), a <b>chuva atual (mm/h)</b>, a temperatura e a qualidade do ar. A previsão de chuva de 72h fica no módulo <b>Telemetria &amp; Prognóstico</b> e no Boletim PDF. Se o alerta mudar de cor (Verde, Laranja ou Vermelho), o sistema indica o nível de risco ativo na bacia.
              </p>
              <div className="p-3 rounded-lg bg-slate-950 border border-slate-800 text-xs text-slate-400">
                💡 <b>Dica:</b> Passe o mouse em qualquer item da barra superior para ler o que cada indicador significa.
              </div>
            </div>
          )}

          {helpStep === 2 && (
            <div className="space-y-3">
              <div className="w-10 h-10 rounded-xl bg-red-500/20 text-red-400 flex items-center justify-center text-lg">
                📱
              </div>
              <h4 className="text-base font-bold text-white">
                2. Ciência Cidadã (Reportar Alagamento)
              </h4>
              <p className="text-slate-200 leading-relaxed font-normal">
                Clique no botão vermelho <b>&ldquo;Reportar Alagamento&rdquo;</b> no topo ou no ícone de localização na barra lateral esquerda. No navegador, marque o ponto no mapa e descreva a situação; para enviar foto, use o bot do Telegram.
              </p>
              <div className="p-3 rounded-lg bg-slate-950 border border-slate-800 text-xs text-slate-400">
                🛡️ <b>Auditoria:</b> Todos os relatos passam por validação geoespacial antes de serem publicados no mapa.
              </div>
            </div>
          )}

          {helpStep === 3 && (
            <div className="space-y-3">
              <div className="w-10 h-10 rounded-xl bg-amber-500/20 text-amber-400 flex items-center justify-center text-lg">
                🕹️
              </div>
              <h4 className="text-base font-bold text-white">
                3. Simulador (Modelo HAND) &amp; Módulos
              </h4>
              <p className="text-slate-200 leading-relaxed font-normal">
                Use os botões na barra vertical esquerda para navegar entre o mapa e as páginas dedicadas dos módulos:
              </p>
              <ul className="list-disc pl-5 space-y-1.5 text-slate-200 text-xs">
                <li><b>Simulador:</b> Simule o nível do Rio Negro e a intensidade de chuva para ver os setores SGB ativados e a faixa do <b>Modelo HAND</b> (&le; 2m, &le; 4m ou &le; 6m), ou teste o botão <i>&ldquo;Cheia Recorde 2021&rdquo;</i>.</li>
                <li><b>Gráficos:</b> Estatísticas de saneamento, supressão vegetal (NDVI) e botão para baixar imagem PNG.</li>
                <li><b>Busca de Bairros:</b> Digite o nome do bairro na barra flutuante central para o mapa navegar até ele.</li>
              </ul>
            </div>
          )}

          {/* Indicador de Passos */}
          <div className="pt-2 flex items-center justify-between border-t border-slate-800">
            <div className="flex gap-1.5">
              {[1, 2, 3].map((step) => (
                <button
                  key={step}
                  aria-label={`Ir para o passo ${step}`}
                  onClick={() => setHelpStep(step)}
                  className={`w-2.5 h-2.5 rounded-full transition-all ${
                    helpStep === step ? 'bg-[#93c02b] w-6' : 'bg-slate-700 hover:bg-slate-600'
                  }`}
                />
              ))}
            </div>

            <div className="flex gap-2">
              {helpStep > 1 && (
                <button
                  onClick={() => setHelpStep((p) => p - 1)}
                  className="px-3.5 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded-lg text-xs font-semibold"
                >
                  ← Anterior
                </button>
              )}
              {helpStep < 3 ? (
                <button
                  onClick={() => setHelpStep((p) => p + 1)}
                  className="px-4 py-1.5 bg-[#589632] hover:bg-[#93c02b] text-white hover:text-slate-950 rounded-lg text-xs font-bold transition-colors"
                >
                  Próximo →
                </button>
              ) : (
                <button
                  onClick={() => aoFechar()}
                  className="px-4 py-1.5 bg-[#589632] hover:bg-[#93c02b] text-white hover:text-slate-950 rounded-lg text-xs font-bold transition-colors"
                >
                  Entendi!
                </button>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
