"""Retenção de dados pessoais (LGPD): passado o prazo, o relato é anonimizado.

Padrão: 365 dias (variável RETENCAO_DIAS). O que acontece ao vencer:
  - relato: apaga descrição, dígitos do telefone e foto; a localização é arredondada (~1 km).
    Bairro, data, nível e status ficam para estatística.
  - mensagens de alerta já enviadas (histórico): o texto é apagado, pois pode repetir o relato.
  - auditoria do ADM: o IP é apagado.
A anonimização não tem volta.
"""
import os

from sqlalchemy import text

DIAS_PADRAO = 365
DIAS_MINIMO = 30  # trava contra erro de configuração que apagaria dados recentes


def dias_de_retencao() -> int:
    valor = os.getenv("RETENCAO_DIAS", "").strip()
    if valor.isdigit() and int(valor) >= DIAS_MINIMO:
        return int(valor)
    return DIAS_PADRAO


def aplicar_retencao(db, pasta_fotos: str, dias: int | None = None) -> dict:
    """Anonimiza o que passou do prazo. Pode rodar quantas vezes for preciso. Faz o commit."""
    limite = {"limite": f"-{dias or dias_de_retencao()} days"}
    vencidos = db.execute(text("""
        SELECT id_relato, url_foto FROM relatos_comunidade
        WHERE datetime(data_relato) < datetime('now', :limite)
          AND (COALESCE(telefone_anonimizado, '') <> '' OR COALESCE(descricao, '') <> '' OR url_foto IS NOT NULL
               OR latitude <> ROUND(latitude, 2) OR longitude <> ROUND(longitude, 2))
    """), limite).fetchall()

    fotos = 0
    for relato in vencidos:
        if relato.url_foto and relato.url_foto.startswith("/uploads/"):
            caminho = os.path.join(pasta_fotos, os.path.basename(relato.url_foto))
            if os.path.isfile(caminho):
                os.remove(caminho)
                fotos += 1
        db.execute(text("""
            UPDATE relatos_comunidade
            SET telefone_anonimizado = '', descricao = '', url_foto = NULL,
                latitude = ROUND(latitude, 2), longitude = ROUND(longitude, 2)
            WHERE id_relato = :id
        """), {"id": relato.id_relato})

    mensagens = db.execute(text("""
        UPDATE historico_disparos_telegram SET mensagem = ''
        WHERE datetime(data_disparo) < datetime('now', :limite) AND COALESCE(mensagem, '') <> ''
    """), limite).rowcount
    ips = db.execute(text("""
        UPDATE auditoria_adm SET ip = ''
        WHERE datetime(data) < datetime('now', :limite) AND COALESCE(ip, '') <> ''
    """), limite).rowcount
    db.commit()
    return {"relatos": len(vencidos), "fotos": fotos, "mensagens": mensagens, "ips": ips}
