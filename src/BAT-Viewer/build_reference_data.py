#!/usr/bin/env python3
"""Build the reference data that BAT-Viewer bundles in data/ (run from the repository, with network access).

1. Site catalogue: the marine Natura 2000 site polygons bundled in BAT-SDM_MPAEU (data/aoi/natura2000), with the
   MSFD region/subregion and IHO seas of every site -> data/sites/.
2. Region polygons (MSFD regions and subregions, IHO sea areas) -> data/regions/ (used for user-supplied sites).
3. Copies of the shared lists from BAT-LIST-Species_Habitats (keep in sync with the bundled-data-sync skill):
   eu_protected_marine_species.csv, eu_protected_marine_habitats.csv, the EUNIS 2022 marine code list and the
   EUNIS 2022 <-> Annex I crosswalk.
4. Annex I habitat types (code, name, priority) for every Annex I code in the crosswalk.
5. The Union list of invasive alien species (Regulation (EU) 1143/2014) from the INBO/TrIAS GBIF checklist, with
   GBIF backbone keys and WoRMS AphiaIDs.
6. The merged characteristic / key species per EUNIS code (PLAN.md 3.5.1), from the sources available now.
7. data/SOURCE.md with the sources, dates and counts.

Usage:  python build_reference_data.py [--offline]   (--offline: only steps that need no network, using caches)
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import date
from pathlib import Path

import pandas as pd

import site_viewer as sv

HERE = Path(__file__).resolve().parent
SRC = HERE.parent
DATA = HERE / "data"
SDM_AOI = SRC / "BAT-SDM_MPAEU" / "data" / "aoi"
LISTS = SRC / "BAT-LIST-Species_Habitats"
CACHE = DATA / "build_cache" / "worms.json"
UNION_DATASET = "79d65658-526c-4c78-9d24-1870d67f8439"   # "List of Invasive Alien Species of Union concern" (INBO)
REGION_TYPES = ("msfd_region", "msfd_subregion", "iho_sea_area")
PICKER_SIMPLIFY_DEG = 0.003                               # site outlines in the site picker
# Annex I names for crosswalk codes that BAT-LIST's marine/coastal transcription does not include
# (Council Directive 92/43/EEC Annex I, EUR-Lex consolidated 2025-07-14; '*' = priority type).
ANNEX1_EXTRA = {
    "1310": "Salicornia and other annuals colonising mud and sand",
    "1320": "Spartina swards (Spartinion maritimae)",
    "1330": "Atlantic salt meadows (Glauco-Puccinellietalia maritimae)",
    "1410": "Mediterranean salt meadows (Juncetalia maritimi)",
    "1420": "Mediterranean and thermo-Atlantic halophilous scrubs (Sarcocornetea fruticosi)",
    "1610": "Baltic esker islands with sandy, rocky and shingle beach vegetation and sublittoral vegetation",
    "1620": "Boreal Baltic islets and small islands",
    "1630": "* Boreal Baltic coastal meadows",
    "1650": "Boreal Baltic narrow inlets",
}
# Region of each characteristic-species source (PLAN.md 3.5.1: regional sources apply only in their region)
FRAMEWORK_REGION = {"Barcelona": "Mediterranean Sea", "HELCOM": "Baltic Sea", "OSPAR": "North-east Atlantic Ocean",
                    "HD Annex I": "all"}


def log(msg):
    print(msg, file=sys.stderr, flush=True)


def build_regions() -> dict:
    """MSFD regions/subregions and IHO seas from BAT-SDM_MPAEU, rewritten with {type, name} properties."""
    aois = pd.read_csv(SDM_AOI / "aois.csv", dtype=str)
    out = DATA / "regions"
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    for r in aois[aois["type"].isin(REGION_TYPES)].itertuples():
        if r.aoi_id == "msfd_eu_marine_regions":
            continue
        g = sv.read_geojson_geom(SDM_AOI / r.file)
        fc = {"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {
            "type": r.type, "name": r.name, "aoi_id": r.aoi_id, "source": r.source, "licence": r.licence},
            "geometry": sv.geom_json(g)}]}
        (out / f"{r.aoi_id}.geojson").write_text(json.dumps(fc), encoding="utf-8")
        n += 1
    return {"region_files": n}


def build_sites() -> dict:
    """Marine Natura 2000 catalogue: polygons + CSV with regions, and a simplified layer for the site picker."""
    aois = pd.read_csv(SDM_AOI / "aois.csv", dtype=str)
    n2k = aois[aois["type"] == "natura2000"].copy()
    sdir = DATA / "sites" / "natura2000"
    sdir.mkdir(parents=True, exist_ok=True)
    rows, feats = [], []
    for r in n2k.itertuples():
        src = SDM_AOI / r.file
        shutil.copyfile(src, sdir / f"{r.aoi_id}.geojson")
        g = sv.read_geojson_geom(src)
        reg = sv.regions_for_geometry(g)
        c = g.representative_point()
        name = r.name
        rows.append({"site_code": r.aoi_id, "site_name": name, "country": r.aoi_id[:2],
                     "area_km2": r.area_km2, "bbox": r.bbox, "lon": round(c.x, 5), "lat": round(c.y, 5),
                     "msfd_region": reg["msfd_region"], "msfd_subregion": reg["msfd_subregion"],
                     "iho_seas": ";".join(reg["iho_seas"]), "source": r.source, "version": r.version,
                     "licence": r.licence, "retrieved": r.retrieved})
        feats.append({"type": "Feature", "properties": {"site_code": r.aoi_id, "site_name": name},
                      "geometry": sv.geom_json(g.simplify(PICKER_SIMPLIFY_DEG, preserve_topology=True))})
    cat = pd.DataFrame(rows).sort_values("site_code")
    cat.to_csv(sv.SITES_CSV, index=False)
    (DATA / "sites" / "natura2000_marine_sites.geojson").write_text(
        json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
    return {"sites": len(cat), "sites_per_region": cat["msfd_region"].value_counts().to_dict()}


def copy_lists() -> dict:
    """Copies of the shared BAT-LIST files (bundled-data-sync keeps them identical)."""
    pairs = [(LISTS / "eu_protected_marine_species.csv", DATA / "eu_protected_marine_species.csv"),
             (LISTS / "eu_protected_marine_habitats.csv", DATA / "eu_protected_marine_habitats.csv"),
             (LISTS / "raw" / "eunis" / "eunis_marine_2022_codes.csv", DATA / "eunis_marine_2022_codes.csv"),
             (LISTS / "raw" / "eunis" / "crosswalk_EUNIS_M_2022_to_Annex_I.csv", DATA / "eunis_annex1_crosswalk.csv")]
    for a, b in pairs:
        shutil.copyfile(a, b)
    return {b.name: sum(1 for _ in open(b, encoding="utf-8")) - 1 for _, b in pairs}


def build_annex1() -> dict:
    """Annex I code, name and priority flag for every Annex I code the crosswalk can return."""
    t = pd.read_csv(LISTS / "raw" / "hd_92-43-EEC_annex_I_marine_coastal_transcribed.tsv", sep="\t", comment="#",
                    dtype=str)
    names = dict(zip(t["code"], t["name"]))
    names.update({k: v for k, v in ANNEX1_EXTRA.items() if k not in names})
    cross = pd.read_csv(DATA / "eunis_annex1_crosswalk.csv", dtype=str, keep_default_na=False)
    codes = sorted({c for c in cross["to"] if c and c != "NA"} | set(names))
    rows = [{"code": c, "name": names.get(c, "").lstrip("* ").strip(), "priority": names.get(c, "").startswith("*"),
             "in_crosswalk": c in set(cross["to"])} for c in codes]
    pd.DataFrame(rows).to_csv(sv.ANNEX1_CSV, index=False)
    return {"annex1_types": len(rows), "without_name": [r["code"] for r in rows if not r["name"]]}


def build_union_list(worms: sv.Worms) -> dict:
    """Union list species from the GBIF checklist, matched to the GBIF backbone (nubKey) and WoRMS."""
    rows, offset = [], 0
    while True:
        r = sv.http_json(f"{sv.GBIF_API}/species", {"datasetKey": UNION_DATASET, "limit": 1000, "offset": offset})
        rows.extend(r.get("results", []))
        offset += len(r.get("results", []))
        if r.get("endOfRecords") or not r.get("results"):
            break
    ds = sv.http_json(f"{sv.GBIF_API}/dataset/{UNION_DATASET}")
    sp = [x for x in rows if str(x.get("rank", "")).upper() in ("SPECIES", "SUBSPECIES", "VARIETY", "FORM")
          and str(x.get("taxonomicStatus", "ACCEPTED")).upper() == "ACCEPTED"]
    names = [x.get("canonicalName") or sv.binomial(x.get("scientificName")) for x in sp]
    matched = worms.match_names([n for n in names if n])
    out = []
    for x, n in zip(sp, names):
        m = matched.get(n) or {}
        out.append({"scientific_name": n, "scientific_name_listed": x.get("scientificName"),
                    "gbif_key": x.get("nubKey"), "kingdom": x.get("kingdom"), "rank": x.get("rank", "").lower(),
                    "aphiaid": m.get("valid_AphiaID"), "worms_name": m.get("valid_name"),
                    "is_marine": m.get("isMarine"), "is_brackish": m.get("isBrackish"),
                    "is_freshwater": m.get("isFreshwater"), "is_terrestrial": m.get("isTerrestrial")})
    df = pd.DataFrame(out).drop_duplicates("scientific_name").sort_values("scientific_name")
    df["source"] = f"GBIF checklist {UNION_DATASET} ({ds.get('title')}, {ds.get('publishingOrganizationTitle', 'INBO')})"
    df["source_modified"] = (ds.get("modified") or "")[:10]
    df.to_csv(sv.IAS_UNION_CSV, index=False)
    mar = df[(df["is_marine"] == 1) | (df["is_brackish"] == 1)]
    return {"union_species": len(df), "with_aphiaid": int(df["aphiaid"].notna().sum()),
            "marine_or_brackish": mar["scientific_name"].tolist(), "checklist_modified": df["source_modified"].iat[0]}


def build_characteristic(worms: sv.Worms) -> dict:
    """Merged characteristic / key species per EUNIS code (one row per code and accepted species, no duplicates).

    Source available in the prototype: the key species of the protected habitat types in BAT-LIST that carry EUNIS
    codes (HD Annex I and the Barcelona reference list). Planned (Phase 1): EUNIS 2022 habitat descriptions, HELCOM
    HUB, OSPAR habitat definitions."""
    h = pd.read_csv(DATA / "eu_protected_marine_habitats.csv", dtype=str)
    rows = []
    for r in h.itertuples():
        if not isinstance(r.eunis_codes, str) or not isinstance(r.key_species_aphiaids, str):
            continue
        for code in [c.strip() for c in r.eunis_codes.split(";") if c.strip()]:
            for a in [x.strip() for x in r.key_species_aphiaids.split(";") if x.strip().isdigit()]:
                rows.append({"eunis_code": code, "aphiaid": int(a), "scientific_name": None, "rank": None,
                             "role": "key", "source": f"BAT-LIST key species ({r.framework} {r.habitat_id})",
                             "region": FRAMEWORK_REGION.get(r.framework, "all")})
    raw = pd.DataFrame(rows)
    recs = worms.records(raw["aphiaid"].unique()) if len(raw) else {}
    accepted_ids = {int(k): (v or {}).get("valid_AphiaID") for k, v in recs.items()}
    recs_acc = worms.records([a for a in accepted_ids.values() if a])
    accepted = {}
    for k, a in accepted_ids.items():
        rec = recs_acc.get(str(a)) if a else None
        if rec:
            accepted[k] = (int(a), rec.get("scientificname"), str(rec.get("rank", "")).lower())
    merged = sv.merge_characteristic(raw, accepted)
    merged.to_csv(sv.CHARACTERISTIC_CSV, index=False)
    return {"input_rows": len(raw), "merged_rows": len(merged), "eunis_codes": int(merged["eunis_code"].nunique()),
            "species": int(merged["aphiaid"].nunique()), "by_region": merged["region"].value_counts().to_dict()}


def write_source_md(stats: dict):
    today = date.today().isoformat()
    u = stats["union"]
    text = f"""# BAT-Viewer bundled data

