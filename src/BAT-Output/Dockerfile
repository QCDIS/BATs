# BAT-Output: renders the Natura2000 dashboard (Quarto + R) from a JSON file into one
# self-contained HTML page. rocker/geospatial ships R, Quarto, sf, leaflet and ggplot2.
FROM rocker/geospatial:4.5.1

RUN install2.r --error --skipinstalled DT \
    && rm -rf /tmp/downloaded_packages

WORKDIR /app
COPY natura2000_dashboard.qmd render_dashboard.R make_example_data.R ./
COPY assets/ ./assets/
COPY data/ ./data/

ENV DASHBOARD_DATA=/app/data/natura2000_dashboard.json \
    DASHBOARD_OUTPUT=/out/natura2000_dashboard.html

ENTRYPOINT ["Rscript", "/app/render_dashboard.R"]
