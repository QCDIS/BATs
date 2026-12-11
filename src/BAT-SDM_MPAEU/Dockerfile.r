# syntax=docker/dockerfile:1.7
# R runtime for mpa_sdm_analysis.R: fit MPA Europe-style SDMs for one species with obissdm.
#
# Build from this folder; obissdm is installed from the vendored source tree,
# passed in as a named build context (it is outside this folder):
#   docker build -f Dockerfile.r --build-context obissdm=../BIO-MPA-mpaeu_msdm-main -t bmd-bat-sdm-mpaeu-r:1.0.0 .
#
# Pinning: rocker/r-ver:4.4.2 sets CRAN to the dated Posit Package Manager snapshot
# https://p3m.dev/cran/__linux__/noble/2025-02-27, so every CRAN package below is the
# version of that day (e.g. terra 1.8-29, sf 1.0-19, xgboost 1.7.8.1, maxnet 0.1.4,
# randomForest 4.7-1.2, blockCV 3.1-5). xgboost < 2 matters: obissdm uses its old API.
# The two GitHub-only packages are pinned to commits.
FROM rocker/r-ver:4.4.2

LABEL org.opencontainers.image.title="bmd-bat-sdm-mpaeu-r" \
      org.opencontainers.image.description="Fit MPA Europe (obissdm) species distribution models for one species: OBIS/GBIF occurrences, Bio-ORACLE v3, maxent/rf/xgboost/ensemble, thresholds and masks" \
      org.opencontainers.image.licenses="MIT"

ARG PRG_SHA=73ce510cb1b9e4675de831d82d9e43d756a66218
ARG BIOORACLER_SHA=71931e3d8898beed46e613c61acc6aa65f0e4d4e

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      libgdal-dev gdal-bin libgeos-dev libproj-dev libudunits2-dev libsqlite3-dev \
      libssl-dev libcurl4-openssl-dev libxml2-dev libfontconfig1-dev libfreetype6-dev \
      libharfbuzz-dev libfribidi-dev libpng-dev libtiff5-dev libjpeg-dev libglpk-dev \
      libnetcdf-dev cmake git ca-certificates \
 && rm -rf /var/lib/apt/lists/*

# obissdm Imports + the packages it calls without declaring them (see DOCS-obissdm_mpaeu_sdm.md, 2.1)
RUN install2.r --error --skipinstalled --ncpus -1 \
      terra sf arrow dplyr tidyr stringr glue fs cli yaml jsonlite rlang lubridate \
      data.table assertthat sys remotes \
      rgbif robis worrms geohashTools \
      modEvA precrec blockCV maxnet glmnet randomForest dismo lightgbm mgcv \
      ecodist spThin future furrr reticulate xgboost isotree predicts \
      rerddap checkmate hoardr memoise ggplot2 \
 && rm -rf /tmp/downloaded_packages

RUN Rscript -e "remotes::install_github('meeliskull/prg/R_package/prg@${PRG_SHA}', upgrade = 'never', dependencies = FALSE)" \
 && Rscript -e "remotes::install_github('bio-oracle/biooracler@${BIOORACLER_SHA}', upgrade = 'never', dependencies = FALSE)" \
 && Rscript -e "for (p in c('prg','biooracler')) stopifnot(requireNamespace(p, quietly = TRUE))"

# obissdm 1.2.0 from the vendored, unmodified source
COPY --from=obissdm . /tmp/obissdm
RUN R CMD INSTALL --no-test-load /tmp/obissdm \
 && rm -rf /tmp/obissdm \
 && Rscript -e "library(obissdm); cat('obissdm', as.character(packageVersion('obissdm')), '\n')"

# Mode of life for --hab-depth auto (obissdm::mp_get_ecoinfo: SeaLifeBase -> FishBase -> WoRMS);
# automap + cowplot: needed by blockCV::cv_spatial_autocor (called by get_block_grid)
RUN install2.r --error --skipinstalled --ncpus -1 rfishbase duckdb automap cowplot \
 && rm -rf /tmp/downloaded_packages

WORKDIR /app
COPY mpa_sdm_analysis.R /app/mpa_sdm_analysis.R

RUN useradd --create-home --uid 1000 bat \
 && mkdir -p /output /work && chown bat:bat /output /work
USER bat

ENV SDMR_OUTPUT_DIR=/output \
    SDMR_WORK_DIR=/work

ENTRYPOINT ["Rscript", "/app/mpa_sdm_analysis.R"]
