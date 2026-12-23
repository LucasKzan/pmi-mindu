"use client";

import React, { useState, useEffect, useRef, useMemo, useCallback } from 'react';
import Link from 'next/link';
import BackendStatusBanner from '../BackendStatusBanner';
import { getApiUrl } from '../config';
import Auditoria from './componentes/Auditoria';
import Fila from './componentes/Fila';
import CadastroOficial from './componentes/CadastroOficial';
import PainelTelegram from './componentes/PainelTelegram';
import Historico from './componentes/Historico';
import BancoDados from './componentes/BancoDados';

export default function AdminCuradoriaPage() {
  const iframeRef = useRef(null);

  // Autenticação da View Exclusiva ADM
  const [autenticado, setAutenticado] = useState(false);
  const [adminToken, setAdminToken] = useState('');
  const [senhaInput, setSenhaInput] = useState('');
  const [erroLogin, setErroLogin] = useState('');
  const [loginCarregando, setLoginCarregando] = useState(false);

  // Aba ativa dentro do Backoffice ADM: 'FILA' | 'CADASTRO_OFICIAL' | 'BANCO_DADOS'
  const [abaAdm, setAbaAdm] = useState('FILA');

  // Dados da fila de relatos comunitários
  const [relatos, setRelatos] = useState([]);
  const [loading, setLoading] = useState(false);
  const [filtroStatus, setFiltroStatus] = useState('PENDENTE'); // 'TODOS', 'PENDENTE', 'APROVADO', 'REJEITADO'
  const [busca, setBusca] = useState('');

  // Estados para Cadastro Direto de Foco Oficial pela Defesa Civil / ADM
  const [pickingPoint, setPickingPoint] = useState(false);
  const [pontoManual, setPontoManual] = useState(false);
  const [oficialBairro, setOficialBairro] = useState('CIDADE NOVA');
  const [oficialNivel, setOficialNivel] = useState('Água na cintura / Invadiu residência (1m)');
  const [oficialDesc, setOficialDesc] = useState('');
  const [oficialLat, setOficialLat] = useState(-3.0355);
  const [oficialLng, setOficialLng] = useState(-59.9625);
  const [salvandoOficial, setSalvandoOficial] = useState(false);
  const [msgSucesso, setMsgSucesso] = useState('');

  // Estados do Motor de Broadcast no Telegram (Zero Cadastro p/ Morador)
  const [tgChatId, setTgChatId] = useState('');
  const [tgLinkCanal, setTgLinkCanal] = useState('https://t.me/alertasigweb');
  const [tgAutoDisparo, setTgAutoDisparo] = useState(true);
  const [tgBotConfigurado, setTgBotConfigurado] = useState(false);
  const [tgHistorico, setTgHistorico] = useState([]);
  const [tgChatsDescobertos, setTgChatsDescobertos] = useState([]);
  const [tgMensagemCustom, setTgMensagemCustom] = useState('');
  const [tgBairroAlvo, setTgBairroAlvo] = useState('TODA A BACIA DO MINDU');
  const [tgFeedback, setTgFeedback] = useState('');
  const [tgCarregando, setTgCarregando] = useState(false);
  const [tgTemplateAlerta, setTgTemplateAlerta] = useState('');
  const [historico, setHistorico] = useState(null);
  const [histDias, setHistDias] = useState(30);
  const [tgTemplatePadrao, setTgTemplatePadrao] = useState('');
  const [mostrarConfigTecnicaBot, setMostrarConfigTecnicaBot] = useState(false);
  const [mostrarModeloMsg, setMostrarModeloMsg] = useState(false);
  const [mostrarLogDisparos, setMostrarLogDisparos] = useState(false);

  const coordsPorBairro = {
    'CIDADE NOVA': [-3.0355, -59.9625],
    'CIDADE DE DEUS': [-3.0215, -59.9410],
    'SÃO JOSÉ OPERÁRIO': [-3.0582, -59.9368],
    'JORGE TEIXEIRA': [-3.0428, -59.9245],
    'COROADO': [-3.0815, -59.9812],
    'TANCREDO NEVES': [-3.0595, -59.9485],
    'PARQUE 10 DE NOVEMBRO': [-3.0766, -60.0076],
    'NOSSA SENHORA DAS GRAÇAS': [-3.1025, -60.0215],
    'SÃO RAIMUNDO': [-3.1155, -60.0385],
    'GLÓRIA': [-3.1195, -60.0345],
    'APARECIDA': [-3.1245, -60.0320],
    'SÃO GERALDO': [-3.1085, -60.0225],
    'CHAPADA': [-3.0955, -60.0220],
    'DOM PEDRO': [-3.0850, -60.0320],
    'CACHOEIRINHA': [-3.1145, -60.0085],
    'SÃO FRANCISCO': [-3.1045, -60.0065],
    'ADRIANÓPOLIS': [-3.0985, -60.0095],
    'ALEIXO': [-3.0895, -59.9965],
    'FLORES': [-3.0598, -60.0025],
    'JAPIIM': [-3.1015, -59.9850],
    'ZUMBI DOS PALMARES': [-3.0715, -59.9560],
    'ARMANDO MENDES': [-3.0885, -59.9520],
    'GILBERTO MESTRINHO': [-3.0685, -59.9320],
    'NOVO ALEIXO': [-3.0485, -59.9720],
  };

  const sendToMap = (payload) => {
    if (iframeRef.current && iframeRef.current.contentWindow) {
      iframeRef.current.contentWindow.postMessage(payload, window.location.origin);
    }
  };

  const encerrarSessao = useCallback((motivo = '') => {
    setAutenticado(false);
    setAdminToken('');
    setSenhaInput('');
    setRelatos([]);
    setHistorico(null);
    setErroLogin(motivo);
  }, []);

  // Toda chamada administrativa leva o token de sessão no cabeçalho (nunca na URL)
  const fetchAdm = useCallback(async (caminho, opcoes = {}) => {
    const resp = await fetch(getApiUrl(caminho), {
      ...opcoes,
      headers: { ...(opcoes.headers || {}), Authorization: `Bearer ${adminToken}` },
    });
    if (resp.status === 401) encerrarSessao('Sessão expirada. Faça login novamente.');
    return resp;
  }, [adminToken, encerrarSessao]);

  const sair = async () => {
    try {
      await fetchAdm('/api/adm/auth/logout', { method: 'POST' });
    } catch {}
    encerrarSessao();
  };

  const baixarRelatos = async (formato, apenasAprovados) => {
    try {
      const resp = await fetchAdm(`/api/adm/exportar-relatos?formato=${formato}&apenas_aprovados=${apenasAprovados}`);
      if (!resp.ok) return;
      const url = URL.createObjectURL(await resp.blob());
      const link = document.createElement('a');
      link.href = url;
      link.download = `relatos_ciencia_cidada_mindu${apenasAprovados ? '_aprovados' : ''}.${formato}`;
      link.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      console.error('Erro ao exportar:', err);
    }
  };

  const carregarRelatos = useCallback(() => {
    setLoading(true);
    fetchAdm('/api/adm/relatos')
      .then((r) => r.json())
      .then((d) => {
        if (d?.relatos) {
          setRelatos(d.relatos);
        }
        setLoading(false);
      })
      .catch(() => setLoading(false));
  }, [fetchAdm]);

  const carregarTelegramStatus = useCallback(() => {
    fetchAdm('/api/adm/telegram/status')
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (d) {
          setTgChatId(d.chat_id || '');
          setTgLinkCanal(d.link_canal || 'https://t.me/alertasigweb');
          setTgAutoDisparo(Boolean(d.auto_disparo));
          setTgBotConfigurado(Boolean(d.bot_configurado));
          setTgHistorico(d.historico || []);
          setTgTemplateAlerta(d.template_alerta || d.template_padrao || '');
          setTgTemplatePadrao(d.template_padrao || '');
        }
      })
      .catch(() => {});
  }, [fetchAdm]);

  useEffect(() => {
    if (!autenticado) return;
    // Adiado para fora do corpo do efeito: as duas cargas atualizam o estado ao começar
    const t = setTimeout(() => {
      carregarRelatos();
      carregarTelegramStatus();
    }, 0);
    return () => clearTimeout(t);
  }, [autenticado, carregarRelatos, carregarTelegramStatus]);

  useEffect(() => {
    if (!(autenticado && abaAdm === 'HISTORICO')) return;
    const t = setTimeout(() => {
      fetchAdm(`/api/adm/historico?dias=${histDias}`)
        .then((r) => (r.ok ? r.json() : null))
        .then((d) => setHistorico(d))
        .catch(() => {});
    }, 0);
    return () => clearTimeout(t);
  }, [autenticado, abaAdm, histDias, relatos, fetchAdm]);

  useEffect(() => {
    document.title = 'Curadoria ADM | SIGWEB — Bacia do Mindu';
    const handleMessage = (event) => {
      if (event.data?.type === 'MAP_CLICK_COORDS') {
        setOficialLat(event.data.lat);
        setOficialLng(event.data.lng);
        if (event.data.bairroDetectado) {
          setOficialBairro(event.data.bairroDetectado.toUpperCase());
        }
        setPontoManual(true);
        setPickingPoint(false);
        setAbaAdm('CADASTRO_OFICIAL');
      }
    };
    window.addEventListener('message', handleMessage);
    return () => window.removeEventListener('message', handleMessage);
  }, []);

  const handleLogin = async (e) => {
    e.preventDefault();
    if (!senhaInput.trim()) return;
    setLoginCarregando(true);
    setErroLogin('');
    try {
      const resp = await fetch(getApiUrl('/api/adm/auth/login'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ senha: senhaInput.trim() }),
      });
      const data = await resp.json();
      if (resp.ok && data.autenticado) {
        setAdminToken(data.token);
        setSenhaInput('');
        setAutenticado(true);
        setErroLogin('');
      } else {
        setErroLogin(data.detail || 'Credencial inválida! Digite a senha correta de administrador.');
      }
    } catch {
      setErroLogin('Falha ao conectar com o servidor para autenticação.');
    } finally {
      setLoginCarregando(false);
    }
  };

  const moderarItem = async (id, acao, lat, lng) => {
    try {
      const resp = await fetchAdm(`/api/adm/relatos/${id}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ acao }),
      });
      if (resp.ok) {
        carregarRelatos();
        carregarTelegramStatus();
        sendToMap({
          type: 'RELOAD_RELATOS',
          incluirPendentes: true,
          lat: acao === 'APROVADO' ? lat : undefined,
          lng: acao === 'APROVADO' ? lng : undefined,
          customText:
            acao === 'APROVADO'
              ? `✅ Relato #${id} APROVADO e publicado no Mapa da Sociedade!`
              : `❌ Relato #${id} atualizado para ${acao}.`,
        });
      }
    } catch (err) {
      console.error('Erro ao moderar:', err);
    }
  };

  const aprovarLoteAltaConfiabilidade = async () => {
    try {
      const resp = await fetchAdm('/api/adm/aprovar-lote-alta', {
        method: 'POST',
      });
      if (resp.ok) {
        carregarRelatos();
        carregarTelegramStatus();
        sendToMap({
          type: 'RELOAD_RELATOS',
          incluirPendentes: true,
          customText: '⚡ Todos os relatos pendentes de ALTA CONFIABILIDADE foram aprovados!',
        });
      }
    } catch (err) {
      console.error('Erro ao aprovar em lote:', err);
    }
  };

  const limparBancoRelatos = async (apenasPendentes) => {
    const msg = apenasPendentes
      ? 'Arquivar todos os relatos PENDENTES da fila?'
      : 'ATENÇÃO: isso arquiva TODOS os focos comunitários (inclusive os aprovados) e os retira do mapa público. Confirmar?';
    if (!window.confirm(msg)) return;
    try {
      const resp = await fetchAdm(`/api/webhook/relatos?apenas_pendentes=${apenasPendentes}&confirmar=ARQUIVAR`, { method: 'DELETE' });
      if (resp.ok) {
        carregarRelatos();
        carregarTelegramStatus();
        sendToMap({ type: 'RELOAD_RELATOS', incluirPendentes: true, cleared: true });
      }
    } catch (err) {
      console.error('Erro ao limpar:', err);
    }
  };

  const cadastrarFocoOficialDireto = async (e) => {
    e.preventDefault();
    if (!oficialDesc.trim()) return;
    setSalvandoOficial(true);
    setMsgSucesso('');
    try {
      const resp = await fetchAdm('/api/webhook/relato', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          telefone_anonimizado: 'DEFESA-CIVIL',
          bairro_relatado: oficialBairro,
          nivel_agua_estimado: oficialNivel,
          descricao: `[OFICIAL DEFESA CIVIL] ${oficialDesc.trim()}`,
          latitude: parseFloat(oficialLat),
          longitude: parseFloat(oficialLng),
          publicar_direto_adm: true,
        }),
      });
      if (resp.ok) {
        setOficialDesc('');
        setPontoManual(false);
        setMsgSucesso(`✅ Foco Oficial publicado imediatamente no Mapa Público (${oficialBairro})!`);
        carregarRelatos();
        sendToMap({
          type: 'RELOAD_RELATOS',
          incluirPendentes: true,
          lat: parseFloat(oficialLat),
          lng: parseFloat(oficialLng),
          customText: `🛡️ Foco Oficial publicado em ${oficialBairro}!`,
        });
      }
    } catch (err) {
      console.error('Erro ao publicar foco oficial:', err);
    } finally {
      setSalvandoOficial(false);
    }
  };

  const salvarConfigTelegram = async (e) => {
    e.preventDefault();
    setTgCarregando(true);
    setTgFeedback('');
    try {
      const resp = await fetchAdm('/api/adm/telegram/config', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          chat_id: tgChatId,
          link_canal: tgLinkCanal,
          auto_disparo: tgAutoDisparo,
          template_alerta: tgTemplateAlerta,
        }),
      });
      const d = await resp.json();
      if (resp.ok) {
        setTgFeedback(`✅ ${d.mensagem}`);
        carregarTelegramStatus();
      } else {
        setTgFeedback(`❌ Erro: ${d.detail || 'Falha ao salvar'}`);
      }
    } catch {
      setTgFeedback('❌ Erro de conexão com o backend FastAPI.');
    } finally {
      setTgCarregando(false);
    }
  };

  const descobrirCanaisTelegram = async () => {
    setTgCarregando(true);
    setTgFeedback('');
    try {
      const resp = await fetchAdm('/api/adm/telegram/descobrir-chats');
      const d = await resp.json();
      if (resp.ok) {
        setTgChatsDescobertos(d.chats || []);
        if (d.chats && d.chats.length > 0) {
          setTgChatId(d.chats[0].chat_id);
          if (d.chats[0].link_sugerido) setTgLinkCanal(d.chats[0].link_sugerido);
          setTgFeedback(`✅ ${d.chats.length} Canal/Grupo detectado(s) e preenchido automaticamente!`);
        } else {
          setTgFeedback(`ℹ️ ${d.dica}`);
        }
      } else {
        setTgFeedback(`❌ ${d.detail || 'Token inválido ou sem permissão.'}`);
      }
    } catch {
      setTgFeedback('❌ Erro ao consultar getUpdates no Telegram.');
    } finally {
      setTgCarregando(false);
    }
  };

  const dispararBoletimTelegram = async (tipo) => {
    if (!window.confirm('Enviar esta mensagem agora para o canal público do Telegram? Não dá para desfazer por aqui.')) return;
    setTgCarregando(true);
    setTgFeedback('');
    try {
      const resp = await fetchAdm('/api/adm/telegram/disparar-boletim', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          tipo_boletim: tipo,
          bairro_alvo: tgBairroAlvo,
          mensagem_customizada: tgMensagemCustom,
        }),
      });
      const d = await resp.json();
      if (resp.ok) {
        setTgFeedback(`📢 ${d.mensagem}`);
        if (tipo === 'PERSONALIZADO') setTgMensagemCustom('');
        carregarTelegramStatus();
      } else {
        setTgFeedback(`❌ ${d.detail || 'Erro ao disparar boletim.'}`);
      }
    } catch {
      setTgFeedback('❌ Erro de conexão ao disparar boletim.');
    } finally {
      setTgCarregando(false);
    }
  };

  const previewAlertaHtml = useMemo(() => {
    const exemplo = {
      '{bairro}': 'CIDADE NOVA',
      '{nivel_agua}': 'Na cintura',
      '{descricao}': 'Rua totalmente alagada, carros ilhados.',
      '{lat}': '-3.03550',
      '{lng}': '-59.96250',
      '{score}': '✅ ALTA CONFIABILIDADE (A 320m do setor SGB)',
    };
    let t = tgTemplateAlerta || '';
    Object.entries(exemplo).forEach(([k, v]) => {
      t = t.split(k).join(v);
    });
    t = t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    t = t.replace(/&lt;(\/?)(b|i|u|code)&gt;/g, '<$1$2>');
    return t.replace(/\n/g, '<br/>');
  }, [tgTemplateAlerta]);

  const kpis = useMemo(() => {
    const pendentes = relatos.filter((r) => r.status === 'PENDENTE').length;
    const aprovados = relatos.filter((r) => r.status === 'APROVADO').length;
    const rejeitados = relatos.filter((r) => r.status === 'REJEITADO').length;
    const encerrados = relatos.filter((r) => r.status === 'ENCERRADO').length;
    const altaConf = relatos.filter(
      (r) => r.status === 'PENDENTE' && r.score_veracidade?.includes('ALTA')
    ).length;
    return { total: relatos.length, pendentes, aprovados, rejeitados, encerrados, altaConf };
  }, [relatos]);

  const relatosFiltrados = useMemo(() => {
    return relatos.filter((r) => {
      if (filtroStatus !== 'TODOS' && r.status !== filtroStatus) return false;
      if (busca.trim() !== '') {
        const q = busca.toLowerCase();
        const match =
          r.bairro?.toLowerCase().includes(q) ||
          r.descricao?.toLowerCase().includes(q) ||
          r.nivel_agua?.toLowerCase().includes(q) ||
          String(r.id).includes(q);
        if (!match) return false;
      }
      return true;
    });
  }, [relatos, filtroStatus, busca]);

  // =====================================================================
  // TELA DE LOGIN MINIMALISTA QUANDO AINDA NÃO AUTENTICADO EM /adm
  // =====================================================================
  if (!autenticado) {
    return (
      <div className="min-h-screen w-full bg-slate-950 text-white flex flex-col justify-center items-center p-4">
        <div className="max-w-sm w-full bg-slate-900/90 border border-slate-800 rounded-2xl shadow-2xl p-8 text-center space-y-6">
          {/* Ícone Geoespacial Customizado + Título Enxuto */}
          <div className="flex flex-col items-center space-y-2.5">
            <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-blue-600 via-indigo-700 to-slate-900 border border-blue-400/30 text-white flex items-center justify-center shadow-lg shadow-blue-500/15">
              <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24">
                <circle cx="12" cy="12" r="8.5" stroke="#38bdf8" strokeWidth="1.6" strokeDasharray="3 2" />
                <circle cx="12" cy="12" r="4" stroke="#ffffff" strokeWidth="1.8" />
                <circle cx="12" cy="12" r="1.5" fill="#38bdf8" />
                <path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22" stroke="#93c5fd" strokeWidth="1.8" strokeLinecap="round" />
              </svg>
            </div>
            <div>
              <h1 className="text-xl font-extrabold tracking-tight text-white">
                SIGWEB <span className="text-blue-400">- ADMINISTRADOR</span>
              </h1>
              <p className="text-xs text-slate-400 mt-1">
                Área restrita para a Curadoria do SIGWEB
              </p>
            </div>
          </div>

          {/* Formulário Direto */}
          <form onSubmit={handleLogin} className="space-y-3.5 text-left">
            <div className="relative">
              <svg className="w-4 h-4 text-slate-500 absolute left-3.5 top-1/2 -translate-y-1/2" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
              </svg>
              <input
                type="password"
                autoFocus
                value={senhaInput}
                onChange={(e) => setSenhaInput(e.target.value)}
                placeholder="Senha de acesso..."
                className="w-full bg-slate-950 border border-slate-800 rounded-xl pl-10 pr-4 py-2.5 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-amber-400 transition-colors"
              />
            </div>

            {erroLogin && (
              <p className="text-red-400 text-xs text-center font-semibold">{erroLogin}</p>
            )}

            <button
              type="submit"
              disabled={loginCarregando}
              className="w-full bg-amber-500 hover:bg-amber-400 disabled:opacity-60 text-slate-950 font-extrabold py-2.5 rounded-xl text-sm shadow-md transition-colors cursor-pointer flex items-center justify-center gap-2"
            >
              {loginCarregando ? (
                <>
                  <span className="w-4 h-4 border-2 border-slate-950 border-t-transparent rounded-full animate-spin"></span>
                  <span>Autenticando...</span>
                </>
              ) : (
                <span>Entrar no Painel</span>
              )}
            </button>
          </form>

          {/* Rodapé Discreto com Retorno ao Mapa */}
          <div className="pt-4 border-t border-slate-800/80 flex items-center justify-between text-[11px] text-slate-500">
            <Link
              href="/"
              className="text-slate-400 hover:text-white font-semibold flex items-center gap-1 transition-colors"
            >
              <span>←</span>
              <span>Voltar ao Mapa</span>
            </Link>
            <span>Adrielly Amaral &amp; Lucas Kzan</span>
          </div>
        </div>
      </div>
    );
  }

  // =====================================================================
  // SALA DE COMANDO E CURADORIA ADM DESBLOQUEADA (/adm)
  // =====================================================================
  return (
    <div className="flex flex-col h-screen w-full bg-slate-100 text-slate-800 overflow-hidden">
      <BackendStatusBanner />
      {/* 1. HEADER EXECUTIVO DO BACKOFFICE ADM */}
      <header className="h-14 bg-slate-950 text-white border-b border-slate-800/90 flex items-center justify-between px-4 shrink-0 shadow-md">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-600 via-indigo-700 to-slate-900 border border-blue-400/30 text-white flex items-center justify-center shadow-inner shrink-0">
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24">
              <circle cx="12" cy="12" r="8.5" stroke="#38bdf8" strokeWidth="1.8" strokeDasharray="3 2" />
              <circle cx="12" cy="12" r="4" stroke="#ffffff" strokeWidth="1.8" />
              <circle cx="12" cy="12" r="1.5" fill="#38bdf8" />
              <path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22" stroke="#93c5fd" strokeWidth="1.8" strokeLinecap="round" />
            </svg>
          </div>
          <span className="text-sm font-extrabold tracking-tight text-white">
            SIGWEB <span className="text-blue-400">- ADMINISTRADOR</span>
          </span>
        </div>

        {/* Painel Central de Status Operacional ADM & Broadcast Telegram */}
        <div className="hidden lg:flex items-center h-8 bg-slate-900/90 border border-slate-800 rounded-lg divide-x divide-slate-800 text-xs shadow-inner">
          <div
            className="flex items-center gap-2 px-3 h-full cursor-help hover:bg-slate-800/60 transition-colors"
            title="Conexão com o Telegram: status do bot oficial e canal público vinculado para disparo automático de alertas hidrológicos."
          >
            <span className={`w-2 h-2 rounded-full ${tgBotConfigurado ? 'bg-emerald-400 animate-pulse' : 'bg-amber-400'}`} />
            <span className="font-semibold text-slate-300">
              Telegram:{' '}
              <b className="text-sky-400">{tgChatId || '@alertasigweb'}</b>
            </span>
          </div>
          <div
            className="flex items-center gap-1.5 px-3 h-full text-slate-300 cursor-help hover:bg-slate-800/60 transition-colors"
            title="Status da Fila de Moderação: quantidade de relatos comunitários aguardando análise (pendentes) e já homologados no mapa (publicados)."
          >
            <span className="text-amber-400 font-bold">{kpis.pendentes}</span>
            <span>pendentes</span>
            <span className="text-slate-600">•</span>
            <span className="text-emerald-400 font-bold">{kpis.aprovados}</span>
            <span>publicados</span>
          </div>

          <div
            className="flex items-center gap-1.5 px-2.5 h-full text-slate-300 cursor-default"
            title="Sessão Operacional Conectada em Tempo Real."
          >
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
            </span>
            <span className="text-xs font-bold tracking-tight text-emerald-400">Ao Vivo</span>
          </div>
        </div>

        {/* Botões Padronizados à Direita (h-8, rounded-lg, SVG nítidos) */}
        <div className="flex items-center gap-2 text-xs">
          <button
            onClick={() => {
              carregarRelatos();
              carregarTelegramStatus();
              sendToMap({ type: 'RELOAD_RELATOS', incluirPendentes: true });
            }}
            className="h-8 px-2.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-200 border border-slate-700 font-semibold flex items-center gap-1.5 transition-colors cursor-pointer"
            title="Sincronizar fila e mapa de auditoria"
          >
            <svg className="w-3.5 h-3.5 text-slate-400" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
            </svg>
            <span className="hidden sm:inline">Atualizar</span>
          </button>

          <Link
            href="/"
            className="h-8 px-3 rounded-lg bg-blue-600 hover:bg-blue-500 text-white font-bold flex items-center gap-1.5 shadow-sm transition-colors"
          >
            <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
              <path strokeLinecap="round" strokeLinejoin="round" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
            </svg>
            <span>Visão da Sociedade</span>
          </Link>

          <button
            onClick={sair}
            className="h-8 px-2.5 rounded-lg bg-red-500/15 hover:bg-red-600 text-red-300 hover:text-white border border-red-500/40 font-bold flex items-center gap-1.5 transition-colors cursor-pointer"
            title="Encerrar sessão administrativa"
          >
            <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
            </svg>
            <span className="hidden md:inline">Bloquear</span>
          </button>
        </div>
      </header>

      {/* 2. FAIXA COMPACTA DOS 4 CARDS DE AUDITORIA NO TOPO (IGUAL À VISÃO PÚBLICA) */}
      <div className="bg-white border-b border-slate-200 px-4 py-2 shrink-0 shadow-xs">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-2.5">
          {/* Card 1: Fila Pendente */}
          <button
            onClick={() => {
              setAbaAdm('FILA');
              setFiltroStatus('PENDENTE');
            }}
            className={`text-left px-3.5 py-2 rounded-xl border transition-all flex items-center justify-between cursor-pointer border-l-4 border-l-amber-500 ${
              filtroStatus === 'PENDENTE' && abaAdm === 'FILA'
                ? 'bg-amber-50/90 border-amber-500 ring-2 ring-amber-400/50'
                : 'bg-slate-50/70 border-slate-200 hover:bg-white hover:border-amber-300'
            }`}
          >
            <div>
              <span className="text-slate-500 text-xs font-bold uppercase tracking-wider block">
                1. Fila Pendente (Triagem)
              </span>
              <div className="text-xl font-black text-amber-600 leading-tight">
                {kpis.pendentes}{' '}
                <span className="text-xs font-semibold text-slate-500">
                  ({kpis.altaConf} alta conf.)
                </span>
              </div>
            </div>
            <div className="w-9 h-9 rounded-lg bg-amber-100 text-amber-600 flex items-center justify-center shrink-0">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
          </button>

          {/* Card 2: Publicados no Mapa */}
          <button
            onClick={() => {
              setAbaAdm('FILA');
              setFiltroStatus('APROVADO');
            }}
            className={`text-left px-3.5 py-2.5 rounded-xl border transition-all flex items-center justify-between cursor-pointer border-l-4 border-l-emerald-600 ${
              filtroStatus === 'APROVADO' && abaAdm === 'FILA'
                ? 'bg-emerald-50/90 border-emerald-500 ring-2 ring-emerald-400/50'
                : 'bg-slate-50/70 border-slate-200 hover:bg-white hover:border-emerald-300'
            }`}
          >
            <div>
              <span className="text-slate-500 text-xs font-bold uppercase tracking-wider block">
                2. Homologados no Mapa
              </span>
              <div className="text-xl font-black text-emerald-700 leading-tight">
                {kpis.aprovados}{' '}
                <span className="text-xs font-semibold text-slate-500">pinos vermelhos</span>
              </div>
            </div>
            <div className="w-9 h-9 rounded-lg bg-emerald-100 text-emerald-600 flex items-center justify-center shrink-0">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
          </button>

          {/* Card 3: Broadcast Telegram */}
          <button
            onClick={() => setAbaAdm('TELEGRAM')}
            className={`text-left px-3.5 py-2.5 rounded-xl border transition-all flex items-center justify-between cursor-pointer border-l-4 border-l-sky-500 ${
              abaAdm === 'TELEGRAM'
                ? 'bg-sky-50/90 border-sky-500 ring-2 ring-sky-400/50'
                : 'bg-slate-50/70 border-slate-200 hover:bg-white hover:border-sky-300'
            }`}
          >
            <div>
              <span className="text-slate-500 text-xs font-bold uppercase tracking-wider block">
                3. Broadcast Telegram
              </span>
              <div className="text-xl font-black text-sky-700 leading-tight">
                {tgHistorico.length}{' '}
                <span className="text-xs font-semibold text-slate-500">
                  disparos ({tgChatId || '@alertasigweb'})
                </span>
              </div>
            </div>
            <div className="w-9 h-9 rounded-lg bg-sky-100 text-sky-600 flex items-center justify-center shrink-0">
              <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
                <path d="M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z" />
              </svg>
            </div>
          </button>

          {/* Card 4: Lançar Foco Oficial */}
          <button
            onClick={() => setAbaAdm('CADASTRO_OFICIAL')}
            className={`text-left px-3.5 py-2.5 rounded-xl border transition-all flex items-center justify-between cursor-pointer border-l-4 border-l-blue-600 ${
              abaAdm === 'CADASTRO_OFICIAL'
                ? 'bg-blue-50/90 border-blue-500 ring-2 ring-blue-400/50'
                : 'bg-slate-50/70 border-slate-200 hover:bg-white hover:border-blue-300'
            }`}
          >
            <div>
              <span className="text-slate-500 text-xs font-bold uppercase tracking-wider block">
                4. Ação Direta Defesa Civil
              </span>
              <div className="text-sm font-black text-blue-700 leading-tight mt-0.5">
                Lançar Foco Oficial
              </div>
            </div>
            <div className="w-9 h-9 rounded-lg bg-blue-100 text-blue-600 flex items-center justify-center shrink-0">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth="2.2" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" d="M12 4v16m8-8H4" />
              </svg>
            </div>
          </button>
        </div>
      </div>

      {/* 3. ÁREA PRINCIPAL DIVIDIDA: MAPA DE AUDITORIA (7 COL) + MESA DE DECISÃO ADM (5 COL) */}
      <div className="flex-1 p-3 flex flex-col overflow-hidden">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-3 flex-1 min-h-0">
          {/* MAPA DE AUDITORIA ADM */}
          <div className="lg:col-span-7 bg-white rounded-xl shadow-sm border border-slate-200 flex flex-col overflow-hidden">
            <div className="px-4 py-2.5 bg-slate-950 text-white flex flex-wrap justify-between items-center gap-2 border-b border-slate-800">
              <div className="flex items-center gap-2.5">
                <div className="w-7 h-7 rounded-lg bg-slate-800 text-blue-400 flex items-center justify-center shrink-0">
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7" />
                  </svg>
                </div>
                <h3 className="font-bold text-xs tracking-wide">
                  Mapa de Auditoria Geoespacial
                </h3>
              </div>

              {/* Legenda Visual dos Pinos Integrada ao Cabeçalho do Mapa + Botão de Captura */}
              <div className="flex items-center gap-2">
                <div className="hidden sm:flex items-center gap-3 px-2.5 py-1 rounded-lg bg-slate-900 border border-slate-800 text-[10px] font-semibold">
                  <span className="flex items-center gap-1.5 text-amber-300">
                    <span className="w-2.5 h-2.5 rounded-full bg-amber-400 ring-2 ring-amber-400/30" />
                    Pino Pendente ({kpis.pendentes})
                  </span>
                  <span className="text-slate-700">|</span>
                  <span className="flex items-center gap-1.5 text-red-300">
                    <span className="w-2.5 h-2.5 rounded-full bg-red-500 ring-2 ring-red-500/30" />
                    Pino Homologado ({kpis.aprovados})
                  </span>
                </div>

                <button
                  onClick={() => {
                    setPickingPoint(true);
                    sendToMap({ type: 'START_PICK_POINT' });
                  }}
                  className={`h-8 px-3 rounded-lg text-[11px] font-bold flex items-center gap-1.5 transition-colors cursor-pointer shrink-0 ${
                    pickingPoint
                      ? 'bg-amber-400 text-slate-950 animate-pulse'
                      : 'bg-blue-600 hover:bg-blue-500 text-white'
                  }`}
                >
                  <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" strokeWidth="2.2" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                    <path strokeLinecap="round" strokeLinejoin="round" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
                  </svg>
                  <span>{pickingPoint ? 'Clique no Mapa...' : 'Capturar Ponto'}</span>
                </button>
              </div>
            </div>
            <div className="flex-1 relative">
              <iframe
                ref={iframeRef}
                src={`/mapa_oficial.html?modo=adm&apiUrl=${encodeURIComponent(getApiUrl())}`}
                onLoad={() => sendToMap({ type: 'SET_ADM_TOKEN', token: adminToken })}
                className="w-full h-full border-0"
                title="Mapa de Auditoria ADM"
              />
            </div>
          </div>

          {/* PAINEL DIREITO: 4 ABAS DE ADMINISTRAÇÃO COM ÍCONES VETORIAIS SVG */}
          <div className="lg:col-span-5 bg-white rounded-xl shadow-sm border border-slate-200 flex flex-col overflow-hidden">
            <div className="flex flex-wrap border-b border-slate-200 bg-slate-50 text-[11px] font-bold shrink-0">
              <button
                onClick={() => setAbaAdm('FILA')}
                className={`flex-1 py-2.5 px-1.5 border-b-2 flex items-center justify-center gap-1.5 transition-colors cursor-pointer ${
                  abaAdm === 'FILA'
                    ? 'border-amber-500 text-amber-700 bg-white'
                    : 'border-transparent text-slate-500 hover:text-slate-800'
                }`}
              >
                <svg className="w-3.5 h-3.5 shrink-0" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" />
                </svg>
                <span>Moderação ({kpis.pendentes})</span>
              </button>
              <button
                onClick={() => setAbaAdm('CADASTRO_OFICIAL')}
                className={`flex-1 py-2.5 px-1.5 border-b-2 flex items-center justify-center gap-1.5 transition-colors cursor-pointer ${
                  abaAdm === 'CADASTRO_OFICIAL'
                    ? 'border-blue-600 text-blue-700 bg-white'
                    : 'border-transparent text-slate-500 hover:text-slate-800'
                }`}
              >
                <svg className="w-3.5 h-3.5 shrink-0" fill="none" stroke="currentColor" strokeWidth="2.2" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M12 4v16m8-8H4" />
                </svg>
                <span>Foco Oficial</span>
              </button>
              <button
                onClick={() => setAbaAdm('TELEGRAM')}
                className={`flex-1 py-2.5 px-1.5 border-b-2 flex items-center justify-center gap-1.5 transition-colors cursor-pointer ${
                  abaAdm === 'TELEGRAM'
                    ? 'border-sky-500 text-sky-700 bg-white'
                    : 'border-transparent text-slate-500 hover:text-slate-800'
                }`}
              >
                <svg className="w-3.5 h-3.5 shrink-0" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z" />
                </svg>
                <span>Telegram ({tgHistorico.length})</span>
              </button>
              <button
                onClick={() => setAbaAdm('HISTORICO')}
                className={`flex-1 py-2.5 px-1.5 border-b-2 flex items-center justify-center gap-1.5 transition-colors cursor-pointer ${
                  abaAdm === 'HISTORICO'
                    ? 'border-violet-600 text-violet-700 bg-white'
                    : 'border-transparent text-slate-500 hover:text-slate-800'
                }`}
              >
                <span>📈 Histórico</span>
              </button>
              <button
                onClick={() => setAbaAdm('BANCO_DADOS')}
                className={`flex-1 py-2.5 px-1.5 border-b-2 flex items-center justify-center gap-1.5 transition-colors cursor-pointer ${
                  abaAdm === 'BANCO_DADOS'
                    ? 'border-emerald-600 text-emerald-700 bg-white'
                    : 'border-transparent text-slate-500 hover:text-slate-800'
                }`}
              >
                <svg className="w-3.5 h-3.5 shrink-0" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M4 7v10c0 2.21 3.582 4 8 4s8-1.79 8-4V7M4 7c0 2.21 3.582 4 8 4s8-1.79 8-4M4 7c0-2.21 3.582-4 8-4s8 1.79 8 4m0 5c0 2.21-3.582 4-8 4s-8-1.79-8-4" />
                </svg>
                <span>Banco SQLite</span>
              </button>
              <button
                onClick={() => setAbaAdm('AUDITORIA')}
                className={`flex-1 py-2.5 px-1.5 border-b-2 flex items-center justify-center gap-1.5 transition-colors cursor-pointer ${
                  abaAdm === 'AUDITORIA'
                    ? 'border-slate-800 text-slate-900 bg-white'
                    : 'border-transparent text-slate-500 hover:text-slate-800'
                }`}
              >
                <span>Auditoria</span>
              </button>
            </div>

            {/* MÓDULO 1: FILA DE MODERAÇÃO DE RELATOS */}
            {abaAdm === 'AUDITORIA' && <Auditoria fetchAdm={fetchAdm} />}

            {abaAdm === 'FILA' && (
              <Fila
                loading={loading}
                filtroStatus={filtroStatus}
                setFiltroStatus={setFiltroStatus}
                busca={busca}
                setBusca={setBusca}
                sendToMap={sendToMap}
                moderarItem={moderarItem}
                aprovarLoteAltaConfiabilidade={aprovarLoteAltaConfiabilidade}
                kpis={kpis}
                relatosFiltrados={relatosFiltrados}
              />
            )}

            {/* MÓDULO 2: CADASTRO DIRETO DE FOCO OFICIAL PELA DEFESA CIVIL / ADM */}
            {abaAdm === 'CADASTRO_OFICIAL' && (
              <CadastroOficial
                setPickingPoint={setPickingPoint}
                pontoManual={pontoManual}
                oficialBairro={oficialBairro}
                setOficialBairro={setOficialBairro}
                oficialNivel={oficialNivel}
                setOficialNivel={setOficialNivel}
                oficialDesc={oficialDesc}
                setOficialDesc={setOficialDesc}
                oficialLat={oficialLat}
                setOficialLat={setOficialLat}
                oficialLng={oficialLng}
                setOficialLng={setOficialLng}
                salvandoOficial={salvandoOficial}
                msgSucesso={msgSucesso}
                setMsgSucesso={setMsgSucesso}
                coordsPorBairro={coordsPorBairro}
                sendToMap={sendToMap}
                cadastrarFocoOficialDireto={cadastrarFocoOficialDireto}
              />
            )}

            {/* MÓDULO 3: MOTOR DE BROADCAST E CANAL OFICIAL NO TELEGRAM (ZERO CADASTRO) */}
            {abaAdm === 'TELEGRAM' && (
              <PainelTelegram
                tgChatId={tgChatId}
                setTgChatId={setTgChatId}
                tgLinkCanal={tgLinkCanal}
                setTgLinkCanal={setTgLinkCanal}
                tgAutoDisparo={tgAutoDisparo}
                setTgAutoDisparo={setTgAutoDisparo}
                tgBotConfigurado={tgBotConfigurado}
                tgHistorico={tgHistorico}
                tgChatsDescobertos={tgChatsDescobertos}
                tgMensagemCustom={tgMensagemCustom}
                setTgMensagemCustom={setTgMensagemCustom}
                tgBairroAlvo={tgBairroAlvo}
                setTgBairroAlvo={setTgBairroAlvo}
                tgFeedback={tgFeedback}
                setTgFeedback={setTgFeedback}
                tgCarregando={tgCarregando}
                tgTemplateAlerta={tgTemplateAlerta}
                setTgTemplateAlerta={setTgTemplateAlerta}
                tgTemplatePadrao={tgTemplatePadrao}
                mostrarConfigTecnicaBot={mostrarConfigTecnicaBot}
                setMostrarConfigTecnicaBot={setMostrarConfigTecnicaBot}
                mostrarModeloMsg={mostrarModeloMsg}
                setMostrarModeloMsg={setMostrarModeloMsg}
                mostrarLogDisparos={mostrarLogDisparos}
                setMostrarLogDisparos={setMostrarLogDisparos}
                coordsPorBairro={coordsPorBairro}
                carregarTelegramStatus={carregarTelegramStatus}
                salvarConfigTelegram={salvarConfigTelegram}
                descobrirCanaisTelegram={descobrirCanaisTelegram}
                dispararBoletimTelegram={dispararBoletimTelegram}
                previewAlertaHtml={previewAlertaHtml}
              />
            )}

            {/* MÓDULO 4: GERENCIADOR DO BANCO DE DADOS E EXPORTAÇÃO DE AUDITORIA */}
            {/* MÓDULO: HISTÓRICO DE RELATOS POR PERÍODO */}
            {abaAdm === 'HISTORICO' && (
              <Historico
                historico={historico}
                histDias={histDias}
                setHistDias={setHistDias}
                baixarRelatos={baixarRelatos}
              />
            )}

            {abaAdm === 'BANCO_DADOS' && (
              <BancoDados
                baixarRelatos={baixarRelatos}
                limparBancoRelatos={limparBancoRelatos}
                kpis={kpis}
              />
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
