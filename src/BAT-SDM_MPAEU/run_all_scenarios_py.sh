#!/usr/bin/env bash
# Run the analysis for every SSP scenario x decade (plus current) on the North Sea
# bbox and the full European extent, validate all outputs, and combine the
# summaries into one table. Containers are named after the image.
#
# Usage: bash run_all_scenarios_py.sh [OUT_DIR] [TAXONID] [MODEL]
#   defaults: scenario_runs_<UTC timestamp>, 151324, ensemble
set -u
cd "$(dirname "$0")"
IMG=bmd-bat-sdm-mpaeu:1.0.0
NAME=bmd-bat-sdm-mpaeu
OUT="${1:-scenario_runs_$(date -u +%Y%m%dT%H%M%SZ)}"
TAXON="${2:-151324}"
MODEL="${3:-ensemble}"
HERE="$(pwd -W 2>/dev/null || pwd)"
export MSYS_NO_PATHCONV=1
mkdir -p "$OUT"
declare -A AOIS=([northsea]="-4,51,9,61" [europe]="europe")
FAILS=0
{
echo "### all-scenario run: taxon $TAXON, model $MODEL, image $IMG, started $(date -u +%FT%TZ)"
for aoi in northsea europe; do
  for scen in current ssp126 ssp245 ssp370 ssp460 ssp585; do
    for dec in dec50 dec100; do
      [ "$scen" = current ] && [ "$dec" = dec100 ] && continue
      run="${aoi}_${scen}"; [ "$scen" != current ] && run="${run}_${dec}"
      mkdir -p "$OUT/$run"
      t0=$(date +%s)
      docker run --rm --name $NAME -v "$HERE/$OUT/$run:/output" $IMG \
        --taxonid "$TAXON" --model "$MODEL" --scenario "$scen" --decade "$dec" --aoi="${AOIS[$aoi]}" \
        > "$OUT/$run.log" 2>&1
      rc=$?; [ $rc -ne 0 ] && FAILS=$((FAILS+1))
      echo "$run exit=$rc ($(( $(date +%s) - t0 ))s)"
    done
  done
done
echo "### independent validation"
dirs=$(cd "$OUT" && ls -d */ | sed 's#/$##' | sed 's#^#/runs/#')
docker run --rm --name $NAME --entrypoint python -v "$HERE/$OUT:/runs:ro" $IMG /app/tests/validate_outputs.py $dirs \
  > "$OUT/validate_outputs.log" 2>&1
echo "validate exit=$? ($(grep -c PASS "$OUT/validate_outputs.log") PASS, $(grep -c FAIL "$OUT/validate_outputs.log") FAIL)"
echo "### combine summaries -> all_scenarios_summary.csv"
docker run --rm --name $NAME --entrypoint python -v "$HERE/$OUT:/runs" $IMG -c '
import json, glob, os, pandas as pd
rows = []
for f in sorted(glob.glob("/runs/*/summary.json")):
    s = json.load(open(f)); st = s["statistics"]; c = s.get("change") or {}
    rows.append({"run": os.path.basename(os.path.dirname(f)), "aoi": s["parameters"]["aoi"],
        "scenario": s["parameters"]["scenario"], "decade": s["parameters"]["decade"] or "",
        "model": s["parameters"]["model"], "threshold": s["threshold"]["value"],
        "n_cells": st["n_cells"], "mean": st["mean"], "median": st["median"], "sd": st["sd"],
        "suitable_area_km2": st["suitable_area_km2"], "suitable_fraction": st["suitable_fraction"],
        "gain_km2": c.get("gain_area_km2"), "loss_km2": c.get("loss_area_km2"),
        "stable_km2": c.get("stable_area_km2"), "pct_change": c.get("pct_change"),
        "mean_suitability_change": c.get("mean_suitability_change")})
df = pd.DataFrame(rows)
order = {"current": 0, "ssp126": 1, "ssp245": 2, "ssp370": 3, "ssp460": 4, "ssp585": 5}
df["_o"] = df.scenario.map(order); df["_d"] = df.decade.map({"": 0, "dec50": 1, "dec100": 2})
df = df.sort_values(["aoi", "_o", "_d"]).drop(columns=["_o", "_d"])
df.to_csv("/runs/all_scenarios_summary.csv", index=False)
pd.set_option("display.width", 250)
print(df[["run", "mean", "sd", "suitable_area_km2", "gain_km2", "loss_km2", "stable_km2", "pct_change"]].round(2).to_string(index=False))
'
echo "### run failures: $FAILS; leftover containers: $(docker ps -a --filter name=$NAME -q | wc -l); finished $(date -u +%FT%TZ)"
} 2>&1 | tee "$OUT/commands_and_results.txt"
