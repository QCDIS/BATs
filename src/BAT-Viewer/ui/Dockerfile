# BAT-Viewer UI image: renders the site dashboard, the policy brief PDF and the site picker with R, leaflet and
# Quarto (modelled on BAT-Output). rocker/geospatial ships R, Quarto (with Typst for the PDF), sf, leaflet, ggplot2.
# Build from src/BAT-Viewer:  docker build -f ui/Dockerfile -t bmd-bat-viewer-ui:0.1.0 .
FROM rocker/geospatial:4.5.1

LABEL org.opencontainers.image.title="bmd-bat-viewer-ui" \
      org.opencontainers.image.description="BAT-Viewer UI: site dashboard, brief PDF and site picker (Quarto)" \
      org.opencontainers.image.version="0.1.0"

RUN install2.r --error --skipinstalled DT \
    && rm -rf /tmp/downloaded_packages

WORKDIR /app/ui
COPY ui/ /app/ui/
COPY data/sites/natura2000_marine_sites.csv data/sites/natura2000_marine_sites.geojson /app/data/sites/

RUN useradd --uid 1000 --create-home --shell /bin/bash viewer 2>/dev/null || true \
    && mkdir -p /out && chown 1000 /out
USER 1000
ENV HOME=/home/viewer UI_OUTPUT=/out XDG_CACHE_HOME=/tmp/cache
ENTRYPOINT ["Rscript", "/app/ui/render_ui.R"]
