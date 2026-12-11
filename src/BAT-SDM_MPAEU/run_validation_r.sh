#!/usr/bin/env bash
# Validation of the R model run (mpa_sdm_analysis.R, image bmd-bat-sdm-mpaeu-r) in Docker.
# Git Bash / Linux; needs internet (WoRMS, OBIS, GBIF, Bio-ORACLE ERDDAP, s3://obis-maps).
# Usage: bash run_validation_r.sh [OUT_DIR]   (default validation_runs_r_<date>)
#   REUSE_RUNS=1  keep model runs whose output already exists in OUT_DIR (each takes ~15 min)
#   WORK_DIR=...  download cache, absolute or relative to this folder (default .sdmr_work, git-ignored)
# Writes OUT_DIR/commands_and_results.txt plus one folder and log per run.
set -u
cd "$(dirname "$0")"
IMG_R=bmd-bat-sdm-mpaeu-r:1.0.0
IMG_PY=bmd-bat-sdm-mpaeu:1.0.0
export MSYS_NO_PATHCONV=1
HERE="$(pwd -W 2>/dev/null || pwd)"
OUT="${1:-validation_runs_r_$(date +%Y%m%d)}"
WORK="${WORK_DIR:-.sdmr_work}"
mkdir -p "$OUT" "$WORK"
WORK_ABS="$(cd "$WORK" && (pwd -W 2>/dev/null || pwd))"   # absolute host path for docker -v
SP=151324                       # Sebastes norvegicus
NATL="-80,25,55,85"             # North Atlantic: covers the species' records (published fit points -72..45 E, 39..81 N)
NS="-4,51,9,61"                 # North Sea bbox (as in run_validation_py.sh)
ESM_SP=111514                   # Escharina alderi: ESM-only in the bucket, 29 fit points around Scotland
NEATL="-20,45,15,70"            # NE Atlantic extent for the ESM runs
SCOT="-8,54,6,62"               # area around the ESM species' records

rrun(){ name=$1; shift; mkdir -p "$OUT/$name"
  if [ "${REUSE_RUNS:-0}" = 1 ] && ls "$OUT/$name"/taxonid=*_run_summary.json >/dev/null 2>&1; then
    echo "$name: reused existing output ($(grep -h "exit=" "$OUT/$name.log" 2>/dev/null))"; return; fi
  local t0=$(date +%s)
  docker run --rm --name "sdmr-$name" -v "$WORK_ABS:/work" -v "$HERE/$OUT/$name:/output" $IMG_R "$@" > "$OUT/$name.log" 2>&1
  echo "$name exit=$? runtime_s=$(( $(date +%s) - t0 ))  args: $*" | tee -a "$OUT/$name.log"; }
