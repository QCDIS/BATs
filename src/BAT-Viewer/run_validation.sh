#!/usr/bin/env bash
# BAT-Viewer prototype validation (Git Bash on Windows, or any bash with Docker).
#
#   ./run_validation.sh [OUT_DIR]        default OUT_DIR = validation_runs (wiped first)
#
# Steps: build both images -> unit tests offline (--network none) -> offline sample run (--network none) ->
# real runs on the two prototype sites (OBIS, GBIF, EUSeaMap, WoRMS online) -> error cases -> BAT-Policy briefs ->
# UI render (dashboards, brief PDFs, site picker; --network none) -> independent checks (validate_outputs.py).
# Everything is tee'd into $OUT/commands_and_results.txt.
set -u
cd "$(dirname "$0")"
HERE="$(pwd -W 2>/dev/null || pwd)"
export MSYS_NO_PATHCONV=1
OUT="${1:-validation_runs}"
IMG=bmd-bat-viewer:0.2.0
UI=bmd-bat-viewer-ui:0.2.0
POL=bmd-bat-policy:1.0.0
START=2000
END=2025
rm -rf "$OUT"; mkdir -p "$OUT"
LOG="$OUT/commands_and_results.txt"
run() { echo "\$ $*" | tee -a "$LOG"; "$@" 2>&1 | tee -a "$LOG"; local rc=${PIPESTATUS[0]}; echo "exit $rc" | tee -a "$LOG"; return $rc; }
expect() { local want=$1; shift; echo "\$ $* (expect exit $want)" | tee -a "$LOG"; "$@" >>"$LOG" 2>&1; local rc=$?
  if [ "$rc" = "$want" ]; then echo "PASS exit $rc" | tee -a "$LOG"; else echo "FAIL exit $rc (want $want)" | tee -a "$LOG"; fi; }
echo "BAT-Viewer validation $(date -u +%Y-%m-%dT%H:%M:%SZ) on $(hostname)" | tee "$LOG"

# 1. images (rebuilt every time, so a stale image is never validated)
run docker build -t $IMG . || exit 1
run docker build -f ui/Dockerfile -t $UI . || exit 1
run docker build -t $POL ../BAT-Policy || exit 1
docker images --format '{{.Repository}}:{{.Tag}} {{.Size}}' | grep -E "bmd-bat-(viewer|policy)" | tee -a "$LOG"

# 2. unit tests, no network
run docker run --rm --network none --name bmd-bat-viewer-test --entrypoint python $IMG -m pytest -q /app/tests/test_unit.py /app/tests/test_modules.py
run docker run --rm --network none --name bmd-bat-policy-test --entrypoint python $POL -m pytest -q /app/tests

# 3. offline sample run (bundled saved inputs of DE1123491), no network
run docker run --rm --network none --name bmd-bat-viewer -v "$HERE/$OUT:/output" $IMG \
    --site DE1123491 --start-year 2020 --end-year 2024 --sources-dir /app/data/sample/DE1123491 \
    --save-sources true --output-dir /output/sample_DE1123491_offline

# 4. real runs (network); --save-sources keeps the inputs for validate_outputs.py.
#    GBIF credentials, if any, come from .env (git-ignored; see .env.example) and are never printed.
ENVF=(); [ -f .env ] && ENVF=(--env-file .env)
for SITE in DE1123491 NL2008001 ES0000518; do   # Baltic coast, North Sea offshore, Mediterranean (Posidonia)
  run docker run --rm --name bmd-bat-viewer -v "$HERE/$OUT:/output" "${ENVF[@]}" $IMG \
      --site $SITE --start-year $START --end-year $END --save-sources true --output-dir /output/$SITE
done

# 5. error cases
expect 2 docker run --rm --network none --name bmd-bat-viewer $IMG
expect 2 docker run --rm --network none --name bmd-bat-viewer $IMG --site NL2008001 --start-year 2020 --end-year 2010
expect 2 docker run --rm --network none --name bmd-bat-viewer $IMG --site NL2008001 --modules hd_bd,foo
expect 2 docker run --rm --network none --name bmd-bat-viewer -e VIEWER_START_YEAR=abc $IMG --site NL2008001
expect 3 docker run --rm --network none --name bmd-bat-viewer $IMG --site NL2008001 --sources-dir /nonexistent
expect 2 docker run --rm --name bmd-bat-viewer $IMG --site NL1000001 --start-year 2000 --end-year 2025 \
    --sources gbif --max-records 20000000   # Wadden Sea: > 100,000 GBIF records, no credentials

# 6. policy briefs (BAT-Policy --viewer)
run docker run --rm --network none --name bmd-bat-policy -v "$HERE/$OUT:/runs" $POL \
    --viewer DE1123491=/runs/DE1123491,NL2008001=/runs/NL2008001,ES0000518=/runs/ES0000518 --output-dir /runs/policy

# 7. UI: dashboards + brief PDFs + site picker, no network
run docker run --rm --network none --name bmd-bat-viewer-ui -v "$HERE/$OUT:/runs" $UI \
    --viewer=DE1123491=/runs/DE1123491,NL2008001=/runs/NL2008001,ES0000518=/runs/ES0000518 --briefs=/runs/policy --output=/runs/ui

# 8. independent checks (+ fresh service counts)
run docker run --rm --name bmd-bat-viewer-check -v "$HERE/$OUT:/runs" --entrypoint python $IMG \
    /app/tests/validate_outputs.py /runs/DE1123491 /runs/NL2008001 /runs/ES0000518 /runs/sample_DE1123491_offline \
    --briefs /runs/policy --ui /runs/ui --online
echo "done: $(date -u +%Y-%m-%dT%H:%M:%SZ)" | tee -a "$LOG"
