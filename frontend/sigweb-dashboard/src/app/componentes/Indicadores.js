"use client";

import { handSimulado, numeroBR } from '../lib/formatar';

/** Três números acima do mapa; cada um muda o que o mapa destaca */
export default function Indicadores({ totais, filtrando, situacao, falhou, foco, aoFocar }) {
  const vazio = situacao || falhou ? 'sem dado' : 'carregando';
  const emAtencao = situacao?.setores_sgb_criticos_count;
  // Os filtros só valem para o primeiro número; os outros dois vêm do servidor, para a bacia toda
  const escopo = filtrando ? ', bacia inteira' : '';
  const itens = [
    ['RISCO', numeroBR(totais.pessoas), `pessoas em ${totais.setores} setores ${filtrando ? 'filtrados' : '(SGB)'}`],
    [
      'ATENCAO',
      emAtencao ?? vazio,
      emAtencao == null ? 'setores em atenção' : `setores em atenção por chuva, ${numeroBR(situacao.pessoas_expostas_momento)} pessoas${escopo}`,
    ],
    ['INUNDACAO', situacao?.domicilios_afetados_cota == null ? vazio : numeroBR(situacao.domicilios_afetados_cota), `${handSimulado(situacao) ? 'domicílios, HAND simulado' : 'domicílios em terreno suscetível (HAND da ANA)'}${escopo}`],
  ];
  return (
    <div className="grid grid-cols-3 bg-faixa border-b border-borda shrink-0">
      {itens.map(([modo, valor, texto]) => (
        <button
          key={modo}
          onClick={() => aoFocar(modo)}
          aria-pressed={foco === modo}
          className={`text-left px-4 py-1.5 border-l border-borda first:border-l-0 cursor-pointer hover:bg-realce max-md:px-2.5 ${
            foco === modo ? 'bg-realce shadow-[inset_0_-3px_var(--color-acao)]' : ''
          }`}
        >
          <b className={`leading-tight font-semibold mr-1.5 max-xl:block ${valor === vazio ? 'text-base text-suave' : 'text-2xl max-md:text-xl'}`}>{valor}</b>
          <small className="text-sm text-suave max-xl:block max-xl:leading-snug">{texto}</small>
        </button>
      ))}
    </div>
  );
}
