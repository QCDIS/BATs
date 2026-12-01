# BAT-Policy: policy aggregator (indicators, area briefs, dashboard) on top of the marine BAT outputs.
FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MPLBACKEND=Agg \
    POL_OUTPUT_DIR=/output

RUN apt-get update && apt-get install -y --no-install-recommends libexpat1 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY policy_aggregator.py fetch_aois.py run_sdm_batch.py pytest.ini ./
COPY aoi/ ./aoi/
COPY data/ ./data/
COPY tests/ ./tests/

RUN useradd -m -u 1000 bat && mkdir -p /output /work && chown bat /output /work
USER bat
# bundled copies (data/): EU protected lists and the MPA Europe SDM species list
ENV POL_AOI_DIR=/app/aoi \
    POL_SPECIES_CSV=/app/data/eu_protected_marine_species.csv \
    POL_HABITATS_CSV=/app/data/eu_protected_marine_habitats.csv \
    POL_SDM_SPECIES_CSV=/app/data/mpaeu_sdm_species.csv

ENTRYPOINT ["python", "/app/policy_aggregator.py"]
