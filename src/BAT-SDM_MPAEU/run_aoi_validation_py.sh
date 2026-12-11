#!/usr/bin/env bash
# Validation of the bundled AOI library (Git Bash / Linux; needs internet for S3).
# Usage: bash run_aoi_validation_py.sh [OUT_DIR]  (default validation_runs_aoi; wiped first)
# Rebuilds the image, runs the offline tests, real runs on bundled AOIs (taxon 151324, data/aoi mounted
# read-only), one error case, and the independent output checks (tests/validate_outputs.py).
set -u
cd "$(dirname "$0")"
export MSYS_NO_PATHCONV=1
IMG=bmd-bat-sdm-mpaeu:1.0.0
HERE="$(pwd -W 2>/dev/null || pwd)"       # Windows path for docker -v under Git Bash
OUT="${1:-validation_runs_aoi}"; rm -rf "$OUT"; mkdir -p "$OUT"; OUTW="$(cd "$OUT" && (pwd -W 2>/dev/null || pwd))"
exec > >(tee "$OUT/commands_and_results.txt") 2>&1
docker build -f Dockerfile.py -t $IMG . > "$OUT/build.log" 2>&1; echo "build exit=$?"
docker image ls ${IMG%:*} --format '{{.Repository}}:{{.Tag}} {{.Size}}'
docker run --rm --name bmd-bat-sdm-mpaeu --network none --entrypoint python -w /app $IMG -m pytest -q 2>&1 | tail -1
run(){ name=$1; shift; mkdir -p "$OUT/$name"
  t0=$(date +%s)
  docker run --rm --name bmd-bat-sdm-mpaeu-$name -v "$HERE/data/aoi:/aoi:ro" -v "$OUTW/$name:/output" $IMG --taxonid 151324 "$@" > "$OUT/$name.log" 2>&1
  echo "$name exit=$? ($(( $(date +%s)-t0 )) s) args: $*"; }
run ospar_ii_current     --aoi /aoi/regional_seas/ospar_region_ii_greater_north_sea.geojson
run msfd_ans_current     --aoi /aoi/msfd/msfd_ans_greater_north_sea.geojson
run msfd_ans_ssp245      --aoi /aoi/msfd/msfd_ans_greater_north_sea.geojson --scenario ssp245 --decade dec50
run helcom_bornholm      --aoi /aoi/regional_seas/helcom_sea007_bornholm_basin.geojson
run eez_irl_current      --aoi /aoi/eez/eez_irl.geojson
run iho_norwegian_sea    --aoi /aoi/iho_sea_areas/iho_norwegian_sea.geojson
run n2k_NL2008001        --aoi /aoi/natura2000/NL2008001.geojson
run n2k_NL2008001_ssp585 --aoi /aoi/natura2000/NL2008001.geojson --scenario ssp585 --decade dec100
run mpaeu_study_area     --aoi /aoi/study_area/mpaeu_study_area.geojson
run n2k_FR5302015_ssp245 --aoi /aoi/natura2000/FR5302015.geojson --scenario ssp245 --decade dec50
run bad_aoi_missing      --aoi /aoi/does_not_exist.geojson
echo "### independent validation"
docker run --rm --name bmd-bat-sdm-mpaeu-val --entrypoint python -e VALIDATE_AOI_DIR=/aoi -v "$HERE/data/aoi:/aoi:ro" -v "$OUTW:/runs:ro" $IMG /app/tests/validate_outputs.py \
  /runs/ospar_ii_current /runs/msfd_ans_current /runs/msfd_ans_ssp245 /runs/helcom_bornholm /runs/eez_irl_current /runs/iho_norwegian_sea /runs/n2k_NL2008001 /runs/n2k_NL2008001_ssp585 /runs/mpaeu_study_area /runs/n2k_FR5302015_ssp245 > "$OUT/validate.log" 2>&1
echo "validate exit=$?"; grep -c "  PASS" "$OUT/validate.log" | sed "s/^/PASS: /"; grep "  FAIL\|CHECKS\|failed" "$OUT/validate.log"
echo "### key statistics"
docker run --rm --entrypoint python -v "$OUTW:/runs:ro" $IMG -c "
import json,glob,os
for f in sorted(glob.glob('/runs/*/summary.json')):
    s=json.load(open(f)); st=s['statistics']; c=s.get('change') or {}
    print(f\"{os.path.basename(os.path.dirname(f)):22s} {s['parameters']['aoi']:44s} cells {st['n_cells']:7d} mean {st['mean']:6.2f} suitable {st['suitable_area_km2']:12.1f} km2\", f\"pct_change {c.get('pct_change')}\" if c else '')
"
