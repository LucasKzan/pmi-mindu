"use client";

import { useEffect, useState } from 'react';

const FILTROS = [
  ['', 'Tudo'],
  ['LOGIN', 'Acessos'],
  ['RELATO', 'Moderação'],
  ['EXPORTACAO', 'Exportações'],
  ['BACKUP', 'Backups'],
];

const NOMES = {
  LOGIN: 'Entrada no painel',
  LOGIN_RECUSADO: 'Senha recusada',
  RELATO_APROVADO: 'Relato aprovado',
  RELATO_REJEITADO: 'Relato rejeitado',
  RELATO_ENCERRADO: 'Alagamento encerrado',
  RELATO_PENDENTE: 'Relato voltou para pendente',
  RELATO_ARQUIVADO: 'Relato arquivado',
  APROVACAO_EM_LOTE: 'Aprovação em lote',
  PUBLICACAO_DIRETA: 'Publicação direta',
  ARQUIVAMENTO_EM_MASSA: 'Arquivamento em massa',
  CONFIG_TELEGRAM: 'Configuração do Telegram',
  DISPARO_BOLETIM: 'Boletim disparado',
  EXPORTACAO_RELATOS: 'Exportação de relatos',
  BACKUP: 'Backup baixado',
  RETENCAO: 'Retenção de dados aplicada',
};

// O banco grava em UTC: converte para o horário de quem está olhando
const quando = (data) => {
  const d = new Date(`${String(data).replace(' ', 'T')}Z`);
  return Number.isNaN(d.getTime()) ? data : d.toLocaleString('pt-BR');
};

/** Registro das ações feitas no painel (quem entrou, o que foi moderado, exportado ou baixado) */
export default function Auditoria({ fetchAdm }) {
  const [filtro, setFiltro] = useState('');
  const [resultado, setResultado] = useState({ filtro: null, eventos: [], erro: false });
  const carregando = resultado.filtro !== filtro;

  useEffect(() => {
    let atual = true;
    fetchAdm(`/api/adm/auditoria?limite=200&acao=${filtro}`)
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(String(r.status)))))
      .then((d) => atual && setResultado({ filtro, eventos: d.eventos, erro: false }))
      .catch(() => atual && setResultado({ filtro, eventos: [], erro: true }));
    return () => {
      atual = false;
    };
  }, [filtro, fetchAdm]);

  return (
    <div className="p-4 overflow-y-auto space-y-3 flex-1 text-xs">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h4 className="font-extrabold text-slate-800 uppercase text-[11px]">🔎 Auditoria do painel</h4>
        <div className="flex gap-1 flex-wrap">
          {FILTROS.map(([valor, rotulo]) => (
            <button
              key={rotulo}
              type="button"
              onClick={() => setFiltro(valor)}
              className={`px-2.5 py-1 rounded-lg text-[11px] font-bold cursor-pointer ${
                filtro === valor ? 'bg-slate-900 text-white' : 'bg-white text-slate-600 border border-slate-300 hover:bg-slate-100'
              }`}
            >
              {rotulo}
            </button>
          ))}
        </div>
      </div>

      {carregando && <p className="text-slate-500">Carregando...</p>}
      {!carregando && resultado.erro && (
        <p role="alert" className="font-bold text-red-800">Não foi possível carregar a auditoria.</p>
      )}
      {!carregando && !resultado.erro && resultado.eventos.length === 0 && (
        <p className="text-slate-500">Nenhuma ação registrada neste filtro.</p>
      )}

      {!carregando && (
        <ul className="space-y-1.5">
          {resultado.eventos.map((e) => (
            <li key={e.id} className="p-2.5 rounded-lg bg-white border border-slate-200">
              <div className="flex justify-between gap-2">
                <span className={`font-bold ${e.acao === 'LOGIN_RECUSADO' ? 'text-red-700' : 'text-slate-800'}`}>
                  {NOMES[e.acao] || e.acao}
                </span>
                <span className="text-[10px] text-slate-500 whitespace-nowrap">{quando(e.data)}</span>
              </div>
              {(e.detalhe || (e.ip && e.ip !== '?')) && (
                <p className="text-[11px] text-slate-600 break-words">
                  {e.detalhe}
                  {e.ip && e.ip !== '?' ? `${e.detalhe ? ' · ' : ''}rede ${e.ip}` : ''}
                </p>
              )}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
