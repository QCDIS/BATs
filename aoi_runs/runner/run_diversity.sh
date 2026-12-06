#!/usr/bin/env bash
# Run the habitat diversity BAT for every AOI in the repo (Git Bash / Linux): the 468 polygons of the SDM BAT's
# AOI library (src/BAT-SDM_MPAEU/data/aoi) and the 8 BAT-Policy pilot AOIs (src/BAT-Policy/aoi).
#
# Usage: bash aoi_runs/runner/run_diversity.sh [OUT_DIR] [sites|regional|all] [--retry]
#   OUT_DIR   default ../diversity (= aoi_runs/diversity, local-only); absolute or relative to
#             this folder (aoi_runs/runner); created if missing, never wiped (resumable)
#   group     sites = Natura 2000 sites + Policy AOIs, regional = the rest, all (default)
#   --retry   allow a second attempt for AOIs whose first attempt failed (default: one attempt)
#
# Layout of OUT_DIR (same as aoi_runs/sdm): scan/ = pre-run tier scan (aoi_tiers.csv/.tsv);
# tool_runs/ = one folder per AOI + attempts.tsv, _attempt_logs/, batch_invocations.log;
# tables/ = aoi_parameters.csv, aoi_results.csv, failures.csv; run_manifest.json and provenance files at the top.
#
# Per AOI the resolution and BPI radii come from OUT_DIR/scan/aoi_tiers.csv (written by run_diversity.py tiers from
# area_km2, checked with the tool's make_grid against --max-cells). Everything else is the tool default.
# An AOI is skipped when OUT_DIR/tool_runs/<run_id>/summary.json exists and has no EUSeaMap service warning.
# At most MHD_BATCH_JOBS (default 2) containers run at once; the EMODnet services slow down under load.
set -u
cd "$(dirname "$0")"
IMG=bmd-bat-marine-habitat-diversity:1.0.0
NAME=bmd-bat-marine-habitat-diversity
HERE="$(pwd -W 2>/dev/null || pwd)"       # Windows path for docker -v under Git Bash
REPO=../..                                # repo root, seen from aoi_runs/runner
LIB="$(cd $REPO/src/BAT-SDM_MPAEU/data/aoi && (pwd -W 2>/dev/null || pwd))"
POL="$(cd $REPO/src/BAT-Policy/aoi && (pwd -W 2>/dev/null || pwd))"
export MSYS_NO_PATHCONV=1
OUT="${1:-../diversity}"
GROUP="${2:-all}"
MAX_ATTEMPTS=1; [ "${3:-}" = "--retry" ] && MAX_ATTEMPTS=2
JOBS="${MHD_BATCH_JOBS:-2}"
SERVICE_WARN='EUSeaMap WFS unavailable|EUSeaMap WFS returned'   # service problems: rerun, not done
# WFS health gate: before each run, a 5-feature request must answer within WFS_PROBE_MAX_S, otherwise wait
# WFS_PROBE_WAIT_S and probe again (at most WFS_PROBE_TRIES times, then run anyway). Avoids spending attempts while
# the EUSeaMap WFS is overloaded. MHD_BATCH_WFS_GATE=0 switches it off.
WFS_GATE="${MHD_BATCH_WFS_GATE:-1}"; WFS_PROBE_MAX_S=30; WFS_PROBE_WAIT_S=300; WFS_PROBE_TRIES=36
WFS_PROBE='https://ows.emodnet-seabedhabitats.eu/geoserver/emodnet_view/wfs?service=WFS&version=2.0.0&request=GetFeature&typeNames=emodnet_view%3Aeusm2025_eunis2019_200&outputFormat=application%2Fjson&srsName=EPSG%3A4326&count=5&bbox=-10,52,-9.9,52.1,EPSG:4326'
mkdir -p "$OUT/scan" "$OUT/tables" "$OUT/tool_runs/_attempt_logs"
OUTW="$(cd "$OUT" && (pwd -W 2>/dev/null || pwd))"   # absolute host path of OUT_DIR for docker -v
RUNS="$OUT/tool_runs"; RUNSW="$OUTW/tool_runs"
[ -f "$RUNS/attempts.tsv" ] || printf 'run_id\tattempt\texit_code\tstatus\tstart_utc\tend_utc\tseconds\terror\n' > "$RUNS/attempts.tsv"

helper(){ docker run --rm --name "$NAME-batch-$1" --entrypoint python -v "$LIB:/aoi/library:ro" -v "$POL:/aoi/policy:ro" \
  -v "$HERE/run_diversity.py:/scripts/run_diversity.py:ro" -v "$OUTW:/out" "$IMG" /scripts/run_diversity.py "$1" /out; }

# 1. tier table (once; it is the record of the per-AOI settings chosen before running)
[ -f "$OUT/scan/aoi_tiers.tsv" ] || helper tiers

