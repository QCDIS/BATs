#!/usr/bin/env python3
"""Independent checks of BAT-Viewer outputs: recompute key results a different way and compare.

    python tests/validate_outputs.py RUN_DIR [RUN_DIR ...] [--briefs DIR] [--ui DIR] [--online]

RUN_DIR is a site_viewer.py output folder written with --save-sources (it needs sources/). Prints PASS/FAIL lines;
exit 0 only if every check passes. The checks do not call site_viewer.py code: areas use a site-centred Lambert
azimuthal equal-area projection and a plain polygon union (instead of EPSG:3035 and the tool's largest-first
clipping), species statistics are recounted from occurrences.csv, and the counts of the services are asked again
(--online).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform, unary_union

DATA = Path(__file__).resolve().parent.parent / "data"
AREA_REL_TOL = 0.005        # 0.5 %: two projections and two overlap treatments
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + detail if detail else ''}")


def union_of(path):
    gj = json.loads(Path(path).read_text(encoding="utf-8"))
    geoms = [shape(f["geometry"]).buffer(0) for f in gj.get("features", []) if f.get("geometry")]
    return unary_union(geoms) if geoms else None


def laea_for(geom):
    c = geom.centroid
    t = Transformer.from_crs("EPSG:4326", f"+proj=laea +lat_0={c.y} +lon_0={c.x} +datum=WGS84 +units=m",
                             always_xy=True)
    return lambda g: transform(t.transform, g)


def check_run(run: Path, online: bool):
    tag = run.name
    s = json.loads((run / "summary.json").read_text(encoding="utf-8"))
    code = s["site"]["code"]
    src = run / "sources"
    site = union_of(src / "site.geojson")
    proj = laea_for(site)
    site_km2 = proj(site).area / 1e6
    check(f"[{tag}] site area", abs(site_km2 - s["site"]["area_km2"]) / site_km2 < AREA_REL_TOL,
          f"{site_km2:.3f} vs {s['site']['area_km2']:.3f} km2")

    hab = pd.read_csv(run / "habitat_area.csv", dtype={"code": str})
    check(f"[{tag}] habitat shares add up to 100 %", abs(hab["share_pct"].sum() - 100) < 1e-3,
          f"{hab['share_pct'].sum():.6f}")
    eus = src / "euseamap.geojson"
    if eus.exists():
        u = union_of(eus)
        mapped = proj(u.intersection(site)).area / 1e6 if u is not None else 0.0
        tool = hab.loc[hab["code"] != "unmapped", "area_km2"].sum()
        check(f"[{tag}] mapped habitat area (union, local LAEA)", abs(mapped - tool) / max(site_km2, 1e-9) < AREA_REL_TOL,
              f"{mapped:.3f} vs {tool:.3f} km2")

    occ = pd.read_csv(run / "occurrences.csv")
    inv = pd.read_csv(run / "species_inventory.csv")
    check(f"[{tag}] species = unique AphiaIDs in occurrences", len(inv) == occ["accepted_aphiaid"].nunique(),
          f"{len(inv)} vs {occ['accepted_aphiaid'].nunique()}")
    check(f"[{tag}] records = inventory total", int(inv["records"].sum()) == len(occ), f"{len(occ)}")
    g = occ.groupby("accepted_aphiaid")["year"].agg(["min", "max", "size"])
    m = inv.set_index("aphiaid")
    ok = (g["min"] == m.loc[g.index, "first_year"]).all() and (g["max"] == m.loc[g.index, "last_year"]).all() \
        and (g["size"] == m.loc[g.index, "records"]).all()
    check(f"[{tag}] first/last year and records per species", ok)
    check(f"[{tag}] records inside the period", occ["year"].between(s["parameters"]["start_year"],
                                                                  s["parameters"]["end_year"]).all())
    from shapely import contains_xy
    inside = contains_xy(site.buffer(1e-9), occ["lon"].values, occ["lat"].values)
    check(f"[{tag}] records inside the site", bool(inside.all()), f"{int((~inside).sum())} outside")
    linked = occ["eunis"].fillna("").astype(str) != ""
    unc = occ["uncertainty_m"]
    lim = s["parameters"]["max_uncertainty_m"]
    check(f"[{tag}] only records with uncertainty < {lim} m are linked", bool((unc[linked] < lim).all()) or
          s["parameters"]["missing_uncertainty"] == "include")

    cons = pd.read_csv(run / "species_conservation.csv")
    check(f"[{tag}] listed species are in the inventory", set(cons["aphiaid"]).issubset(set(inv["aphiaid"])))
    prot = pd.read_csv(DATA / "eu_protected_marine_species.csv")
    pid = set(prot["aphiaid"].dropna().astype(int))
    by_id = set(inv["aphiaid"].astype(int)) & pid
    check(f"[{tag}] every inventory species with a listed AphiaID is in the conservation table",
          by_id.issubset(set(cons["aphiaid"].astype(int))), f"{len(by_id)} by id, {len(cons)} listed")
    nis = pd.read_csv(run / "nis_species.csv")
    check(f"[{tag}] NIS are in the inventory", set(nis["aphiaid"]).issubset(set(inv["aphiaid"])))

    log = pd.read_csv(run / "cleaning_log.csv")
    last = log.groupby("source").tail(1)
    check(f"[{tag}] cleaning log ends with the records written", int(last["remaining"].sum()) == len(occ),
          f"{int(last['remaining'].sum())} vs {len(occ)}")
    for srcname, d in log.groupby("source", sort=False):
        first = int(d["remaining"].iloc[0])
        check(f"[{tag}] cleaning log {srcname}: downloaded - removed = kept",
              first - int(d["removed"].sum()) == int(d["remaining"].iloc[-1]))

    # ---- policy modules (when they ran)
    tol = 1e-6 + 0.005 * site_km2
    g = run / "msfd_species_groups.csv"
    if g.exists():
        grp = pd.read_csv(g)
        check(f"[{tag}] MSFD D1 groups add up to the inventory", int(grp["species"].sum()) == len(inv),
              f"{int(grp['species'].sum())} vs {len(inv)}")
        cyc = pd.read_csv(run / "nis_per_cycle.csv")
        nis_here = nis[nis["nis_status"] == "alien in region"]
        check(f"[{tag}] MSFD D2 cycles add up to the NIS in region", int(cyc["nis_first_recorded"].sum()) ==
              len(nis_here), f"{int(cyc['nis_first_recorded'].sum())} vs {len(nis_here)}")
        check(f"[{tag}] MSFD D2 record counts per cycle = records", int(cyc["records_all_species"].sum()) == len(occ))
        b = pd.read_csv(run / "msfd_broad_habitats.csv")
        check(f"[{tag}] MSFD D6 broad habitat area = mapped EUNIS area",
              abs(b["area_km2"].sum() - hab.loc[hab["code"] != "unmapped", "area_km2"].sum()) < 1e-6)
    for name, cols in (("nrl_habitat_groups.csv", ["area_eunis_km2", "area_possible_km2", "area_mapped_km2"]),
                       ("annex1_maps.csv", ["area_mapped_km2", "area_high_km2"]), ("pressures.csv", ["area_km2"]),
                       ("wfd_water_bodies.csv", ["overlap_km2"]), ("survey_habitats.csv", ["area_km2"])):
        f = run / name
        if f.exists():
            t = pd.read_csv(f)
            ok = all((t[c].fillna(0) <= site_km2 + tol).all() and (t[c].fillna(0) >= 0).all() for c in cols if c in t)
            check(f"[{tag}] {name}: every area within 0 and the site area", ok)
    nr = run / "nrl_habitat_groups.csv"
    if nr.exists():
        t = pd.read_csv(nr)
        check(f"[{tag}] NRR: possible area >= EUNIS area for every group",
              bool((t["area_possible_km2"] + 1e-9 >= t["area_eunis_km2"]).all()))
    gb = run / "gbf_indicators.csv"
    nat_csv = DATA / "national_marine_areas.csv"
    if gb.exists() and nat_csv.exists():
        t = pd.read_csv(gb).set_index("indicator")
        nat = pd.read_csv(nat_csv).set_index("country").loc[code[:2]]
        key = "Site area as share of the national EEZ"
        if key in t.index:
            check(f"[{tag}] GBF: site share of the EEZ recomputed", abs(float(t.loc[key, "value"]) -
                                                                        100 * s["site"]["area_km2"] / nat["eez_km2"]) < 1e-6)
    sdf = run / "sdf_species.csv"
    if sdf.exists() and sdf.stat().st_size > 1:
        t = pd.read_csv(sdf)
        rec_names = set(inv["species"].str.lower())
        okr = t[t["status"] == "reported and recorded"]["species"].str.lower().isin(rec_names).all()
        okn = ~t[t["status"] == "reported, not recorded"]["species"].str.lower().isin(rec_names).any()
        check(f"[{tag}] SDF comparison statuses consistent with the inventory", bool(okr and okn))

    dash = json.loads((run / "dashboard.json").read_text(encoding="utf-8"))
    k = s["kpis"]
    check(f"[{tag}] dashboard KPIs match summary", [x["value"] for x in dash["kpis"]][1:3] ==
          [k["species"], k["records"]])
    if online:
        for name in ("obis", "gbif"):
            meta = s["sources"].get(name, {})
            q = meta.get("query")
            if not q or "matched" not in meta:      # saved samples record 'downloaded', not a live count
                continue
            if name == "obis":
                url = "https://api.obis.org/v3/occurrence?" + urllib.parse.urlencode({**q, "size": 1})
                n = json.loads(urllib.request.urlopen(url, timeout=120).read())["total"]
            else:
                url = "https://api.gbif.org/v1/occurrence/search?" + urllib.parse.urlencode({**q, "limit": 0})
                n = json.loads(urllib.request.urlopen(url, timeout=120).read())["count"]
            # live services change: allow 2 % drift since the run
            check(f"[{tag}] {name} matched count still current (±2 %)", abs(n - meta["matched"]) <= 0.02 * max(n, 1),
                  f"{meta['matched']} at run time, {n} now")
    return code


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--briefs", default="", help="BAT-Policy --viewer output folder")
    ap.add_argument("--ui", default="", help="render_ui.R output folder")
    ap.add_argument("--online", action="store_true")
    a = ap.parse_args(argv)
    char = pd.read_csv(DATA / "characteristic_species.csv", dtype={"eunis_code": str})
    check("characteristic list: no duplicate (EUNIS, AphiaID, region)",
          not char.duplicated(["eunis_code", "aphiaid", "region"]).any(), f"{len(char)} rows")
    rows = list(char[["eunis_code", "aphiaid", "region"]].itertuples(index=False, name=None))
    listed = set(rows)
    dup_levels = sum(1 for c, aid, r in rows if any((c[:k], aid, rr) in listed
                                                    for k in range(1, len(c)) for rr in (r, "all")))
    check("characteristic list: no species repeated below a parent code", dup_levels == 0, f"{dup_levels}")
    codes = []
    for r in a.runs:
        codes.append(check_run(Path(r), a.online))
    if a.briefs:
        for c in codes:
            b = Path(a.briefs) / "viewer" / c / "brief.json"
            check(f"[{c}] brief.json written", b.exists())
            if b.exists():
                bj = json.loads(b.read_text(encoding="utf-8"))
                check(f"[{c}] brief has the four milestone sections",
                      [x["milestone"] for x in bj["sections"]] == ["MS24", "MS25", "MS26", "MS27"])
                check(f"[{c}] brief: all four milestone sections have results",
                      [x["status"] for x in bj["sections"]] == ["done"] * 4)
    if a.ui:
        for c in codes:
            h = Path(a.ui) / f"{c}_dashboard.html"
            check(f"[{c}] dashboard HTML rendered", h.exists() and h.stat().st_size > 100_000,
                  f"{h.stat().st_size if h.exists() else 0} bytes")
            if h.exists():
                t = h.read_text(encoding="utf-8", errors="replace")
                tabs = ["Overview", "Habitats", "Species", "Invasive &amp; non-indigenous", "MSFD &amp; WFD",
                        "Habitats &amp; Birds Directives", "Restoration &amp; targets", "Policy brief",
                        "Data quality", "About"]
                missing = [x for x in tabs if x not in t]
                check(f"[{c}] dashboard has all 10 tabs", not missing, ", ".join(missing))
                check(f"[{c}] brief PDF embedded in the dashboard", "data:application/pdf;base64," in t)
                # real external loads only: <script src="http..."> or a stylesheet <link href="http...">
                # (URLs inside embedded JavaScript strings, e.g. tile-provider attributions, are not loads)
                ext = re.findall(r"<script[^>]*\ssrc=[\"']https?://|<link[^>]*rel=[\"']stylesheet[\"'][^>]*"
                                 r"href=[\"']https?://", t)
                check(f"[{c}] dashboard self-contained (no external JS/CSS)", not ext, f"{len(ext)} external")
            p = Path(a.ui) / f"{c}_brief.pdf"
            check(f"[{c}] brief PDF rendered", p.exists() and p.read_bytes()[:5] == b"%PDF-")
        check("site picker rendered", (Path(a.ui) / "site_picker.html").exists())
    n_fail = RESULTS.count(False)
    print(f"\n{len(RESULTS) - n_fail}/{len(RESULTS)} checks passed")
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
