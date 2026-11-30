FROM rocker/geospatial:4.3.3

ENV DEBIAN_FRONTEND=noninteractive

# Keep renv-based installation; use geospatial base to avoid terra/GDAL source-compile mismatch.
WORKDIR /freshwater_sdm_IAS
COPY scripts/renv.lock ./renv.lock

RUN R -q -e "install.packages('renv', repos='https://cloud.r-project.org')" \
	&& R -q -e "options(renv.consent = TRUE); renv::restore(lockfile = 'renv.lock', prompt = FALSE)"

COPY scripts/*.R /freshwater_sdm_IAS/scripts/

CMD ["echo", "R workflows for species distribution modeling in Biodiversity Meets Data (BMD).\nPlease specify a command in the docker run statement and mount your data volumes as needed."]
