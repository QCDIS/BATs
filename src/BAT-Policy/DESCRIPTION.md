# BAT-Policy: marine BAT outputs for policy makers

**Overview.** BAT-Policy turns the outputs of the BMD marine Biodiversity Analysis Tools (BATs) into products that a
marine manager or reporting team can use for one area of interest (AOI), such as a Natura 2000 site: indicators, a
one-page area brief, support tables for Habitats Directive Art. 17 and the MSFD, GIS layers and a comparison
dashboard. It does not re-run or change any BAT. It reads what the BATs wrote and joins the results on WoRMS AphiaID
(species) and EUNIS codes (habitats). Everything it produces is **supporting information, not an official
assessment**.

**Current status.** Version 1.0.0, Docker image `bmd-bat-policy:1.0.0`, Apache 2.0.

- Validated on 2026-12-01 ([VALIDATION.md](VALIDATION.md)) on two pilot sites and two comparison sites:
  - pilots: Doggersbank NL2008001 and the Gulf of Lion canyons ESZZ16001;
  - comparison sites: Doggerbank DE1003301 and Klaverbank NL2008002.
- Validation results:
  - 9,660 SDM runs, 0 failed;
  - unit tests pass;
  - 78 of 78 independent output checks pass;
  - all error cases give the documented exit codes.
- The Argo workflow and RO-Crate pass `argo lint` but have not run on the BMD cluster.
- The eDNA demonstration uses synthetic data.
- The briefs have not yet been reviewed by policy users.

**Features**

- One brief per area, written for non-specialists: caveats first, key numbers, maps, the 10 protected taxa most
  exposed to climate change, candidate protected habitat types, eDNA and trend sections, data licences.
- A confidence label (high / medium / low) and a plain-language "future prospects" reading for every protected taxon.
- Comparison of several areas in a network: protected taxa and habitat types found in only one area, climate exposure,
  habitat heterogeneity.
- Every parameter is a CLI flag or a `POL_*` environment variable, with documented exit codes, so it runs as an
  Argo/NaaVRE step.
- Reproducible: `run_pilot.sh` rebuilds the whole pilot, and `run_manifest.json` records the version and parameters.

**User inputs**

- **The areas:** Natura 2000 sitecode(s), or an `aoi/` library. `fetch_aois.py` builds one, with a reference region
  (for "% of regional habitat") and a context box (for the heterogeneity comparison).
- **Optional selections:** the protected-list instruments (HD, BD, OSPAR, Barcelona, HELCOM, EU 2019/1241), the
  scenario set (`current`, `compare` or `full`, which is 11 layers), and the key scenarios to map.
- **BAT outputs:**
  - SDM runs from `run_sdm_batch.py` (BAT-SDM_MPAEU);
  - habitat diversity runs (BAT-marine_habitat_diversity);
  - optionally, eDNA results (`edna_biodiversity.py`) and temporal-trend results (BAT-temporal_trends).

**Methods**

- **Species:** the suitable area now and its % change under 5 SSPs × 2050/2100, for every EU-protected taxon with an
  MPA Europe model. Stacked binary maps give protected-species richness. Cells that stay suitable give climate
  refugia.
- **Future prospects:** *poor* when the worst scenario loses ≥ 50 % of suitable habitat, *inadequate* when it loses
  30–50 %, *uncertain* when scenarios disagree, otherwise *good* or *slight decline*.
- **Confidence:** from the model type, the number of fitting records and whether the scenarios agree.
- **Habitats:**
  - EUSeaMap EUNIS classes are matched to the protected habitat lists (candidate, possible sub-type, or not
    inferable);
  - they are mapped to MSFD broad habitat types (Decision (EU) 2017/848);
  - the site's heterogeneity is compared with its context box.
- **eDNA:** each detection of a protected taxon is checked against the modelled suitable habitat at its sample points.
- **Trends:** protected taxa are classed as winners or losers using Mann-Kendall tests and Sen's slope.

See the rules in [README.md](README.md#rules) and the data flow in
[policy_aggregator.drawio.png](policy_aggregator.drawio.png).

**Outputs**

- Per area:
  - `brief.html`;
  - `indicators.json` / `.csv`;
  - `species_indicators.csv`;
  - `art17_support.csv`, `msfd_support.csv`;
  - habitat tables;
  - `assessability_gaps.csv`;
  - eDNA and trend tables;
  - GeoTIFF layers: `richness_*_cog.tif`, `refugia_*_cog.tif`;
  - PNG maps.
- For the whole run: `network_comparison.csv`, an `index.html` dashboard and `run_manifest.json`.

**Planned future updates** ([PLAN-BATs_for_policy.md](PLAN-BATs_for_policy.md) section 9;
[REPORT.md](REPORT.md) section 5)

- Review the briefs and the indicator list with 3–5 policy users (an Art. 17 team, an MSFD authority, an MPA manager,
  an MSP planner, a convention secretariat).
- Run the Argo workflow on the BMD cluster with registry image tags, and build a NaaVRE version.
- Scale up from the pilot sites:
  - precompute all marine Natura 2000 sites and the MSFD sub-regions, using official polygons as reference regions
    (the SDM, trends and habitat runs over the full AOI library in `aoi_runs/` are the inputs for this);
  - add on-demand runs for user-drawn polygons.
- Use a real eDNA survey of a pilot site in place of the synthetic demonstration.
- Read the six MPA Europe habitat products (seagrass, kelp, corals, bivalve beds, maerl, polychaete reefs).
- Add EUNIS crosswalks for OSPAR and HELCOM habitats, EUSeaMap confidence, basemaps, and an update of the protected
  list to HELCOM Red List II.

**Policy relevance** ([EU policy report](../../docs/DOCS-policy_eu_marine_biodiversity.md), status December 2026)

- **Nature Restoration Regulation (EU) 2024/1991:** Art. 14(2) asks restoration plans to take projected climate change
  into account. The SSP change tables and refugia layers fit this most directly. Draft national plans were due on
  1 Sep 2026.
- **Habitats Directive Art. 17:** `art17_support.csv` gives a reading of "future prospects" for HD species. The
  2019–2024 reports were due in 2025.
- **MSFD (third cycle):** species distribution and habitat for species (D1C4/D1C5), and the extent of broad habitat
  types (Decision 2017/848).
- **30 % / 10 % protection targets** (Biodiversity Strategy 2030, GBF Target 3, OSPAR, HELCOM, Barcelona): network
  comparison, richness and refugia support gap analysis and the choice of sites. Current EU marine protection is
  13.8 %.
- **Common Fisheries Policy Art. 11:** habitat evidence for fishing measures in Natura 2000 sites, such as the 2025
  Dogger Bank bottom-gear ban, which covers NL2008001 and DE1003301.
- **Maritime spatial planning and regional conventions:** spatial layers to make the ecosystem-based approach
  concrete, and results per region.
- **Limits:** the tool cannot supply habitat condition, pressures, bycatch, non-indigenous species, or Art. 17
  population and reference values. MPA Europe layers are licensed CC BY-NC.
