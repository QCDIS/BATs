# Marine habitat and seafloor diversity BAT
FROM python:3.12-slim-bookworm

LABEL org.opencontainers.image.title="bmd-bat-marine-habitat-diversity" \
      org.opencontainers.image.description="Map marine habitat / seafloor classes (EMODnet bathymetry + EUSeaMap + Bio-ORACLE) and their diversity for an area of interest" \
      org.opencontainers.image.version="1.0.0" \
      org.opencontainers.image.licenses="Apache-2.0"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    MPLBACKEND=Agg \
    MPLCONFIGDIR=/tmp/matplotlib \
    MHD_OUTPUT_DIR=/output

# libexpat1 is needed by the rasterio wheel's bundled GDAL
RUN apt-get update \
 && apt-get install -y --no-install-recommends libexpat1 ca-certificates \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY habitat_diversity_analysis.py .
COPY data/ data/
COPY pytest.ini .
COPY tests/ tests/

RUN useradd --create-home --uid 1000 bat \
 && mkdir -p /output && chown bat:bat /output
USER bat

ENTRYPOINT ["python", "/app/habitat_diversity_analysis.py"]
