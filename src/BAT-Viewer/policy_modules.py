"""BAT-Viewer policy modules and extra EMODnet / EEA layers (split out of site_viewer.py, PLAN.md section 7.2).

site_viewer.run() sets ``core`` to its own module before calling these functions, so this file uses the core helpers
(HTTP, projections, site, warnings) without importing site_viewer a second time.

Modules (PLAN.md section 2):
* hd_bd extras (MS26): Standard Data Form comparison, Art. 17 habitat context (EMODnet copy of the Art. 17 layers),
  EMODnet Annex I habitat maps (decision E: the main Annex I source where they exist), European Red List columns;
* ias extras (MS24): JRC MSFD-NIS baseline and EASIN columns on the NIS table (decision G: all WRiMS records kept);
* msfd extras (MS25): human-activity pressures overlapping the site (EMODnet Human Activities);
* wfd (MS25): coastal and transitional water bodies with their status;
* nrl (MS27): area per Nature Restoration Regulation Annex II habitat group, Annex III species;
* gbf (MS27): site-level indicators for the Kunming-Montreal GBF and the 30 % target;
* survey maps: EMODnet habitat maps from surveys, as a second habitat source with its agreement with EUSeaMap.
"""
from __future__ import annotations

import json
import re

import numpy as np
import pandas as pd

core = None   # set by site_viewer.run()
# Responses of the extra layers, keyed by request; saved with --save-sources (sources/extras.json) and read back with
# --sources-dir, so an offline re-run gives the same results.
EXTRAS = {}
OFFLINE = False


def cached_json(url, params, timeout):
    """GET JSON through the EXTRAS cache (offline: a missing key raises, so the caller records a warning)."""
    key = url + "?" + json.dumps(params, sort_keys=True)
    if key in EXTRAS:
        return EXTRAS[key]
    if OFFLINE:
        raise RuntimeError("not in the saved sources (offline run)")
    val = core.http_json(url, params, timeout=timeout, retries=2)
    EXTRAS[key] = val
    return val

# ---- settings -------------------------------------------------------------------------------------------------------
SH_WFS = "https://ows.emodnet-seabedhabitats.eu/geoserver/emodnet_view/wfs"
ML_WFS = "https://ows.emodnet-seabedhabitats.eu/geoserver/emodnet_view_maplibrary/wfs"
HA_WFS = "https://ows.emodnet-humanactivities.eu/wfs"
UBA_WFD = "https://datahub.uba.de/server/rest/services/Wa/WRRL/MapServer/5/query"   # German WFD water bodies
WEB_MERCATOR = "EPSG:3857"   # the EMODnet map-library box index answers only to bboxes in EPSG:3857 (checked 2026-12-16)
WFS_PAGE = 1000
MAX_MAPS = 12                # survey / Annex I maps read per site (largest overlap first)
# EMODnet map-library box indexes (one row per map: gui, map_type, sum_conf)
ANNEX1_INDEX = "emodnet_view:habitat_boxes_n2000"
SURVEY_INDEX = "emodnet_view:habitat_boxes_eunis_2019"
# Art. 17 habitat distribution layers with the Member-State conservation status (cs_ms), one per Annex I type
ART17_LAYER = "emodnet_view:art17_hab_{code}"
ART17_CODES = {"1110", "1120", "1130", "1140", "1150", "1160", "1170", "1180"}
# Habitat-specific layers -> Nature Restoration Regulation Annex II group number (evidence of mapped habitat)
NRR_EVIDENCE_LAYERS = {"emodnet_view:seagrass_eov_poly_2025": 1, "emodnet_view:macroalgae_eov_poly_2025": 2,
                       "emodnet_view:coralligenous_platforms_poly_2025": 5, "emodnet_view:livecoral_eov_poly_2025": 5}
OSPAR_POLY_LAYER = "emodnet_view:ospar2025_polygons"
# OSPAR threatened/declining habitats -> NRR Annex II group (only types that clearly belong to one group)
OSPAR_TO_NRR = {"Zostera beds": 1, "Cymodocea meadows": 1, "Kelp forests": 2, "Ostrea edulis beds": 3,
                "Modiolus modiolus beds": 3, "Intertidal Mytilus edulis beds on mixed and sandy sediments": 3,
                "Maerl beds": 4, "Lophelia pertusa reefs": 5, "Coral gardens": 5, "Deep-sea sponge aggregations": 5,
                "Oceanic ridges with hydrothermal vents/fields": 6}
# EMODnet Human Activities layers used as pressure context (MSFD D6, maritime spatial planning)
PRESSURE_LAYERS = {"emodnet:windfarmspoly": "Wind farms", "emodnet:aggregateareas": "Aggregate extraction areas",
                   "emodnet:dredgespoilpoly": "Dredge spoil dumping", "emodnet:dredging": "Dredging",
                   "emodnet:pipelines": "Pipelines", "emodnet:platforms": "Offshore platforms",
                   "emodnet:munitionspoly": "Munition dump sites"}
