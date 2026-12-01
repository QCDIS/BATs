#!/usr/bin/env bash
# Full in-Docker validation (Git Bash / Linux). Needs internet for OBIS and GBIF.
# Usage: bash run_validation.sh [OUT_DIR]   (default: validation_runs; OUT_DIR is
# relative to this folder, is wiped first, and receives the run outputs, logs and
# OUT_DIR/commands_and_results.txt)
set -u
cd "$(dirname "$0")"
IMG=bmd-bat-temporal-trends:1.0.0
NAME=bmd-bat-temporal-trends
HERE="$(pwd -W 2>/dev/null || pwd)"       # Windows path for docker -v under Git Bash
export MSYS_NO_PATHCONV=1
OUT="${1:-validation_runs}"
rm -rf "$OUT" && mkdir -p "$OUT"
echo "output folder: $OUT"
DUTCH="3,51.5,5,53.5"                     # Dutch coastal North Sea bbox
NS="-4,51,9,61"                           # North Sea bbox
run(){ name=$1; shift; mkdir -p $OUT/$name
  local t0=$SECONDS
  docker run --rm --name $NAME -v "$HERE/$OUT:/data" -v "$HERE/$OUT/$name:/output" $IMG "$@" > $OUT/$name.log 2>&1
  echo "$name exit=$? ($((SECONDS - t0)) s)  args: $*"; }
{
echo "### docker build"; docker build -t $IMG . > $OUT/build.log 2>&1; echo "build exit=$?"
docker image ls ${IMG%:*} --format '{{.Repository}}:{{.Tag}} {{.Size}}'
echo "### pytest offline (--network none)"
docker run --rm --name $NAME --network none --entrypoint python -w /app $IMG -m pytest -v 2>&1 | tail -40
echo "### synthetic Darwin Core inputs"
docker run --rm --name $NAME --entrypoint python -v "$HERE/$OUT:/data" $IMG /app/tests/make_test_data.py /data/test_data
echo "### real runs"
run csv_synthetic      --source csv --input /data/test_data/synthetic_occurrence.csv --start-year 2000 --end-year 2017 --bin-years 3 --min-records-bin 20 --aoi 0,50,10,56
run dwca_synthetic     --source csv --input /data/test_data/synthetic_event_dwca.zip --start-year 2000 --end-year 2017 --bin-years 3 --min-records-bin 20 --aoi 0,50,10,56
run obis_echinodermata --source obis --taxon 1806 --aoi "$DUTCH" --start-year 1990 --end-year 2019 --bin-years 5
run gbif_echinodermata --source gbif --taxon 50 --aoi "$DUTCH" --start-year 2000 --end-year 2019 --bin-years 4
run obis_fish_checklist --source obis --taxon 10194 --aoi "$NS" --start-year 1980 --end-year 2019 --bin-years 5 --obis-mode checklist --group-rank order
echo "### env-only run (Argo style): marine mammals, European extent, EU-protected species only"
mkdir -p $OUT/env_only_mammals_protected
t0=$SECONDS
docker run --rm --name $NAME -e TT_SOURCE=obis -e TT_TAXON=1837 -e TT_START_YEAR=1990 -e TT_END_YEAR=2019 \
  -e TT_GROUP_RANK=family -e TT_PROTECTED_ONLY=true -v "$HERE/$OUT/env_only_mammals_protected:/output" $IMG \
  > $OUT/env_only_mammals_protected.log 2>&1; echo "env_only_mammals_protected exit=$? ($((SECONDS - t0)) s)"
echo "### error handling"
run missing_input  --source csv --input /data/nope.csv
run csv_no_input   --source csv
run bad_bbox       --aoi "10,50,5,60"
run bad_years      --start-year 2010 --end-year 2000
run unknown_taxon  --source obis --taxon "Notarealus speciesus"
run gbif_too_many  --source gbif --taxon 50 --aoi "$NS" --max-records 1000
docker run --rm --name $NAME -e TT_BIN_YEARS=abc $IMG > $OUT/bad_env.log 2>&1; echo "bad_env exit=$?"
for f in missing_input csv_no_input bad_bbox bad_years unknown_taxon gbif_too_many bad_env; do
  echo "  $f: $(grep ERROR $OUT/$f.log | head -1 | sed 's/^[0-9-]* [0-9:,]* //')"; done
echo "### key results"
for d in csv_synthetic dwca_synthetic obis_echinodermata gbif_echinodermata obis_fish_checklist env_only_mammals_protected; do
  docker run --rm --name $NAME --entrypoint python -v "$HERE/$OUT:/runs:ro" $IMG -c "
import json; s=json.load(open('/runs/$d/summary.json')); t=s['totals']; r=s['trends_all_groups']
f=lambda m: (r.get(m) or {})
print('$d:', 'records', t['records'], 'species', t['species'], 'groups', len(t['groups']), 'mode', s['parameters']['obis_mode_used'],
 '| rarefied richness', f('richness_rarefied').get('trend'), f('richness_rarefied').get('mk_p'),
 '| shannon', f('shannon').get('trend'), '| status', s['species_status_all'], '| gained/lost', s['gained_lost_all'],
 '| winners', s['winners'][:3], 'losers', s['losers'][:3], '| protected', t['protected_species'], '| runtime', s['runtime_s'])" 2>&1
done
echo "### independent validation (tests/validate_outputs.py)"
docker run --rm --name $NAME --entrypoint python -v "$HERE/$OUT:/runs:ro" $IMG /app/tests/validate_outputs.py \
  /runs/csv_synthetic /runs/dwca_synthetic /runs/obis_echinodermata /runs/gbif_echinodermata /runs/obis_fish_checklist /runs/env_only_mammals_protected
echo "validate exit=$?"
} 2>&1 | tee $OUT/commands_and_results.txt
