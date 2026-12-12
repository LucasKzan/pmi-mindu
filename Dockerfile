FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DEBIAN_FRONTEND=noninteractive

WORKDIR /app

# Bibliotecas de sistema para os pacotes geoespaciais (GDAL, GEOS, PROJ)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libgdal-dev \
    gdal-bin \
    libgeos-dev \
    libproj-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Dependências Python (versões fixas em backend/requirements.txt)
COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/backend/requirements.txt

# Somente o que a API lê: código, dados tratados e produtos, e os JSON servidos ao site
COPY backend /app/backend
COPY data/processed /app/data/processed
COPY data/products /app/data/products
COPY frontend/sigweb-dashboard/public/data /app/frontend/sigweb-dashboard/public/data

# Usuário sem privilégios; ele precisa gravar o banco SQLite e as fotos
RUN useradd --system --create-home --uid 10001 sigweb \
    && mkdir -p /app/backend/uploads \
    && chown -R sigweb:sigweb /app/backend
USER sigweb

EXPOSE 8000
ENV PORT=8000

HEALTHCHECK --interval=60s --timeout=5s --start-period=60s --retries=3 \
    CMD curl -fsS "http://localhost:${PORT}/api/saude" || exit 1

CMD ["sh", "-c", "cd /app/backend/api && uvicorn main:app --host 0.0.0.0 --port ${PORT}"]
