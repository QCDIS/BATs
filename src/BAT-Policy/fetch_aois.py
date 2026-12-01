#!/usr/bin/env python3
"""Build the standard AOI library in aoi/ (Phase 1 of PLAN-BATs_for_policy.md).

An AOI (area of interest) is the area a policy question is about. Every BAT in the chain runs on the same AOIs, so
they are fetched once and stored as GeoJSON files plus one index table, ``aoi/aois.csv``.

Three kinds of AOI:

* ``natura2000``      a Natura 2000 site polygon, downloaded from the EMODnet Human Activities WFS (layer
                      ``emodnet:natura2000areas``, a copy of the EEA Natura 2000 end-of-year dataset);
* ``reference_bbox``  a rectangle for the region a site belongs to (used for "% of regional habitat inside the
                      site"). These are approximations, not official MSFD sub-region boundaries;
* ``context_bbox``    a rectangle around a site (site envelope + a margin), used to compare the site's habitat
                      heterogeneity with that of its surroundings.

Two modes:

* default: the pilot set defined in ``AOIS`` below (2 pilot sites, 2 comparison sites, 2 regions, 2 context boxes);
* ``--site CODE``: one site, with its reference region (``--reference-bbox``) and context box (``--context-pad``).
  This is what the Argo workflow uses.

Standard library only:
    python fetch_aois.py [--out aoi] [--timeout 120]
    python fetch_aois.py --site NL2008001 --reference-bbox -4,51,9,61 --context-pad 0.5 --out aoi
Every option also has an environment variable (POL_AOI_DIR, POL_TIMEOUT, POL_SITE, POL_REFERENCE_BBOX,
POL_CONTEXT_PAD); the CLI flag wins.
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

# --------------------------------------------------------------------------
# Data source: the Natura 2000 Web Feature Service
# --------------------------------------------------------------------------
# EMODnet Human Activities publishes the EEA Natura 2000 sites as an OGC Web Feature Service (WFS).
WFS = "https://ows.emodnet-humanactivities.eu/wfs"
LAYER = "emodnet:natura2000areas"
WFS_VERSION = "2.0.0"
WFS_OUTPUT_FORMAT = "application/json"     # GeoJSON
CRS = "EPSG:4326"                          # lon/lat (WGS84), the CRS every BAT reads AOIs in
# The public WFS is sometimes slow: try each request WFS_ATTEMPTS times, pausing
# WFS_RETRY_PAUSE_S x attempt number between tries (2 s, 4 s, 6 s).
WFS_ATTEMPTS = 3
WFS_RETRY_PAUSE_S = 2

# --------------------------------------------------------------------------
# Defaults of the CLI options (each can also be set with its environment variable)
# --------------------------------------------------------------------------
DEFAULT_AOI_DIR = "aoi"                    # POL_AOI_DIR
DEFAULT_TIMEOUT_S = 120                    # POL_TIMEOUT: seconds per WFS request
DEFAULT_REFERENCE_BBOX = "-4,51,9,61"      # POL_REFERENCE_BBOX: Greater North Sea rectangle (minx,miny,maxx,maxy)
DEFAULT_CONTEXT_PAD_DEG = 0.5              # POL_CONTEXT_PAD: degrees added around a site for its context box

# --------------------------------------------------------------------------
# AOI naming, outputs and licences
# --------------------------------------------------------------------------
REFERENCE_PREFIX = "REF_"                  # REF_<site>: reference region of a site (single-site mode)
CONTEXT_PREFIX = "CTX_"                    # CTX_<site>: context box around a site
AOI_INDEX_CSV = "aois.csv"                 # index table read by run_sdm_batch.py and policy_aggregator.py
CONTEXT_BBOX_DECIMALS = 2                  # decimals of a computed context box
INDEX_BBOX_DECIMALS = 4                    # decimals of the bbox column in aois.csv
NATURA2000_SOURCE = f"EMODnet Human Activities WFS {LAYER}"
NATURA2000_LICENCE = "EEA Natura 2000 data: free reuse with attribution (EEA standard re-use policy)"
BBOX_SOURCE = "fetch_aois.py"
BBOX_LICENCE = "CC0 (rectangle defined here)"

# Exit codes
EXIT_OK, EXIT_SERVICE_ERROR, EXIT_INVALID_INPUT, EXIT_NOT_FOUND = 0, 1, 2, 3

# The pilot AOI set. One tuple per AOI:
#   (aoi_id, kind, name, role, sitecode or bbox "minx,miny,maxx,maxy", reference aoi_id, note)
# role: "pilot" = full analysis (all scenarios, context box), "compare" = comparison site for use case B,
#       "reference" = regional denominator, "context" = surroundings of a pilot site.
# An empty bbox for a context box means "compute it from the site's envelope" (see main()).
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
    """Progress and errors go to stderr, so stdout stays clean for pipelines."""
    print(msg, file=sys.stderr, flush=True)


def fetch_site(code: str, timeout: int) -> dict:
    """Download one Natura 2000 site as GeoJSON (EPSG:4326) from the WFS.

    The site is selected with a CQL filter on its sitecode. The request is tried WFS_ATTEMPTS times with a growing
    pause, because the public WFS is sometimes slow. Returns {"url": request URL, "data": GeoJSON FeatureCollection};
    the URL is kept so aois.csv can record exactly where the polygon came from."""
    q = {
        "service": "WFS", "version": WFS_VERSION, "request": "GetFeature", "typeNames": LAYER,
        "outputFormat": WFS_OUTPUT_FORMAT, "srsName": CRS,
        "CQL_FILTER": f"sitecode='{code}'",
    }
    url = WFS + "?" + urllib.parse.urlencode(q)
    last = None
    for attempt in range(WFS_ATTEMPTS):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as r:
                data = json.loads(r.read().decode("utf-8"))
            return {"url": url, "data": data}
        except Exception as e:  # noqa: BLE001 - retried, then reported
            last = e
            log(f"WARNING {code}: attempt {attempt + 1} failed: {e}")
            time.sleep(WFS_RETRY_PAUSE_S * (attempt + 1))   # 2 s, 4 s, 6 s
    raise RuntimeError(f"WFS request for {code} failed: {last}")


def bounds(geom: dict) -> list[float]:
    """Bounding box [minx, miny, maxx, maxy] of any GeoJSON geometry.

    Coordinates are nested to a different depth for Polygon and MultiPolygon, so walk() recurses until it reaches a
    [x, y] pair (a list whose first element is a number)."""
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
    """A rectangle as a one-feature GeoJSON FeatureCollection (closed ring: first point repeated at the end)."""
    x0, y0, x1, y1 = bbox
    return {"type": "FeatureCollection", "features": [{
        "type": "Feature", "properties": props,
        "geometry": {"type": "Polygon", "coordinates": [[[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]]]}}]}


def main(argv=None) -> int:
    # ---- parameters: CLI flag > environment variable > default
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=os.environ.get("POL_AOI_DIR", DEFAULT_AOI_DIR))
    ap.add_argument("--timeout", type=int, default=int(os.environ.get("POL_TIMEOUT", DEFAULT_TIMEOUT_S)))
    ap.add_argument("--site", default=os.environ.get("POL_SITE", ""),
                    help="one Natura 2000 sitecode: build a library with only this site, its reference region "
                         "(--reference-bbox) and a context box (site envelope + --context-pad); default: the pilot set")
    ap.add_argument("--reference-bbox", default=os.environ.get("POL_REFERENCE_BBOX", DEFAULT_REFERENCE_BBOX))
    ap.add_argument("--context-pad", type=float,
                    default=float(os.environ.get("POL_CONTEXT_PAD", DEFAULT_CONTEXT_PAD_DEG)))
    a = ap.parse_args(argv)

    # ---- which AOIs to build: the pilot set, or one site with its own reference region and context box.
    # In single-site mode the AOI ids are derived from the sitecode (REF_<code>, CTX_<code>), which is how the
    # Argo workflow refers to them.
    aois = AOIS
    if a.site:
        code = a.site.strip().upper()
        aois = [(code, "natura2000", code, "pilot", code, REFERENCE_PREFIX + code, "Site given with --site"),
                (REFERENCE_PREFIX + code, "reference_bbox", f"Reference region for {code}", "reference",
                 a.reference_bbox, "", "Rectangle given with --reference-bbox"),
                (CONTEXT_PREFIX + code, "context_bbox", f"{code} + {a.context_pad} deg context box", "context", "", "",
                 "Computed from the site envelope")]
    os.makedirs(a.out, exist_ok=True)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    # rows = lines of aois.csv; envelopes = site bounding boxes, needed later for the context boxes.
    # The order of AOIS matters: a site must come before its CTX_ box.
    rows, envelopes = [], {}
    for aid, kind, name, role, spec, ref, note in aois:
        if kind == "natura2000":
            # -- a real site: download its polygon and keep the official attributes
            try:
                res = fetch_site(spec, a.timeout)
            except RuntimeError as e:
                log(f"ERROR {e}")
                return EXIT_SERVICE_ERROR
            feats = res["data"].get("features", [])
            if not feats:
                log(f"ERROR not found: Natura 2000 site {spec} is not in {LAYER}")
                return EXIT_NOT_FOUND
            f = feats[0]
            p = f["properties"]
            # The WFS attribute names are short (ms = member state, mar_perc = marine share in %,
            # release_da = release date of the Natura 2000 dataset).
            props = {"aoi_id": aid, "sitecode": p.get("sitecode"), "sitename": p.get("sitename"),
                     "ms": p.get("ms"), "sitetype": p.get("sitetype"), "sitedesc": p.get("sitedesc"),
                     "area_ha": p.get("area_ha"), "mar_perc": p.get("mar_perc"),
                     "release_date": p.get("release_da"), "source": NATURA2000_SOURCE,
                     "retrieved": now}
            fc = {"type": "FeatureCollection", "features": [
                {"type": "Feature", "properties": props, "geometry": f["geometry"]}]}
            bb = bounds(f["geometry"])
            envelopes[aid] = bb
            src, lic = res["url"], NATURA2000_LICENCE
            area = p.get("area_ha")
            # In --site mode the name is just the code; replace it by the official site name.
            if name == spec and p.get("sitename"):
                name = f"{p['sitename']} ({p.get('ms') or spec[:2]})"
        else:
            # -- a rectangle (reference region or context box)
            # A context box without an explicit bbox = envelope of its site (CTX_<site id>) + context_pad degrees.
            site_id = aid[len(CONTEXT_PREFIX):]
            if not spec and aid.startswith(CONTEXT_PREFIX) and site_id in envelopes:
                e, pad = envelopes[site_id], a.context_pad
                spec = ",".join(f"{v:.{CONTEXT_BBOX_DECIMALS}f}"
                                for v in (e[0] - pad, e[1] - pad, e[2] + pad, e[3] + pad))
            try:
                bb = [float(v) for v in spec.split(",")]
            except ValueError:
                bb = []
            if len(bb) != 4:
                log(f"ERROR invalid input: bad bbox for {aid}: {spec!r}")
                return EXIT_INVALID_INPUT
            if not (bb[0] < bb[2] and bb[1] < bb[3]):
                log(f"ERROR invalid input: bad bbox for {aid}: {spec}")
                return EXIT_INVALID_INPUT
            fc = bbox_feature(bb, {"aoi_id": aid, "name": name, "source": f"defined in {BBOX_SOURCE}",
                                   "retrieved": now})
            src, lic, area = BBOX_SOURCE, BBOX_LICENCE, ""
        # -- write the GeoJSON and remember its row for aois.csv
        path = os.path.join(a.out, f"{aid}.geojson")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(fc, fh, ensure_ascii=False)
        # Only pilot sites get a context box (CTX_<id>); every site names its reference region.
        rows.append({"aoi_id": aid, "kind": kind, "role": role, "name": name, "file": f"{aid}.geojson",
                     "bbox": ",".join(f"{v:.{INDEX_BBOX_DECIMALS}f}" for v in bb), "area_ha_official": area,
                     "reference_aoi": ref, "context_aoi": f"{CONTEXT_PREFIX}{aid}" if role == "pilot" else "",
                     "source_url": src, "licence": lic, "retrieved": now, "note": note})
        log(f"wrote {path}")
    # ---- the index table read by run_sdm_batch.py and policy_aggregator.py
    index_path = os.path.join(a.out, AOI_INDEX_CSV)
    with open(index_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    log(f"wrote {index_path} ({len(rows)} AOIs)")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
