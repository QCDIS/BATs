#!/usr/bin/env python3
"""Build the list of species that have MPA Europe SDM outputs in s3://obis-maps/sdm/.

Steps (all anonymous HTTPS, standard library only):

1. List the ``taxonid=<id>/`` prefixes under ``sdm/species/`` (S3 ListObjectsV2,
   following continuation tokens). One prefix = one taxon with outputs.
2. Read each taxon's STAC item (``sdm/stac/species-catalog/...``) for the
   scientific name, model group, fitted methods, number of fit points and
   the scenarios that have a prediction layer.
3. Add taxonomy / WoRMS status from the project's source species list in the
   bucket (``sdm/source/model=mpaeu/data/all_splist_*.csv``, newest file).
4. Resolve any id still missing a name or taxonomy as a WoRMS AphiaID
   (``AphiaRecordsByAphiaIDs``, batches of 50).
5. Flag taxa in the bundled BAT species CSV and in the EU protected marine lists.

Output: ``data/mpaeu_sdm_species.csv`` (one row per taxon in the bucket).
STAC items are cached (``--cache-dir``) so re-runs only fetch new taxa;
pass ``--refresh`` to ignore the cache.

Usage::

    python build_species_list.py [--output data/mpaeu_sdm_species.csv] [--workers 16]

Exit codes: 0 ok, 1 error.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import logging
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

LOG = logging.getLogger("mpaeu_species_list")
HERE = Path(__file__).resolve().parent
BUCKET = "https://obis-maps.s3.amazonaws.com"
SPECIES_PREFIX = "sdm/species/"
STAC_ITEM = "sdm/stac/species-catalog/species-mpaeu/species-mpaeu-collection/taxonid={id}/taxonid={id}.json"
SPLIST_PREFIX = "sdm/source/model=mpaeu/data/all_splist_"
WORMS = "https://www.marinespecies.org/rest/AphiaRecordsByAphiaIDs"
S3NS = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
UA = {"User-Agent": "BAT-SDM_MPAEU species-list builder"}
SCEN_ORDER = ["current"] + [f"{s}_{d}" for s in ("ssp126", "ssp245", "ssp370", "ssp460", "ssp585")
                            for d in ("dec50", "dec100")]
# STAC method token -> BAT --model name
METHOD_NAMES = {"rf_classification_ds": "rf"}
TAXO = ["kingdom", "phylum", "class", "order", "family", "genus"]
COLUMNS = (["taxonid", "scientificName", "authority", "status", "valid_AphiaID", "valid_name", "rank"]
           + TAXO + ["group", "methods", "has_ensemble", "n_scenarios", "scenarios", "fit_n_points",
                     "hab_depth", "name_source", "in_bat_species_csv", "eu_protected"])


def get(url: str, retries: int = 4, timeout: int = 60) -> bytes | None:
    """GET with retries; returns None on 404 / 204."""
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return None if r.status == 204 else r.read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                return None
            if attempt == retries - 1:
                raise
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if attempt == retries - 1:
                raise
        time.sleep(2 ** attempt)
    return None


def s3_list(prefix: str, delimiter: str | None = None):
    """Yield (keys, common_prefixes) pages of an anonymous ListObjectsV2."""
    token = None
    while True:
        q = {"list-type": "2", "prefix": prefix}
        if delimiter:
            q["delimiter"] = delimiter
        if token:
            q["continuation-token"] = token
        root = ET.fromstring(get(f"{BUCKET}/?{urllib.parse.urlencode(q)}"))
        keys = [e.text for e in root.findall("s3:Contents/s3:Key", S3NS)]
        prefixes = [e.text for e in root.findall("s3:CommonPrefixes/s3:Prefix", S3NS)]
        yield keys, prefixes
        token = root.findtext("s3:NextContinuationToken", namespaces=S3NS)
        if root.findtext("s3:IsTruncated", namespaces=S3NS) != "true" or not token:
            return


def list_taxonids() -> list[int]:
    ids = set()
    for _, prefixes in s3_list(SPECIES_PREFIX, "/"):
        for p in prefixes:
            m = re.fullmatch(r"sdm/species/taxonid=(\d+)/", p)
            if m:
                ids.add(int(m.group(1)))
            else:
                LOG.warning("unexpected prefix %s", p)
    return sorted(ids)


def parse_stac(taxonid: int, raw: bytes | None) -> dict:
    if raw is None:
        return {"taxonid": taxonid, "stac": False}
    item = json.loads(raw)
    props = item.get("properties", {})
    scen = set()
    for key in item.get("assets", {}):
        m = re.fullmatch(r"method=.+?_scen=(.+)_what=prediction", key)
        if m:
            scen.add(m.group(1))
    methods = [METHOD_NAMES.get(m, m) for m in props.get("methods", [])]
    return {"taxonid": taxonid, "stac": True, "scientificName": props.get("scientificName", ""),
            "group": props.get("group", ""), "methods": methods, "fit_n_points": props.get("fit_n_points"),
            "hab_depth": props.get("hab_depth", ""),
            "scenarios": sorted(scen, key=lambda s: SCEN_ORDER.index(s) if s in SCEN_ORDER else 99)}


def fetch_stac(ids: list[int], cache_file: Path, workers: int, refresh: bool) -> dict[int, dict]:
    cache: dict[int, dict] = {}
    if cache_file.exists() and not refresh:
        for line in cache_file.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                cache[rec["taxonid"]] = rec
    todo = [i for i in ids if i not in cache]
    LOG.info("STAC items: %d cached, %d to fetch", len(ids) - len(todo), len(todo))
    cache_file.parent.mkdir(parents=True, exist_ok=True)
    mode = "w" if refresh else "a"
    with open(cache_file, mode, encoding="utf-8") as fh, ThreadPoolExecutor(workers) as pool:
        futures = {i: pool.submit(get, f"{BUCKET}/{STAC_ITEM.format(id=i)}") for i in todo}
        for n, (i, fut) in enumerate(futures.items(), 1):
            rec = parse_stac(i, fut.result())
            cache[i] = rec
            fh.write(json.dumps(rec) + "\n")
            if n % 1000 == 0:
                LOG.info("  %d / %d", n, len(todo))
    return cache


def load_splist() -> tuple[str, dict[int, dict]]:
    keys = [k for page, _ in s3_list(SPLIST_PREFIX) for k in page if k.endswith(".csv")]
    if not keys:
        LOG.warning("no source species list found under %s", SPLIST_PREFIX)
        return "", {}
    key = sorted(keys)[-1]
    LOG.info("source species list: %s", key)
    text = get(f"{BUCKET}/{key}", timeout=300).decode("utf-8")
    rows = {}
    for r in csv.DictReader(io.StringIO(text)):
        try:
            rows[int(r["AphiaID"])] = r
        except (KeyError, ValueError):
            continue
    return key, rows


def worms_lookup(ids: list[int], cache_file: Path) -> dict[int, dict]:
    cache = json.loads(cache_file.read_text(encoding="utf-8")) if cache_file.exists() else {}
    todo = [i for i in ids if str(i) not in cache]
    LOG.info("WoRMS: %d cached, %d to resolve", len(ids) - len(todo), len(todo))
    for k in range(0, len(todo), 50):
        batch = todo[k:k + 50]
        q = urllib.parse.urlencode([("aphiaids[]", i) for i in batch] + [("marine_only", "false")])
        raw = get(f"{WORMS}?{q}")
        recs = json.loads(raw) if raw else []
        found = {r["AphiaID"]: r for r in recs if r}
        for i in batch:
            cache[str(i)] = found.get(i)
        cache_file.write_text(json.dumps(cache), encoding="utf-8")
        time.sleep(0.5)
    return {int(k): v for k, v in cache.items() if v and int(k) in set(ids)}


def load_ids(path: Path, columns: list[str]) -> set[int]:
    if not path.exists():
        LOG.warning("%s not found; flag left empty", path)
        return set()
    out = set()
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            for c in columns:
                v = (r.get(c) or "").strip()
                if v.isdigit():
                    out.add(int(v))
    return out


def build(args) -> int:
    cache_dir = Path(args.cache_dir)
    ids = list_taxonids()
    LOG.info("taxa with outputs under %s: %d", SPECIES_PREFIX, len(ids))
    stac = fetch_stac(ids, cache_dir / "stac_items.jsonl", args.workers, args.refresh)
    splist_key, splist = load_splist()

    need_worms = [i for i in ids if i not in splist]
    worms = worms_lookup(need_worms, cache_dir / "worms.json") if need_worms else {}

    bat_ids = load_ids(Path(args.bat_species_csv), ["AphiaID"])
    prot_ids = load_ids(Path(args.protected_csv), ["aphiaid", "mpaeu_taxonid"])

    rows = []
    for i in ids:
        s, sp, w = stac.get(i, {}), splist.get(i), worms.get(i)
        row = {c: "" for c in COLUMNS}
        row["taxonid"] = i
        if sp:
            row.update({"scientificName": sp.get("scientificName", ""), "authority": sp.get("authority", ""),
                        "status": sp.get("status", ""), "valid_AphiaID": sp.get("valid_AphiaID", ""),
                        "valid_name": sp.get("valid_name", ""), "rank": "Species",
                        **{t: sp.get(t, "") for t in TAXO}})
            row["name_source"] = "splist"
        elif w:
            row.update({"scientificName": w.get("scientificname") or "", "authority": w.get("authority") or "",
                        "status": w.get("status") or "", "valid_AphiaID": w.get("valid_AphiaID") or "",
                        "valid_name": w.get("valid_name") or "", "rank": w.get("rank") or "",
                        **{t: w.get(t) or "" for t in TAXO}})
            row["name_source"] = "worms"
        if s.get("scientificName"):
            if not row["scientificName"]:
                row["name_source"] = "stac"
            row["scientificName"] = s["scientificName"]  # name as published with the model
        if s.get("stac"):
            row.update({"group": s["group"], "methods": ";".join(s["methods"]),
                        "has_ensemble": "ensemble" in s["methods"], "n_scenarios": len(s["scenarios"]),
                        "scenarios": "all" if s["scenarios"] == SCEN_ORDER else ";".join(s["scenarios"]), "fit_n_points": s["fit_n_points"] or "",
                        "hab_depth": s["hab_depth"]})
        if row["valid_AphiaID"] in ("NA", None):
            row["valid_AphiaID"] = ""
        row["in_bat_species_csv"] = i in bat_ids
        row["eu_protected"] = i in prot_ids
        rows.append(row)

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=COLUMNS)
        wr.writeheader()
        wr.writerows(rows)

    named = sum(1 for r in rows if r["scientificName"])
    by_src = {}
    for r in rows:
        by_src[r["name_source"] or "unresolved"] = by_src.get(r["name_source"] or "unresolved", 0) + 1
    LOG.info("wrote %s: %d rows, %d named, %d unresolved; name/taxonomy source %s; "
             "no STAC metadata %d; ensemble %d; in BAT CSV %d; EU protected %d; source list %s",
             out, len(rows), named, len(rows) - named, by_src,
             sum(1 for r in rows if r["group"] == ""), sum(1 for r in rows if r["has_ensemble"] is True),
             sum(1 for r in rows if r["in_bat_species_csv"]), sum(1 for r in rows if r["eu_protected"]),
             splist_key)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--output", default=str(HERE / "data" / "mpaeu_sdm_species.csv"))
    ap.add_argument("--cache-dir", default=os.path.join(tempfile.gettempdir(), "mpaeu_sdm_species_cache"))
    ap.add_argument("--bat-species-csv", default=str(HERE / "data" / "species-details.csv"))
    ap.add_argument("--protected-csv", default=str(HERE.parent / "BAT-eu_protected_marine_lists"
                                                    / "eu_protected_marine_species.csv"))
    ap.add_argument("--workers", type=int, default=16, help="parallel STAC item downloads")
    ap.add_argument("--refresh", action="store_true", help="ignore cached STAC items / WoRMS records")
    ap.add_argument("--log-level", default="INFO")
    args = ap.parse_args(argv)
    logging.basicConfig(level=args.log_level.upper(), format="%(asctime)s %(levelname)s %(message)s")
    if args.refresh:
        wf = Path(args.cache_dir) / "worms.json"
        if wf.exists():
            wf.unlink()
    try:
        return build(args)
    except Exception as e:  # noqa: BLE001
        LOG.error("%s: %s", type(e).__name__, e)
        return 1


if __name__ == "__main__":
    sys.exit(main())