NAME_FIELDS = ("name", "sitename", "site_name", "status", "material", "site_type", "power_mw")
# WFD status codes (UBA *_I fields, WISE codes 1-5)
ECO_STATUS = {1: "high", 2: "good", 3: "moderate", 4: "poor", 5: "bad", 6: "not assessed"}
CHEM_STATUS = {2: "good", 5: "not good", 6: "not assessed"}
WFD_CATEGORY = {"Küstengewässer": "coastal", "Übergangsgewässer": "transitional"}
NRR_REGION = {"North-east Atlantic Ocean": "Atlantic", "Baltic Sea": "Baltic Sea", "Mediterranean Sea": "Mediterranean Sea",
              "Black Sea": "Black Sea"}
THREATENED = {"CR", "EN", "VU"}
# Country names used by the EMODnet Art. 17 layers -> Natura 2000 country prefix
COUNTRY_CODE = {"BELGIUM": "BE", "BULGARIA": "BG", "CYPRUS": "CY", "GERMANY": "DE", "DENMARK": "DK", "ESTONIA": "EE",
                "SPAIN": "ES", "FINLAND": "FI", "FRANCE": "FR", "GREECE": "GR", "CROATIA": "HR", "IRELAND": "IE",
                "ITALY": "IT", "LITHUANIA": "LT", "LATVIA": "LV", "MALTA": "MT", "NETHERLANDS": "NL", "POLAND": "PL",
                "PORTUGAL": "PT", "ROMANIA": "RO", "SWEDEN": "SE", "SLOVENIA": "SI", "UNITED KINGDOM": "UK"}
RL_ORDER = ["CO", "CR", "EN", "VU", "NT", "LC", "DD", "NE", "NA"]   # habitat and species Red List categories


# =====================================================================================================================
# WFS helpers
# =====================================================================================================================
def wfs_features(url, layer, bbox, srs, timeout, warnings, label, max_features=50_000):
    """All features of a WFS 2.0 layer in a bbox. None (and a warning) on failure.

    The first request has no paging parameters: several EMODnet layers have no primary key and refuse paging
    ("Cannot do natural order without a primary key", checked 2026-12-16). Only when the server reports more matches
    than it returned are further pages requested; if paging is refused the features received so far are kept and a
    warning says the layer may be incomplete."""
    base = {"service": "WFS", "version": "2.0.0", "request": "GetFeature", "typeNames": layer,
            "outputFormat": "application/json", "srsName": core.WGS84,
            "bbox": ",".join(f"{v:.6f}" for v in bbox) + f",{srs}"}
    try:
        gj = cached_json(url, base, timeout) or {}
    except Exception as exc:  # noqa: BLE001 - every extra layer is optional
        warnings.append(f"{label}: {layer} unavailable ({str(exc)[:160]})")
        core.LOG.warning(warnings[-1])
        return None
    feats = list(gj.get("features", []))
    matched = gj.get("numberMatched")
    if not (isinstance(matched, int) and matched > len(feats)):
        return feats
    byid, start = {}, 0
    try:
        while start < min(matched, max_features):
            page = cached_json(url, {**base, "count": WFS_PAGE, "startIndex": start}, timeout) or {}
            got = page.get("features", [])
            for k, f in enumerate(got):
                byid.setdefault(f.get("id") or f"{start}_{k}", f)
            start += len(got)
            if not got:
                break
        return list(byid.values())
    except Exception as exc:  # noqa: BLE001
        warnings.append(f"{label}: {layer} returned {len(feats)} of {matched} features and refused paging "
                        f"({str(exc)[:100]}); the layer may be incomplete")
        core.LOG.warning(warnings[-1])
        return feats


def bbox3857(site):
    tf = core.transformer(core.WGS84, WEB_MERCATOR)
    x0, y0, x1, y1 = site.geom.bounds
    a, b = tf.transform(x0, y0)
    c, d = tf.transform(x1, y1)
    return (a, b, c, d)


def clip_features(feats, site):
    """GeoJSON features -> [(geometry clipped to the site in EPSG:3035, properties)] (empty parts dropped)."""
    from shapely import make_valid
    from shapely.geometry import shape
    out = []
    for f in feats or []:
        if not f.get("geometry"):
            continue
        g = shape(f["geometry"])
        if not g.is_valid:
            g = make_valid(g)
        g = core.to_ea(g)
        if not g.is_valid:
            g = make_valid(g)
        if not g.intersects(site.geom_ea):
            continue
        piece = g.intersection(site.geom_ea)
        if not piece.is_empty:
            out.append((piece, f.get("properties") or {}))
    return out


