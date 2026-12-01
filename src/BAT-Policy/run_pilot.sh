#!/usr/bin/env bash
# Reproduce the BAT-Policy pilot (PLAN-BATs_for_policy.md, Phase 1) in Docker, from Git Bash or Linux.
#
#   ./run_pilot.sh [OUT_DIR]          default OUT_DIR = policy_output (rewritten); pilot_runs/ is reused
#   ./run_pilot.sh --refresh-aois     also re-download the Natura 2000 polygons
#
# Steps (each skips work that is already done, so a rerun only fills gaps):
#   1. build bmd-bat-policy:1.0.0 (the four BAT images must exist: see each BAT's README)
#   2. AOI library (fetch_aois.py)                                        -> aoi/
#   3. SDM batch: 333 protected taxa x scenarios on 4 sites + 2 regions    -> pilot_runs/sdm/
#   4. habitat diversity on the 4 sites and 2 context boxes                -> pilot_runs/habitat/
#   5. temporal trends (OBIS, protected taxa) on the 4 sites               -> pilot_runs/trends/
#   6. eDNA: edna_biodiversity.py on the eDNA BAT's synthetic North Sea survey -> pilot_runs/edna/
#   7. unit tests, 8. aggregator -> OUT_DIR, 9. independent output checks, 10. error cases
# Everything is logged to OUT_DIR/commands_and_results.txt.
set -u
cd "$(dirname "$0")"
export MSYS_NO_PATHCONV=1
OUT=policy_output; REFRESH=false
for arg in "$@"; do case "$arg" in --refresh-aois) REFRESH=true ;; -*) echo "unknown option $arg"; exit 2 ;;
  *) OUT="${arg%/}" ;; esac; done
