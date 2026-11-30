#!/usr/bin/env bash
# ==============================================================================
# VRE-BIO PEMA Runtime Launcher & Verifier
# ==============================================================================
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TOOL_SOURCE_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

IMAGE_NAME="vre-bio-pema-runtime:latest"
CONTAINER_NAME="VRE-BIO-pema-runtime-container"
VOLUME_NAME="VRE-BIO-pema-runtime-data"

echo "================================================================="
echo "   VRE-BIO PEMA Runtime Environment                             "
echo "   Location: tools/pema/runtime                             "
echo "================================================================="

if ! docker image inspect "$IMAGE_NAME" >/dev/null 2>&1; then
    echo "[Docker] Building image $IMAGE_NAME..."
    docker build -t "$IMAGE_NAME" "$SCRIPT_DIR"
fi

docker volume create "$VOLUME_NAME" >/dev/null 2>&1 || true
docker rm -f "$CONTAINER_NAME" >/dev/null 2>&1 || true

echo "[Docker] Launching $CONTAINER_NAME with mounted tool source..."
docker run --rm \
    --name "$CONTAINER_NAME" \
    -v "$TOOL_SOURCE_DIR:/workspace/tool:ro" \
    -v "$VOLUME_NAME:/workspace/outputs" \
    "$IMAGE_NAME" \
    python3 /workspace/verify_runtime.py

echo "[VRE-BIO] PEMA Runtime Environment verified successfully!"
