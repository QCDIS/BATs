#!/usr/bin/env python3
"""Independent checks of a policy_aggregator.py output folder against the raw BAT outputs it was built from.

It does not import policy_aggregator: every number is recomputed here with separate code (plain csv/json reading,
rasterio window reads, matplotlib.path for point-in-polygon), then compared.

    python validate_outputs.py --output <policy_output> --sdm-runs <sdm> --habitat-runs <habitat> --aoi-dir <aoi>
        [--edna AOI=FOLDER] [--trends AOI=FOLDER,...] [--samples 300]

Prints one PASS/FAIL line per check and a summary; exit 0 when all pass, 1 otherwise.
"""
import argparse
import csv
import json
import math
import os
import random
import sys

import numpy as np

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((bool(ok), name, detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  [{detail}]" if detail else ""))


def rows(path, delim=","):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh, delimiter=delim))


def num(v):
    try:
        f = float(v)
        return None if math.isnan(f) else f
    except (TypeError, ValueError):
        return None


def close(a, b, rel=1e-3, abs_=1e-3):
    if a is None or b is None:
        return a is None and b is None
    return abs(a - b) <= max(abs_, rel * max(abs(a), abs(b)))


def validate_aoi(a, aid, rng):
    out = os.path.join(a.output, aid)
    ind = json.load(open(os.path.join(out, "indicators.json"), encoding="utf-8"))
    expected = ["indicators.json", "indicators.csv", "brief.html", "art17_support.csv", "msfd_support.csv",
                "assessability_gaps.csv"]
    missing = [f for f in expected if not os.path.exists(os.path.join(out, f))]
    check(f"{aid}: core files exist", not missing, ", ".join(missing))

    # ---------------- SDM: every species row equals its source summary.json
    sdm_dir = os.path.join(a.sdm_runs, aid)
    sp_path = os.path.join(out, "species_indicators.csv")
    if os.path.isdir(sdm_dir) and os.path.exists(sp_path):
        sp = rows(sp_path)
        src_taxa = sorted(t for t in os.listdir(sdm_dir)
                          if os.path.exists(os.path.join(sdm_dir, t, "current", "summary.json")))
        check(f"{aid}: one species row per taxon with a current run", len(sp) == len(src_taxa),
              f"{len(sp)} rows, {len(src_taxa)} runs")
        bad = []
        for r in sp:
            tid = r["mpaeu_taxonid"]
            cur = json.load(open(os.path.join(sdm_dir, tid, "current", "summary.json")))
            if not close(num(r["suitable_area_km2"]), cur["statistics"]["suitable_area_km2"]):
                bad.append(f"{tid} area")
            for tag in os.listdir(os.path.join(sdm_dir, tid)):
                if tag == "current":
                    continue
                p = os.path.join(sdm_dir, tid, tag, "summary.json")
                if not os.path.exists(p):
                    continue
                ch = json.load(open(p)).get("change", {})
                if not close(num(r.get(f"pct_change_{tag}")), num(ch.get("pct_change"))):
                    bad.append(f"{tid} {tag}")
        check(f"{aid}: species areas and % change equal the SDM summaries", not bad, "; ".join(bad[:5]))
        present = [r for r in sp if r["present_now"] == "True"]
        check(f"{aid}: count of taxa with suitable habitat now",
              ind.get("protected_taxa_with_suitable_habitat_now") == len(present),
              f"{ind.get('protected_taxa_with_suitable_habitat_now')} vs {len(present)}")
        for dec in ("dec50", "dec100"):
            k = f"taxa_losing_gt50pct_{dec}_any_ssp"
            if k in ind:
                n = 0
                for r in present:
                    vals = [num(r.get(f"pct_change_{s}_{dec}")) for s in ("ssp126", "ssp245", "ssp370", "ssp460",
                                                                          "ssp585")]
                    vals = [v for v in vals if v is not None]
                    n += bool(vals) and min(vals) <= -50
                check(f"{aid}: {k}", ind[k] == n, f"{ind[k]} vs {n}")
        ref = ind.get("reference_aoi")
        shares = []
        for r in present:
            p = os.path.join(a.sdm_runs, ref or "", r["mpaeu_taxonid"], "current", "summary.json")
            if ref and os.path.exists(p):
                ra = json.load(open(p))["statistics"]["suitable_area_km2"]
                if ra:
                    shares.append(100 * float(r["suitable_area_km2"]) / ra)
        if shares:
            check(f"{aid}: median share of regional habitat", close(ind.get("median_share_of_region_pct"),
                                                                    float(np.median(shares))),
                  f"{ind.get('median_share_of_region_pct')} vs {np.median(shares):.4f}")
        # richness raster at random cells = number of binary maps equal to 1
        rp = os.path.join(out, "richness_current_cog.tif")
        if os.path.exists(rp):
            import rasterio
            with rasterio.open(rp) as ds:
                rich = ds.read(1)
            bins = []
            for t in src_taxa:
                b = os.path.join(sdm_dir, t, "current", "binary_cog.tif")
                if os.path.exists(b):
                    with rasterio.open(b) as ds:
                        bins.append(ds.read(1))
            mism = 0
            cells = [(rng.randrange(rich.shape[0]), rng.randrange(rich.shape[1])) for _ in range(a.samples)]
            for i, j in cells:
                vals = [b[i, j] for b in bins if b.shape == rich.shape]
                expect = sum(1 for v in vals if v == 1) if any(v != 255 for v in vals) else -1
                mism += int(rich[i, j]) != expect
            check(f"{aid}: richness raster recounted at {len(cells)} random cells", mism == 0, f"{mism} mismatches")
        # Art. 17 table: one row per taxon present now or with regional habitat
        art = rows(os.path.join(out, "art17_support.csv"))
        check(f"{aid}: Art. 17 table rows >= taxa present now", len(art) >= len(present), f"{len(art)}")
        check(f"{aid}: Art. 17 rows labelled as supporting information",
              all("not an assessment" in r["status_of_information"] for r in art))

    # ---------------- habitats
    hs_path = os.path.join(a.habitat_runs, aid, "summary.json")
    if os.path.exists(hs_path):
        hs = json.load(open(hs_path, encoding="utf-8"))
        eun = hs["diversity"]["eunis"]["classes"]
        ht = rows(os.path.join(out, "habitat_types.csv"))
        check(f"{aid}: one habitat row per EUNIS class", len(ht) == len(eun), f"{len(ht)} vs {len(eun)}")
        tot_src = sum(c["area_km2"] for c in eun)
        tot_out = sum(float(r["area_km2"]) for r in ht)
        check(f"{aid}: EUNIS class areas preserved", close(tot_src, tot_out), f"{tot_out:.2f} vs {tot_src:.2f}")
        bht = rows(os.path.join(out, "msfd_broad_habitat_types.csv"))
        derivable = sum(float(r["area_km2"]) for r in ht if r["msfd_broad_habitat_type"])
        check(f"{aid}: MSFD broad habitat type areas sum to the derivable EUNIS area",
              close(sum(float(r["area_km2"]) for r in bht), derivable))
        # every candidate's area = sum of the areas of the EUNIS classes it lists
        area_by_code = {r["eunis_code"]: float(r["area_km2"]) for r in ht}
        ph = rows(os.path.join(out, "protected_habitat_types.csv"))
        bad = [r["habitat_id"] for r in ph
               if not close(float(r["area_km2"]), sum(area_by_code[c] for c in r["eunis_classes"].split(";")))]
        check(f"{aid}: protected habitat type areas = sum of their EUNIS classes", not bad, ", ".join(bad[:5]))
        not_inf = {"1130", "1140", "1150", "1160", "8330"}
        leaked = [r["code_original"] for r in ph if r["framework"] == "HD Annex I" and r["match"] == "candidate"
                  and r["code_original"] in not_inf]
        check(f"{aid}: landform-defined HD types never reported as candidates", not leaked, ",".join(leaked))
        het = ind.get("heterogeneity", {}).get("combined", {})
        check(f"{aid}: heterogeneity copied from the habitat summary",
              close(het.get("effective_number"), hs["diversity"]["combined"]["effective_number"]))
        ctx = ind.get("context_aoi")
        cp = os.path.join(a.habitat_runs, ctx or "", "summary.json")
        if ctx and os.path.exists(cp) and "heterogeneity_ratio_to_context" in ind:
            cs = json.load(open(cp, encoding="utf-8"))
            exp = hs["diversity"]["combined"]["effective_number"] / cs["diversity"]["combined"]["effective_number"]
            check(f"{aid}: heterogeneity ratio to context", close(ind["heterogeneity_ratio_to_context"]["combined"],
                                                                  exp), f"{exp:.4f}")

    # ---------------- eDNA
    for e_aid, folder in a.edna:
        if e_aid != aid:
            continue
        src = rows(os.path.join(folder, "detection", "protected_species_detected.tsv"), "\t")
        det = rows(os.path.join(out, "edna_protected_detections.csv"))
        check(f"{aid}: eDNA protected detections carried over", len(det) == len(src), f"{len(det)} vs {len(src)}")
        check(f"{aid}: eDNA reads carried over",
              sorted(int(r["reads"]) for r in det) == sorted(int(r["total_reads"]) for r in src))
        from matplotlib.path import Path
        g = json.load(open(os.path.join(a.aoi_dir, f"{aid}.geojson"), encoding="utf-8"))
        geoms = [f["geometry"] for f in g["features"]] if g.get("type") == "FeatureCollection" else [g]
        paths = []
        for gm in geoms:
            polys = gm["coordinates"] if gm["type"] == "MultiPolygon" else [gm["coordinates"]]
            paths += [Path(np.asarray(p[0])) for p in polys]
        smp = rows(os.path.join(out, "edna_samples.csv"))
        src_summ = json.load(open(os.path.join(folder, "summary.json"), encoding="utf-8"))
        n_src = sum(1 for s in src_summ.get("samples", {}).values()
                    if (s.get("metadata") or {}).get("_lat") is not None)
        check(f"{aid}: eDNA sample coordinates carried over", sum(1 for s in smp if s["latitude"]) == n_src,
              f"{sum(1 for s in smp if s['latitude'])} vs {n_src} samples with coordinates")
        bad = [s["sample"] for s in smp if s["latitude"] and
               (s["inside_area"] == "True") != any(p.contains_point((float(s["longitude"]), float(s["latitude"])))
                                                   for p in paths)]
        check(f"{aid}: eDNA sample inside/outside the site (matplotlib.path)", not bad, ",".join(bad))

    # ---------------- trends
    for t_aid, folder in a.trends:
        if t_aid != aid:
            continue
        st = rows(os.path.join(folder, "species_trends.csv")) if os.path.exists(
            os.path.join(folder, "species_trends.csv")) else []
        p = os.path.join(out, "trends_protected_taxa.csv")
        got = rows(p) if os.path.exists(p) else []
        check(f"{aid}: protected trend rows (all rows of a --protected-only run)", len(got) == len(st),
              f"{len(got)} vs {len(st)}")

    # ---------------- brief
    html = open(os.path.join(out, "brief.html"), encoding="utf-8").read()
    check(f"{aid}: brief has caveats, licences and embedded maps",
          "Read this first" in html and "CC BY-NC" in html and html.count("data:image/png;base64") >= 1,
          f"{html.count('data:image/png;base64')} images")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--output", required=True)
    ap.add_argument("--sdm-runs", required=True)
    ap.add_argument("--habitat-runs", required=True)
    ap.add_argument("--aoi-dir", required=True)
    ap.add_argument("--edna", default="")
    ap.add_argument("--trends", default="")
    ap.add_argument("--samples", type=int, default=300)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    a.edna = [tuple(x.split("=", 1)) for x in a.edna.split(",") if x]
    a.trends = [tuple(x.split("=", 1)) for x in a.trends.split(",") if x]
    rng = random.Random(a.seed)
    manifest = json.load(open(os.path.join(a.output, "run_manifest.json")))
    for aid in manifest["aois"]:
        validate_aoi(a, aid, rng)
    net = rows(os.path.join(a.output, "network_comparison.csv"))
    check("network comparison has one row per area", len(net) == len(manifest["aois"]))
    check("dashboard index.html links every brief",
          all(f"{aid}/brief.html" in open(os.path.join(a.output, "index.html"), encoding="utf-8").read()
              for aid in manifest["aois"]))
    n_fail = sum(1 for ok, _, _ in RESULTS if not ok)
    print(f"\n{len(RESULTS) - n_fail} PASS, {n_fail} FAIL" + ("  ALL CHECKS PASSED" if not n_fail else ""))
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
