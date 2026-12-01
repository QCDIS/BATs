#!/usr/bin/env bash
# In-Docker validation of edna_biodiversity.py (Git Bash / Linux): unit tests (offline), synthetic survey data,
# real PEMA outputs from run_validation.sh, error cases, independent checks (tests/validate_biodiversity.py).
# Everything goes to biodiversity_runs/ (or OUT_DIR): one folder + one .log per run, biodiversity_report.md,
# commands_and_results.txt.
#
# Usage: ./run_biodiversity_validation.sh [--build] [--pema-runs DIR] [--pema-data DIR] [OUT_DIR]
#   --build          rebuild the image first (bmd-bat-edna-pema:1.0.0)
#   --pema-runs DIR  outputs of ./run_validation.sh to analyse (default validation_runs; needs 16S_swarm_rdp,
#                    16S_vsearch_crest, markers_12S_swarm_crest, markers_12S_swarm_rdp, COI_mock_swarm_crest)
#   --pema-data DIR  the test datasets of run_validation.sh, for the mocks' truth.tsv (default data)
# No network needed: the reference lists are read from ../BAT-eu_protected_marine_lists and ../BAT-SDM_MPAEU.
set -u
cd "$(dirname "$0")"
IMG=bmd-bat-edna-pema:1.0.0
NAME=bmd-bat-edna-pema
BUILD=false; OUT=biodiversity_runs; PEMA_RUNS=validation_runs; PEMA_DATA=data
while [[ $# -gt 0 ]]; do case "$1" in
    --build) BUILD=true ;;
    --pema-runs) PEMA_RUNS="${2%/}"; shift ;;
    --pema-data) PEMA_DATA="${2%/}"; shift ;;
    -*) echo "Unknown option $1"; exit 2 ;;
    *) OUT="${1%/}" ;; esac; shift; done
