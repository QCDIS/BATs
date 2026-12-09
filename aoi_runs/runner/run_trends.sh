#!/usr/bin/env bash
# Run the temporal trends BAT for every AOI in the repo (Git Bash / Linux): the 468 polygons of the SDM BAT's
# AOI library (src/BAT-SDM_MPAEU/data/aoi) and the 8 BAT-Policy pilot AOIs (src/BAT-Policy/aoi).
#
# Usage: bash aoi_runs/runner/run_trends.sh [OUT_DIR] [sites|regional|all|<run_id>,<run_id>,...]
#   OUT_DIR   default ../trends (= aoi_runs/trends, local-only); absolute or relative to
#             this folder (aoi_runs/runner); created if missing, never wiped (resumable)
#   selection sites = Natura 2000 sites + Policy AOIs, regional = the rest, all (default),
#             or a comma-separated list of run ids (pilot)
#
# Layout of OUT_DIR (same as aoi_runs/diversity): scan/ = AOI list (aoi_list.csv/.tsv);
# tool_runs/ = one folder per AOI + attempts.tsv, _attempt_logs/, batch_invocations.log;
# tables/ = aoi_parameters.csv, aoi_results.csv, species_status.csv, failures.csv; run_manifest.json and
# provenance files at the top.
#
# Every AOI gets the same parameters (CLI below, "trends" in run_params.json): OBIS, all taxa, 1990-2024 in 5-year
# bins, groups by class, --obis-mode auto (records mode up to 100,000 records, else per-bin checklist); the rest
# is the tool default.
# An AOI is skipped when OUT_DIR/tool_runs/<run_id>/summary.json exists, when it already ended with exit 3
# (no OBIS records: final), or when it has used TT_BATCH_MAX_ATTEMPTS attempts (default 2).
# A run that exits 1 (network / other error) or hits the batch timeout (TT_BATCH_TIMEOUT, default 3 h) is retried
# once automatically after TT_BATCH_RETRY_WAIT seconds (default 120). Exit 2 (invalid input) is not retried.
# At most TT_BATCH_JOBS (default 2) containers run at once, to be polite to the OBIS API.
set -u
cd "$(dirname "$0")"
IMG=bmd-bat-temporal-trends:1.0.0
NAME=bmd-bat-temporal-trends
HERE="$(pwd -W 2>/dev/null || pwd)"       # Windows path for docker -v under Git Bash
REPO=../..                                # repo root, seen from aoi_runs/runner
# AOI polygons are read from TT_BATCH_AOI_REPO (default: this checkout), as they are in its working tree,
# uncommitted edits included; e.g. TT_BATCH_AOI_REPO=/c/DockerShare/BATs for the main checkout
AOI_REPO="${TT_BATCH_AOI_REPO:-$REPO}"
LIB="$(cd $AOI_REPO/src/BAT-SDM_MPAEU/data/aoi && (pwd -W 2>/dev/null || pwd))"
POL="$(cd $AOI_REPO/src/BAT-Policy/aoi && (pwd -W 2>/dev/null || pwd))"
AOI_REPOW="$(cd $AOI_REPO && (pwd -W 2>/dev/null || pwd))"   # for git -C (no MSYS path conversion below)
export MSYS_NO_PATHCONV=1
OUT="${1:-../trends}"
SEL="${2:-all}"
JOBS="${TT_BATCH_JOBS:-2}"
MAX_ATTEMPTS="${TT_BATCH_MAX_ATTEMPTS:-2}"
TMO="${TT_BATCH_TIMEOUT:-10800}"
RETRY_WAIT="${TT_BATCH_RETRY_WAIT:-120}"
# the parameters of every run (keep in step with CLI in run_trends.py and "trends" in run_params.json)
CLI="--source obis --start-year 1990 --end-year 2024 --bin-years 5 --group-rank class --obis-mode auto --max-records 100000"
mkdir -p "$OUT/scan" "$OUT/tables" "$OUT/tool_runs/_attempt_logs"
OUTW="$(cd "$OUT" && (pwd -W 2>/dev/null || pwd))"   # absolute host path of OUT_DIR for docker -v
RUNS="$OUT/tool_runs"; RUNSW="$OUTW/tool_runs"
[ -f "$RUNS/attempts.tsv" ] || printf 'run_id\tattempt\texit_code\tstatus\tstart_utc\tend_utc\tseconds\terror\n' > "$RUNS/attempts.tsv"

helper(){ docker run --rm --name "$NAME-batch-$1" --network none --entrypoint python -v "$LIB:/aoi/library:ro" \
  -v "$POL:/aoi/policy:ro" -v "$HERE/run_trends.py:/scripts/run_trends.py:ro" -v "$OUTW:/out" "$IMG" \
  /scripts/run_trends.py "$1" /out; }

