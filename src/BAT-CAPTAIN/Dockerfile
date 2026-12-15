# BAT-CAPTAIN: conservation prioritisation with CAPTAIN under a budget
# Build (from this folder; the unmodified CAPTAIN v0.1.15 code comes from the vendored upstream tree):
#   docker build --build-context captain_src=../BIO-captain-project-main -t bmd-bat-captain:1.0.0 .
FROM python:3.10-slim-bookworm

LABEL org.opencontainers.image.title="bmd-bat-captain" \
      org.opencontainers.image.description="Budget-limited conservation prioritisation with CAPTAIN (reinforcement-learning policies) plus random and greedy baselines" \
      org.opencontainers.image.licenses="Apache-2.0 AND CC-BY-NC-ND-4.0 AND CC-BY-4.0" \
      org.opencontainers.image.version="1.0.0"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONHASHSEED=0 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    MPLBACKEND=Agg \
    MPLCONFIGDIR=/tmp/matplotlib \
    NUMBA_CACHE_DIR=/tmp/numba \
    PYTHONPATH=/opt/captain-project \
    CAPTAIN_OUTPUT_DIR=/output

# libexpat1 is needed by the rasterio wheel's bundled GDAL
RUN apt-get update \
 && apt-get install -y --no-install-recommends libexpat1 \
 && rm -rf /var/lib/apt/lists/*

# gym 0.21's setup.py has metadata that recent pip/setuptools reject: install it with old build tools
RUN pip install "pip==23.3.2" "setuptools==65.5.0" "wheel==0.38.4" \
 && pip install --no-build-isolation "gym==0.21.0"

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

# CAPTAIN v0.1.15, copied unmodified (CC BY-NC-ND 4.0: no changes are made to it)
COPY --from=captain_src captain/ /opt/captain-project/captain/
COPY --from=captain_src LICENSE.md README.md pyproject.toml /opt/captain-project/

COPY captain_planning.py ./
COPY data/ data/
COPY pytest.ini .
COPY tests/ tests/

RUN useradd --create-home --uid 1000 bat \
 && mkdir -p /output /tmp/numba /tmp/matplotlib && chown bat:bat /output /tmp/numba /tmp/matplotlib
USER bat

ENTRYPOINT ["python", "/app/captain_planning.py"]
