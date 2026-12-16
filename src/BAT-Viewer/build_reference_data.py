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
import io
import json
import re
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


RAW = DATA / "raw"
# Region codes of the EUNIS 2022 descriptions -> MSFD region names used by site_viewer.py
EUNIS_DESC_REGION = {"BAL": "Baltic Sea", "BLK": "Black Sea", "MED": "Mediterranean Sea",
                     "ATL": "North-east Atlantic Ocean"}
# JRC MSFD-NIS file stems -> MSFD region / subregion names used by site_viewer.py
JRC_AREA = {"GreaterNorthSea": "Greater North Sea", "BalticSea": "Baltic Sea", "CelticSeas": "Celtic Seas",
            "BayofBiscay": "Bay of Biscay and the Iberian Coast", "Macaronesia": "Macaronesia",
            "WesternMediterranean": "Western Mediterranean Sea", "AdriaticSea": "Adriatic Sea",
            "IonianCentral": "Ionian Sea and the Central Mediterranean Sea",
            "Aegean-Levantine": "Aegean-Levantine Sea", "BlackSea": "Black Sea"}
SP_SUFFIX = re.compile(r"\s+(spp?\.?|sp\.?|indet\.?)$", re.I)


def clean_name(name: str, prev_genus: str = "") -> str:
    """Taxon name as printed -> a name WoRMS can match: drop 'spp.'/'sp.', expand 'F. serratus' with the genus of
    the previous item in the same block, keep 'Genus species' or a single genus."""
    n = re.sub(r"\s+", " ", str(name)).strip().strip(".;,")
    n = SP_SUFFIX.sub("", n).strip()
    m = re.match(r"^([A-Z])\.\s*([a-z][\w-]+)", n)
    if m and prev_genus and prev_genus[0] == m.group(1):
        n = f"{prev_genus} {m.group(2)}"
    parts = n.split(" ")
    if len(parts) >= 2 and parts[1][:1].islower():
        return f"{parts[0]} {parts[1]}"
    return parts[0] if parts and parts[0][:1].isupper() else ""


def resolve_names(worms: sv.Worms, names) -> dict:
    """name -> (accepted AphiaID, accepted name, rank) via exact WoRMS matches; unmatched names are left out."""
    names = sorted({n for n in names if n})
    got = worms.match_names(names)
    acc = {}
    for n, m in got.items():
        if m and m.get("valid_AphiaID"):
            acc[n] = int(m["valid_AphiaID"])
    recs = worms.records(list(acc.values()))
    out = {}
    for n, a in acc.items():
        r = recs.get(str(a)) or {}
        out[n] = (a, r.get("scientificname") or n, str(r.get("rank", "")).lower())
    return out