# 1. AOI list (once; the record of the AOIs and their run order)
[ -f "$OUT/scan/aoi_list.tsv" ] || helper aois
# cross-check with the AOI set of the other aoi_runs batches (diversity/), when it sits next to OUT_DIR
DIV="$OUT/../diversity/scan/aoi_tiers.tsv"
if [ -f "$DIV" ]; then
  d=$(diff <(cut -f1 "$DIV" | tr -d '
' | sort) <(cut -f1 "$OUT/scan/aoi_list.tsv" | tr -d '
' | sort) | grep -c '^[<>]')
  echo "AOI list vs diversity/scan/aoi_tiers.tsv: $d run ids differ" | tee -a "$OUT/scan/aoi_list_check.txt"
fi

# 2. provenance of this invocation
{ echo "start_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ) selection=$SEL max_attempts=$MAX_ATTEMPTS jobs=$JOBS timeout_s=$TMO host=$(hostname)"
  echo "git_commit=$(git rev-parse HEAD)"
  echo "image=$(docker image inspect $IMG --format '{{.Id}} {{json .RepoDigests}} created {{.Created}}')"
  echo "cli=$CLI"
  echo "aoi_repo=$AOI_REPOW aoi_repo_commit=$(git -C "$AOI_REPOW" rev-parse HEAD)"
} >> "$RUNS/batch_invocations.log"
git rev-parse HEAD > "$OUT/git_commit.txt"
{ git status --short -- $REPO/src/BAT-temporal_trends .
  git -C "$AOI_REPOW" status --short -- src/BAT-SDM_MPAEU/data/aoi src/BAT-Policy/aoi | sed "s|^|aoi_repo: |"
} > "$OUT/git_status_short.txt"
docker image inspect $IMG --format '{{json .}}' > "$OUT/image_inspect.json"
docker version --format '{{.Server.Version}} {{.Server.Os}}/{{.Server.Arch}}' > "$OUT/docker_version.txt" 2>&1

one_attempt(){   # one container run; appends to attempts.tsv; returns the exit code
  local rid=$1 file=$2 attempt=$3 d="$RUNS/$1"
  [ -f "$d/$rid.log" ] && cp "$d/$rid.log" "$RUNS/_attempt_logs/${rid}_attempt$((attempt - 1)).log"
  rm -rf "$d" && mkdir -p "$d"
  docker rm -f "$NAME-$rid" > /dev/null 2>&1
  local start s0 ec status err
  start=$(date -u +%Y-%m-%dT%H:%M:%SZ); s0=$(date +%s)
  # shellcheck disable=SC2086
  timeout "$TMO" docker run --rm --name "$NAME-$rid" -v "$LIB:/aoi/library:ro" -v "$POL:/aoi/policy:ro" \
    -v "$RUNSW/$rid:/output" "$IMG" --aoi "$file" $CLI > "$d/$rid.log" 2>&1
  ec=$?
  [ $ec -eq 124 ] && docker rm -f "$NAME-$rid" > /dev/null 2>&1
  if [ $ec -eq 0 ] && [ -f "$d/summary.json" ]; then status=done
  elif [ $ec -eq 3 ]; then status=no_data
  elif [ $ec -eq 124 ]; then status=timeout
  else status=failed; fi
  err=$(grep -m1 ' ERROR ' "$d/$rid.log" | sed 's/^[0-9-]* [0-9:,]* //' | tr '\t\r' '  ' | cut -c1-300)
  [ $ec -eq 124 ] && err="batch timeout after ${TMO}s"
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$rid" "$attempt" "$ec" "$status" "$start" \
    "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$(( $(date +%s) - s0 ))" "$err" >> "$RUNS/attempts.tsv"
  echo "$(date -u +%H:%M:%S) $rid attempt=$attempt exit=$ec $status $(( $(date +%s) - s0 ))s ${err:0:120}"
  return $ec
}
run_one(){
  IFS=$'\t' read -r rid group file <<< "$1"
  [ -f "$RUNS/$rid/summary.json" ] && return 0
  local last n ec
  last=$(grep "^$rid"$'\t' "$RUNS/attempts.tsv" | tail -1 | cut -f4)
  [ "$last" = no_data ] && return 0
  n=$(grep -c "^$rid"$'\t' "$RUNS/attempts.tsv")
  while [ "$n" -lt "$MAX_ATTEMPTS" ]; do
    n=$((n + 1))
    one_attempt "$rid" "$file" "$n"; ec=$?
    case $ec in 1|124|125|137) ;; *) return 0 ;; esac   # retry only network/other errors and timeouts
    [ "$n" -lt "$MAX_ATTEMPTS" ] && sleep "$RETRY_WAIT"
  done
}
export -f run_one one_attempt
export OUT OUTW RUNS RUNSW IMG NAME LIB POL MAX_ATTEMPTS TMO RETRY_WAIT CLI

# 3. runs, in the order of aoi_list.tsv (sites + Policy first, then regional AOIs from small to large)
# command per AOI: docker run --rm --name $NAME-<run_id> -v <library>:/aoi/library:ro -v <policy>:/aoi/policy:ro
#   -v OUT_DIR/tool_runs/<run_id>:/output $IMG --aoi /aoi/<catalogue>/<file> $CLI
tr -d '\r' < "$OUT/scan/aoi_list.tsv" \
  | awk -F'\t' -v s="$SEL" 'BEGIN { n = split(s, ids, ","); for (i = 1; i <= n; i++) want[ids[i]] = 1 }
      s == "all" || $2 == s || ($1 in want)' \
  | xargs -d '\n' -P "$JOBS" -I{} bash -c 'run_one "$1"' _ {}

# 4. tables
echo "end_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ) selection=$SEL" >> "$RUNS/batch_invocations.log"
helper collect
helper manifest
echo "leftover containers: $(docker ps -a --filter name=$NAME- --format '{{.Names}}' | wc -l)"