def area_union(geoms) -> float:
    """Area (km²) of the union of polygonal geometries (overlaps counted once)."""
    from shapely.ops import unary_union
    polys = [g for g in geoms if g.geom_type in ("Polygon", "MultiPolygon", "GeometryCollection")]
    return unary_union(polys).area / 1e6 if polys else 0.0


def maplibrary(index_layer, site, args, warnings, label):
    """EMODnet map-library maps overlapping the site: box index (EPSG:3857 bbox) -> per-map layers (EPSG:4326)."""
    idx = wfs_features(SH_WFS, index_layer, bbox3857(site), WEB_MERCATOR, args.timeout, warnings, label)
    if idx is None:
        return None, []
    maps = []
    for f in idx:
        p = f.get("properties") or {}
        gui = str(p.get("gui") or "").strip().lower()
        if gui and gui not in [m["gui"] for m in maps]:
            maps.append({"gui": gui, "map_type": p.get("map_type"), "sum_conf": p.get("sum_conf")})
    maps = maps[:MAX_MAPS]
    pieces = []
    for m in maps:
        feats = wfs_features(ML_WFS, f"emodnet_view_maplibrary:{m['gui']}", site.geom.bounds, core.WGS84,
                             args.timeout, warnings, label)
        for g, p in clip_features(feats, site):
            pieces.append((g, {**p, "_gui": m["gui"]}))
    return maps, pieces


# =====================================================================================================================
# Annex I maps and Art. 17 context (hd_bd, decision E)
# =====================================================================================================================
def _annex_code(p):
    for k in ("annexi", "annex_i", "annex1", "hab_type"):
        v = str(p.get(k) or "").strip()
        m = re.match(r"^(\d{4})", v)
        if m:
            return m.group(1)
    return None


def _confidence(p):
    c = str(p.get("confidence") or p.get("text_conf") or "").strip()
    if c:
        return c
    sc = p.get("sum_conf")
    return f"score {sc}" if sc not in (None, "") else "unknown"


def annex1_maps(site, args, warnings, meta):
    """EMODnet Annex I habitat maps clipped to the site: area per Annex I type (overlaps between maps counted once),
    area with 'High' confidence, maps used. Returns (table, pieces for the map layer)."""
    maps, pieces = maplibrary(ANNEX1_INDEX, site, args, warnings, "Annex I maps")
    meta["annex1_maps"] = {"source": "EMODnet Seabed Habitats map library (Annex I maps)", "index": ANNEX1_INDEX,
                           "maps": [m["gui"] for m in maps or []], "licence": "per map (owners keep ownership)"}
    rows, keep = [], []
    by = {}
    for g, p in pieces:
        code = _annex_code(p)
        if not code:
            continue
        keep.append((g, {"code": code, "confidence": _confidence(p), "map": p["_gui"]}))
        by.setdefault(code, []).append((g, _confidence(p), p["_gui"]))
    for code, items in sorted(by.items()):
        rows.append({"code": code, "area_mapped_km2": area_union([g for g, _, _ in items]),
                     "area_high_km2": area_union([g for g, c, _ in items if c.lower() == "high"]),
                     "confidence": ";".join(sorted({c for _, c, _ in items})),
                     "maps": ";".join(sorted({m for _, _, m in items})), "n_polygons": len(items)})
    return pd.DataFrame(rows, columns=["code", "area_mapped_km2", "area_high_km2", "confidence", "maps",
                                       "n_polygons"]), keep


def merge_annex1(a1: pd.DataFrame, maps: pd.DataFrame, annex: pd.DataFrame) -> pd.DataFrame:
    """Annex I types table with both sources; decision E: the mapped area is the main figure where a map exists."""
    names = dict(zip(annex["code"].astype(str), annex["name"]))
    prio = dict(zip(annex["code"].astype(str), annex["priority"].astype(str).str.lower().eq("true")))
    a = a1.copy()
    for c in ("area_mapped_km2", "area_high_km2"):
        a[c] = 0.0
    a["map_confidence"] = ""
    a["maps"] = ""
    if len(maps):
        m = maps.set_index("code")
        for code in m.index:
            if code not in set(a["code"]):
                a = pd.concat([a, pd.DataFrame([{"code": code, "habitat": names.get(code, ""),
                                                 "priority": prio.get(code, False), "area_single_km2": 0.0,
                                                 "area_max_km2": 0.0, "share_max_pct": 0.0, "eunis": "",
                                                 "match": "map only", "not_inferable": ""}])], ignore_index=True)
        a["area_mapped_km2"] = a["code"].map(m["area_mapped_km2"]).fillna(0.0)
        a["area_high_km2"] = a["code"].map(m["area_high_km2"]).fillna(0.0)
        a["map_confidence"] = a["code"].map(m["confidence"]).fillna("")
        a["maps"] = a["code"].map(m["maps"]).fillna("")
    a["main_source"] = np.where(a["area_mapped_km2"] > 0, "EMODnet Annex I map", "EUNIS crosswalk")
    return a.sort_values("code").reset_index(drop=True)


