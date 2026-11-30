#!/usr/bin/env bash
# Full in-Docker validation (Git Bash / Linux): builds the images, makes the test datasets in data/,
# runs every test configuration (tests/configs/*.yaml) in a container named bmd-bat-edna-pema, checks the
# error handling, validates all outputs (tests/validate_outputs.py) and writes everything to validation_runs/ (or --out DIR)
# (one folder + one .log per run, build.log, validation_report.md, commands_and_results.txt).
#
# Usage: ./run_validation.sh [--skip-build] [--no-markers] [--no-dada2] [--out DIR | DIR]
#   --out DIR  write to DIR instead of validation_runs/ (e.g. validation_runs_20261130-1200 to keep earlier runs)
# Needs internet the first time: reference databases (~1.3 GB, kept in data/dbs/) and NCBI Taxonomy lookups.
set -u
cd "$(dirname "$0")"
IMG=bmd-bat-edna-pema:1.0.0
IMG_DADA2=bmd-bat-edna-pema:1.0.0-dada2
NAME=bmd-bat-edna-pema
BUILD=true; MARKERS=true; DADA2=true; OUT=validation_runs
while [[ $# -gt 0 ]]; do case "$1" in
    --skip-build) BUILD=false ;; --no-markers) MARKERS=false ;; --no-dada2) DADA2=false ;;
    --out) OUT="${2%/}"; shift ;;
    -*) echo "Unknown option $1"; exit 1 ;;
    *) OUT="${1%/}" ;; esac; shift; done

HERE="$(pwd -W 2>/dev/null || pwd)"            # Windows path for docker -v under Git Bash
PEMA="$(cd ../BIO-PEMA && (pwd -W 2>/dev/null || pwd))"   # the original PEMA repository, mounted read-only
export MSYS_NO_PATHCONV=1
USER_OPT=(); [[ "$(uname -s)" == Linux ]] && USER_OPT=(--user "$(id -u):$(id -g)")
case "$OUT" in ""|.|..|data*|tests*|/*) echo "--out must be a new sub-folder name, e.g. validation_runs_rerun"; exit 1 ;; esac
rm -rf "$OUT" && mkdir -p "$OUT" data/dbs
MOUNTS=(-v "$PEMA:/pema:ro" -v "$HERE/tests:/tests:ro" -v "$HERE/data:/data" -v "$HERE/$OUT:/runs")
PY=(docker run --rm --name $NAME "${USER_OPT[@]}" "${MOUNTS[@]}" --entrypoint /usr/local/bin/_entrypoint.sh $IMG python)

run(){ img=$1; t=$2; shift 2; s=$(date +%s)
  docker run --rm --name $NAME "${USER_OPT[@]}" "${MOUNTS[@]}" $img "$@" > $OUT/$t.log 2>&1
  echo "$t exit=$?  ($(( $(date +%s) - s )) s)  args: $*"; }

TESTS=(16S_swarm_rdp COI_mock_swarm_crest COI_mock_vsearch_rdp 16S_vsearch_crest)
$MARKERS && for c in tests/configs/markers_*.yaml; do TESTS+=("$(basename "$c" .yaml)"); done
{
echo "### $(date -u '+%Y-%m-%d %H:%M UTC')  container name: $NAME"
if $BUILD; then
  echo "### docker build"
  docker build -t $IMG . > $OUT/build.log 2>&1; echo "build $IMG exit=$?"
  $DADA2 && { docker build -t $IMG_DADA2 --build-arg WITH_DADA2=true . >> $OUT/build.log 2>&1; echo "build $IMG_DADA2 exit=$?"; }
fi
docker image ls bmd-bat-edna-pema --format '{{.Repository}}:{{.Tag}} {{.Size}}'
docker run --rm --name $NAME $IMG --version

echo "### test datasets (data/, kept between runs; deterministic)"
"${PY[@]}" /tests/make_test_data.py --pema-dir /pema --out /data $($MARKERS && echo --markers) 2>&1 | tail -8

echo "### pipeline runs (tests/configs/<run>.yaml -> $OUT/<run>/)"
for t in "${TESTS[@]}"; do run $IMG $t --config /tests/configs/$t.yaml; done
$DADA2 && run $IMG_DADA2 16S_dada2_rdp --config /tests/configs/16S_dada2_rdp.yaml

echo "### error handling (expected: exit 1 with an ERROR line, or 2 for a bad option)"
run $IMG err_no_reads_dir   --raw-reads /data/missing --marker-gene 16S --classifier rdp --rdp-database 16srrna --outdir /runs/err_no_reads_dir
run $IMG err_bad_marker     --raw-reads /data/16S_real --marker-gene 28S
run $IMG err_its_no_primers --raw-reads /data/markers/ITS --marker-gene ITS --outdir /runs/err_its_no_primers
run $IMG err_custom_crest_no_mount --raw-reads /data/16S_real --marker-gene 16S --crest-database my_db --outdir /runs/err_custom_crest_no_mount
run $IMG err_dada2_without_r --raw-reads /data/16S_real --marker-gene 16S --clustering-algo dada2 --classifier rdp --rdp-database 16srrna --outdir /runs/err_dada2_without_r
for f in err_no_reads_dir err_bad_marker err_its_no_primers err_custom_crest_no_mount err_dada2_without_r; do
  echo "  $f: $(grep -h -m1 -E 'ERROR|error:' $OUT/$f.log | sed 's/^\[[^]]*\] //')"; done

echo "### independent validation (tests/validate_outputs.py -> $OUT/validation_report.md)"
"${PY[@]}" /tests/validate_outputs.py --results /runs --data /data --pema-dir /pema --report /runs/validation_report.md \
  > $OUT/validate.log 2>&1
echo "validate exit=$?"
grep -m1 -E 'ALL CHECKS PASSED|CHECK\(S\) FAILED' $OUT/validation_report.md
grep -c '| PASS |' $OUT/validation_report.md | sed 's/^/checks passed: /'
} 2>&1 | tee $OUT/commands_and_results.txt
