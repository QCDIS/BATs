#!/usr/bin/env python3
"""Build the standard AOI library in aoi/ (Phase 1 of PLAN-BATs_for_policy.md).

Natura 2000 site boundaries come from the EMODnet Human Activities WFS (layer
emodnet:natura2000areas, a copy of the EEA Natura 2000 end-of-year dataset).
Reference/context regions are rectangles defined here; they are approximations
(see aoi/aois.csv, column `kind` = reference_bbox) and not official MSFD
sub-region boundaries.

Standard library only:  python fetch_aois.py [--out aoi] [--timeout 120]
Exit codes: 0 ok, 1 service error, 2 invalid input, 3 site not found.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

WFS = "https://ows.emodnet-humanactivities.eu/wfs"
LAYER = "emodnet:natura2000areas"

# id, kind, name, role, sitecode or bbox, reference id, note
AOIS = [
    ("NL2008001", "natura2000", "Doggersbank (NL)", "pilot", "NL2008001", "REF_NORTHSEA",
     "Pilot A: SCI, 100 % marine; sandbank habitat 1110"),
    ("ESZZ16001", "natura2000", "Sistema de canones submarinos occidentales del Golfo de Leon (ES)", "pilot",
     "ESZZ16001", "REF_GULFOFLION", "Pilot B: SCI, 100 % marine; Cap de Creus canyon system"),
    ("DE1003301", "natura2000", "Doggerbank (DE)", "compare", "DE1003301", "REF_NORTHSEA",
     "Use case B: comparison site, North Sea"),
    ("NL2008002", "natura2000", "Klaverbank (NL)", "compare", "NL2008002", "REF_NORTHSEA",
     "Use case B: comparison site, North Sea (gravel and reef habitat)"),
    ("REF_NORTHSEA", "reference_bbox", "Greater North Sea (approximate rectangle)", "reference",
     "-4,51,9,61", "", "Approximation of the MSFD Greater North Sea sub-region; same bbox as the SDM BAT validation"),
    ("REF_GULFOFLION", "reference_bbox", "Gulf of Lion and Catalan Sea (approximate rectangle)", "reference",
     "0,40,6.5,43.7", "", "Context region for ESZZ16001; part of the MSFD Western Mediterranean sub-region"),
    ("CTX_NL2008001", "context_bbox", "Doggersbank + 0.5 deg context box", "context",
     "2.26,53.88,4.76,56.15", "", "Context box for the habitat-heterogeneity comparison (same 200 m parameters)"),
    ("CTX_ESZZ16001", "context_bbox", "Gulf of Lion canyons + 0.5 deg context box", "context",
     "", "", "Computed from the site envelope + 0.5 deg"),
]


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


def fetch_site(code: str, timeout: int) -> dict:
    q = {
        "service": "WFS", "version": "2.0.0", "request": "GetFeature", "typeNames": LAYER,
        "outputFormat": "application/json", "srsName": "EPSG:4326",
        "CQL_FILTER": f"sitecode='{code}'",
    }
    url = WFS + "?" + urllib.parse.urlencode(q)
    last = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as r:
                data = json.loads(r.read().decode("utf-8"))
            return {"url": url, "data": data}
        except Exception as e:  # noqa: BLE001 - retried, then reported
            last = e
            log(f"WARNING {code}: attempt {attempt + 1} failed: {e}")
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"WFS request for {code} failed: {last}")


def bounds(geom: dict) -> list[float]:
    xs, ys = [], []

    def walk(a):
        if isinstance(a[0], (int, float)):
            xs.append(a[0]); ys.append(a[1])
        else:
            for b in a:
                walk(b)
    walk(geom["coordinates"])
    return [min(xs), min(ys), max(xs), max(ys)]


def bbox_feature(bbox: list[float], props: dict) -> dict:
    x0, y0, x1, y1 = bbox
    return {"type": "FeatureCollection", "features": [{
        "type": "Feature", "properties": props,
        "geometry": {"type": "Polygon", "coordinates": [[[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]]]}}]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=os.environ.get("POL_AOI_DIR", "aoi"))
    ap.add_argument("--timeout", type=int, default=int(os.environ.get("POL_TIMEOUT", "120")))
    ap.add_argument("--site", default=os.environ.get("POL_SITE", ""),
                    help="one Natura 2000 sitecode: build a library with only this site, its reference region "
                         "(--reference-bbox) and a context box (site envelope + --context-pad); default: the pilot set")
    ap.add_argument("--reference-bbox", default=os.environ.get("POL_REFERENCE_BBOX", "-4,51,9,61"))
    ap.add_argument("--context-pad", type=float, default=float(os.environ.get("POL_CONTEXT_PAD", "0.5")))
    a = ap.parse_args(argv)
    aois = AOIS
    if a.site:
        code = a.site.strip().upper()
        aois = [(code, "natura2000", code, "pilot", code, "REF_" + code, "Site given with --site"),
                ("REF_" + code, "reference_bbox", f"Reference region for {code}", "reference", a.reference_bbox, "",
                 "Rectangle given with --reference-bbox"),
                ("CTX_" + code, "context_bbox", f"{code} + {a.context_pad} deg context box", "context", "", "",
                 "Computed from the site envelope")]
    os.makedirs(a.out, exist_ok=True)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    rows, envelopes = [], {}
    for aid, kind, name, role, spec, ref, note in aois:
        if kind == "natura2000":
            try:
                res = fetch_site(spec, a.timeout)
            except RuntimeError as e:
                log(f"ERROR {e}")
                return 1
            feats = res["data"].get("features", [])
            if not feats:
                log(f"ERROR not found: Natura 2000 site {spec} is not in {LAYER}")
                return 3
            f = feats[0]
            p = f["properties"]
            props = {"aoi_id": aid, "sitecode": p.get("sitecode"), "sitename": p.get("sitename"),
                     "ms": p.get("ms"), "sitetype": p.get("sitetype"), "sitedesc": p.get("sitedesc"),
                     "area_ha": p.get("area_ha"), "mar_perc": p.get("mar_perc"),
                     "release_date": p.get("release_da"), "source": f"EMODnet Human Activities WFS {LAYER}",
                     "retrieved": now}
            fc = {"type": "FeatureCollection", "features": [
                {"type": "Feature", "properties": props, "geometry": f["geometry"]}]}
            bb = bounds(f["geometry"])
            envelopes[aid] = bb
            src, lic = res["url"], "EEA Natura 2000 data: free reuse with attribution (EEA standard re-use policy)"
            area = p.get("area_ha")
            if name == spec and p.get("sitename"):
                name = f"{p['sitename']} ({p.get('ms') or spec[:2]})"
        else:
            if not spec and aid.startswith("CTX_") and aid[4:] in envelopes:
                e, pad = envelopes[aid[4:]], a.context_pad
                spec = ",".join(f"{v:.2f}" for v in (e[0] - pad, e[1] - pad, e[2] + pad, e[3] + pad))
            try:
                bb = [float(v) for v in spec.split(",")]
            except ValueError:
                bb = []
            if len(bb) != 4:
                log(f"ERROR invalid input: bad bbox for {aid}: {spec!r}")
                return 2
            if not (bb[0] < bb[2] and bb[1] < bb[3]):
                log(f"ERROR invalid input: bad bbox for {aid}: {spec}")
                return 2
            fc = bbox_feature(bb, {"aoi_id": aid, "name": name, "source": "defined in fetch_aois.py",
                                   "retrieved": now})
            src, lic, area = "fetch_aois.py", "CC0 (rectangle defined here)", ""
        path = os.path.join(a.out, f"{aid}.geojson")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(fc, fh, ensure_ascii=False)
        rows.append({"aoi_id": aid, "kind": kind, "role": role, "name": name, "file": f"{aid}.geojson",
                     "bbox": ",".join(f"{v:.4f}" for v in bb), "area_ha_official": area,
                     "reference_aoi": ref, "context_aoi": f"CTX_{aid}" if role == "pilot" else "",
                     "source_url": src, "licence": lic, "retrieved": now, "note": note})
        log(f"wrote {path}")
    with open(os.path.join(a.out, "aois.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    log(f"wrote {os.path.join(a.out, 'aois.csv')} ({len(rows)} AOIs)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