def art17_habitats(codes, site, regions, args, warnings, meta):
    """Member-State conservation status of Annex I types from the EMODnet copy of the Art. 17 habitat layers."""
    rows = []
    for code in sorted(set(codes) & ART17_CODES):
        feats = wfs_features(SH_WFS, ART17_LAYER.format(code=code), site.geom.bounds, core.WGS84, args.timeout,
                             warnings, "Art. 17 habitat layer")
        for f in feats or []:
            p = f.get("properties") or {}
            ms = str(p.get("ms") or p.get("country_code") or "").strip().upper()
            iso = ms if len(ms) == 2 else COUNTRY_CODE.get(ms, "")
            rows.append({"code": code, "habitat": p.get("habitat_description"), "member_state": iso or ms,
                         "region": p.get("region"), "status_ms": p.get("cs_ms"), "site_country": iso == site.country})
    meta["art17_habitats"] = {"source": "EMODnet Seabed Habitats copy of the Habitats Directive Art. 17 habitat "
                                        "distribution with Member-State conservation status",
                              "layers": ART17_LAYER, "licence": "see EEA / EMODnet metadata"}
    df = pd.DataFrame(rows, columns=["code", "habitat", "member_state", "region", "status_ms", "site_country"])
    return df.drop_duplicates().sort_values(["site_country", "code"], ascending=[False, True]).reset_index(drop=True)


# =====================================================================================================================
# Standard Data Form comparison (hd_bd)
# =====================================================================================================================
def sdf_comparison(site, inv, cons, a1_types):
    """Species (and habitats, when the table is bundled) reported in the site's Standard Data Form vs recorded."""
    out = {}
    if core.SDF_SPECIES_CSV.exists():
        s = pd.read_csv(core.SDF_SPECIES_CSV, dtype=str)
        s = s[s["SITECODE"] == site.code].copy()
        s["name"] = s["SPECIESNAME"].map(lambda n: core.binomial(n) or str(n).strip())
        rec_names = {str(n).lower(): r for n, r in zip(inv["species"], inv.itertuples())}
        rows = []
        for r in s.itertuples():
            hit = rec_names.get(str(r.name).lower())
            rows.append({"species": r.name, "sdf_code": r.SPECIESCODE, "group": r.SPGROUP,
                         "population_type": r.POPULATION_TYPE, "population_grade": r.POPULATION,
                         "data_quality": r.DATAQUALITY, "abundance": r.ABUNDANCE_CATEGORY,
                         "status": "reported and recorded" if hit is not None else "reported, not recorded",
                         "records": int(hit.records) if hit is not None else 0,
                         "last_year": int(hit.last_year) if hit is not None else None})
        reported = {str(n).lower() for n in s["name"]}
        # recorded, not reported: species of the annexes that an SDF lists (HD Annex II, BD Annex I)
        for r in cons.itertuples():
            annex2 = "II" in str(getattr(r, "hd_annex", "")).split(";")
            bd1 = str(getattr(r, "bd_annex_i", "")).strip().lower() in ("true", "yes", "1", "i")
            if (annex2 or bd1) and str(r.species).lower() not in reported:
                rows.append({"species": r.species, "sdf_code": "", "group": "", "population_type": "",
                             "population_grade": "", "data_quality": "", "abundance": "",
                             "status": "recorded, not reported", "records": int(r.records),
                             "last_year": int(r.last_year)})
        out["sdf_species"] = pd.DataFrame(rows)
    if core.SDF_HABITATS_CSV.exists():
        h = pd.read_csv(core.SDF_HABITATS_CSV, dtype=str)
        h = h[h["SITECODE"] == site.code]
        cand = set(a1_types["code"]) if len(a1_types) else set()
        rows = [{"code": r.HABITATCODE, "habitat": r.DESCRIPTION, "cover_ha": r.COVER_HA,
                 "representativity": r.REPRESENTATIVITY, "conservation": r.CONSERVATION,
                 "status": "reported, candidate or mapped" if r.HABITATCODE in cand else "reported, not inferred"}
                for r in h.itertuples()]
        rows += [{"code": c, "habitat": "", "cover_ha": "", "representativity": "", "conservation": "",
                  "status": "candidate or mapped, not reported"} for c in sorted(cand - set(h["HABITATCODE"]))]
        out["sdf_habitats"] = pd.DataFrame(rows)
    return out


