"use client";

/** Canal de alertas no Telegram */
export default function Telegram({
  telegramInfo,
  carregarStatusTelegramPublico,
}) {
  return (
    <div className="p-4 overflow-y-auto space-y-4 flex-1 text-sm">
      <div className="p-4 rounded-xl bg-sky-950 text-white border border-sky-800 space-y-2 shadow-md">
        <div className="flex items-center justify-between">
          <span className="text-xs font-black uppercase tracking-wider text-sky-300">
            ✈️ Broadcast Comunitário — Sem Cadastro de Telefone
          </span>
          <span className="text-xs font-black px-2.5 py-0.5 rounded bg-emerald-500 text-slate-950 uppercase">
            Sem Cadastro
          </span>
        </div>
        <p className="text-xs text-sky-100 leading-relaxed font-normal">
          Você <b>não precisa preencher formulários nem informar seu número</b>. Basta apontar a câmera do celular para o <b>QR Code</b> abaixo ou clicar no botão para entrar no Canal Oficial de Alertas da Bacia do Mindu no Telegram!
        </p>
      </div>

      {/* CARTÃO DO QR CODE + BOTÃO DIRETO T.ME */}
      <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 flex flex-col sm:flex-row items-center gap-4 shadow-xs">
        <div className="bg-white p-3 rounded-xl border-2 border-sky-500 shadow-md shrink-0">
          <img
            src={`https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=${encodeURIComponent(
              telegramInfo.link_canal || 'https://t.me/alertasigweb'
            )}`}
            alt="QR Code Canal Telegram SIGWEB Mindu"
            className="w-32 h-32 object-contain"
          />
        </div>
        <div className="space-y-2.5 text-center sm:text-left flex-1">
          <div>
            <span className="text-xs font-black uppercase tracking-wider text-sky-700 block">
              Acesso Instantâneo (1 Clique)
            </span>
            <h4 className="text-base font-black text-slate-900">
              Canal de Alertas Hidrológicos — Bacia do Mindu
            </h4>
            <p className="text-xs text-slate-600 mt-1 leading-relaxed">
              Receba notificações sonoras no celular sempre que um novo foco de alagamento for homologado pela Defesa Civil / Curadoria ou quando o Rio Negro / Igarapé do Mindu atingir cota de alerta.
            </p>
          </div>

          <a
            href={telegramInfo.link_canal || 'https://t.me/alertasigweb'}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center justify-center w-full py-3 px-4 rounded-xl bg-sky-600 hover:bg-sky-700 text-white font-black text-sm shadow-md transition-colors"
          >
            ✈️ Entrar no Canal Oficial no Telegram ↗
          </a>
          <div className="text-xs text-slate-500 font-mono truncate">
            Link direto: {telegramInfo.link_canal}
          </div>
        </div>
      </div>

      {/* FEED PÚBLICO DOS ÚLTIMOS DISPAROS DE BROADCAST */}
      <div className="space-y-2.5">
        <div className="flex items-center justify-between">
          <h4 className="font-black text-slate-900 uppercase text-xs">
            📡 Últimos Alertas Transmitidos pelo Bot ({telegramInfo.historico.length})
          </h4>
          <button
            type="button"
            onClick={carregarStatusTelegramPublico}
            className="text-xs text-sky-700 font-bold hover:underline cursor-pointer"
          >
            🔄 Atualizar Feed
          </button>
        </div>

        <div className="space-y-3">
          {telegramInfo.historico.map((item) => (
            <div
              key={item.id}
              className="p-3.5 rounded-xl bg-white border border-slate-200 shadow-xs space-y-1.5"
            >
              <div className="flex items-center justify-between">
                <span className="px-2.5 py-0.5 rounded bg-sky-100 text-sky-900 font-black text-xs">
                  📢 {item.tipo_alerta}
                </span>
                <span className="text-xs text-slate-400 font-mono font-medium">
                  {item.data_disparo}
                </span>
              </div>
              <div className="text-xs font-bold text-slate-900">
                📍 Recorte / Bairro: {item.bairro}
              </div>
              <p className="text-xs text-slate-700 whitespace-pre-line bg-slate-50 p-3 rounded-lg border border-slate-100 leading-relaxed font-normal">
                {item.mensagem}
              </p>
            </div>
          ))}

          {telegramInfo.historico.length === 0 && (
            <div className="p-5 rounded-xl bg-slate-50 border border-dashed border-slate-300 text-center text-slate-500 space-y-1">
              <p className="font-bold text-slate-700 text-sm">
                Nenhum alerta extraordinário disparado nas últimas horas.
              </p>
              <p className="text-xs leading-relaxed">
                Assim que a Sala de Curadoria ADM aprovar um foco comunitário ou emitir um Boletim Hidrológico, ele aparecerá automaticamente aqui e no Canal do Telegram.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
