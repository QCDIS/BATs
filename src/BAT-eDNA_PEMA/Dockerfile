# Single image for pema_edna.py: PEMA's eDNA metabarcoding analysis in one Python file.
#
#   docker build -t bmd-bat-edna-pema:1.0.0 .
#   docker build -t bmd-bat-edna-pema:1.0.0-dada2 --build-arg WITH_DADA2=true .   # adds R + DADA2 (5.3 GB instead of 3.2 GB)
#
# Tools (versions as in the containers of the PEMA Nextflow pipeline):
#   fastp 1.0.1, VSEARCH 2.30.4, Swarm 3.1.6, cutadapt 5.2, crest4 (+ BLAST+), RDPClassifier 2.13
# Also edna_biodiversity.py (downstream diversity / detections / occurrences; numpy from pandas, matplotlib-base
# for its plots, pytest for its tests):
#   docker run --rm --name bmd-bat-edna-pema -v ${PWD}:/data --entrypoint edna_biodiversity.py bmd-bat-edna-pema:1.0.0 --help
FROM mambaorg/micromamba:1.5.10

ARG WITH_DADA2=false

RUN micromamba install -y -n base -c conda-forge -c bioconda --strict-channel-priority \
        python=3.12 pyyaml pandas \
        fastp=1.0.1 vsearch=2.30.4 swarm=3.1.6 cutadapt=5.2 \
        crest4 blast rdp_classifier=2.13 \
    && if [ "${WITH_DADA2}" = "true" ]; then \
        micromamba install -y -n base -c conda-forge -c bioconda --strict-channel-priority \
            bioconductor-dada2 r-ggplot2 ; \
       fi \
    && micromamba clean --all --yes \
    && find /opt/conda -name '__pycache__' -type d -prune -exec rm -rf {} + \
    && rm -rf /opt/conda/pkgs /opt/conda/share/doc /opt/conda/share/man

# edna_biodiversity.py: plots (matplotlib-base, no GUI backends) and tests (pytest); own layer so the tool layer
# above stays cached. Do not pin pytest: crest4 needs pytest >= 9, and a conflicting pin makes micromamba silently
# uninstall crest4 (this happened with pytest=8.4). Same channels as above so bioconda packages stay solvable.
RUN micromamba install -y -n base -c conda-forge -c bioconda --strict-channel-priority \
        matplotlib-base=3.10 pytest \
    && micromamba clean --all --yes \
    && find /opt/conda -name '__pycache__' -type d -prune -exec rm -rf {} + \
    && rm -rf /opt/conda/pkgs /opt/conda/share/doc /opt/conda/share/man

# Fail the build if a later install removed any tool (micromamba can uninstall packages to satisfy a new pin).
# MAMBA_DOCKERFILE_ACTIVATE=1: run this step inside the activated base environment (python, tools on the PATH)
ARG MAMBA_DOCKERFILE_ACTIVATE=1
RUN python -c "import crest4, yaml, pandas, matplotlib, pytest" \
    && for t in fastp vsearch swarm cutadapt crest4 blastn rdp_classifier; do command -v "$t" >/dev/null \
         || { echo "missing tool: $t" >&2; exit 1; }; done \
    && if [ "${WITH_DADA2}" = "true" ]; then Rscript -e 'suppressMessages(library(dada2))'; fi

USER root
RUN mkdir -p /opt/pema /data /dbs/crest4 /dbs/rdp && chmod -R a+rwX /data /dbs
COPY pema_edna.py edna_biodiversity.py /opt/pema/
RUN sed -i 's/\r$//' /opt/pema/*.py \
    && chmod a+rx /opt/pema/pema_edna.py /opt/pema/edna_biodiversity.py \
    && ln -s /opt/pema/edna_biodiversity.py /usr/local/bin/edna_biodiversity.py
USER $MAMBA_USER

# crest4 keeps (and downloads) its databases here; mount a volume on /dbs to keep them between runs
ENV CREST4_DIR=/dbs/crest4 \
    PYTHONUNBUFFERED=1 \
    MPLCONFIGDIR=/tmp/matplotlib \
    PATH=/opt/conda/bin:$PATH

WORKDIR /data
ENTRYPOINT ["/usr/local/bin/_entrypoint.sh", "python", "/opt/pema/pema_edna.py"]
CMD ["--help"]
