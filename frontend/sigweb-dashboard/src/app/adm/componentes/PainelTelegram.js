"use client";

import { horaDoBanco } from '../../lib/formatar';

/** Canal, modelo de mensagem e disparo de boletins */
export default function PainelTelegram({
  tgChatId,
  setTgChatId,
  tgLinkCanal,
  setTgLinkCanal,
  tgAutoDisparo,
  setTgAutoDisparo,
  tgBotConfigurado,
  tgHistorico,
  tgChatsDescobertos,
  tgMensagemCustom,
  setTgMensagemCustom,
  tgBairroAlvo,
  setTgBairroAlvo,
  tgFeedback,
  setTgFeedback,
  tgCarregando,
  tgTemplateAlerta,
  setTgTemplateAlerta,
  tgTemplatePadrao,
  mostrarConfigTecnicaBot,
  setMostrarConfigTecnicaBot,
  mostrarModeloMsg,
  setMostrarModeloMsg,
  mostrarLogDisparos,
  setMostrarLogDisparos,
  coordsPorBairro,
  carregarTelegramStatus,
  salvarConfigTelegram,
  descobrirCanaisTelegram,
  dispararBoletimTelegram,
  previewAlertaHtml,
}) {
  return (
    <div className="p-4 overflow-y-auto space-y-4 flex-1 text-xs">
      <div className="p-3.5 rounded bg-faixa text-texto border border-borda">
        <div className="flex items-center justify-between mb-1">
          <span className="text-xs font-semibold text-acao">
            ✈️ Broadcast Oficial no Telegram — Zero Cadastro para Moradores
          </span>
          <span
            className={`text-xs font-semibold px-2 py-0.5 rounded ${
              tgBotConfigurado
                ? 'bg-realce text-texto'
                : 'bg-alerta-fundo text-texto'
            }`}
          >
            {tgBotConfigurado ? '🟢 BOT ATIVO NA API' : '🟡 MODO FEED LOCAL / DEMO'}
          </span>
        </div>
        <p className="text-xs text-suave leading-relaxed">
          Os moradores entram no Canal Público escaneando o <b>QR Code</b> na View Pública (sem preencher formulários). Sempre que você <b>Aprovar um Relato</b> ou <b>Lançar um Foco Oficial</b>, o Bot transmite o alerta + pino GPS automaticamente para todos!
        </p>
      </div>

      {tgFeedback && (
        <div className="p-3 rounded bg-faixa border border-borda text-acao font-semibold flex justify-between items-center">
          <span>{tgFeedback}</span>
          <button onClick={() => setTgFeedback('')} className="text-acao ml-2">
            ✕
          </button>
        </div>
      )}

      {/* DISPARO IMEDIATO EM 1 CLIQUE */}
      <div className="p-3.5 rounded bg-campo border border-borda space-y-3">
        <div className="flex items-center justify-between">
          <h4 className="font-semibold text-texto text-xs">
            📢 Disparo de Boletim ou Alerta de Emergência Agora
          </h4>
          <button
            type="button"
            disabled={tgCarregando}
            onClick={() => dispararBoletimTelegram('HIDROLOGICO')}
            className="bg-acao hover:bg-topo text-white font-semibold px-3 py-1.5 rounded text-xs transition-colors cursor-pointer"
          >
            📡 Disparar Boletim Hidrológico (ANA + Open-Meteo)
          </button>
        </div>

        <div className="border-t border-borda pt-2.5 space-y-2">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            <div>
              <label className="block text-xs font-semibold text-suave mb-0.5">
                Recorte / Bairro Alvo do Comunicado:
              </label>
              <select
                value={tgBairroAlvo}
                onChange={(e) => setTgBairroAlvo(e.target.value)}
                className="w-full bg-campo border border-borda rounded px-2 py-1.5 font-semibold text-xs"
              >
                <option value="TODA A BACIA DO MINDU">🚨 TODA A BACIA DO MINDU (Geral)</option>
                {Object.keys(coordsPorBairro).map((b) => (
                  <option key={b} value={b}>
                    📍 {b}
                  </option>
                ))}
              </select>
            </div>
            <div className="flex items-end">
              <button
                type="button"
                disabled={tgCarregando || !tgMensagemCustom.trim()}
                onClick={() => dispararBoletimTelegram('PERSONALIZADO')}
                className="w-full bg-emerg hover:bg-emerg disabled:bg-faixa disabled:text-suave text-white font-semibold py-1.5 px-3 rounded text-xs transition-colors cursor-pointer"
              >
                🚨 Transmitir Alerta Personalizado no Canal
              </button>
            </div>
          </div>
          <textarea
            rows={2}
            value={tgMensagemCustom}
            onChange={(e) => setTgMensagemCustom(e.target.value)}
            placeholder="Digite um aviso extraordinário da Defesa Civil para disparo imediato no Canal do Telegram..."
            className="placeholder-suave w-full bg-campo border border-borda rounded p-2 text-xs"
          />
        </div>
      </div>

      {/* HISTÓRICO DE DISPAROS DE BROADCAST (RECOLHIDO POR PADRÃO) */}
      <button
        type="button"
        onClick={() => setMostrarLogDisparos((v) => !v)}
        className="w-full flex items-center justify-between px-3 py-2 rounded bg-campo border border-borda text-xs font-semibold text-suave hover:text-texto cursor-pointer"
      >
        <span>📜 Log de Disparos de Broadcast ({tgHistorico.length})</span>
        <span>{mostrarLogDisparos ? '▲' : '▼'}</span>
      </button>
      {mostrarLogDisparos && (
        <div className="p-3.5 rounded bg-campo border border-borda space-y-2">
          <div className="flex items-center justify-between">
            <h4 className="font-semibold text-texto text-xs">
              📜 Log de Disparos de Broadcast ({tgHistorico.length})
            </h4>
            <button
              type="button"
              onClick={carregarTelegramStatus}
              className="text-xs text-acao font-semibold hover:underline cursor-pointer"
            >
              🔄 Atualizar Log
            </button>
          </div>
          <div className="space-y-2 max-h-56 overflow-y-auto pr-1">
            {tgHistorico.map((item) => (
              <div
                key={item.id}
                className="p-2.5 rounded bg-campo border border-borda text-xs space-y-1"
              >
                <div className="flex justify-between items-center">
                  <span className="font-semibold text-acao">
                    #{item.id} • {item.tipo_alerta} — {item.bairro}
                  </span>
                  <span className="text-xs font-mono bg-faixa px-1.5 py-0.5 rounded text-suave">
                    {horaDoBanco(item.data_disparo)}
                  </span>
                </div>
                <p className="text-xs text-suave whitespace-pre-line line-clamp-3">
                  {item.mensagem}
                </p>
                <div className="text-xs font-semibold text-acao">
                  📡 Status: {item.status_envio}
                </div>
              </div>
            ))}
            {tgHistorico.length === 0 && (
              <p className="text-center text-suave py-4 text-xs">
                Nenhum disparo registrado ainda. Clique em &ldquo;Disparar Boletim Hidrológico&rdquo; acima ou aprove um relato para testar!
              </p>
            )}
          </div>
        </div>
      )}

      {/* MODELO EDITÁVEL DA MENSAGEM AUTOMÁTICA DE ALERTA (RECOLHIDO POR PADRÃO) */}
      <button
        type="button"
        onClick={() => setMostrarModeloMsg((v) => !v)}
        className="w-full flex items-center justify-between px-3 py-2 rounded bg-campo border border-borda text-xs font-semibold text-suave hover:text-texto cursor-pointer"
      >
        <span>📝 Modelo da Mensagem Automática de Alerta</span>
        <span>{mostrarModeloMsg ? '▲' : '▼'}</span>
      </button>
      {mostrarModeloMsg && (
      <form
        onSubmit={salvarConfigTelegram}
        className="p-3.5 rounded bg-campo border border-borda space-y-2"
      >
        <h4 className="font-semibold text-texto text-xs">
          📝 Modelo da Mensagem Automática de Alerta
        </h4>
        <p className="text-xs text-suave">
          Texto enviado ao Canal sempre que um alerta é aprovado ou publicado. Aceita HTML do Telegram
          (<code>&lt;b&gt;</code>, <code>&lt;i&gt;</code>, <code>&lt;code&gt;</code>) e as variáveis abaixo.
        </p>
        <div className="flex flex-wrap gap-1">
          {['{bairro}', '{nivel_agua}', '{descricao}', '{lat}', '{lng}', '{score}'].map((v) => (
            <button
              key={v}
              type="button"
              onClick={() => setTgTemplateAlerta((t) => t + v)}
              className="px-2 py-0.5 rounded bg-faixa border border-borda text-acao font-mono text-xs cursor-pointer hover:bg-realce"
            >
              {v}
            </button>
          ))}
        </div>
        <textarea
          rows={9}
          value={tgTemplateAlerta}
          onChange={(e) => setTgTemplateAlerta(e.target.value)}
          className="placeholder-suave w-full bg-campo border border-borda rounded p-2 font-mono text-xs"
        />
        <div className="rounded bg-faixa border border-borda p-2.5">
          <span className="text-xs font-semibold text-acao block mb-1">
            👁️ Prévia no Telegram (dados de exemplo)
          </span>
          <div
            className="bg-campo rounded border border-borda p-2.5 text-[12px] text-texto leading-snug"
            dangerouslySetInnerHTML={{ __html: previewAlertaHtml }}
          />
        </div>
        <div className="flex items-center justify-between">
          <button
            type="button"
            onClick={() => setTgTemplateAlerta(tgTemplatePadrao)}
            className="text-xs font-semibold text-suave hover:text-texto cursor-pointer"
          >
            ↺ Restaurar Padrão
          </button>
          <button
            type="submit"
            disabled={tgCarregando}
            className="bg-acao hover:bg-topo text-white font-semibold px-3.5 py-1.5 rounded text-xs cursor-pointer"
          >
            💾 Salvar Modelo de Mensagem
          </button>
        </div>
        {tgFeedback && <p className="text-xs font-semibold text-texto">{tgFeedback}</p>}
      </form>
      )}

      {/* TOGGLE DISCRETO DAS CONFIGURAÇÕES TÉCNICAS */}
      <button
        type="button"
        onClick={() => setMostrarConfigTecnicaBot((v) => !v)}
        className="w-full flex items-center justify-between px-3 py-2 rounded bg-campo border border-borda text-xs font-semibold text-suave hover:text-texto cursor-pointer"
      >
        <span>⚙️ Vincular Bot (@BotFather) e Canal Público do Telegram ({tgChatId || '@alertasigweb'} conectado)</span>
        <span>{mostrarConfigTecnicaBot ? '▲' : '▼'}</span>
      </button>

      {/* CONFIGURAÇÃO DO BOTFATHER E CANAL */}
      {mostrarConfigTecnicaBot && (
      <form
        onSubmit={salvarConfigTelegram}
        className="p-3.5 rounded bg-campo border border-borda space-y-2.5"
      >
        <div className="flex items-center justify-between">
          <h4 className="font-semibold text-texto text-xs">
            ⚙️ Vincular Bot (@BotFather) e Canal Público do Telegram
          </h4>
          <span className="text-xs text-suave">100% Gratuito • API Oficial</span>
        </div>

        <div className="p-2.5 rounded bg-campo border border-borda text-xs text-suave space-y-1">
          <p>
            <b>Como criar em 1 minuto no Telegram:</b> 1) Abra <b>@BotFather</b> no Telegram, envie <code>/newbot</code> e salve o <b>Token</b> em <code>TELEGRAM_BOT_TOKEN</code> no arquivo <code>backend/.env</code>. 2) Crie um <b>Canal Público</b> (ex: <code>t.me/alerta_mindu_sigweb</code>) ou Grupo e adicione seu Bot como <b>Administrador</b>. 3) Clique em <b>🔍 Detectar Canal</b> abaixo!
          </p>
        </div>

        <div>
          <span className="block text-xs font-semibold text-texto mb-0.5">
            Bot Token: definido no servidor (backend/.env) — {tgBotConfigurado ? 'configurado ✅' : 'não configurado ⚠️'}
          </span>
          <div className="flex gap-1.5">
            <button
              type="button"
              onClick={descobrirCanaisTelegram}
              className="bg-acao hover:bg-topo text-white font-semibold px-2.5 py-1.5 rounded text-xs shrink-0 cursor-pointer"
            >
              🔍 Detectar Canal
            </button>
          </div>
        </div>

        {tgChatsDescobertos.length > 0 && (
          <div className="p-2 rounded bg-faixa border border-borda space-y-1">
            <span className="text-xs font-semibold text-acao block">
              Canais/Grupos detectados no seu Bot (clique para usar):
            </span>
            <div className="flex flex-wrap gap-1.5">
              {tgChatsDescobertos.map((ch) => (
                <button
                  key={ch.chat_id_numerico}
                  type="button"
                  onClick={() => {
                    setTgChatId(ch.chat_id);
                    if (ch.link_sugerido) setTgLinkCanal(ch.link_sugerido);
                  }}
                  className="bg-campo hover:bg-realce text-acao border border-borda px-2 py-1 rounded text-xs font-semibold cursor-pointer"
                >
                  {ch.titulo} ({ch.chat_id})
                </button>
              ))}
            </div>
          </div>
        )}

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
          <div>
            <label className="block text-xs font-semibold text-texto mb-0.5">
              Chat ID ou @username do Canal:
            </label>
            <input
              type="text"
              value={tgChatId}
              onChange={(e) => setTgChatId(e.target.value)}
              placeholder="Ex: @alerta_mindu_sigweb ou -100..."
              className="placeholder-suave w-full bg-campo border border-borda rounded px-2.5 py-1.5 font-mono text-xs"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-texto mb-0.5">
              Link Público do Convite (gera o QR Code):
            </label>
            <input
              type="text"
              value={tgLinkCanal}
              onChange={(e) => setTgLinkCanal(e.target.value)}
              placeholder="https://t.me/alertasigweb"
              className="placeholder-suave w-full bg-campo border border-borda rounded px-2.5 py-1.5 font-mono text-xs"
            />
          </div>
        </div>

        <div className="flex items-center justify-between pt-1">
          <label className="flex items-center space-x-2 cursor-pointer">
            <input
              type="checkbox"
              checked={tgAutoDisparo}
              onChange={(e) => setTgAutoDisparo(e.target.checked)}
              className="placeholder-suave rounded border-borda"
            />
            <span className="text-xs font-semibold text-texto">
              Disparar automaticamente no Telegram sempre que eu Aprovar um Relato
            </span>
          </label>
          <button
            type="submit"
            disabled={tgCarregando}
            className="bg-acao hover:bg-topo text-white font-semibold px-3.5 py-1.5 rounded text-xs cursor-pointer"
          >
            💾 Salvar Configuração
          </button>
        </div>
      </form>
      )}
    </div>
  );
}