def build_characteristic(worms: sv.Worms) -> dict:
    """Merged characteristic / key species per EUNIS code (PLAN.md 3.5.1; decision D: all sources).

    Sources: BAT-LIST key species of protected habitat types (HD Annex I, Barcelona); the explicit "Characteristic
    species" sections of the EUNIS 2022 marine descriptions (EEA; Baltic ones from HELCOM HUB); the species named in
    the OSPAR habitat definitions (EUNIS 2004 -> 2022 via the EEA crosswalk, many-to-many). One row per EUNIS code,
    accepted AphiaID and region; names WoRMS cannot match exactly go to characteristic_unmatched.csv."""
    rows = []
    h = pd.read_csv(DATA / "eu_protected_marine_habitats.csv", dtype=str)
    for r in h.itertuples():
        if not isinstance(r.eunis_codes, str) or not isinstance(r.key_species_aphiaids, str):
            continue
        for code in [c.strip() for c in r.eunis_codes.split(";") if c.strip()]:
            for a in [x.strip() for x in r.key_species_aphiaids.split(";") if x.strip().isdigit()]:
                rows.append({"eunis_code": code, "aphiaid": int(a), "name": None, "role": "key",
                             "source": f"BAT-LIST key species ({r.framework} {r.habitat_id})",
                             "region": FRAMEWORK_REGION.get(r.framework, "all")})
    named = []
    e = pd.read_csv(RAW / "eunis2022_characteristic_species.tsv", sep="\t", comment="#", dtype=str)
    e = e[e["looks_like_taxon_name"].str.lower() == "true"]
    prev = {}
    for r in e.itertuples():
        n = clean_name(r.species_name_as_printed, prev.get(r.eunis_code, ""))
        if n:
            prev[r.eunis_code] = n.split(" ")[0]
        named.append({"eunis_code": r.eunis_code, "name": n, "printed": r.species_name_as_printed,
                      "role": "characteristic", "source": "EUNIS 2022 description",
                      "region": EUNIS_DESC_REGION.get(str(r.region), "all")})
    o = pd.read_csv(RAW / "ospar_habitat_species.tsv", sep="\t", comment="#", dtype=str)
    for r in o.itertuples():
        for code in str(r.eunis2022_codes_via_EEA_crosswalk).split("|"):
            if code.strip() and code.strip().lower() != "nan":
                named.append({"eunis_code": code.strip(), "name": clean_name(r.species_name_as_printed),
                              "printed": r.species_name_as_printed, "role": "typical",
                              "source": f"OSPAR habitat definition ({r.ospar_habitat})",
                              "region": "North-east Atlantic Ocean"})
    nm = pd.DataFrame(named)
    resolved = resolve_names(worms, nm["name"].unique())
    nm["aphiaid"] = nm["name"].map(lambda n: resolved.get(n, (None,))[0])
    unmatched = nm[nm["aphiaid"].isna()][["eunis_code", "printed", "name", "source", "region"]]
    unmatched.to_csv(DATA / "characteristic_unmatched.csv", index=False)
    rows += nm[nm["aphiaid"].notna()][["eunis_code", "aphiaid", "name", "role", "source", "region"]].to_dict("records")
    raw = pd.DataFrame(rows).rename(columns={"name": "scientific_name"})
    raw["aphiaid"] = raw["aphiaid"].astype(int)
    raw["rank"] = None
    recs = worms.records(raw["aphiaid"].unique())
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
            "species": int(merged["aphiaid"].nunique()), "by_region": merged["region"].value_counts().to_dict(),
            "by_source": {k: int(v) for k, v in raw["source"].str.split(" \\(").str[0].value_counts().items()},
            "unmatched_names": len(unmatched)}


def build_nrr(worms: sv.Worms) -> dict:
    """Nature Restoration Regulation (EU) 2024/1991: Annex II marine habitat groups (EUNIS 2022 codes) and Annex III
    marine species, from the transcription in raw/ (Publications Office text, 2026-12-16)."""
    a2 = pd.read_csv(RAW / "nrr_annex2_marine.tsv", sep="\t", comment="#", dtype=str)
    g = a2["group"].str.extract(r"^(\d+):\s*(.+)$")
    a2 = a2.assign(group_no=g[0].astype(int), group=g[1].str.strip())
    a2 = a2.rename(columns={"eunis_name_as_printed": "eunis_name", "region_if_any": "region",
                            "annex_I_habitats_as_printed": "annex1"})
    a2[["group_no", "group", "eunis_code", "eunis_name", "region", "annex1"]].to_csv(sv.NRR_GROUPS_CSV, index=False)
    a3 = pd.read_csv(RAW / "nrr_annex3_marine_species.tsv", sep="\t", comment="#", dtype=str)
    a3["name"] = a3["scientific_name_as_printed"].map(clean_name)
    res = resolve_names(worms, a3["name"])
    a3["aphiaid"] = a3["name"].map(lambda n: res.get(n, (None,))[0])
    a3["accepted_name"] = a3["name"].map(lambda n: res.get(n, (None, None))[1])
    a3["rank"] = a3["name"].map(lambda n: res.get(n, (None, None, ""))[2])
    a3.rename(columns={"scientific_name_as_printed": "scientific_name", "group": "annex_item",
                       "common_name_as_printed": "common_name"})[
        ["scientific_name", "accepted_name", "aphiaid", "rank", "common_name", "annex_item"]].to_csv(
        sv.NRR_SPECIES_CSV, index=False)
    return {"annex2_rows": len(a2), "groups": a2.groupby("group_no")["group"].first().to_dict(),
            "annex3_species": len(a3), "annex3_with_aphiaid": int(a3["aphiaid"].notna().sum())}


