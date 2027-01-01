"use client";

import Icone from './Icone';

const TOPICOS = [
  ['Situação', 'Apresenta o panorama atual da sub-bacia e os setores prioritários em atenção. A seleção de um setor direciona o mapa ao polígono correspondente; os indicadores superiores alternam os destaques cartográficos.'],
  ['Critério de priorização', 'Integra os setores do SGB cujo limiar pluviométrico foi atingido, considerando a maior precipitação registrada na sub-bacia. A cota do Rio Negro é exibida como referência de jusante (cotas do SGB), sem associar setores específicos. A ordenação prioriza o grau de risco e, em seguida, a população estimada — critério exploratório do projeto.'],
  ['Chuva por hora', 'As barras sólidas indicam precipitação medida pelo CEMADEN; as barras hachuradas representam previsão de modelo numérico. A estação pluviométrica pode ser selecionada no cabeçalho do gráfico ou no mapa (posições aproximadas).'],
  ['Simulador', 'Permite ajustar a cota do Rio Negro e a precipitação para avaliar quais setores entrariam em atenção. Uma faixa superior identifica continuamente o caráter simulado do cenário.'],
  ['Modelos', 'Reúne quatro módulos exploratórios: Exposição (proporção de domicílios em área de inundação por setor censitário), Deslizamento (suscetibilidade relativa das encostas em cinco classes), Propostas (Índice de Vulnerabilidade Ambiental por microbacia) e Vazões (teste experimental HEC-HMS sem calibração). Não substituem avaliação de risco individual nem previsão oficial.'],
  ['Relevo 3D', 'Representa tridimensionalmente o escoamento superficial preferencial (direção e acumulação de fluxo sobre o modelo ANADEM 30 m). Não constitui simulação de inundação nem estimativa de profundidade.'],
  ['Dados', 'Disponibiliza a extração das bases cartográficas e dos três modelos exploratórios em CSV, GeoJSON, Shapefile, GeoPackage ou KML, acompanhados de metadados de origem, data de cálculo e natureza do dado.'],
  ['Registro de ocorrência', 'Permite indicar a localização no mapa e descrever a situação observada. A publicação ocorre exclusivamente após curadoria técnica; o envio de fotografias é realizado pelo bot no Telegram.'],
];

/** Guia de uso, em uma página */
export default function GuiaRapido({ aoFechar }) {
  return (
    <div className="fixed inset-0 z-50 bg-black/60 flex items-center justify-center p-4" onClick={aoFechar}>
      <div
        role="dialog"
        aria-modal="true"
        aria-label="Guia"
        className="w-full max-w-xl max-h-full overflow-y-auto bg-painel text-texto border-l-4 border-acao px-6 py-5"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-xl font-semibold">Guia</h2>
          <button autoFocus onClick={aoFechar} className="flex items-center gap-1.5 border border-suave rounded px-3 py-0.5 cursor-pointer hover:bg-realce">
            <Icone nome="fechar" className="w-4 h-4" />
            Fechar
          </button>
        </div>
        <dl className="space-y-3">
          {TOPICOS.map(([titulo, texto]) => (
            <div key={titulo}>
              <dt className="font-semibold">{titulo}</dt>
              <dd className="text-suave">{texto}</dd>
            </div>
          ))}
        </dl>
        <p className="mt-4 pt-3 border-t border-borda text-suave">
          O sistema apoia a decisão. O alerta oficial é o da Defesa Civil: 199.
        </p>
        <p className="mt-1 text-sm text-suave">
          SIGWEB 2.0, por Adrielly Amaral e Lucas Kzan.
        </p>
      </div>
    </div>
  );
}