case "$OUT" in ""|.|..|aoi*|pilot_runs*|tests*|data*|argo*|/*) echo "OUT_DIR must be a new sub-folder name"; exit 2 ;; esac
winpath(){ (cd "$1" && (pwd -W 2>/dev/null || pwd)); }
HERE="$(winpath .)"; SRC="$(winpath ..)"
USER_OPT=(); [[ "$(uname -s)" == Linux ]] && USER_OPT=(--user "$(id -u):$(id -g)")
rm -rf "$OUT" && mkdir -p "$OUT" pilot_runs/{sdm,habitat,trends,edna}
LOG="$OUT/commands_and_results.txt"
SITES="NL2008001 ESZZ16001 DE1003301 NL2008002"

{
echo "### $(date -u '+%Y-%m-%d %H:%M UTC')  BAT-Policy pilot -> $OUT"
echo "### 1. build"
docker build -t bmd-bat-policy:1.0.0 . > "$OUT/build.log" 2>&1; echo "build exit=$?"
docker image ls --format '{{.Repository}}:{{.Tag}} {{.Size}}' | grep -E "^bmd-bat-(policy|sdm-mpaeu|marine-habitat-diversity|temporal-trends|edna-pema):1.0.0 "

echo "### 2. AOI library"
if $REFRESH || [[ ! -f aoi/aois.csv ]]; then python fetch_aois.py --out aoi; echo "fetch_aois exit=$?"; else echo "aoi/aois.csv exists (use --refresh-aois to re-download)"; fi

echo "### 3. SDM batch (resumable)"
s=$(date +%s)
docker run --rm --name bmd-bat-policy-sdm-batch "${USER_OPT[@]}" --entrypoint python \
  -v "$HERE:/policy" -v "$SRC/BAT-eu_protected_marine_lists:/lists:ro" -v "$SRC/BAT-SDM_MPAEU/data:/sdmdata:ro" \
  -v "$HERE/pilot_runs/sdm:/output" bmd-bat-sdm-mpaeu:1.0.0 /policy/run_sdm_batch.py \
  --plan NL2008001:full,ESZZ16001:full,DE1003301:compare,NL2008002:compare,REF_NORTHSEA:current,REF_GULFOFLION:current \
  --workers 20 > pilot_runs/sdm_batch_rerun.log 2>&1
echo "sdm batch exit=$? ($(( $(date +%s) - s )) s); $(tail -1 pilot_runs/sdm_batch_rerun.log)"

echo "### 4. habitat diversity (default parameters: EPSG:3035, 200 m, window 9)"
for a in $SITES CTX_NL2008001 CTX_ESZZ16001; do
  if [[ -f pilot_runs/habitat/$a/summary.json ]]; then echo "$a exists"; continue; fi
  s=$(date +%s); mkdir -p pilot_runs/habitat/$a
  docker run --rm --name bmd-bat-marine-habitat-diversity-$a "${USER_OPT[@]}" -v "$HERE/aoi:/aoi:ro" \
    -v "$HERE/pilot_runs/habitat/$a:/output" bmd-bat-marine-habitat-diversity:1.0.0 --aoi /aoi/$a.geojson \
    > pilot_runs/habitat/$a.log 2>&1
  echo "$a exit=$? ($(( $(date +%s) - s )) s)"
done

echo "### 5. temporal trends (OBIS, protected taxa, 1990-2019, 5-year bins)"
for a in $SITES; do
  if [[ -f pilot_runs/trends/$a/summary.json ]]; then echo "$a exists"; continue; fi
  s=$(date +%s)
  docker run --rm --name bmd-bat-temporal-trends-$a "${USER_OPT[@]}" -v "$HERE/aoi:/aoi:ro" \
    -v "$HERE/pilot_runs/trends/$a:/output" bmd-bat-temporal-trends:1.0.0 --source obis --aoi /aoi/$a.geojson \
    --protected-only true --start-year 1990 --end-year 2019 --bin-years 5 > pilot_runs/trends/$a.log 2>&1
  echo "$a exit=$? ($(( $(date +%s) - s )) s)"
done

echo "### 6. eDNA (synthetic 12S North Sea survey of the eDNA BAT; coordinates assumed)"
if [[ -f pilot_runs/edna/north_sea_synthetic/summary.json ]]; then echo "north_sea_synthetic exists"; else
  M=(-v "$SRC/BAT-eDNA_PEMA/tests:/tests:ro" -v "$HERE/pilot_runs/edna:/runs" \
     -v "$SRC/BAT-eu_protected_marine_lists:/lists:ro" -v "$SRC/BAT-SDM_MPAEU/data:/sdm:ro")
  docker run --rm --name bmd-bat-edna-pema "${USER_OPT[@]}" "${M[@]}" --entrypoint /usr/local/bin/_entrypoint.sh \
    bmd-bat-edna-pema:1.0.0 python /tests/make_biodiversity_data.py --out /runs/synthetic_input > pilot_runs/edna/make_data.log 2>&1
  echo "synthetic data exit=$?"
  docker run --rm --name bmd-bat-edna-pema "${USER_OPT[@]}" "${M[@]}" --entrypoint edna_biodiversity.py \
    bmd-bat-edna-pema:1.0.0 --input /runs/synthetic_input/synthetic_run --metadata /runs/synthetic_input/metadata.csv \
    --protected-list /lists/eu_protected_marine_species.csv --species-list /sdm/species-details.csv \
    --outdir /runs/north_sea_synthetic > pilot_runs/edna/north_sea_synthetic.log 2>&1
  echo "edna_biodiversity exit=$?"
fi

echo "### 7. unit tests (offline)"
docker run --rm --name bmd-bat-policy --network none "${USER_OPT[@]}" -v "$HERE:/app:ro" \
  -v "$SRC/BAT-eu_protected_marine_lists:/lists:ro" -e POL_TEST_LISTS=/lists -e PYTHONDONTWRITEBYTECODE=1 -w /app \
  --entrypoint python bmd-bat-policy:1.0.0 -m pytest -q -W ignore::DeprecationWarning > "$OUT/pytest.log" 2>&1
echo "pytest exit=$?  $(tail -1 "$OUT/pytest.log")"

AGG=(docker run --rm --name bmd-bat-policy "${USER_OPT[@]}" -v "$SRC:/src:ro" -v "$HERE:/policy:ro"
     -v "$HERE/$OUT:/output" bmd-bat-policy:1.0.0 --aoi-dir /policy/aoi
     --species-csv /src/BAT-eu_protected_marine_lists/eu_protected_marine_species.csv
     --habitats-csv /src/BAT-eu_protected_marine_lists/eu_protected_marine_habitats.csv
     --sdm-species-csv /src/BAT-SDM_MPAEU/data/mpaeu_sdm_species.csv
     --sdm-runs /policy/pilot_runs/sdm --habitat-runs /policy/pilot_runs/habitat)
EDNA="NL2008001=/policy/pilot_runs/edna/north_sea_synthetic"
TRENDS="NL2008001=/policy/pilot_runs/trends/NL2008001,ESZZ16001=/policy/pilot_runs/trends/ESZZ16001,DE1003301=/policy/pilot_runs/trends/DE1003301,NL2008002=/policy/pilot_runs/trends/NL2008002"

echo "### 8. aggregator"
s=$(date +%s)
"${AGG[@]}" --edna "$EDNA" --trends "$TRENDS" > "$OUT/aggregator.log" 2>&1
echo "aggregator exit=$? ($(( $(date +%s) - s )) s); $(grep -v Deprecation "$OUT/aggregator.log" | tail -1)"

echo "### 9. independent output checks (tests/validate_outputs.py)"
docker run --rm --name bmd-bat-policy "${USER_OPT[@]}" -v "$HERE:/policy:ro" -v "$HERE/$OUT:/output:ro" \
  --entrypoint python bmd-bat-policy:1.0.0 /policy/tests/validate_outputs.py --output /output \
  --sdm-runs /policy/pilot_runs/sdm --habitat-runs /policy/pilot_runs/habitat --aoi-dir /policy/aoi \
  --edna "$EDNA" --trends "$TRENDS" > "$OUT/validate.log" 2>&1
echo "validate exit=$?  $(tail -1 "$OUT/validate.log")"

echo "### 10. error cases (expected exit codes in brackets)"
e(){ exp=$1; shift; "${AGG[@]}" --output-dir /tmp/err "$@" > "$OUT/err.log" 2>&1; c=$?
     echo "[$exp] exit=$c  $* :: $(grep ERROR "$OUT/err.log" | tail -1 | sed 's/^.*ERROR //')"; }
e 2 --aois NOPE
e 2 --key-scenarios ssp999_dec50
e 2 --edna NL2008001
e 3 --edna NL2008001=/policy/pilot_runs/does_not_exist
e 3 --trends NL2008001=/policy/pilot_runs/edna
rm -f "$OUT/err.log"
echo "leftover containers: $(docker ps -a --filter name=bmd-bat-policy -q | wc -l)"
echo "### done $(date -u '+%Y-%m-%d %H:%M UTC')"
} 2>&1 | tee "$LOG"
