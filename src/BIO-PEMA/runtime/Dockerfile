# ==============================================================================
# VRE-BIO PEMA Runtime Environment (hariszaf/pema)
# ==============================================================================
FROM vre-bio-pema:latest

LABEL org.opencontainers.image.title="VRE-BIO PEMA Runtime Environment" \
      org.opencontainers.image.description="Containerized execution runtime for hariszaf/pema" \
      org.opencontainers.image.vendor="VRE-BIO"

USER root

WORKDIR /workspace

RUN mkdir -p /workspace/tool /workspace/data /workspace/outputs

COPY verify_runtime.py /workspace/verify_runtime.py
RUN chmod +x /workspace/verify_runtime.py

CMD ["python", "/workspace/verify_runtime.py"]