# =====================================================================================================================
# Red Lists and NIS baselines (columns on existing tables)
# =====================================================================================================================
def red_list_species(inv: pd.DataFrame) -> pd.Series:
    """European Red List category (European region) per inventory species, by name ('' when not assessed)."""
    if not core.RL_SPECIES_CSV.exists() or inv.empty:
        return pd.Series("", index=inv.index)
    rl = pd.read_csv(core.RL_SPECIES_CSV, dtype=str)
    cat = dict(zip(rl["name"].str.lower(), rl["europe_category"].fillna("")))
    return inv["species"].map(lambda n: cat.get(str(n).lower(), "")).fillna("")


def red_list_habitats(hab: pd.DataFrame) -> pd.DataFrame:
    """Worst EU28+ Red List category of the Red List habitats cross-walked to each EUNIS class (exact code)."""
    if not core.RL_HABITATS_CSV.exists():
        return hab.assign(rl_eu28plus="", rl_habitats="")
    rl = pd.read_csv(core.RL_HABITATS_CSV, dtype=str)

    def worst(cats):
        cats = [c for c in cats if isinstance(c, str) and c in RL_ORDER]
        return min(cats, key=RL_ORDER.index) if cats else ""
    g = rl.groupby("eunis_code")
    w = g["eu28plus"].agg(lambda s: worst(list(s)))
    n = g["rl_code"].agg(lambda s: ";".join(sorted(set(s.dropna()))))
    return hab.assign(rl_eu28plus=hab["code"].map(w).fillna(""), rl_habitats=hab["code"].map(n).fillna(""))


def nis_baselines(nis: pd.DataFrame, regions: dict, country: str) -> pd.DataFrame:
    """Add JRC MSFD-NIS status for the site's (sub)region and EASIN status / first EU introduction (decision G:
    columns only, nothing is filtered)."""
    if nis.empty:
        return nis.assign(jrc_status=pd.Series(dtype=str), easin_status=pd.Series(dtype=str),
                          easin_first_eu=pd.Series(dtype=str))
    out = nis.copy()
    if core.NIS_JRC_CSV.exists():
        j = pd.read_csv(core.NIS_JRC_CSV, dtype=str)
        areas = {regions.get("msfd_subregion") or "", regions.get("msfd_region") or ""} - {""}
        j = j[j["msfd_area"].isin(areas)]
        st = j.groupby(j["name"].str.lower())["status"].agg(lambda s: ";".join(sorted(set(s.dropna()))))
        out["jrc_status"] = out["species"].str.lower().map(st).fillna("not listed")
    if core.EASIN_CSV.exists():
        e = pd.read_csv(core.EASIN_CSV, dtype=str)
        e = e.drop_duplicates("name_clean").set_index(e.drop_duplicates("name_clean")["name_clean"].str.lower())
        out["easin_status"] = out["species"].str.lower().map(e["status"]).fillna("not listed")
        out["easin_first_eu"] = out["species"].str.lower().map(e["first_introductions_eu"]).fillna("")
    return out


# =====================================================================================================================
# Pressures (msfd context)
# =====================================================================================================================
def pressures(site, args, warnings, meta):
    """Human-activity features of EMODnet Human Activities that overlap the site: count, area or length."""
    rows = []
    for layer, label in PRESSURE_LAYERS.items():
        feats = wfs_features(HA_WFS, layer, site.geom.bounds, core.WGS84, args.timeout, warnings, "Human Activities")
        if feats is None:
            continue
        clipped = clip_features(feats, site)
        if not clipped:
            continue
        geoms = [g for g, _ in clipped]
        kinds = {g.geom_type for g in geoms}
        area = area_union(geoms)
        length = sum(g.length for g in geoms if "Line" in g.geom_type) / 1000
        names = sorted({str(p.get(k)) for _, p in clipped for k in NAME_FIELDS[:2] if p.get(k)})[:8]
        rows.append({"pressure": label, "layer": layer, "features": len(clipped),
                     "area_km2": round(area, 3) if area else 0.0, "length_km": round(length, 2),
                     "share_pct": round(100 * area / site.area_km2, 2) if area else 0.0,
                     "examples": "; ".join(names), "geometry": "/".join(sorted(kinds))})
    meta["pressures"] = {"source": "EMODnet Human Activities WFS", "url": HA_WFS, "layers": list(PRESSURE_LAYERS),
                         "licence": "per layer (see EMODnet Human Activities)"}
    return pd.DataFrame(rows, columns=["pressure", "layer", "features", "area_km2", "length_km", "share_pct",
                                       "examples", "geometry"])


