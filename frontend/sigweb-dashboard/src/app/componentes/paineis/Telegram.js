"use client";

/** Canal de alertas no Telegram */
export default function Telegram({
  telegramInfo,
  carregarStatusTelegramPublico,
}) {
  return (
    <div className="px-5 md:px-8 py-4 overflow-y-auto space-y-4 flex-1 text-base">
      <div className="pb-1">
        <div className="flex items-center justify-between">
          <span className="text-sm font-semibold text-slate-700">
            Avisos no celular, sem cadastro
          </span>
          
        </div>
        <p className="text-sm text-slate-700 leading-relaxed font-normal">
          Aponte a câmera do celular para o QR Code ou abra o canal pelo botão.
        </p>
      </div>

      {/* CARTÃO DO QR CODE + BOTÃO DIRETO T.ME */}
      <div className="p-4 rounded bg-white border border-slate-300 flex flex-col sm:flex-row items-center gap-4">
        <div className="bg-white p-3 rounded border-2 border-slate-300 shrink-0">
          {/* eslint-disable-next-line @next/next/no-img-element */}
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
            <span className="text-sm font-semibold text-slate-700 block">
              Canal do projeto
            </span>
            <h4 className="text-base font-semibold text-slate-700">
              Canal de Alertas Hidrológicos — Bacia do Mindu
            </h4>
            <p className="text-sm text-slate-700 mt-1 leading-relaxed">
              Receba notificações sonoras no celular quando a curadoria do projeto confirmar um relato de alagamento ou publicar um boletim. O alerta oficial é o da Defesa Civil (199).
            </p>
          </div>

          <a
            href={telegramInfo.link_canal || 'https://t.me/alertasigweb'}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center justify-center w-full py-3 px-4 rounded bg-[#24503d] hover:bg-mata text-white font-semibold text-sm transition-colors"
          >
            Abrir o canal 
          </a>
          <div className="text-sm text-slate-700 truncate">
            Link direto: {telegramInfo.link_canal}
          </div>
        </div>
      </div>

      {/* FEED PÚBLICO DOS ÚLTIMOS DISPAROS DE BROADCAST */}
      <div className="space-y-2.5">
        <div className="flex items-center justify-between">
          <h4 className="font-semibold text-slate-700 text-sm">
            Últimos Alertas Transmitidos pelo Bot ({telegramInfo.historico.length})
          </h4>
          <button
            type="button"
            onClick={carregarStatusTelegramPublico}
            className="text-sm text-slate-700 font-semibold hover:underline cursor-pointer"
          >
            Atualizar Feed
          </button>
        </div>

        <div className="space-y-3">
          {telegramInfo.historico.map((item) => (
            <div
              key={item.id}
              className="p-3.5 rounded bg-white border border-slate-300 space-y-1.5"
            >
              <div className="flex items-center justify-between">
                <span className="px-2.5 py-0.5 rounded bg-white text-slate-700 font-semibold text-sm">
                  {item.tipo_alerta}
                </span>
                <span className="text-sm text-slate-400 font-medium">
                  {item.data_disparo}
                </span>
              </div>
              <div className="text-sm font-semibold text-slate-700">
                Recorte / Bairro: {item.bairro}
              </div>
              <p className="text-sm text-slate-700 whitespace-pre-line bg-white p-3 rounded border border-slate-100 leading-relaxed font-normal">
                {item.mensagem}
              </p>
            </div>
          ))}

          {telegramInfo.historico.length === 0 && (
            <div className="p-5 rounded bg-white border border-dashed border-slate-300 text-center text-slate-700 space-y-1">
              <p className="font-semibold text-slate-700 text-sm">
                Nenhum alerta extraordinário disparado nas últimas horas.
              </p>
              <p className="text-sm leading-relaxed">
                Assim que a Sala de Curadoria ADM aprovar um foco comunitário ou emitir um Boletim Hidrológico, ele aparecerá automaticamente aqui e no Canal do Telegram.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
