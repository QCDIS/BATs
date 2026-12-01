#!/usr/bin/env bash
# Full in-Docker validation (Git Bash / Linux). Needs internet for EMODnet and Bio-ORACLE.
# Usage: bash run_validation.sh [OUT_DIR]   (default: validation_runs; OUT_DIR is
# relative to this folder, is wiped first, and receives the run outputs, logs and
# OUT_DIR/commands_and_results.txt)
set -u
cd "$(dirname "$0")"
IMG=bmd-bat-marine-habitat-diversity:1.0.0
NAME=bmd-bat-marine-habitat-diversity
HERE="$(pwd -W 2>/dev/null || pwd)"       # Windows path for docker -v under Git Bash
export MSYS_NO_PATHCONV=1
OUT="${1:-validation_runs}"
rm -rf "$OUT" && mkdir -p "$OUT"
echo "output folder: $OUT"
IROISE="-5.25,48.30,-4.95,48.50"          # Iroise Sea / Ouessant, Brittany (rocky, heterogeneous)
DOGGER="1.6,54.6,2.4,55.0"                # Dogger Bank, North Sea (sandy, homogeneous)
NS="-4,51,9,61"                           # North Sea bbox used by BAT-SDM_MPAEU's validation
EUROPE="-41,20,47,89"                     # MPA Europe study-area extent (BAT-SDM_MPAEU default AOI 'europe')
run(){ name=$1; shift; mkdir -p $OUT/$name
  docker run --rm --name $NAME -v "$HERE/$OUT/$name:/output" $IMG "$@" > $OUT/$name.log 2>&1
  echo "$name exit=$?  args: $*"; }
# polygon AOI for the env-only run: Cap de Creus canyon, Gulf of Lion (Mediterranean)
cat > $OUT/capdecreus.geojson <<'GJ'
{"type": "Feature", "properties": {"name": "Cap de Creus canyon"}, "geometry": {"type": "Polygon",
 "coordinates": [[[3.20, 42.25], [3.55, 42.22], [3.70, 42.40], [3.45, 42.52], [3.22, 42.45], [3.20, 42.25]]]}}
GJ
{
echo "### docker build"; docker build -t $IMG . > $OUT/build.log 2>&1; echo "build exit=$?"
docker image ls ${IMG%:*} --format '{{.Repository}}:{{.Tag}} {{.Size}}'
echo "### pytest (network, MHD_RUN_INTEGRATION=1)"
docker run --rm --name $NAME --entrypoint python -w /app -e MHD_RUN_INTEGRATION=1 $IMG -m pytest -v 2>&1 | tail -36
echo "### pytest offline (--network none)"
docker run --rm --name $NAME --network none --entrypoint python -w /app $IMG -m pytest -q 2>&1 | tail -1
echo "### real runs (online: EMODnet Bathymetry WCS + EUSeaMap 2025 WFS + Bio-ORACLE v3 ERDDAP)"
run iroise_online   --aoi "$IROISE" --save-sources true
run dogger_online   --aoi "$DOGGER"
echo "### North Sea (same AOI as BAT-SDM_MPAEU), 1 km, BPI radii x5: tiled WCS + paged WFS (_800 layer)"
run northsea_sdm_aoi --aoi "$NS" --resolution 1000 --bpi-fine 1000,5000 --bpi-broad 5000,25000 --save-sources true
echo "### MPA Europe study-area extent (BAT-SDM_MPAEU 'europe' AOI), 5 km, BPI radii x25 (~1,500 WCS tiles, ~190 WFS pages)"
run europe_sdm_extent --aoi "$EUROPE" --resolution 5000 --bpi-fine 5000,25000 --bpi-broad 25000,125000 --timeout 300
echo "### offline run from the bundled sample (--network none); must reproduce iroise_online"
mkdir -p $OUT/iroise_offline
docker run --rm --name $NAME --network none -v "$HERE/$OUT/iroise_offline:/output" $IMG --aoi "$IROISE" \
  --bathymetry /app/data/sample_iroise/bathymetry.tif --habitats /app/data/sample_iroise/habitats.geojson \
  --env-source /app/data/sample_iroise > $OUT/iroise_offline.log 2>&1; echo "iroise_offline exit=$?"
docker run --rm --name $NAME --entrypoint python -v "$HERE/$OUT:/runs:ro" $IMG -c "
import json, math
def same(x, y):
    if isinstance(x, dict): return x.keys() == y.keys() and all(same(x[k], y[k]) for k in x)
    if isinstance(x, list): return len(x) == len(y) and all(same(i, j) for i, j in zip(x, y))
    if isinstance(x, float) and isinstance(y, float): return math.isclose(x, y, rel_tol=1e-6, abs_tol=1e-9)
    return x == y
a=json.load(open('/runs/iroise_online/summary.json')); b=json.load(open('/runs/iroise_offline/summary.json'))
for k in ('diversity','window_diversity','terrain','environment','area','grid','kmeans'):
    print('  offline == online (exact / rel 1e-6):', k, a[k]==b[k], same(a[k], b[k]))
"
echo "### env-only run (Argo style): polygon AOI, 250 m, primary scheme eunis, window 7, k=5"
mkdir -p $OUT/env_only_capdecreus && cp $OUT/capdecreus.geojson $OUT/env_only_capdecreus/
docker run --rm --name $NAME -e MHD_AOI=/output/capdecreus.geojson -e MHD_RESOLUTION=250 \
  -e MHD_PRIMARY_SCHEME=eunis -e MHD_WINDOW=7 -e MHD_N_CLUSTERS=5 -e MHD_DEPTH_BREAKS=50,200,1000 \
  -v "$HERE/$OUT/env_only_capdecreus:/output" $IMG > $OUT/env_only_capdecreus.log 2>&1
echo "env_only_capdecreus exit=$?"
echo "### error handling"
docker run --rm --name $NAME $IMG > $OUT/no_args.log 2>&1; echo "no_args exit=$?"
run bad_bbox        --aoi "10,50,5,60"
run bad_window      --aoi "$IROISE" --window 4
docker run --rm --name $NAME -e MHD_AOI="$IROISE" -e MHD_ENV_VARS=thetao,xyz $IMG > $OUT/bad_env_var_env.log 2>&1; echo "bad_env_var_env exit=$?"
run too_large       --aoi "-10,40,10,60"
run sahara          --aoi "10,25,10.1,25.1" --habitats none --env-source none
run missing_bathy   --aoi "$IROISE" --bathymetry /nope/bathy.tif
for f in no_args bad_bbox bad_window bad_env_var_env too_large sahara missing_bathy; do
  echo "  $f: $(grep ERROR $OUT/$f.log | sed 's/^[0-9-]* [0-9:,]* //' | cut -c1-200)"; done
echo "### independent validation (tests/validate_outputs.py)"
docker run --rm --name $NAME --entrypoint python -v "$HERE/$OUT:/runs:ro" $IMG /app/tests/validate_outputs.py \
  /runs/iroise_online /runs/dogger_online /runs/northsea_sdm_aoi /runs/europe_sdm_extent /runs/iroise_offline \
  /runs/env_only_capdecreus
echo "validate exit=$?"
echo "### leftover containers"; docker ps -a --filter name=$NAME --format '{{.Names}}' | wc -l
} 2>&1 | tee $OUT/commands_and_results.txt