Built by `build_reference_data.py` on {today}. Do not edit by hand: rebuild, and keep the copies of shared lists in
sync with the `bundled-data-sync` skill.

| File | Content | Source | Licence |
|---|---|---|---|
| `sites/natura2000_marine_sites.csv`, `sites/natura2000/*.geojson` | {stats['sites']['sites']} marine Natura 2000 sites: polygon, name, area, MSFD region/subregion, IHO seas | Copied from `BAT-SDM_MPAEU/data/aoi/natura2000` (EEA Natura 2000 via the EMODnet Human Activities WFS `emodnet:natura2000areas`); regions intersected with `regions/` | EEA standard re-use policy |
| `sites/natura2000_marine_sites.geojson` | The same sites, simplified ({PICKER_SIMPLIFY_DEG}°), for the site picker map | derived | as above |
| `regions/*.geojson` | {stats['regions']['region_files']} MSFD regions/subregions and IHO sea areas | Copied from `BAT-SDM_MPAEU/data/aoi` (EEA MSFD regions; Marine Regions IHO Sea Areas) | CC BY 4.0 |
| `eu_protected_marine_species.csv` | EU / regionally protected marine species with AphiaIDs and GBIF keys | Copy of `BAT-LIST-Species_Habitats` | see that BAT |
| `eu_protected_marine_habitats.csv` | Protected marine habitat types with EUNIS 2022 codes and key species | Copy of `BAT-LIST-Species_Habitats` | see that BAT |
| `eunis_marine_2022_codes.csv` | EUNIS 2022 marine codes and names | Copy of `BAT-LIST-Species_Habitats/raw/eunis` (EEA, via R package `eunis.habitats` 0.1.0) | CC0 |
| `eunis_annex1_crosswalk.csv` | EUNIS 2022 marine → HD Annex I (`from`, `to`; **no relationship types**) | as above | CC0 |
| `annex1_habitat_types.csv` | {stats['annex1']['annex1_types']} Annex I codes with name and priority flag | BAT-LIST transcription of Annex I; names of the salt-marsh and Boreal Baltic types added from the same EUR-Lex text | EUR-Lex reuse |
| `ias_union_list.csv` | {u['union_species']} species of the Union list of invasive alien species, {u['with_aphiaid']} with a WoRMS AphiaID; marine or brackish in WoRMS: {', '.join('*' + x + '*' for x in u['marine_or_brackish']) or 'none'} | GBIF checklist `{UNION_DATASET}` (List of Invasive Alien Species of Union concern, INBO/TrIAS; modified {u['checklist_modified']}), matched to WoRMS | CC0 (checklist) |
| `characteristic_species.csv` | Merged characteristic / key species: {stats['characteristic']['merged_rows']} rows, {stats['characteristic']['eunis_codes']} EUNIS codes, {stats['characteristic']['species']} species; by region {stats['characteristic']['by_region']} | Key species of protected habitat types in BAT-LIST that carry EUNIS codes (HD Annex I, Barcelona reference list), resolved to accepted WoRMS AphiaIDs and merged without duplicates (PLAN.md 3.5.1) | see BAT-LIST |
| `build_cache/worms.json` | WoRMS responses used by this build | WoRMS REST API | CC BY 4.0 |
| `sample/DE1123491/` | Offline sample: saved inputs of a real run (see its README) | OBIS, GBIF, EUSeaMap, WoRMS | per source |

