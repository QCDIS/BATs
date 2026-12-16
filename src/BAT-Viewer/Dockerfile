# BAT-Viewer analysis image: site_viewer.py (OBIS/GBIF records, EUSeaMap habitats, Annex I, IAS/NIS) for one
# marine Natura 2000 site. The UI (R + Quarto) is a separate image: ui/Dockerfile.
FROM python:3.12-slim-bookworm

LABEL org.opencontainers.image.title="bmd-bat-viewer" \
      org.opencontainers.image.description="BAT-Viewer: species records and habitat types of a marine Natura 2000 site (prototype)" \
      org.opencontainers.image.version="0.2.0" \
      org.opencontainers.image.source="src/BAT-Viewer" \
      org.opencontainers.image.licenses="MIT"

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MPLCONFIGDIR=/tmp/matplotlib
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY site_viewer.py policy_modules.py build_reference_data.py ./
COPY data/ ./data/
COPY tests/ ./tests/

RUN useradd --uid 1000 --create-home viewer && mkdir -p /output && chown viewer /output
USER viewer
ENV VIEWER_OUTPUT_DIR=/output
ENTRYPOINT ["python", "/app/site_viewer.py"]