# =====================================================================================================================
# WFD (MS25)
# =====================================================================================================================
def wfd_module(site, args, warnings, meta) -> dict:
    """Coastal and transitional WFD water bodies overlapping the site, with ecological and chemical status.

    The EEA WISE services were unavailable when this was built (HTTP 503, 2026-12-16), so the only source wired in is
    the German federal service (UBA, WasserBLIcK/BfG, 2021 assessment of the 3rd RBMP cycle) for German sites. Other
    countries get an empty table and a 'pending' note until the EEA WISE source is added."""
    cols = ["water_body", "category", "overlap_km2", "share_of_site_pct", "ecological_status", "chemical_status",
            "benthic_invertebrates", "phytoplankton", "macrophytes_phytobenthos", "fish"]
    if site.country != "DE":
        meta["wfd"] = {"status": "pending: EEA WISE WFD source not yet available (EEA services returned 503 on "
                                  "2026-12-16); only German sites are served (UBA)"}
        return {"tables": {"wfd_water_bodies": pd.DataFrame(columns=cols)},
                "kpis": {"wfd_water_bodies": None}, "note": meta["wfd"]["status"]}
    x0, y0, x1, y1 = site.geom.bounds
    q = {"geometry": f"{x0},{y0},{x1},{y1}", "geometryType": "esriGeometryEnvelope", "inSR": "4326",
         "spatialRel": "esriSpatialRelIntersects", "outFields": "*", "returnGeometry": "true", "outSR": "4326",
         "f": "geojson"}
    try:
        gj = cached_json(UBA_WFD, q, args.timeout)
    except Exception as exc:  # noqa: BLE001
        warnings.append(f"WFD (UBA) unavailable ({str(exc)[:160]})")
        return {"tables": {"wfd_water_bodies": pd.DataFrame(columns=cols)}, "kpis": {"wfd_water_bodies": None}}
    meta["wfd"] = {"source": "Umweltbundesamt (UBA) WRRL map service, WasserBLIcK/BfG (2022), assessment 2021",
                   "url": UBA_WFD, "licence": "not stated by the service (check before redistribution)"}
    rows = []
    for g, p in clip_features((gj or {}).get("features", []), site):
        cat = WFD_CATEGORY.get(str(p.get("GEW_KAT")), None)
        if cat is None:
            continue
        ia = lambda k: int(p[k]) if p.get(k) not in (None, "") else None  # noqa: E731
        rows.append({"water_body": p.get("EU_CD"), "category": cat, "overlap_km2": round(g.area / 1e6, 3),
                     "share_of_site_pct": round(100 * g.area / 1e6 / site.area_km2, 2),
                     "ecological_status": ECO_STATUS.get(ia("ECO_GES_I"), ""),
                     "chemical_status": CHEM_STATUS.get(ia("CH_GES_I"), ""),
                     "benthic_invertebrates": ECO_STATUS.get(ia("ECO_MZ_I"), ""),
                     "phytoplankton": ECO_STATUS.get(ia("ECO_PP_I"), ""),
                     "macrophytes_phytobenthos": ECO_STATUS.get(ia("ECO_MPPB_I"), ""),
                     "fish": ECO_STATUS.get(ia("ECO_FISH_I"), "")})
    df = pd.DataFrame(rows, columns=cols).sort_values("overlap_km2", ascending=False)
    good = df["ecological_status"].isin(["high", "good"]).sum() if len(df) else 0
    return {"tables": {"wfd_water_bodies": df},
            "kpis": {"wfd_water_bodies": int(len(df)), "wfd_good_or_better": int(good)}}


