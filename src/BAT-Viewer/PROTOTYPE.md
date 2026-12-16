# BAT-Viewer prototype (Phase P): for approval

**Version 0.1.0, 2026-12-15.** This is the prototype that [PLAN.md](PLAN.md) section 10 (Phase P) asks for before the
full build. It shows the core analysis and one complete policy module, `ias` for MS24, end to end: analysis →
policy brief → dashboard + PDF. It also shows the `hd_bd` module (MS26) without the Standard Data Form comparison.
The other modules appear as tabs that describe their planned content. Results of the test runs are in
[VALIDATION.md](VALIDATION.md).

## What to look at

After `run_validation.sh`, the rendered pages are in `validation_runs/ui/`. Open them through a local web server
(the dashboards are 5–10 MB, too large for some browsers' `file://` previews):

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory validation_runs/ui
```

| Page | What it shows |
|---|---|
| `site_picker.html` | The 356 marine Natura 2000 sites on a map (clusters → outlines from zoom 8) and in a searchable table; dashboards link from there |
| `NL2008001_dashboard.html` | Doggersbank (offshore North Sea), 2000–2025 |
| `DE1123491_dashboard.html` | Flensburger Förde (coastal Baltic), 2000–2025 |
| `*_brief.pdf` | The policy brief of each site (also downloadable from the dashboard's Policy brief tab) |

## What works

| Part | Status |
|---|---|
| Site from the bundled catalogue (356 marine sites) or the Natura 2000 WFS | Works |
| OBIS + GBIF download, step-wise cleaning with a log, duplicates removed within and between sources | Works |
| WoRMS: accepted AphiaID, exact name matches only, marine/brackish filter (listed species always kept) | Works |
| EUSeaMap 2025 habitats: area per EUNIS class, shares add up to 100 % | Works |
| EUNIS → Annex I (single candidate / ambiguous / unresolved; single and maximum area) | Works, with the crosswalk limits below |
| Records linked to habitats (uncertainty < 100 m) | Works |
| Characteristic species: merge without duplicates | Works; little source data (see below) |
| `hd_bd`: listed species, last year recorded, recent flag | Works |
| `ias`: Union-list species, marine NIS (alien in the region per WoRMS/WRiMS), first record, timeline | Works |
| BAT-Policy `--viewer`: brief.json / brief.md with the four milestone sections | Works |
| UI: dashboard (10 tabs), brief PDF (Typst), site picker, map behaviour from the HTML doc page | Works; checked in a browser |
| Offline reproduction (`--sources-dir`, bundled sample, `--network none`) | Works; identical result tables |
| Docker images, unit tests, independent checks, `run_validation.sh` | Works |

## What is planned (shown as tabs that describe their content)

- **MSFD & WFD (MS25):** D1 species groups, D2 NIS per assessment cycle, D6 broad habitat types and pressures, WFD
  water bodies and their status.
- **Habitats & Birds Directives (MS26), rest of the module:** comparison with the site's Standard Data Form and the
  Art. 17 context.
- **Restoration & targets (MS27):** Nature Restoration Regulation Annex II habitat groups and Annex III species,
  30/10 contribution, GBF indicators.
- **Second habitat sources:** EMODnet survey maps and composite habitat maps, and the consensus between maps.

## What the prototype showed (findings for the review)

1. **Q4 answered: the EEA crosswalk has no relationship types.** `eunis.habitats` gives only `from,to` pairs, so a
   "single candidate" cannot be called a definite match. In addition, offshore classes have no Annex I entry: the
   crosswalk gives `MD5 → NA`, so Doggersbank's MD52 sands are "unresolved", although the site is designated for
   1110 sandbanks. The composite Annex I maps of EMODnet (Phase 2) are needed for offshore sites.
2. **Characteristic species: almost no source data for the North Sea and Baltic.** The only machine-readable
   habitat → species links available now are BAT-LIST's key species, 213 of 214 rows Mediterranean. The merge logic
   is complete and tested, but both prototype sites get no characteristic species. Phase 1 must add the EUNIS 2022
   habitat descriptions, HELCOM HUB and OSPAR definitions.
3. **WoRMS environment flags are imperfect for birds.** WoRMS flags some coastal waterbirds as not marine (e.g.
   *Cygnus olor*, *Bucephala clangula*). Species on the protected list are therefore always kept. Other
   non-marine taxa, including land invasive species such as *Heracleum mantegazzianum*, are listed in
   `taxa_not_marine.csv` (marine scope, D2).
4. **Coastal GBIF data are mostly land observations.** In Flensburger Förde 17,815 records (976 taxa: birds,
   insects, plants) were set aside as not marine, against 10,503 records kept. The cleaning log shows this step.
5. **Few records can be linked to habitats.** Only 10 % (Flensburger Förde) and 1 % (Doggersbank) of the records
   have a coordinate uncertainty below 100 m (most offshore survey records give none), so habitat-level statistics
   rest on few records. Decide whether records without an uncertainty value may be linked
   (`--missing-uncertainty include`).
6. **Large sites need GBIF credentials.** The Wadden Sea (NL1000001) has about 13 million GBIF records (convex-hull
   query), so it stops with exit 2 and asks for GBIF credentials (`.env`). The download-API code path is written
   but not tested (no account; Q7).
7. **Service speed.** WoRMS fuzzy name matching timed out (> 60 s per 50 names) on batches of land taxa; the exact
   `AphiaRecordsByNames` endpoint takes about 11 s. GBIF rate-limits parallel requests (HTTP 429). Both are handled
   (exact endpoint; 2 parallel GBIF requests; back-off on 429) and the answers are cached.
8. **"First record" is not arrival.** For NIS, the first record in the downloaded period is reported, with a
   confidence note. Short periods make every NIS look "new". Use long periods (e.g. 2000–2025) for MS24
   statements.

9. **The regional NIS status depends on WoRMS locality names, and WRiMS has debatable entries.** The first
   validation run matched "North Atlantic" and classed native species such as *Cancer pagurus* as alien, because
   of the WoRMS locality "Brazilian part of the North Atlantic Ocean". Ocean-wide words are no longer used: only the
   IHO sea, the MSFD subregion localities and the country's EEZ count. A unit test covers this case. Some remaining
   WRiMS "Alien" records are cryptogenic or debated (e.g. *Ciona intestinalis*, *Goneplax rhomboides* in the North
   Sea). Filtering on WoRMS `qualityStatus` ("checked") or on the JRC MSFD D2 baseline list would make the list
   stricter (decision G).

## Decisions (review of 2026-12-16)

| # | Decision | Answer |
|---|---|---|
| A | Approve the prototype and go on with PLAN.md Phases 1–7? | **Approved.** Phases 1–7 go ahead. |
| B | Q11: how does a user start a run from the site picker? | **Static picker for now** (copy the run command). |
| C | Q7: is a GBIF account available for BMD runs? | **No account.** The site picker gets a form where users enter their own GBIF account. The form only builds a `.env` file in the browser for download, so nothing is sent anywhere. |
| D | Characteristic species: which sources to add first? | **All**: EUNIS 2022 descriptions, HELCOM HUB and OSPAR definitions. |
| E | Offshore Annex I: EMODnet composite Annex I maps as the main source where they exist? | **Yes.** |
| F | Q12: milestone dates | **Answered by the concept documents** in `docs/Project-BMD/`. MS24 was dated 24 Nov 2025 (M9), MS25 submitted 5 Feb 2026 (M12), MS26 31 Mar 2026 (M13) and MS27 dated 26 Jun 2026 (M16). All are submitted, so the phases have no fixed deadline. |
| G | NIS list: which WRiMS records to keep? | **All** WRiMS "Alien" records for the region (the D2 baseline and `qualityStatus` stay as columns, not filters). |
