# MPA Europe marine SDM analysis BAT
FROM python:3.12-slim-bookworm

LABEL org.opencontainers.image.title="bmd-bat-sdm-mpaeu" \
      org.opencontainers.image.description="Analyse published MPA Europe (OBIS) species distribution models from s3://obis-maps/sdm" \
      org.opencontainers.image.licenses="MIT"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    MPLBACKEND=Agg \
    MPLCONFIGDIR=/tmp/matplotlib \
    GDAL_DISABLE_READDIR_ON_OPEN=EMPTY_DIR \
    CPL_VSIL_CURL_ALLOWED_EXTENSIONS=.tif \
    AWS_NO_SIGN_REQUEST=YES \
    MPA_OUTPUT_DIR=/output

# libexpat1 is needed by the rasterio/pyogrio wheels' bundled GDAL
RUN apt-get update \
 && apt-get install -y --no-install-recommends libexpat1 ca-certificates \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY mpa_sdm_analysis.py mpa_sdm_ssp_analysis.py ./
COPY data/ data/
COPY pytest.ini .
COPY tests/ tests/

RUN useradd --create-home --uid 1000 bat \
 && mkdir -p /output && chown bat:bat /output
USER bat

ENTRYPOINT ["python", "/app/mpa_sdm_analysis.py"]
