# Temporal trends in marine biodiversity BAT
FROM python:3.12-slim-bookworm

LABEL org.opencontainers.image.title="bmd-bat-temporal-trends" \
      org.opencontainers.image.description="Long-term trends in marine species composition, community structure and abundance from OBIS, GBIF or Darwin Core data" \
      org.opencontainers.image.version="1.0.0" \
      org.opencontainers.image.licenses="Apache-2.0"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    MPLBACKEND=Agg \
    MPLCONFIGDIR=/tmp/matplotlib \
    TT_OUTPUT_DIR=/output

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY temporal_trends_analysis.py .
COPY data/ data/
COPY pytest.ini .
COPY tests/ tests/

RUN useradd --create-home --uid 1000 bat \
 && mkdir -p /output && chown bat:bat /output
USER bat

ENTRYPOINT ["python", "/app/temporal_trends_analysis.py"]
