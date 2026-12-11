#!/usr/bin/env bash
# Full in-Docker validation (Git Bash / Linux). Needs internet for S3.
# Usage: bash run_validation_py.sh [OUT_DIR]   (default: validation_runs; OUT_DIR is
# relative to this folder, is wiped first, and receives the run outputs, logs and
# OUT_DIR/commands_and_results.txt)
set -u
cd "$(dirname "$0")"
IMG=bmd-bat-sdm-mpaeu:1.0.0
HERE="$(pwd -W 2>/dev/null || pwd)"       # Windows path for docker -v under Git Bash
export MSYS_NO_PATHCONV=1
OUT="${1:-validation_runs}"
rm -rf "$OUT" && mkdir -p "$OUT"
echo "output folder: $OUT"
NS="-4,51,9,61"                           # North Sea bbox
run(){ name=$1; shift; mkdir -p $OUT/$name
  docker run --rm --name bmd-bat-sdm-mpaeu -v "$HERE/$OUT/$name:/output" $IMG "$@" > $OUT/$name.log 2>&1
  echo "$name exit=$?  args: $*"; }
{
echo "### docker build"; docker build -f Dockerfile.py -t $IMG . > $OUT/build.log 2>&1; echo "build exit=$?"
docker image ls ${IMG%:*} --format '{{.Repository}}:{{.Tag}} {{.Size}}'
echo "### pytest (network, MPA_RUN_INTEGRATION=1)"
docker run --rm --name bmd-bat-sdm-mpaeu --entrypoint python -w /app -e MPA_RUN_INTEGRATION=1 $IMG -m pytest -v 2>&1 | tail -34
echo "### pytest offline (--network none)"
docker run --rm --name bmd-bat-sdm-mpaeu --network none --entrypoint python -w /app $IMG -m pytest -q 2>&1 | tail -1
echo "### real runs (taxon 151324 Sebastes norvegicus, ensemble, mask fit_region_max_depth, p10)"
run cur_northsea    --taxonid 151324 --scenario current --aoi "$NS"
run cur_full        --taxonid 151324 --scenario current
run ssp245_northsea --taxonid 151324 --scenario ssp245 --decade dec50 --aoi "$NS"
run ssp245_full     --taxonid 151324 --scenario ssp245 --decade dec50
echo "### env-only run (Argo style)"; mkdir -p $OUT/env_only_maxent_ssp585
docker run --rm --name bmd-bat-sdm-mpaeu -e MPA_TAXONID=151324 -e MPA_MODEL=maxent -e MPA_SCENARIO=ssp585 -e MPA_DECADE=dec100 \
  -e MPA_AOI="$NS" -v "$HERE/$OUT/env_only_maxent_ssp585:/output" $IMG \
  > $OUT/env_only_maxent_ssp585.log 2>&1; echo "env_only_maxent_ssp585 exit=$?"
echo "### error handling"
run bad_taxon       --taxonid 999999999
run bad_taxon_nocsv --taxonid 999999999 --species-csv none
run bad_bbox        --taxonid 151324 --aoi "10,50,5,60"
docker run --rm --name bmd-bat-sdm-mpaeu -e MPA_TAXONID=151324 -e MPA_MODEL=glm $IMG > $OUT/bad_model_env.log 2>&1; echo "bad_model_env exit=$?"
docker run --rm --name bmd-bat-sdm-mpaeu $IMG > $OUT/no_args.log 2>&1; echo "no_args exit=$?"
for f in bad_taxon bad_taxon_nocsv bad_bbox bad_model_env no_args; do
  echo "  $f: $(grep ERROR $OUT/$f.log | sed 's/^[0-9-]* [0-9:,]* //')"; done
echo "### independent validation (tests/validate_outputs.py)"
docker run --rm --name bmd-bat-sdm-mpaeu --entrypoint python -v "$HERE/$OUT:/runs:ro" $IMG /app/tests/validate_outputs.py \
  /runs/cur_northsea /runs/cur_full /runs/ssp245_northsea /runs/ssp245_full /runs/env_only_maxent_ssp585
echo "validate exit=$?"
} 2>&1 | tee $OUT/commands_and_results.txt