ana(){ name=$1; run=$2; shift 2; mkdir -p "$OUT/analysis/$name"
  docker run --rm -v "$HERE/$OUT/$run:/data:ro" -v "$HERE/$OUT/analysis/$name:/output" $IMG_PY \
    --taxonid $SP --base-url /data "$@" > "$OUT/analysis/$name.log" 2>&1
  echo "analysis $name exit=$?  args: --base-url $run $*"; }
{
echo "### docker build (Dockerfile.r)"
docker build -f Dockerfile.r --build-context obissdm=../BIO-MPA-mpaeu_msdm-main -t $IMG_R . > "$OUT/build.log" 2>&1
echo "build exit=$?"; docker image ls ${IMG_R%:*} --format '{{.Repository}}:{{.Tag}} {{.Size}}'
docker run --rm --entrypoint Rscript $IMG_R -e 'for (p in c("obissdm","terra","sf","maxnet","randomForest","xgboost","blockCV","biooracler","robis","rgbif","worrms","predicts","modEvA","isotree","rfishbase")) cat(p, as.character(packageVersion(p)), "\n"); cat(R.version.string, "\n"); cat("repos:", getOption("repos"), "\n")'

echo "### input errors (expect exit 2, offline: --network none) and not found (expect exit 3)"
for args in "" "--taxonid 151324 --extent 10,50,5,60" "--taxonid 151324 --scenarios ssp999" \
            "--taxonid 151324 --algorithms glm" "--taxonid 151324 --hab-depth deep" "--taxonid 151324 --bogus 1" \
            "--taxonid 151324 --fit-mode guess" "--taxonid 151324 --esm maybe" "--taxonid 151324 --fit-mode pretrained --params-from /no/log.json"; do
  docker run --rm --network none $IMG_R $args > "$OUT/err.log" 2>&1; echo "exit=$?  args: [$args]  $(grep ERROR "$OUT/err.log" | sed 's/^[0-9-]* [0-9:]* //')"; done
docker run --rm --network none -e SDMR_TAXONID=151324 -e SDMR_DECADES=dec75 $IMG_R > "$OUT/err.log" 2>&1
echo "exit=$?  env SDMR_DECADES=dec75  $(grep ERROR "$OUT/err.log" | sed 's/^[0-9-]* [0-9:]* //')"; rm -f "$OUT/err.log"
rrun not_found --taxonid 999999999 --scenarios none
rrun low_data  --taxonid $SP --extent=10,35,12,37 --scenarios none

echo "### real runs (taxon $SP, --fit-mode tune with the upstream grids, current + SSP2-4.5 dec50/dec100)"
rrun api_natl    --taxonid $SP --extent=$NATL --scenarios ssp245 --decades all --save-models false
rrun mpaeu_natl  --taxonid $SP --extent=$NATL --scenarios ssp245 --decades all --save-models false --occurrences mpaeu
echo "### pretrained hyper-parameters (--fit-mode pretrained, no grid search) and their update (--fit-mode finetune)"
# published model's log.json (default --params-from published), same points as the published model
rrun mpaeu_natl_pretrained --taxonid $SP --extent=$NATL --scenarios ssp245 --decades all --save-models false --occurrences mpaeu --fit-mode pretrained
# finetune: update the published hyper-parameters (small grid around them), same points
rrun mpaeu_natl_finetune --taxonid $SP --extent=$NATL --scenarios ssp245 --decades all --save-models false --occurrences mpaeu --fit-mode finetune
# own earlier run's log.json (api_natl), today's records
mkdir -p "$WORK/pretrained_logs"; cp "$OUT/api_natl/taxonid=$SP/model=mpaeu/taxonid=${SP}_model=mpaeu_what=log.json" "$WORK/pretrained_logs/api_natl_log.json"
rrun api_natl_pretrained --taxonid $SP --extent=$NATL --scenarios ssp245 --decades all --save-models false --fit-mode pretrained --params-from /work/pretrained_logs/api_natl_log.json
for r in api_natl mpaeu_natl mpaeu_natl_pretrained mpaeu_natl_finetune api_natl_pretrained; do echo "--- $r"; grep -E " INFO (species|records|occurrences|SAC|fit points|pretrained|variable set|best hypothesis|fitting|(maxent|rf|xgboost) done|good models|succeeded)| (WARNING|ERROR)" "$OUT/$r.log" | sed 's/^[0-9-]* //'; done

echo "### ESM: ensemble of small models (taxon $ESM_SP Escharina alderi, 29 published fit points, extent $NEATL)"
rrun esm_mpaeu            --taxonid $ESM_SP --extent=$NEATL --scenarios ssp245 --decades dec50 --save-models false --occurrences mpaeu
rrun esm_mpaeu_pretrained --taxonid $ESM_SP --extent=$NEATL --scenarios ssp245 --decades dec50 --save-models false --occurrences mpaeu --fit-mode pretrained
# today's records: 53 fit points, so --esm auto fits the full models; --esm only forces an ESM
rrun esm_api              --taxonid $ESM_SP --extent=$NEATL --scenarios ssp245 --decades dec50 --save-models false
rrun esm_api_only         --taxonid $ESM_SP --extent=$NEATL --scenarios ssp245 --decades dec50 --save-models false --esm only
for r in esm_mpaeu esm_mpaeu_pretrained esm_api esm_api_only; do echo "--- $r"; grep -E " INFO (species|records|occurrences|ESM|SAC|fit points|pretrained|succeeded)| (WARNING|ERROR)" "$OUT/$r.log" | sed 's/^[0-9-]* //'; done

echo "### outputs readable by mpa_sdm_analysis.py --base-url (North Sea, default mask + p10)"
ana api_cur_ensemble     api_natl --model ensemble --scenario current --aoi=$NS
ana api_ssp245_ensemble  api_natl --model ensemble --scenario ssp245 --decade dec50 --aoi=$NS
ana api_ssp245d100_maxent api_natl --model maxent --scenario ssp245 --decade dec100 --aoi=$NS
ana mpaeu_ssp245_ensemble mpaeu_natl --model ensemble --scenario ssp245 --decade dec50 --aoi=$NS
ana mpaeu_pretrained_ssp245_ensemble mpaeu_natl_pretrained --model ensemble --scenario ssp245 --decade dec50 --aoi=$NS
ana mpaeu_finetune_ssp245_ensemble mpaeu_natl_finetune --model ensemble --scenario ssp245 --decade dec50 --aoi=$NS
ana api_pretrained_ssp245_ensemble api_natl_pretrained --model ensemble --scenario ssp245 --decade dec50 --aoi=$NS
ana_esm(){ name=$1; run=$2; shift 2; mkdir -p "$OUT/analysis/$name"
  docker run --rm -v "$HERE/$OUT/$run:/data:ro" -v "$HERE/$OUT/analysis/$name:/output" $IMG_PY \
    --taxonid $ESM_SP --base-url /data "$@" > "$OUT/analysis/$name.log" 2>&1
  echo "analysis $name exit=$?  args: --base-url $run $*"; }
ana_esm esm_mpaeu_ssp245      esm_mpaeu            --model esm --scenario ssp245 --decade dec50 --aoi=$SCOT
ana_esm esm_pretrained_ssp245 esm_mpaeu_pretrained --model esm --scenario ssp245 --decade dec50 --aoi=$SCOT
ana_esm esm_api_only_ssp245   esm_api_only         --model esm --scenario ssp245 --decade dec50 --aoi=$SCOT
ana_esm esm_api_auto_ssp245   esm_api              --model maxent --scenario ssp245 --decade dec50 --aoi=$SCOT
mkdir -p "$OUT/analysis/published_esm_ssp245"
docker run --rm -v "$HERE/$OUT/analysis/published_esm_ssp245:/output" $IMG_PY --taxonid $ESM_SP --model esm \
  --scenario ssp245 --decade dec50 --aoi=$SCOT > "$OUT/analysis/published_esm_ssp245.log" 2>&1
echo "analysis published_esm_ssp245 exit=$?"
mkdir -p "$OUT/analysis/published_ssp245_ensemble"
docker run --rm -v "$HERE/$OUT/analysis/published_ssp245_ensemble:/output" $IMG_PY --taxonid $SP --model ensemble \
  --scenario ssp245 --decade dec50 --aoi=$NS > "$OUT/analysis/published_ssp245_ensemble.log" 2>&1
echo "analysis published_ssp245_ensemble exit=$?"
for d in "$OUT"/analysis/*/; do n=$(basename "$d"); docker run --rm --entrypoint python -v "$HERE/$d:/r:ro" $IMG_PY -c "
import json; s=json.load(open('/r/summary.json')); st=s['statistics']; c=s.get('change') or {}
print('$n'.ljust(28), 'thr', s['threshold']['label'].ljust(9), 'mean %.1f'%st['mean'], 'suitable_km2 %.0f'%st['suitable_area_km2'],
      ('pct_change %.1f'%c['pct_change']) if c else '')"; done

echo "### comparison with the published layers (tests/compare_r_published.py)"
for r in api_natl mpaeu_natl mpaeu_natl_pretrained mpaeu_natl_finetune api_natl_pretrained; do echo "--- $r"
  docker run --rm --entrypoint python -v "$HERE/$OUT/$r:/runs:ro" -v "$HERE/$OUT/compare_$r:/cmp" -v "$HERE/tests:/t:ro" $IMG_PY \
    /t/compare_r_published.py --local-root /runs --taxonid $SP --scenarios current,ssp245_dec50,ssp245_dec100 \
    --area northsea=$NS --area natl=$NATL --out /cmp; echo "compare exit=$?"; done
for r in esm_mpaeu esm_mpaeu_pretrained esm_api_only; do echo "--- $r"
  docker run --rm --entrypoint python -v "$HERE/$OUT/$r:/runs:ro" -v "$HERE/$OUT/compare_$r:/cmp" -v "$HERE/tests:/t:ro" $IMG_PY \
    /t/compare_r_published.py --local-root /runs --taxonid $ESM_SP --scenarios current,ssp245_dec50 \
    --area scotland=$SCOT --area neatl=$NEATL --out /cmp; echo "compare exit=$?"; done
} 2>&1 | tee "$OUT/commands_and_results.txt"