# 2. provenance of this invocation
{ echo "start_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ) group=$GROUP max_attempts=$MAX_ATTEMPTS jobs=$JOBS host=$(hostname)"
  echo "git_commit=$(git rev-parse HEAD)"
  echo "image=$(docker image inspect $IMG --format '{{.Id}} {{json .RepoDigests}} created {{.Created}}')"
} >> "$RUNS/batch_invocations.log"
git rev-parse HEAD > "$OUT/git_commit.txt"
git status --short -- $REPO/src/BAT-marine_habitat_diversity $REPO/src/BAT-SDM_MPAEU/data/aoi $REPO/src/BAT-Policy/aoi > "$OUT/git_status_short.txt"
docker image inspect $IMG --format '{{json .}}' > "$OUT/image_inspect.json"
docker version --format '{{.Server.Version}} {{.Server.Os}}/{{.Server.Arch}}' > "$OUT/docker_version.txt" 2>&1

run_one(){
  IFS=$'\t' read -r rid group file res fine broad timeout <<< "$1"
  local d="$RUNS/$rid"
  if [ -f "$d/summary.json" ] && ! grep -Eq "$SERVICE_WARN" "$d/summary.json"; then return 0; fi
  local n; n=$(grep -c "^$rid"$'\t' "$RUNS/attempts.tsv")
  [ "$n" -ge "$MAX_ATTEMPTS" ] && return 0
  local attempt=$((n + 1))
  [ -f "$d/$rid.log" ] && cp "$d/$rid.log" "$RUNS/_attempt_logs/${rid}_attempt$n.log"
  rm -rf "$d" && mkdir -p "$d"
  local args=(--aoi "$file" --resolution "$res" --bpi-fine "$fine" --bpi-broad "$broad")
  [ -n "$timeout" ] && args+=(--timeout "$timeout")
  docker rm -f "$NAME-$rid" > /dev/null 2>&1
  wfs_wait
  local start s0 ec status err
  start=$(date -u +%Y-%m-%dT%H:%M:%SZ); s0=$(date +%s)
  docker run --rm --name "$NAME-$rid" -v "$LIB:/aoi/library:ro" -v "$POL:/aoi/policy:ro" \
    -v "$RUNSW/$rid:/output" "$IMG" "${args[@]}" > "$d/$rid.log" 2>&1
  ec=$?
  if [ $ec -eq 0 ] && [ -f "$d/summary.json" ]; then
    if grep -Eq "$SERVICE_WARN" "$d/summary.json"; then status=service_warning; else status=done; fi
  else status=failed; fi
  err=$(grep -m1 ' ERROR ' "$d/$rid.log" | sed 's/^[0-9-]* [0-9:,]* //' | tr '\t' ' ' | cut -c1-300)
  [ $status = service_warning ] && err=$(grep -Eo "($SERVICE_WARN)[^\"]{0,200}" "$d/summary.json" | head -1)
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$rid" "$attempt" "$ec" "$status" "$start" \
    "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$(( $(date +%s) - s0 ))" "$err" >> "$RUNS/attempts.tsv"
  echo "$(date -u +%H:%M:%S) $rid attempt=$attempt exit=$ec $status $(( $(date +%s) - s0 ))s ${err:0:120}"
}
wfs_wait(){
  [ "$WFS_GATE" = 1 ] || return 0
  local i t
  for ((i = 1; i <= WFS_PROBE_TRIES; i++)); do
    t=$(curl -s -o /dev/null -w '%{http_code} %{time_total}' --max-time "$WFS_PROBE_MAX_S" "$WFS_PROBE")
    [ "${t%% *}" = 200 ] && return 0
    echo "$(date -u +%H:%M:%S) WFS probe slow/failed ($t), waiting ${WFS_PROBE_WAIT_S}s [$i/$WFS_PROBE_TRIES]"
    sleep "$WFS_PROBE_WAIT_S"
  done
}
export -f run_one wfs_wait
export OUT OUTW RUNS RUNSW IMG NAME HERE LIB POL MAX_ATTEMPTS SERVICE_WARN WFS_GATE WFS_PROBE_MAX_S WFS_PROBE_WAIT_S WFS_PROBE_TRIES WFS_PROBE

# 3. runs, in the order of aoi_tiers.tsv (sites + Policy first, then regional AOIs from small to large)
# command per AOI: docker run --rm --name $NAME-<run_id> -v <library>:/aoi/library:ro -v <policy>:/aoi/policy:ro
#   -v OUT_DIR/tool_runs/<run_id>:/output $IMG --aoi /aoi/<catalogue>/<file> --resolution R --bpi-fine F --bpi-broad B [--timeout T]
awk -F'\t' -v g="$GROUP" 'g == "all" || $2 == g' "$OUT/scan/aoi_tiers.tsv" | tr -d '\r' \
  | xargs -d '\n' -P "$JOBS" -I{} bash -c 'run_one "$1"' _ {}

# 4. tables
echo "end_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ) group=$GROUP" >> "$RUNS/batch_invocations.log"
helper collect
helper manifest
echo "leftover containers: $(docker ps -a --filter name=$NAME- --format '{{.Names}}' | wc -l)"
