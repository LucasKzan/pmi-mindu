"use client";

import { diaEHora } from '../lib/formatar';
import Icone from './Icone';

const FUNDO = { perigo: 'bg-alerta-fundo', 'grande perigo': 'bg-emerg-fundo' };

/** Aviso oficial do INMET para Manaus, vigente ou marcado para as próximas horas */
export default function FaixaAvisoInmet({ avisos }) {
  const aviso = avisos?.find((a) => a.vigente) ?? avisos?.[0];
  if (!aviso) return null;
  const severidade = (aviso.severidade || 'aviso').toLowerCase();
  return (
    <div role="status" className={`${FUNDO[severidade] ?? 'bg-[#ffe14d]'} text-[#231d00] px-4.5 py-2 flex items-center gap-2.5 shrink-0`}>
      <Icone nome="alerta" />
      <span>
        <b className="font-semibold">INMET: {severidade}{aviso.evento && `, ${aviso.evento.toLowerCase()}`} em Manaus</b>{' '}
        {!aviso.vigente && `a partir de ${diaEHora(aviso.inicio)} `}até {diaEHora(aviso.fim)}. Os alertas oficiais competem à Defesa Civil (199).
      </span>
    </div>
  );
}