# =====================================================================================================================
# Nature Restoration Regulation (MS27)
# =====================================================================================================================
def nrl_module(site, regions, hab, inv, args, warnings, meta) -> dict:
    """Area per Annex II habitat group from the EUSeaMap classes and from habitat-specific EMODnet maps, and the
    Annex III species recorded in the site."""
    groups = pd.read_csv(core.NRR_GROUPS_CSV, dtype=str)
    region = NRR_REGION.get(regions.get("msfd_region", ""), "")
    g = groups[groups["region"] == region]
    classes = hab[~hab["code"].isin(["unmapped", "unclassified"])]
    rows = []
    for (no, name), sub in g.groupby(["group_no", "group"]):
        codes = list(sub["eunis_code"])
        mapped = classes[classes["code"].map(lambda c: any(c.startswith(a) for a in codes))]
        possible = classes[classes["code"].map(lambda c: any(a.startswith(c) and a != c for a in codes))
                           & ~classes["code"].isin(mapped["code"])]
        rows.append({"group_no": int(no), "group": name, "area_eunis_km2": mapped["area_km2"].sum(),
                     "area_possible_km2": mapped["area_km2"].sum() + possible["area_km2"].sum(),
                     "eunis_classes": ";".join(mapped["code"]), "possible_classes": ";".join(possible["code"]),
                     "area_mapped_km2": 0.0, "mapped_sources": ""})
    df = pd.DataFrame(rows)
    # habitat-specific EMODnet maps as direct evidence (union per group, overlaps counted once)
    ev = {}
    for layer, no in NRR_EVIDENCE_LAYERS.items():
        feats = wfs_features(SH_WFS, layer, site.geom.bounds, core.WGS84, args.timeout, warnings, "NRR habitat maps")
        for gm, _ in clip_features(feats, site):
            ev.setdefault(no, []).append((gm, layer.split(":")[1]))
    feats = wfs_features(SH_WFS, OSPAR_POLY_LAYER, site.geom.bounds, core.WGS84, args.timeout, warnings,
                         "OSPAR habitats")
    ospar = []
    for gm, p in clip_features(feats, site):
        t = str(p.get("habtype") or "")
        ospar.append({"habitat": t, "status": p.get("habstatus"), "certainty": p.get("certainty"),
                      "area_km2": gm.area / 1e6})
        if t in OSPAR_TO_NRR:
            ev.setdefault(OSPAR_TO_NRR[t], []).append((gm, "OSPAR " + t))
    if len(df):
        df["area_mapped_km2"] = df["group_no"].map(lambda n: area_union([x for x, _ in ev.get(n, [])]))
        df["mapped_sources"] = df["group_no"].map(lambda n: ";".join(sorted({s for _, s in ev.get(n, [])})))
        df["share_pct"] = 100 * df[["area_eunis_km2", "area_mapped_km2"]].max(axis=1) / site.area_km2
    meta["nrl"] = {"annex": "Regulation (EU) 2024/1991 Annex II (marine groups) and Annex III",
                   "habitat_maps": list(NRR_EVIDENCE_LAYERS) + [OSPAR_POLY_LAYER], "region": region}
    sp = pd.read_csv(core.NRR_SPECIES_CSV, dtype={"aphiaid": "Int64"})
    rec = []
    inv_ids = dict(zip(inv["aphiaid"].astype("Int64"), inv.itertuples())) if len(inv) else {}
    for r in sp.itertuples():
        hits = []
        if str(r.rank) == "family":
            hits = [x for x in inv.itertuples() if str(getattr(x, "family", "")) == r.accepted_name]
        elif pd.notna(r.aphiaid) and r.aphiaid in inv_ids:
            hits = [inv_ids[r.aphiaid]]
        rec.append({"species": r.scientific_name, "accepted_name": r.accepted_name, "common_name": r.common_name,
                    "recorded": bool(hits), "records": int(sum(h.records for h in hits)),
                    "last_year": max((int(h.last_year) for h in hits), default=None)})
    species = pd.DataFrame(rec)
    kpis = {"nrl_groups_present": int(((df["area_eunis_km2"] > 0) | (df["area_mapped_km2"] > 0)).sum()) if len(df)
            else 0, "nrl_species_recorded": int(species["recorded"].sum()) if len(species) else 0}
    return {"tables": {"nrl_habitat_groups": df, "nrl_species": species,
                       "ospar_habitats": pd.DataFrame(ospar, columns=["habitat", "status", "certainty", "area_km2"])},
            "kpis": kpis}


# =====================================================================================================================
# Survey habitat maps (second habitat source, consensus with EUSeaMap)
# =====================================================================================================================
def survey_habitats(site, pieces_eusm, args, warnings, meta):
    """EMODnet habitat maps from surveys (EUNIS 2019 index): area per EUNIS code (level 3 at most) and the share of
    the survey-mapped area where EUSeaMap gives the same code or a finer one below it (agreement). Returns (table,
    kpis, layer pieces)."""
    maps, pieces = maplibrary(SURVEY_INDEX, site, args, warnings, "Survey habitat maps")
    meta["survey_maps"] = {"source": "EMODnet Seabed Habitats habitat maps from surveys (EUNIS 2019)",
                           "index": SURVEY_INDEX, "maps": [m["gui"] for m in maps or []],
                           "licence": "per map (owners keep ownership)"}
    from shapely.ops import unary_union
    from shapely.strtree import STRtree
    by, layer = {}, []
    for g, p in pieces:
        code = str(p.get("eunis_l3") or p.get("hab_type") or "").strip()
        m = re.match(r"^(M[A-H]\d{1,2})", code)
        if not m:
            continue
        l3 = m.group(1)[:4]          # EUNIS code at level 3 at most (some maps give level 2, e.g. MC4)
        by.setdefault(l3, []).append((g, p["_gui"], p.get("sum_conf")))
        layer.append((g, {"code": l3, "map": p["_gui"], "confidence": p.get("sum_conf")}))
    rows, agree_area, total = [], 0.0, 0.0
    tree = STRtree([d["geom"] for d in pieces_eusm]) if pieces_eusm else None
    for l3, items in sorted(by.items()):
        u = unary_union([g for g, _, _ in items])
        same = 0.0
        if tree is not None:
            for j in tree.query(u):
                if pieces_eusm[j]["code"].startswith(l3):   # same class, or a finer EUSeaMap class below it
                    same += u.intersection(pieces_eusm[j]["geom"]).area
        total += u.area
        agree_area += same
        rows.append({"code": l3, "area_km2": u.area / 1e6, "agreement_with_euseamap_pct": 100 * same / u.area
                     if u.area else 0.0, "maps": ";".join(sorted({m for _, m, _ in items}))})
    df = pd.DataFrame(rows, columns=["code", "area_km2", "agreement_with_euseamap_pct", "maps"])
    kpis = {"survey_maps": len(maps or []), "survey_mapped_share_pct": 100 * total / 1e6 / site.area_km2,
            "survey_euseamap_agreement_pct": 100 * agree_area / total if total else None}
    return df, kpis, layer


