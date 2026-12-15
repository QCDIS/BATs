#!/usr/bin/env bash
# Full in-Docker validation of BAT-CAPTAIN (Git Bash / Linux).
# Usage: bash run_validation.sh [OUT_DIR]   (default: validation_runs; relative to this folder, wiped first)
# Needs internet for: the integration tests (Zenodo) and the real-data step (BAT-SDM_MPAEU reading
# s3://obis-maps). Set SKIP_SDM=1 to skip the real-data step. All CAPTAIN runs use --network none.
set -u
cd "$(dirname "$0")"
IMG=bmd-bat-captain:1.0.0
SDM_IMG=bmd-bat-sdm-mpaeu:1.0.0
HERE="$(pwd -W 2>/dev/null || pwd)"       # Windows path for docker -v under Git Bash
export MSYS_NO_PATHCONV=1
OUT="${1:-validation_runs}"
rm -rf "$OUT" && mkdir -p "$OUT"
echo "output folder: $OUT"
POLICY_DIR="$HERE/../BAT-Policy"
SAMPLE="--mode empirical --species-input /app/data/sample_empirical/puvsp.csv --planning-units /app/data/sample_empirical/planning_units.csv --cost /app/data/sample_empirical/pu.csv --locked-in /app/data/sample_empirical/locked_in.geojson"
# 33 EU-protected taxa with an MPA Europe SDM (every 10th of the 322 run for NL2008001 by BAT-Policy)
TAXA="100854 105816 105838 105862 105901 105928 107518 123989 125416 126450 127178 132371 135159 137079 137092 137104 137115 137133 137156 137181 137200 139499 140521 141101 145199 146733 159023 179053 212723 289447 416693 712453 1605284"
CTX="2.26,53.88,4.76,56.15"               # BAT-Policy context box CTX_NL2008001 (Doggersbank)