def build_red_lists() -> dict:
    """European Red List of Habitats (marine; EEA EUNIS 2022 crosswalk with status) and European Red Lists of
    species 2006-2017 (EEA; compact extract)."""
    h = pd.read_csv(RAW / "rlh_marine_eunis2022_crosswalk_with_status.tsv", sep="\t", dtype=str)
    h = h.rename(columns={"Code": "eunis_code", "Name": "eunis_name", "Red List relationship": "relationship",
                          "Red List code (for EEA publication)": "rl_code", "Red List name": "rl_name",
                          "RL status EU 28": "eu28", "RL status EU28+": "eu28plus"})
    h[["sea", "eunis_code", "eunis_name", "relationship", "rl_code", "rl_name", "eu28", "eu28plus"]].to_csv(
        sv.RL_HABITATS_CSV, index=False)
    sp = pd.read_csv(RAW / "european_red_list_species_2017_compact.csv", dtype=str)
    sp = sp.rename(columns={"scientificName": "scientific_name", "speciesGroup": "species_group",
                            "taxonomicRankClass": "class", "taxonomicRankFamily": "family",
                            "europeanRegionalRedListCategory": "europe_category",
                            "euRegionalRedListCategory": "eu_category", "populationTrend": "population_trend",
                            "endemicToEurope": "endemic_europe"})
    # birds have no scientificName in this release: build it from the genus and species columns
    built = (sp["taxonomicRankGenus"].fillna("").str.capitalize() + " " + sp["taxonomicRankSpecies"].fillna("")).str.strip()
    sp["scientific_name"] = sp["scientific_name"].fillna(built)
    sp["name"] = sp["scientific_name"].map(lambda n: sv.binomial(n) or n)
    sp[["name", "scientific_name", "species_group", "class", "family", "europe_category", "eu_category",
        "population_trend", "endemic_europe"]].to_csv(sv.RL_SPECIES_CSV, index=False)
    return {"habitat_rows": len(h), "habitat_eunis_codes": int(h["eunis_code"].nunique()), "species": len(sp),
            "species_groups": sp["species_group"].value_counts().to_dict()}


def build_nis_baselines() -> dict:
    """JRC MSFD-NIS lists per MSFD subregion (2023 updates) and the EASIN marine catalogue; used as extra columns of
    the NIS table (decision G: all WRiMS 'Alien' records are kept, these do not filter)."""
    j = pd.read_csv(RAW / "jrc_msfd_nis_subregions_combined.tsv", sep="\t", dtype=str)
    j["msfd_area"] = j["msfd_subregion_file"].map(JRC_AREA).fillna(j["msfd_subregion_file"])
    j["name"] = j["species_name_as_printed"].map(lambda n: sv.binomial(n) or str(n).strip())
    j[["name", "species_name_as_printed", "status", "msfd_area", "year", "country", "source_file"]].to_csv(
        sv.NIS_JRC_CSV, index=False)
    e = pd.read_csv(RAW / "easin_marine_catalogue.tsv", sep="\t", dtype=str)
    e["name_clean"] = e["name"].map(lambda n: sv.binomial(n) or str(n).strip())
    e.to_csv(sv.EASIN_CSV, index=False)
    return {"jrc_rows": len(j), "jrc_areas": j["msfd_area"].value_counts().to_dict(),
            "jrc_status": j["status"].value_counts().to_dict(), "easin_species": len(e)}


# Natura 2000 country prefix -> bundled Marine Regions EEZ files (BAT-SDM_MPAEU/data/aoi/eez)
EEZ_FILES = {"BE": ["bel"], "BG": ["bgr"], "CY": ["cyp"], "DE": ["deu"], "DK": ["dnk"], "EE": ["est"],
             "ES": ["esp", "esp_canarias"], "FI": ["fin"], "FR": ["fra"], "GR": ["grc"], "HR": ["hrv"], "IE": ["irl"],
             "IT": ["ita"], "LT": ["ltu"], "LV": ["lva"], "MT": ["mlt"], "NL": ["nld"], "PL": ["pol"],
             "PT": ["prt", "prt_azores", "prt_madeira"], "RO": ["rou"], "SE": ["swe"], "SI": ["svn"]}
N2K_WFS_LAYER = "emodnet:natura2000areas"