**Gap (prototype):** the only machine-readable habitat → species links available now are BAT-LIST's key species,
which are almost all Mediterranean (Barcelona list). North Sea and Baltic sites therefore get few or no
characteristic species until the EUNIS 2022 habitat descriptions, HELCOM HUB and OSPAR definitions are added
(PLAN.md Phase 1).
"""
    (DATA / "SOURCE.md").write_text(text, encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--offline", action="store_true", help="use cached WoRMS/GBIF answers only")
    a = ap.parse_args(argv)
    DATA.mkdir(exist_ok=True)
    worms = sv.Worms(sv.WORMS_API, CACHE, sv.DEFAULT_TIMEOUT_S, offline=a.offline)
    stats = {}
    log("regions ...")
    stats["regions"] = build_regions()
    log("sites ...")
    stats["sites"] = build_sites()
    log("lists ...")
    stats["lists"] = copy_lists()
    stats["annex1"] = build_annex1()
    log("Union list ...")
    stats["union"] = build_union_list(worms)
    log("characteristic species ...")
    stats["characteristic"] = build_characteristic(worms)
    worms.save()
    write_source_md(stats)
    (DATA / "build_log.json").write_text(json.dumps(sv.r6(stats), indent=2, default=str), encoding="utf-8")
    log(json.dumps(sv.r6(stats), indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
