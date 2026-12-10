"""Funções de segurança da API, sem dependência do restante do sistema."""

import hashlib
import hmac
import html
import io
import ipaddress
import os
import re
import secrets
import time
import uuid

from PIL import Image, ImageOps

# =========================================================================
# ORIGENS (CORS)
# =========================================================================
ORIGENS_PADRAO = (
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "https://pmi-mindu.vercel.app",
)
# Máquina local e rede privada (celular na mesma rede durante a apresentação)
REGEX_ORIGEM_LOCAL = r"http://(localhost|127\.0\.0\.1|192\.168\.\d{1,3}\.\d{1,3}|10\.\d{1,3}\.\d{1,3}\.\d{1,3})(:\d+)?"


def origens_permitidas(valor_env: str) -> list[str]:
    """Origens padrão mais as de ALLOWED_ORIGINS. O curinga '*' é ignorado."""
    extras = [o.strip().rstrip("/") for o in (valor_env or "").split(",")]
    return sorted(set(ORIGENS_PADRAO) | {o for o in extras if o and o != "*"})


# =========================================================================
# IP DO CLIENTE E LIMITE DE ENVIOS
# =========================================================================
def _interno(ip: str) -> bool:
    try:
        endereco = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return endereco.is_private or endereco.is_loopback


def ip_do_cliente(request) -> str:
    """
    IP usado nos limites. O X-Forwarded-For só é considerado quando a conexão vem de um
    proxy da rede interna; lê-se da direita para a esquerda, pois o início é forjável.
    SIGWEB_PROXIES_CONFIAVEIS=N fixa a posição quando há N proxies conhecidos.
    """
    direto = request.client.host if request.client else "?"
    cadeia = [p.strip() for p in request.headers.get("x-forwarded-for", "").split(",") if p.strip()]
    if not cadeia or not _interno(direto):
        return direto
    saltos = os.getenv("SIGWEB_PROXIES_CONFIAVEIS", "").strip()
    if saltos.isdigit() and int(saltos) > 0:
        return cadeia[-min(int(saltos), len(cadeia))]
    return next((ip for ip in reversed(cadeia) if not _interno(ip)), cadeia[0])


class LimitePorChave:
    """No máximo `maximo` eventos por chave a cada `janela_s` segundos (em memória)."""

    def __init__(self, maximo: int, janela_s: int):
        self.maximo = maximo
        self.janela_s = janela_s
        self._eventos: dict[str, list[float]] = {}

    def permitir(self, chave: str) -> bool:
        agora = time.time()
        if len(self._eventos) > 5000:
            self._eventos = {k: v for k, v in self._eventos.items() if v and agora - v[-1] < self.janela_s}
        recentes = [t for t in self._eventos.get(chave, []) if agora - t < self.janela_s]
        self._eventos[chave] = recentes
        if len(recentes) >= self.maximo:
            return False
        recentes.append(agora)
        return True


# =========================================================================
# ESCAPES DE SAÍDA
# =========================================================================
def escapar_tg(valor) -> str:
    """Texto vindo de usuários dentro de mensagens HTML do Telegram."""
    return html.escape(str(valor if valor is not None else ""), quote=False)


def neutralizar_formula(valor):
    """Impede que o Excel/Calc execute como fórmula um texto exportado em CSV."""
    if isinstance(valor, str) and valor.lstrip(" ").startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + valor
    return valor


# =========================================================================
# FOTOS
# =========================================================================
TAMANHO_MAX_FOTO = 5 * 1024 * 1024
PIXELS_MAX_FOTO = 40_000_000
NOME_FOTO = re.compile(r"[A-Za-z0-9_-]+\.(jpg|jpeg|png|webp)")
_CHAVE_FOTOS = secrets.token_bytes(32)  # links assinados deixam de valer ao reiniciar


def salvar_imagem_limpa(dados: bytes, pasta: str) -> str:
    """
    Confere se os bytes são mesmo uma imagem e grava uma cópia JPEG só com os pixels
    (sem EXIF, GPS ou outros metadados). Devolve o nome do arquivo.
    """
    if len(dados) > TAMANHO_MAX_FOTO:
        raise ValueError("Foto excede o limite máximo permitido de 5MB")
    with Image.open(io.BytesIO(dados)) as original:
        if original.format not in ("JPEG", "PNG", "WEBP"):
            raise ValueError("Formato de imagem não aceito")
        if original.width * original.height > PIXELS_MAX_FOTO:
            raise ValueError("Imagem grande demais")
        girada = ImageOps.exif_transpose(original).convert("RGB")
        limpa = Image.new("RGB", girada.size)
        limpa.paste(girada)
    nome = f"tg_{int(time.time())}_{uuid.uuid4().hex[:16]}.jpg"
    limpa.save(os.path.join(pasta, nome), "JPEG", quality=88)
    return nome


def _assinatura(nome: str, expira: int) -> str:
    return hmac.new(_CHAVE_FOTOS, f"{nome}:{expira}".encode(), hashlib.sha256).hexdigest()


def assinar_foto(url: str | None, validade_s: int) -> str | None:
    """Acrescenta ao link um passe temporário, para o ADM ver fotos ainda não aprovadas."""
    if not url or not url.startswith("/uploads/"):
        return url
    expira = int(time.time()) + validade_s
    return f"{url}?t={expira}.{_assinatura(url.rsplit('/', 1)[-1], expira)}"


def assinatura_valida(nome: str, passe: str) -> bool:
    expira, _, assinatura = (passe or "").partition(".")
    if not expira.isdigit() or int(expira) < time.time():
        return False
    return hmac.compare_digest(assinatura.encode(), _assinatura(nome, int(expira)).encode())


# =========================================================================
# CABEÇALHOS DE SEGURANÇA (middleware ASGI)
# =========================================================================
CABECALHOS = (
    (b"x-content-type-options", b"nosniff"),
    (b"x-frame-options", b"DENY"),
    (b"referrer-policy", b"no-referrer"),
    (b"strict-transport-security", b"max-age=31536000"),
    (b"content-security-policy", b"default-src 'none'; frame-ancestors 'none'"),
)


class CabecalhosSeguranca:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        caminho = scope.get("path", "")

        async def enviar(mensagem):
            if mensagem["type"] == "http.response.start":
                extras = [
                    (n, v) for n, v in CABECALHOS
                    # A documentação interativa (quando ligada) precisa carregar scripts
                    if not (n == b"content-security-policy" and caminho in ("/docs", "/redoc"))
                ]
                if caminho.startswith("/api/adm"):
                    extras.append((b"cache-control", b"no-store"))
                mensagem["headers"] = [*mensagem.get("headers", []), *extras]
            await send(mensagem)

        await self.app(scope, receive, enviar)