def build_national_areas() -> dict:
    """Per Member State: EEZ area and the area of its marine Natura 2000 network (union of all sites with any marine
    part, clipped to the EEZ, so overlapping SPA/SCI sites count once). Context for the 30 % target (gbf module)."""
    from shapely import make_valid
    from shapely.geometry import shape
    from shapely.ops import unary_union
    rows = []
    for ms, files in EEZ_FILES.items():
        eez = unary_union([sv.read_geojson_geom(SDM_AOI / "eez" / f"eez_{f}.geojson") for f in files])
        eez_ea = make_valid(sv.to_ea(eez))   # projection can make rings invalid
        q = {"service": "WFS", "version": "2.0.0", "request": "GetFeature", "typeNames": N2K_WFS_LAYER,
             "outputFormat": "application/json", "srsName": sv.WGS84, "propertyName": "sitecode,the_geom",
             "CQL_FILTER": f"mar_perc > 0 AND ms='{ms}'"}
        gj = sv.http_json(sv.N2K_WFS, q, timeout=300)
        geoms = []
        for f in gj.get("features", []):
            if f.get("geometry"):
                g = shape(f["geometry"])
                geoms.append(g if g.is_valid else make_valid(g))
        n2k = make_valid(sv.to_ea(unary_union(geoms))) if geoms else None
        marine = n2k.intersection(eez_ea).area / 1e6 if n2k is not None else 0.0
        rows.append({"country": ms, "eez_km2": round(eez_ea.area / 1e6, 1), "n2k_marine_km2": round(marine, 1),
                     "n2k_marine_share_pct": round(100 * marine / (eez_ea.area / 1e6), 2),
                     "n2k_sites_with_marine_part": len(geoms)})
        log(f"  {ms}: {len(geoms)} sites, {marine:,.0f} km2 of {eez_ea.area / 1e6:,.0f} km2 EEZ")
    df = pd.DataFrame(rows)
    df.to_csv(sv.NATIONAL_AREAS_CSV, index=False)
    return {"countries": len(df), "eu_n2k_marine_share_pct": round(100 * df["n2k_marine_km2"].sum() /
                                                                   df["eez_km2"].sum(), 2)}


# Natura 2000 Standard Data Forms (EEA tabular release). EEA services returned HTTP 503 on 2026-12-16, so the end-2023
# SPECIES table comes from the Internet Archive copy of the EEA's own download; HABITATS is read when its URL works.
SDF_SPECIES_URLS = [
    "http://web.archive.org/web/20260926165152id_/https://sdi.eea.europa.eu/datashare/s/9k9273NTdWo89KW/download"
    "?path=%2FCSV%20files&files=Natura2000_end2023_SPECIES.csv",
]
SDF_HABITATS_URLS = [
    "https://sdi.eea.europa.eu/datashare/s/9k9273NTdWo89KW/download?path=%2FCSV%20files"
    "&files=Natura2000_end2023_HABITATS.csv",
]
SDF_SPECIES_COLS = ["SITECODE", "SPECIESCODE", "SPECIESNAME", "SPGROUP", "NONPRESENCEINSITE", "POPULATION_TYPE",
                    "LOWERBOUND", "UPPERBOUND", "COUNTING_UNIT", "ABUNDANCE_CATEGORY", "DATAQUALITY", "POPULATION",
                    "CONSERVATION", "ISOLATION", "GLOBAL"]
SDF_HABITATS_COLS = ["SITECODE", "HABITATCODE", "DESCRIPTION", "NON_PRESENCE_IN_SITE", "COVER_HA", "REPRESENTATIVITY",
                     "RELSURFACE", "CONSERVATION", "GLOBAL", "DATAQUALITY"]


def _first_csv(urls, timeout):
    for u in urls:
        try:
            b = sv.http_get(u, timeout=timeout, retries=2)
            return u, pd.read_csv(io.BytesIO(b), dtype=str, encoding="utf-8-sig", low_memory=False)
        except Exception as exc:  # noqa: BLE001 - each source is optional
            log(f"  not available: {u[:110]} ({exc})")
    return None, None


