# Single image for pema_edna.py: PEMA's eDNA metabarcoding analysis in one Python file.
#
#   docker build -t bmd-bat-edna-pema:1.0.0 .
#   docker build -t bmd-bat-edna-pema:1.0.0-dada2 --build-arg WITH_DADA2=true .   # adds R + DADA2 (5.3 GB instead of 3.2 GB)
#
# Tools (versions as in the containers of the PEMA Nextflow pipeline):
#   fastp 1.0.1, VSEARCH 2.30.4, Swarm 3.1.6, cutadapt 5.2, crest4 (+ BLAST+), RDPClassifier 2.13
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

USER root
RUN mkdir -p /opt/pema /data /dbs/crest4 /dbs/rdp && chmod -R a+rwX /data /dbs
COPY pema_edna.py /opt/pema/pema_edna.py
RUN chmod a+rx /opt/pema/pema_edna.py
USER $MAMBA_USER

# crest4 keeps (and downloads) its databases here; mount a volume on /dbs to keep them between runs
ENV CREST4_DIR=/dbs/crest4 \
    PYTHONUNBUFFERED=1 \
    PATH=/opt/conda/bin:$PATH

WORKDIR /data
ENTRYPOINT ["/usr/local/bin/_entrypoint.sh", "python", "/opt/pema/pema_edna.py"]
CMD ["--help"]
