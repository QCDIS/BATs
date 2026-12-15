---
name: viewer-run
description: Run BAT-Viewer (src/BAT-Viewer, prototype 0.1.0) for a marine Natura 2000 site - OBIS/GBIF species records (cleaned, deduplicated, WoRMS-resolved), EUSeaMap EUNIS habitat areas and Annex I candidates, EU/regionally listed species, Union-list invasive alien species and marine non-indigenous species (WoRMS/WRiMS), characteristic species, the BAT-Policy site brief, and the R/Quarto dashboard with the brief PDF and site picker. Use for questions like "which protected or invasive species were recorded in site X since 2000", "which habitat types does this marine Natura 2000 site have", or to make a site dashboard/brief.
---

# Run BAT-Viewer

Full reference: `src/BAT-Viewer/README.md` (parameters, outputs, caveats); design in `PLAN.md`; prototype status and
open decisions in `PROTOTYPE.md`; results in `VALIDATION.md`.

## Key facts

- Input: `--site` (env `VIEWER_SITE`) = a marine Natura 2000 code; `--start-year`/`--end-year`. 356 marine sites are
  bundled (`--list-sites`); other codes are looked up in the EMODnet Natura 2000 WFS.
- Three steps, three images:
  1. `bmd-bat-viewer:0.1.0` (`site_viewer.py`) writes the tables, layers, `dashboard.json` and `summary.json`;
  2. `bmd-bat-policy:1.0.0 --viewer SITE=FOLDER` writes `viewer/<SITE>/brief.json` + `brief.md`;
  3. `bmd-bat-viewer-ui:0.1.0` (`ui/render_ui.R`) renders `<SITE>_dashboard.html`, `<SITE>_brief.pdf` and
     `site_picker.html` (works with `--network none`).
- Prototype modules: `hd_bd`, `ias`. `msfd`, `wfd`, `nrl`, `gbf` are planned; they only give a warning and a tab that
  describes them.
- GBIF search API limit 100,000 records. Above it, the run stops with exit 2 unless `GBIF_USER`, `GBIF_PWD` and
  `GBIF_EMAIL` are set (`.env`, `docker run --env-file .env`). Never print or commit those values.
- WoRMS name matching takes ~11 s per 50 names; answers are cached in `<output>/cache/worms.json`, or use
  `--cache-dir`. `--save-sources true` keeps every input; `--sources-dir` re-runs offline from them.

## Commands (from src/BAT-Viewer, PowerShell)

```powershell
docker run --rm --name bmd-bat-viewer -v ${PWD}/output:/output --env-file .env bmd-bat-viewer:0.1.0 --site NL2008001 --start-year 2000 --end-year 2025 --save-sources true --output-dir /output/NL2008001
docker run --rm --network none --name bmd-bat-policy -v ${PWD}/output:/runs bmd-bat-policy:1.0.0 --viewer NL2008001=/runs/NL2008001 --output-dir /runs/policy
docker run --rm --network none --name bmd-bat-viewer-ui -v ${PWD}/output:/runs bmd-bat-viewer-ui:0.1.0 --viewer=NL2008001=/runs/NL2008001 --briefs=/runs/policy --output=/runs/ui
```

The pages are 5–10 MB: open them through `python -m http.server` rather than `file://`.

## Reading the results

- `species_conservation.csv`: listings, last year and `recent` (last 6 years).
- `nis_species.csv`: `alien in region` counts as NIS; `alien elsewhere` is context only. "First year" is the first
  record in the period, not the arrival year.
- `habitat_annex1.csv`: the EEA crosswalk has no relationship types. "Single candidate" is not a confirmed
  occurrence, and offshore classes (MD…) are usually unresolved.
- `characteristic_species.csv` is mostly empty outside the Mediterranean until PLAN.md Phase 1 adds sources.
- `taxa_not_marine.csv` lists what the marine filter set aside. Listed species are always kept.
- `cleaning_log.csv` shows why records were removed.