# =====================================================================================================================
# GBF and 30 % target context (MS27)
# =====================================================================================================================
def gbf_module(site, inv, mods, nis, cov_quality, hab) -> dict:
    """Site-level indicators for the Kunming-Montreal GBF targets and the EU 30 % target. Context only."""
    rows = []
    nat = pd.read_csv(core.NATIONAL_AREAS_CSV) if core.NATIONAL_AREAS_CSV.exists() else pd.DataFrame()
    n = nat[nat["country"] == site.country] if len(nat) else nat
    if len(n):
        r = n.iloc[0]
        rows += [{"target": "T3 (30x30)", "indicator": "Site area as share of the national EEZ",
                  "value": 100 * site.area_km2 / r["eez_km2"], "unit": "%", "note": "Marine Regions EEZ v12"},
                 {"target": "T3 (30x30)", "indicator": "Site area as share of the national marine Natura 2000 network",
                  "value": 100 * site.area_km2 / r["n2k_marine_km2"], "unit": "%",
                  "note": "union of all sites with a marine part, clipped to the EEZ"},
                 {"target": "T3 (30x30)", "indicator": "National marine Natura 2000 network as share of the EEZ",
                  "value": r["n2k_marine_share_pct"], "unit": "%",
                  "note": "Natura 2000 only; other designations (CDDA) not included"}]
    rl = inv.get("red_list_europe", pd.Series(dtype=str))
    assessed = rl[rl.isin(RL_ORDER)]
    rows += [{"target": "T4 / A.3", "indicator": "Recorded species assessed in the European Red Lists",
              "value": int(len(assessed)), "unit": "species", "note": "EEA European Red Lists 2006-2017"},
             {"target": "T4 / A.3", "indicator": "Recorded species threatened in Europe (CR, EN, VU)",
              "value": int(assessed.isin(THREATENED).sum()), "unit": "species",
              "note": ", ".join(sorted(inv.loc[rl.isin(THREATENED), "species"]))[:300]}]
    here = nis[nis["nis_status"] == "alien in region"] if len(nis) else nis
    if "msfd" in mods:
        c = mods["msfd"]["tables"]["nis_per_cycle"]
        last = c.iloc[-1] if len(c) else None
        rows.append({"target": "T6", "indicator": "NIS first recorded in the latest assessment cycle",
                     "value": int(last["nis_first_recorded"]) if last is not None else 0, "unit": "species",
                     "note": f"cycle {last['cycle']}" if last is not None else ""})
    rows.append({"target": "T6", "indicator": "Non-indigenous species recorded (alien in region)",
                 "value": int(len(here)), "unit": "species", "note": "WoRMS/WRiMS"})
    if "nrl" in mods:
        g = mods["nrl"]["tables"]["nrl_habitat_groups"]
        rows.append({"target": "T2 (restoration)", "indicator": "Area of NRR Annex II habitat groups in the site",
                     "value": float(g[["area_eunis_km2", "area_mapped_km2"]].max(axis=1).sum()) if len(g) else 0.0,
                     "unit": "km²", "note": "EUNIS classes or habitat-specific maps; groups can overlap"})
    for q in cov_quality:
        if q["indicator"].startswith(("Records after cleaning", "Years with records", "Datasets")):
            rows.append({"target": "T21 (data)", "indicator": q["indicator"], "value": q["value"],
                         "unit": q["unit"], "note": ""})
    df = pd.DataFrame(rows, columns=["target", "indicator", "value", "unit", "note"])
    return {"tables": {"gbf_indicators": df}, "kpis": {"gbf_indicators": int(len(df))}}