def build_sdf() -> dict:
    """Standard Data Form rows (species, habitats) for the sites of the bundled catalogue."""
    sites = set(pd.read_csv(sv.SITES_CSV, dtype=str)["site_code"])
    out = {}
    for kind, urls, cols, path in (("species", SDF_SPECIES_URLS, SDF_SPECIES_COLS, sv.SDF_SPECIES_CSV),
                                   ("habitats", SDF_HABITATS_URLS, SDF_HABITATS_COLS, sv.SDF_HABITATS_CSV)):
        url, df = _first_csv(urls, 600)
        if df is None:
            out[kind] = "not available (EEA services unavailable); the module reports this table as pending"
            continue
        df = df[df["SITECODE"].isin(sites)]
        df[[c for c in cols if c in df.columns]].to_csv(path, index=False)
        out[kind] = {"rows": len(df), "sites": int(df["SITECODE"].nunique()), "url": url}
    return out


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
| `characteristic_species.csv` | Merged characteristic / key species: {stats['characteristic']['merged_rows']} rows, {stats['characteristic']['eunis_codes']} EUNIS codes, {stats['characteristic']['species']} species; by region {stats['characteristic']['by_region']} | EUNIS 2022 descriptions (EEA; `raw/eunis2022_characteristic_species.tsv`), OSPAR Agreement 2008-07 rev. 2021 (`raw/ospar_habitat_species.tsv`) and BAT-LIST key species, resolved to accepted WoRMS AphiaIDs and merged without duplicates (PLAN.md 3.5.1) | CC BY 4.0 (EEA); OSPAR; see BAT-LIST |
| `nrr_habitat_groups.csv`, `nrr_annex3_species.csv` | Nature Restoration Regulation (EU) 2024/1991: {(stats.get('nrr') or dict()).get('annex2_rows', '?')} Annex II rows (7 marine habitat groups x 4 regions, EUNIS 2022 codes) and {(stats.get('nrr') or dict()).get('annex3_species', '?')} Annex III marine species with WoRMS AphiaIDs | Transcription of the Official Journal text (Publications Office cellar, retrieved 2026-12-16; EUR-Lex returned a bot challenge), `raw/nrr_*.tsv` | EUR-Lex reuse |
| `red_list_habitats_marine.csv` | European Red List of Habitats (marine) cross-walked to EUNIS 2022, with relationship type and EU28 / EU28+ categories | EEA "EUNIS marine habitat classification 2022 with crosswalks to Red List" (Internet Archive copy of the EEA file; EEA services returned 503 on 2026-12-16), `raw/rlh_*.tsv` | CC BY 4.0 |
| `red_list_species_europe.csv` | European Red Lists of species 2006-2017 ({(stats.get('red_lists') or dict()).get('species', '?')} taxa; birds named from genus + species) | EEA "European Red Lists of species" CSV (Internet Archive copy), compact extract `raw/european_red_list_species_2017_compact.csv` | CC BY 4.0 |
| `nis_baseline_jrc.csv`, `easin_marine.csv` | JRC MSFD-NIS lists per MSFD subregion (2023 updates; status non-indigenous / cryptogenic / ...) and the EASIN marine catalogue ({(stats.get('nis_baselines') or dict()).get('easin_species', '?')} species) | JRC open data `jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/MSFD-NIS/`; EASIN API `catxg/env/MAR` | CC BY 4.0 (JRC); EASIN terms |
| `characteristic_unmatched.csv` | Characteristic-species names WoRMS could not match exactly (for review) | derived | |
| `sdf_species.csv`, `sdf_habitats.csv` | Standard Data Form species (end-2023 release) for the bundled sites; habitat table when the EEA download works | EEA Natura 2000 tabular data (species table via the Internet Archive copy of the EEA download) | CC BY 4.0 (DG ENV) |
| `national_marine_areas.csv` | Per Member State: EEZ area and the area of the marine Natura 2000 network (union of all sites with a marine part, clipped to the EEZ) | Marine Regions EEZ v12 (bundled in BAT-SDM_MPAEU); EEA Natura 2000 via the EMODnet Human Activities WFS | CC BY 4.0 |
| `raw/` | The transcriptions and source extracts above, with their provenance in header comments | see each file | as above |
| `build_cache/worms.json` | WoRMS responses used by this build | WoRMS REST API | CC BY 4.0 |
| `sample/DE1123491/` | Offline sample: saved inputs of a real run (see its README) | OBIS, GBIF, EUSeaMap, WoRMS | per source |

**Characteristic species** now merge three sources (decision D): EUNIS 2022 habitat descriptions (Baltic ones
from HELCOM HUB), OSPAR habitat definitions (EUNIS 2004 codes cross-walked to 2022, many-to-many) and BAT-LIST key
species. **Pending EEA data** (services unavailable on 2026-12-16): Standard Data Form habitats, Art. 17 species and
habitat tables, WISE WFD. Rebuild with `python build_reference_data.py` once they are reachable.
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
    log("Nature Restoration Regulation ...")
    stats["nrr"] = build_nrr(worms)
    stats["red_lists"] = build_red_lists()
    stats["nis_baselines"] = build_nis_baselines()
    if not a.offline:
        log("Standard Data Forms ...")
        stats["sdf"] = build_sdf()
        log("national marine areas (EEZ, Natura 2000 network) ...")
        stats["national_areas"] = build_national_areas()
    worms.save()
    write_source_md(stats)
    (DATA / "build_log.json").write_text(json.dumps(sv.r6(stats), indent=2, default=str), encoding="utf-8")
    log(json.dumps(sv.r6(stats), indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