case "$OUT" in ""|.|..|data*|tests*|/*) echo "OUT_DIR must be a new sub-folder name, e.g. biodiversity_runs_rerun"; exit 2 ;; esac

winpath(){ (cd "$1" && (pwd -W 2>/dev/null || pwd)); }
HERE="$(winpath .)"
export MSYS_NO_PATHCONV=1
USER_OPT=(); [[ "$(uname -s)" == Linux ]] && USER_OPT=(--user "$(id -u):$(id -g)")
rm -rf "$OUT" && mkdir -p "$OUT" data
[[ -d "$PEMA_RUNS" ]] || { echo "--pema-runs: '$PEMA_RUNS' not found (run ./run_validation.sh first)"; exit 1; }
MOUNTS=(-v "$HERE/tests:/tests:ro" -v "$HERE/data:/data" -v "$HERE/$OUT:/runs"
        -v "$(winpath "$PEMA_RUNS"):/pema_runs:ro" -v "$(winpath "$PEMA_DATA"):/pema_data:ro"
        -v "$(winpath ../BAT-eu_protected_marine_lists):/lists:ro" -v "$(winpath ../BAT-SDM_MPAEU/data):/sdm:ro")
DOCKER=(docker run --rm --name $NAME "${USER_OPT[@]}" "${MOUNTS[@]}")
PY=("${DOCKER[@]}" --entrypoint /usr/local/bin/_entrypoint.sh $IMG python)
PROT=/lists/eu_protected_marine_species.csv
SPEC=/sdm/species-details.csv
SYN=/data/biodiversity_synthetic

run(){ t=$1; shift; s=$(date +%s)
  "${DOCKER[@]}" --entrypoint edna_biodiversity.py $IMG --outdir /runs/$t "$@" > $OUT/$t.log 2>&1
  echo "$t exit=$?  ($(( $(date +%s) - s )) s)  args: $*"; }

{
echo "### $(date -u '+%Y-%m-%d %H:%M UTC')  container name: $NAME, PEMA runs: $PEMA_RUNS"
if $BUILD; then docker build -t $IMG . > $OUT/build.log 2>&1; echo "build $IMG exit=$?"; fi
docker image ls bmd-bat-edna-pema:1.0.0 --format '{{.Repository}}:{{.Tag}} {{.Size}}'
"${DOCKER[@]}" --entrypoint edna_biodiversity.py $IMG --version

echo "### unit tests (offline: --network none)"
docker run --rm --name $NAME --network none "${USER_OPT[@]}" -v "$HERE:/app:ro" -v "$(winpath ..):/src:ro" \
  -e EDNA_BIO_TEST_PROTECTED_LIST=/src/BAT-eu_protected_marine_lists/eu_protected_marine_species.csv \
  -e EDNA_BIO_TEST_SPECIES_LIST=/src/BAT-SDM_MPAEU/data/species-details.csv -e PYTHONDONTWRITEBYTECODE=1 \
  -w /app --entrypoint /usr/local/bin/_entrypoint.sh $IMG python -m pytest -q -p no:cacheprovider \
  tests/test_edna_biodiversity.py > $OUT/pytest.log 2>&1
echo "pytest exit=$?  $(tail -1 $OUT/pytest.log)"

echo "### synthetic data (tests/make_biodiversity_data.py -> data/biodiversity_synthetic)"
"${PY[@]}" /tests/make_biodiversity_data.py --out $SYN

echo "### runs (-> $OUT/<run>/)"
run synthetic --input $SYN/synthetic_run --metadata $SYN/metadata.csv --protected-list $PROT --species-list $SPEC
run synthetic_strict --input $SYN/synthetic_run --metadata $SYN/metadata.csv --protected-list $PROT \
    --species-list $SPEC --min-identity 97 --min-relative-abundance 0.1 --rarefy min --plot-ranks class,family
s=$(date +%s)
"${DOCKER[@]}" -e EDNA_BIO_INPUT=$SYN/synthetic_run -e EDNA_BIO_OUTDIR=/runs/synthetic_env \
  -e EDNA_BIO_METADATA=$SYN/metadata.csv -e EDNA_BIO_DIVERSITY_LEVEL=species -e EDNA_BIO_PLOTS=false \
  --entrypoint edna_biodiversity.py $IMG > $OUT/synthetic_env.log 2>&1
echo "synthetic_env exit=$?  ($(( $(date +%s) - s )) s)  env-only: EDNA_BIO_INPUT, _OUTDIR, _METADATA, _DIVERSITY_LEVEL=species, _PLOTS=false"
run 16S_swarm_rdp --input /pema_runs/16S_swarm_rdp --detection-rank genus
run 16S_swarm_rdp_genus_rarefied --input /pema_runs/16S_swarm_rdp --diversity-level genus --rarefy min \
    --detection-rank genus --min-confidence 0.9
run 16S_vsearch_crest --input /pema_runs/16S_vsearch_crest --detection-rank genus --plot-ranks phylum,family
run markers_12S_swarm_crest --input /pema_runs/markers_12S_swarm_crest --metadata $SYN/metadata_mock_AB.csv \
    --protected-list $PROT --species-list $SPEC
run markers_12S_swarm_rdp --input /pema_runs/markers_12S_swarm_rdp --metadata $SYN/metadata_mock_AB.csv \
    --min-confidence 0.8
run COI_mock_swarm_crest --input /pema_runs/COI_mock_swarm_crest --metadata $SYN/metadata_mock_AB.csv \
    --protected-list $PROT --species-list $SPEC --plot-ranks phylum,class

echo "### error handling (expected: exit 1 with an ERROR line, or 2 for an invalid option)"
run err_missing_input --input /pema_runs/does_not_exist
run err_bad_rarefy --input $SYN/synthetic_run --rarefy lots
run err_bad_rank --input $SYN/synthetic_run --detection-rank family
printf 'sample_id,latitude,longitude\nS01,123.0,2.0\n' > $OUT/bad_metadata.csv
run err_bad_coordinates --input $SYN/synthetic_run --metadata /runs/bad_metadata.csv
printf 'station,latitude,longitude\nX,52.0,2.0\n' > $OUT/no_sample_metadata.csv
run err_metadata_no_sample_column --input $SYN/synthetic_run --metadata /runs/no_sample_metadata.csv
for f in err_missing_input err_bad_rarefy err_bad_rank err_bad_coordinates err_metadata_no_sample_column; do
  echo "  $f: $(grep -h -m1 -E 'ERROR|error:' $OUT/$f.log | sed 's/^\[[^]]*\] //')"; rm -rf "$OUT/$f"; done

echo "### independent validation (tests/validate_biodiversity.py -> $OUT/biodiversity_report.md)"
"${PY[@]}" /tests/validate_biodiversity.py --results /runs --report /runs/biodiversity_report.md \
  --truth synthetic=$SYN/truth.tsv --truth synthetic_strict=$SYN/truth.tsv --truth synthetic_env=$SYN/truth.tsv \
  --truth markers_12S_swarm_crest=/pema_data/markers/12S/truth.tsv \
  --truth markers_12S_swarm_rdp=/pema_data/markers/12S/truth.tsv@genus \
  --truth COI_mock_swarm_crest=/pema_data/COI_mock/truth.tsv > $OUT/validate.log 2>&1
echo "validate exit=$?"
grep -m1 -E 'ALL CHECKS PASSED|CHECK\(S\) FAILED' $OUT/biodiversity_report.md
grep -c '| PASS |' $OUT/biodiversity_report.md | sed 's/^/checks passed: /'
grep '^FAIL' $OUT/validate.log
} 2>&1 | tee $OUT/commands_and_results.txt