run(){ name=$1; shift; mkdir -p $OUT/$name
  local t0=$(date +%s)
  docker run --rm --name bmd-bat-captain --network none -v "$HERE/$OUT/$name:/output" $IMG "$@" > $OUT/$name.log 2>&1
  local rc=$?; echo "$name exit=$rc  ($(( $(date +%s) - t0 )) s)  args: $*"; }
{
echo "### docker build"
docker build --build-context captain_src=../BIO-captain-project-main -t $IMG . > $OUT/build.log 2>&1; echo "build exit=$?"
docker image ls ${IMG%:*} --format '{{.Repository}}:{{.Tag}} {{.Size}}'
echo "### pytest offline (--network none)"
docker run --rm --name bmd-bat-captain --network none --entrypoint python -w /app $IMG -m pytest -q 2>&1 | tail -3
echo "### pytest integration (network, CAPTAIN_RUN_INTEGRATION=1)"
docker run --rm --name bmd-bat-captain -e CAPTAIN_RUN_INTEGRATION=1 --entrypoint python -w /app $IMG -m pytest -v tests/test_integration.py 2>&1 | grep -E "PASSED|FAILED|SKIPPED|ERROR|passed|failed"

echo "### simulated runs (CAPTAIN system 50x50 cells, 100 species, 5x5-cell units, 20 steps)"
run sim_species_loss
run sim_value_loss  --objective value_loss --replicates 3
run sim_area_target --objective area_target --target 0.08 --replicates 3

echo "### empirical runs on the bundled synthetic sample (144 PUs, 30 species, 9 locked in)"
run emp_sample_species_target  $SAMPLE --replicates 10
run emp_sample_species_target2 $SAMPLE --replicates 10
cmp -s $OUT/emp_sample_species_target/selections.csv $OUT/emp_sample_species_target2/selections.csv \
  && echo "reproducibility: identical selections.csv for the same seed" || echo "reproducibility: selections DIFFER"
run emp_sample_stop_target  $SAMPLE --stop target --budget 0.5 --replicates 3
run emp_sample_area_target  $SAMPLE --objective area_target --target 0.3 --budget 0.5 --replicates 3
run emp_sample_area         $SAMPLE --objective area --replicates 3 --cost uniform
echo "### env-only run (Argo style)"; mkdir -p $OUT/env_only_sample
docker run --rm --name bmd-bat-captain --network none -e CAPTAIN_MODE=empirical \
  -e CAPTAIN_SPECIES_INPUT=/app/data/sample_empirical/puvsp.csv -e CAPTAIN_PLANNING_UNITS=/app/data/sample_empirical/planning_units.csv \
  -e CAPTAIN_COST=/app/data/sample_empirical/pu.csv -e CAPTAIN_BUDGET=0.2 -e CAPTAIN_REPLICATES=3 \
  -v "$HERE/$OUT/env_only_sample:/output" $IMG > $OUT/env_only_sample.log 2>&1; echo "env_only_sample exit=$?"

if [ "${SKIP_SDM:-0}" != "1" ] && docker image inspect $SDM_IMG >/dev/null 2>&1; then
  echo "### real data: BAT-SDM_MPAEU current habitat suitability for 33 protected taxa over $CTX (network)"
  mkdir -p $OUT/sdm_inputs; nok=0
  for t in $TAXA; do mkdir -p $OUT/sdm_inputs/$t/current
    docker run --rm --name bmd-bat-sdm-mpaeu -v "$HERE/$OUT/sdm_inputs/$t/current:/output" $SDM_IMG \
      --taxonid $t --scenario current --aoi=$CTX --png false > $OUT/sdm_inputs/$t.log 2>&1 && nok=$((nok+1))
  done; echo "SDM runs ok: $nok / $(echo $TAXA | wc -w)"
  echo "### CAPTAIN on the SDM outputs: 0.1 deg PUs, cost = area, Doggersbank (NL2008001) locked in"
  rdir(){ name=$1; shift; mkdir -p $OUT/$name; local t0=$(date +%s)
    docker run --rm --name bmd-bat-captain --network none -v "$HERE/$OUT/$name:/output" \
      -v "$HERE/$OUT/sdm_inputs:/sdm:ro" -v "$POLICY_DIR/aoi:/aoi:ro" $IMG "$@" > $OUT/$name.log 2>&1
    echo "$name exit=$?  ($(( $(date +%s) - t0 )) s)  args: $*"; }
  rdir sdm_doggersbank_species_target --mode empirical --species-input /sdm --aoi=$CTX --pu-size 0.1 \
       --locked-in /aoi/NL2008001.geojson --target 0.3 --budget 0.1 --replicates 5
  rdir sdm_doggersbank_area_target --mode empirical --species-input /sdm --aoi=$CTX --pu-size 0.1 \
       --locked-in /aoi/NL2008001.geojson --objective area_target --target 0.3 --budget 0.3 --replicates 3
  REAL="/runs/sdm_doggersbank_species_target /runs/sdm_doggersbank_area_target"
else
  echo "### real-data step skipped (SKIP_SDM=1 or $SDM_IMG not built)"; REAL=""
fi

echo "### error handling"
run err_budget_zero     --budget 0
run err_objective       --objective nonsense
run err_mode_objective  --objective species_target
run err_missing_model   --model /app/data/models/missing.log
run err_missing_input   --mode empirical --species-input /app/data/none.csv
run err_aoi_no_units    $SAMPLE --aoi 10,40,11,41
run err_budget_too_low  $SAMPLE --budget 0.00001
for f in err_budget_zero err_objective err_mode_objective err_missing_model err_missing_input err_aoi_no_units err_budget_too_low; do
  echo "  $f: $(grep -E 'ERROR|error:' $OUT/$f.log | head -1 | sed 's/^[0-9-]* [0-9:,]* //')"; done

echo "### independent validation (tests/validate_outputs.py)"
docker run --rm --name bmd-bat-captain --network none --entrypoint python -v "$HERE/$OUT:/runs:ro" $IMG /app/tests/validate_outputs.py \
  /runs/sim_species_loss /runs/sim_value_loss /runs/sim_area_target /runs/emp_sample_species_target \
  /runs/emp_sample_stop_target /runs/emp_sample_area_target /runs/emp_sample_area /runs/env_only_sample $REAL \
  > $OUT/validate_outputs.txt 2>&1
echo "validate exit=$?  $(tail -1 $OUT/validate_outputs.txt)"; grep FAIL $OUT/validate_outputs.txt

echo "### results (objective metric: captain vs best baseline)"
for d in sim_species_loss sim_value_loss sim_area_target emp_sample_species_target emp_sample_stop_target emp_sample_area_target emp_sample_area env_only_sample sdm_doggersbank_species_target sdm_doggersbank_area_target; do
  [ -f $OUT/$d/summary.json ] && docker run --rm --name bmd-bat-captain --network none --entrypoint python -v "$HERE/$OUT:/runs:ro" $IMG -c "
import json; s=json.load(open('/runs/$d/summary.json')); o=s['objective']; i=s['inputs']
r={p: round(v[o['metric']],4) for p,v in s['results'].items() if v.get(o['metric']) is not None}
print('  $d: units=%s species=%s budget=%.4g  %s(%s): %s  target_met=%s  runtime=%ss' % (i['n_planning_units'], i['n_species'], s['budget']['absolute'], o['metric'], o['direction'], r, o['target_met'], s['run']['runtime_s']))"
done
echo "### leftover containers: $(docker ps -a --filter name=bmd-bat-captain -q | wc -l)"
} 2>&1 | tee $OUT/commands_and_results.txt
