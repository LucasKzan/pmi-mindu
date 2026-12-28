"use client";

import Icone from './Icone';

const TOPICOS = [
  ['Situação', 'O quadro Agora diz como está a bacia e quais setores olhar primeiro. Toque em um setor para vê-lo no mapa. Os três números acima do mapa mudam o que ele destaca.'],
  ['Como a lista é ordenada', 'Entram os setores do SGB cujo limiar de chuva foi atingido. Vale a maior chuva medida na bacia. O Rio Negro entra só como nível, com as cotas de inundação do SGB, sem apontar setores. Primeiro vem o grau de risco e depois o número de pessoas. É um critério exploratório do projeto.'],
  ['Chuva por hora', 'Barra cheia é chuva medida pelo CEMADEN. Barra hachurada é previsão de modelo. Escolha o pluviômetro no título do gráfico ou no mapa, onde a posição deles é aproximada.'],
  ['Simulador', 'Mude o nível do rio e a chuva para ver quais setores entrariam em atenção. Uma faixa avisa que o cenário não é real.'],
  ['Modelos', 'Mostra a parcela de domicílios em área de inundação em cada setor do censo. É um resultado exploratório: descreve o levantamento e não indica o risco de uma casa. A aba Deslizamento compara as encostas dentro da bacia. A aba Propostas mostra o índice ambiental por microbacia e o que verificar em campo.'],
  ['Dados', 'Baixe as bases do mapa e dos três modelos em CSV, GeoJSON, Shapefile, GeoPackage ou KML. As dos modelos trazem a fonte, a data do cálculo e o aviso de resultado exploratório.'],
  ['Relatar alagamento', 'Marque o ponto no mapa e descreva a situação. O relato só aparece depois da curadoria. Para enviar foto, use o bot do Telegram.'],
];

/** Guia de uso, em uma página */
export default function GuiaRapido({ aoFechar }) {
  return (
    <div className="fixed inset-0 z-50 bg-black/60 flex items-center justify-center p-4" onClick={aoFechar}>
      <div
        role="dialog"
        aria-modal="true"
        aria-label="Guia"
        className="w-full max-w-xl max-h-full overflow-y-auto bg-[#fbfdfb] text-[#14231c] border-l-4 border-marca px-6 py-5"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-xl font-semibold">Guia</h2>
          <button autoFocus onClick={aoFechar} className="flex items-center gap-1.5 border border-slate-500 rounded px-3 py-0.5 cursor-pointer hover:bg-slate-100">
            <Icone nome="fechar" className="w-4 h-4" />
            Fechar
          </button>
        </div>
        <dl className="space-y-3">
          {TOPICOS.map(([titulo, texto]) => (
            <div key={titulo}>
              <dt className="font-semibold">{titulo}</dt>
              <dd className="text-slate-700">{texto}</dd>
            </div>
          ))}
        </dl>
        <p className="mt-4 pt-3 border-t border-slate-300 text-slate-700">
          O sistema apoia a decisão. O alerta oficial é o da Defesa Civil: 199.
        </p>
        <p className="mt-1 text-sm text-slate-600">
          SIGWEB 2.0, por Adrielly Amaral e Lucas Kzan.
        </p>
      </div>
    </div>
  );
}
