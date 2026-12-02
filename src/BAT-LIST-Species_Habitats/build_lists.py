#!/usr/bin/env python
"""Build the EU protected MARINE species and habitat lists.

Outputs (UTF-8, comma-separated):
    eu_protected_marine_species.csv
    eu_protected_marine_habitats.csv
    build_log.json            (machine-readable counts and unresolved names, used by VALIDATION.md)

Inputs are cached under raw/ (official texts, transcriptions of web/PDF-only sources, HELCOM XLSX files,
EUNIS crosswalks). Taxon names are resolved with the public WoRMS REST API and then matched to GBIF, OBIS and the
Catalogue of Life (ChecklistBank); every response is cached in raw/{worms,gbif,obis,col}_cache/ so re-runs are offline
and reproducible. Delete a cache folder to refresh that source.

Usage:
    python build_lists.py [--mpaeu-csv PATH] [--delay SECONDS] [--col-dataset 3LR] [--col-xr-dataset 3LXR]

Env vars: MPAEU_SPECIES_CSV, PROTECTED_LISTS_DELAY, COL_DATASET, COL_XR_DATASET.
Exit codes: 0 ok, 1 API/other error, 2 invalid input (missing or malformed input file).

Only the Python standard library and openpyxl are needed (pandas is NOT used here on purpose).

How the build works (main() at the bottom runs these steps in order):
    1. Load the MPA Europe species-details.csv: which AphiaIDs have a published SDM, and under which licence.
    2. Read every source listing (load_hd, load_bd, load_ospar, load_barcelona, load_helcom, load_eu1241). Each listed
       name becomes one "listing" dict: {source, field, value, entry, common, note, src}, see L().
    3. resolve_listings(): parse each listed name, match it in WoRMS, follow synonyms to the accepted name, map
       subspecies to their species, and expand "all species of genus/family X" listings (HIGHER).
    4. build_species(): merge all listings of the same accepted AphiaID into one row, keep marine/brackish taxa only,
       link the MPA Europe SDM, and add the GBIF, OBIS and Catalogue of Life ids (gbif_for, obis_for, col_for).
    5. build_habitats(): one row per protected habitat (HD Annex I, OSPAR, Barcelona, HELCOM), with EUNIS 2022 codes,
       the matching MPA Europe habitat product(s) and the AphiaIDs/GBIF/OBIS/COL ids of the habitat's key species.
    6. Write the two CSVs and build_log.json (LOG): validate_lists.py reads all three to write VALIDATION.md.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import OrderedDict, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))      # folder of this script; the CSVs are written here
RAW = os.path.join(HERE, "raw")                         # cached source texts and API responses
CACHE = os.path.join(RAW, "worms_cache")                # one JSON file per WoRMS request
WORMS = "https://www.marinespecies.org/rest/"           # WoRMS REST API base URL
# List of species modelled by MPA Europe (AphiaID, species name, licence), from the mpaeu_maps repository
DEFAULT_MPAEU_CSV = os.path.join(HERE, "..", "BIO-MPA-mpaeu_maps-main", "species-details.csv")
BUILD_DATE = "2026-11-30"                               # written to build_log.json; update when the sources are refreshed

# ---- Output files (written next to this script) --------------------------------------------------------------------
SPECIES_CSV = os.path.join(HERE, "eu_protected_marine_species.csv")
HABITAT_CSV = os.path.join(HERE, "eu_protected_marine_habitats.csv")
BUILD_LOG_JSON = os.path.join(HERE, "build_log.json")

# ---- Input files under raw/ (official texts and transcriptions; see README.md "Sources") -------------------------
HD_SPECIES_TSV = os.path.join(RAW, "hd_92-43-EEC_annexes_II_IV_V_transcribed.tsv")           # HD Annex II/IV/V
HD_HABITATS_TSV = os.path.join(RAW, "hd_92-43-EEC_annex_I_marine_coastal_transcribed.tsv")   # HD Annex I (marine/coastal)
BD_TSV = os.path.join(RAW, "bd_2009-147-EC_annex_I_transcribed.tsv")                         # Birds Directive Annex I
OSPAR_TSV = os.path.join(RAW, "ospar_2008-06_list_transcribed.tsv")                          # OSPAR species + habitats
BARC_SPECIES_TXT = os.path.join(RAW, "barcelona_decision_IG26-4_COP23_2023.txt")             # Barcelona Annex II/III
BARC_AMENDMENT_TXT = os.path.join(RAW, "barcelona_decision_IG27-7.txt")                      # 2025 amendments
BARC_HABITATS_TXT = os.path.join(RAW, "barcelona_decision_IG24-7_COP21_2019.txt")            # Barcelona habitat list
EU1241_TSV = os.path.join(RAW, "eu_2019-1241_annex_I_prohibited_species_transcribed.tsv")    # Reg. 2019/1241 Annex I
HELCOM_DIR = os.path.join(RAW, "helcom_rl2024")                                              # HELCOM Red List XLSX files
EUNIS_CROSSWALK_CSV = os.path.join(RAW, "eunis", "crosswalk_Annex_I_to_EUNIS_M_2022.csv")    # from export_eunis_crosswalk.R
EUNIS_CODES_CSV = os.path.join(RAW, "eunis", "eunis_marine_2022_codes.csv")                  # from export_eunis_crosswalk.R

# ---- HTTP settings shared by the WoRMS, GBIF, OBIS and ChecklistBank clients --------------------------------------
DEFAULT_DELAY = 0.3          # seconds before each uncached request (override: --delay / PROTECTED_LISTS_DELAY)
MAX_ATTEMPTS = 6             # tries per request before the build stops with exit code 1
HTTP_TIMEOUT = 120           # seconds to wait for one response
HTTP_HEADERS = {"User-Agent": "eu-protected-marine-lists/1.0 (research build script)", "Accept": "application/json"}
WORMS_NOT_FOUND_CODES = (204, 400, 404)   # WoRMS HTTP answers meaning "no such record" (cached as None, not an error)
NOT_FOUND_CODES = (400, 404, 410)         # the same for GBIF, OBIS and ChecklistBank
WORMS_PAGE_SIZE = 50         # WoRMS returns paged lists 50 records at a time
WORMS_MATCH_BATCH = 50       # names per AphiaRecordsByMatchNames request (WoRMS maximum)

# ---- Name matching -------------------------------------------------------------------------------------------------
# A fuzzy WoRMS match ('near_2', 'near_3') is accepted only if genus and epithet are at least this similar (0-1)
# to the listed name.
FUZZY_GENUS_MIN_SIMILARITY = 0.85
FUZZY_EPITHET_MIN_SIMILARITY = 0.8
# Ranks below species. Listed taxa at these ranks are mapped to their species (species_of)...
INFRA_RANKS_TO_SPECIES = ("subspecies", "variety", "forma", "natio", "form", "subvariety")
# ...and these are the ones skipped when expanding a genus/family, or checked for a non-marine subspecies.
INFRA_RANKS = ("subspecies", "variety", "forma")
# Prefix of the WoRMS LSID; GBIF's copy of the WoRMS checklist stores AphiaIDs as "<prefix><AphiaID>".
WORMS_LSID_PREFIX = "urn:lsid:marinespecies.org:taxname:"
VERNACULAR_LANGUAGE = "eng"   # WoRMS language code of the common name used when a source list gives none

# ---- Text extracted from the Barcelona decision PDFs ---------------------------------------------------------------
PDF_PAGE_HEADER_PREFIX = "UNEP/MED"                 # running header on every page (skipped)
PDF_PAGE_NUMBER = re.compile(r"Page \d+")           # page number lines (skipped)
BARC_ANNEX_HEADINGS = {"Annex II:": "II", "Annex III:": "III"}   # heading line -> annex the following species are in

# ---- HELCOM Red List -----------------------------------------------------------------------------------------------
HELCOM_THREATENED = ("CR", "EN", "VU")   # categories kept (critically endangered, endangered, vulnerable)
# All Red List categories that can start a species row (used to count every assessed row)
HELCOM_ALL_CATEGORIES = ("RE", "CR", "EN", "VU", "NT", "LC", "DD", "NA", "NE")

# Short source labels (with version / date) written to the `sources` columns.
SRC = {
    "HD": "HD 92/43/EEC Annex {annex} (EUR-Lex consolidated 01992L0043-20250714)",
    "HD_I": "HD 92/43/EEC Annex I (EUR-Lex consolidated 01992L0043-20250714)",
    "BD": "BD 2009/147/EC Annex I (EUR-Lex consolidated 02009L0147-20190626)",
    "OSPAR": "OSPAR Agreement 2008-06 (current text, amended 2021)",
    "BARC": "Barcelona SPA/BD Protocol Annex {annex} (Decision IG.26/4 COP23 2023 + Decision IG.27/7 COP24 2025)",
    "BARC_HAB": "Barcelona Reference List of Marine Habitat Types (Decision IG.24/7 Annex VII, COP21 2019)",
    "HELCOM": "HELCOM Red List II 2024 (BSEP Red List II species, June 2025; Annex {annex} XLSX)",
    "HELCOM_HAB": "HELCOM Red List II 2024 habitats/biotopes (June 2025; {annex} XLSX)",
    "EU1241": "Reg. (EU) 2019/1241 Annex I prohibited species (EUR-Lex consolidated 02019R1241-20260101)",
    "EUNIS": "EUNIS marine 2022 <-> Annex I crosswalk (EEA, via CRAN eunis.habitats 0.1.0)",
    "MPAEU": "MPA Europe stacked-SDM habitat products (s3://obis-maps/sdm/habitat/, codes/post_habitat.R)",
}

# MPA Europe habitat products (IDs confirmed with `aws s3 ls --no-sign-request s3://obis-maps/sdm/habitat/model=mpaeu/`)
# and the AphiaIDs they are stacked from (BIO-MPA-mpaeu_sdm-main/codes/post_habitat.R, `biogenic_groups`).
MPAEU_PRODUCTS = OrderedDict([
    ("seagrass", [145794, 145793, 145795]),
    ("kelp", [145725, 145728, 234483, 145735, 145724]),
    ("corals", [1245747, 135209, 135168]),
    ("bivalves_beds", [140480, 140481, 140467, 140658]),
    ("maerl", [145165, 145170, 145199]),
    ("polychaete_reefs", [130866, 130867]),
])

# Everything the build wants to report goes into LOG, which is saved as build_log.json at the end.
#   warnings             free-text messages (aliases used, names matched via alternatives, ...)
#   unresolved           listed names with no acceptable WoRMS match (left out of the species CSV)
#   non_marine_excluded  names that resolved to taxa WoRMS does not flag as marine or brackish (left out)
#   fuzzy_matches        non-exact WoRMS matches that were accepted (worth a manual check)
#   rejected_fuzzy       non-exact WoRMS candidates that were too different from the listed name
#   higher_taxa          genus/family listings kept at that rank (not expanded to species)
#   expansions           genus/family listings expanded to their European marine species
#   counts               numbers per source / per output, shown in VALIDATION.md
#   gbif, obis, col      (added by build_species) one entry per species row with its match result
LOG: dict = {"warnings": [], "unresolved": [], "non_marine_excluded": [], "fuzzy_matches": [], "rejected_fuzzy": [],
             "higher_taxa": [], "expansions": {}, "counts": {}}

# --------------------------------------------------------------------------------------------- WoRMS client
# Seconds to wait before each uncached API request (all four APIs). Retries wait longer: delay * (1, 3, 5, ...).
# Set with --delay / PROTECTED_LISTS_DELAY.
_DELAY = DEFAULT_DELAY


def worms(path: str, params: dict | list | None = None):
    """GET a WoRMS REST endpoint with an on-disk cache. Returns parsed JSON or None (204/400/404).

    `params` may be a list of (key, value) pairs so the same key can repeat (e.g. scientificnames[]=A&scientificnames[]=B).
    The cache file name is the SHA-1 of the full URL, so the same request is only ever sent once; "not found" answers
    (None) are cached too. Up to 6 attempts are made before a RuntimeError is raised (exit code 1)."""
    qs = ("?" + urllib.parse.urlencode(params, doseq=True)) if params else ""
    url = WORMS + path + qs
    key = hashlib.sha1(url.encode("utf-8")).hexdigest()
    fn = os.path.join(CACHE, key + ".json")
    if os.path.exists(fn):   # cached: no network request
        with open(fn, encoding="utf-8") as f:
            return json.load(f)["data"]
    data, last_err = None, None
    for attempt in range(MAX_ATTEMPTS):
        time.sleep(_DELAY * (1 + 2 * attempt))
        try:
            req = urllib.request.Request(url, headers=HTTP_HEADERS)
            with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as r:
                body = r.read()
            data = json.loads(body) if body.strip() else None
            last_err = None
            break
        except urllib.error.HTTPError as e:
            if e.code in WORMS_NOT_FOUND_CODES:
                data, last_err = None, None
                break
            last_err = f"HTTP {e.code}"
        except Exception as e:  # network hiccup: retry
            last_err = repr(e)
    if last_err is not None:
        raise RuntimeError(f"WoRMS request failed after retries: {url}: {last_err}")
    os.makedirs(CACHE, exist_ok=True)
    with open(fn, "w", encoding="utf-8") as f:
        json.dump({"url": url, "data": data}, f)
    return data


def record(aphia_id: int) -> dict | None:
    """The full WoRMS record of one AphiaID (name, rank, status, valid_AphiaID, classification, habitat flags)."""
    return worms(f"AphiaRecordByAphiaID/{int(aphia_id)}")


def match_names(names: list[str]) -> dict[str, list]:
    """Match many scientific names in WoRMS (TAXAMATCH, batches of 50). Returns {name: [candidate records]}.

    Each candidate has a `match_type` ('exact', 'exact_genus', 'near_1', 'phonetic', ...); choose() picks the best one.
    marine_only=false so that non-marine taxa are found too and can be reported as excluded, not as unresolved."""
    out = {}
    uniq = sorted(set(n for n in names if n))
    for i in range(0, len(uniq), WORMS_MATCH_BATCH):
        chunk = uniq[i:i + WORMS_MATCH_BATCH]
        res = worms("AphiaRecordsByMatchNames", [("scientificnames[]", n) for n in chunk] + [("marine_only", "false")])
        res = res or [[] for _ in chunk]
        for n, r in zip(chunk, res):
            out[n] = r or []
    return out


def is_marine(rec: dict) -> bool:
    """True if WoRMS flags the taxon as marine or brackish (the scope of these lists)."""
    return bool(rec and (rec.get("isMarine") == 1 or rec.get("isBrackish") == 1))


def species_of(rec: dict) -> tuple[dict, str | None]:
    """Map an accepted infraspecific record to its parent species. Returns (species_record, note)."""
    rank = (rec.get("rank") or "").lower()
    if rank in INFRA_RANKS_TO_SPECIES:
        parent = rec.get("parentNameUsageID")
        prec = record(parent) if parent else None
        if prec and (prec.get("rank") or "").lower() == "species":
            if prec.get("status") != "accepted" and prec.get("valid_AphiaID"):
                prec = record(prec["valid_AphiaID"]) or prec
            return prec, f"listed infraspecific taxon {rec['scientificname']} (AphiaID {rec['AphiaID']}) mapped to its species"
    return rec, None


_children_cache: dict[int, list] = {}


def species_descendants(aphia_id: int) -> list[dict]:
    """All accepted marine species under a higher taxon (recursive AphiaChildrenByAphiaID, marine_only=true)."""
    out, stack, seen = [], [aphia_id], set()
    while stack:
        tid = stack.pop()
        if tid in seen:
            continue
        seen.add(tid)
        offset = 1
        while True:
            ch = worms(f"AphiaChildrenByAphiaID/{tid}", {"marine_only": "true", "offset": offset}) or []
            for c in ch:
                if c.get("status") != "accepted":
                    continue
                if (c.get("rank") or "").lower() == "species":
                    out.append(c)
                elif (c.get("rank") or "").lower() not in INFRA_RANKS:
                    stack.append(c["AphiaID"])
            if len(ch) < WORMS_PAGE_SIZE:   # a short page is the last one
                break
            offset += WORMS_PAGE_SIZE
    return out


# WoRMS distribution localities that count as "European waters" when a genus/family listing is expanded to species:
# the ERMS scope, OSPAR/HELCOM areas, named European seas, and the EEZs of EU/EEA and neighbouring countries.
EUROPEAN_LOCALITY = re.compile(
    r"European waters \(ERMS scope\)|^OSPAR Region|HELCOM|Mediterranean|Black Sea|Baltic|North Sea|Adriatic|Aegean|Ionian|"
    r"Tyrrhenian|Ligurian|Alboran|Balearic|Biscay|Celtic Sea|English Channel|Kattegat|Skagerrak|Wadden|Gulf of Bothnia|"
    r"Gulf of Finland|Gulf of Riga|Barents|Norwegian Sea|"
    r"\b(?:Belgian|Dutch|German|Danish|Swedish|Finnish|Polish|Estonian|Latvian|Lithuanian|French|Spanish|Portuguese|Italian|"
    r"Maltese|Greek|Croatian|Slovenian|Cypriote|Cypriot|Bulgarian|Romanian|Irish|Norwegian|Icelandic|Faeroe|Azores|Madeiran|"
    r"Canary Islands|United Kingdom|Montenegrin|Albanian)\s+Exclusive\s+[Ee]conomic", re.I)


def in_european_waters(aphia_id: int) -> bool:
    """True if WoRMS has a distribution record in European seas / EU-EEA EEZs (incl. 'European waters (ERMS scope)')."""
    d = worms(f"AphiaDistributionsByAphiaID/{aphia_id}") or []
    return any(EUROPEAN_LOCALITY.search(x.get("locality") or "") for x in d)


def english_vernacular(aphia_id: int) -> str:
    """First English common name WoRMS has for the taxon ('' if none). Used when no source listing gives one."""
    v = worms(f"AphiaVernacularsByAphiaID/{aphia_id}") or []
    eng = [x["vernacular"] for x in v if x.get("language_code") == VERNACULAR_LANGUAGE and x.get("vernacular")]
    return eng[0].strip() if eng else ""


def synonym_ids(aphia_id: int) -> set[int]:
    """AphiaIDs of all WoRMS synonyms of an accepted taxon. Used to find an MPA Europe SDM published under an old name,
    and to accept a COL record that points to a WoRMS synonym."""
    ids, offset = set(), 1
    while True:   # WoRMS returns at most 50 records per page; offset is 1-based
        s = worms(f"AphiaSynonymsByAphiaID/{aphia_id}", {"offset": offset}) or []
        ids.update(int(x["AphiaID"]) for x in s if x.get("AphiaID"))
        if len(s) < WORMS_PAGE_SIZE:
            break
        offset += WORMS_PAGE_SIZE
    return ids


# --------------------------------------------------------------------------------------------- GBIF client
GBIF = "https://api.gbif.org/"
GBIF_CACHE = os.path.join(RAW, "gbif_cache")
GBIF_WORMS_DATASET = "2d59e5db-57ad-41ff-97d6-11f5fb264527"   # 'World Register of Marine Species' checklist in GBIF
GBIF_FUZZY_MIN_CONF = 90   # a FUZZY GBIF name match is only trusted (key filled in) at this confidence or higher


def gbif(path: str, params: dict | None = None):
    """GET a GBIF API endpoint with an on-disk cache (raw/gbif_cache). Returns parsed JSON or None (404/410)."""
    url = GBIF + path + ("?" + urllib.parse.urlencode(params) if params else "")
    fn = os.path.join(GBIF_CACHE, hashlib.sha1(url.encode("utf-8")).hexdigest() + ".json")
    if os.path.exists(fn):
        with open(fn, encoding="utf-8") as f:
            return json.load(f)["data"]
    data, last_err = None, None
    for attempt in range(MAX_ATTEMPTS):
        time.sleep(_DELAY * (1 + 2 * attempt))
        try:
            req = urllib.request.Request(url, headers=HTTP_HEADERS)
            with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as r:
                body = r.read()
            data, last_err = (json.loads(body) if body.strip() else None), None
            break
        except urllib.error.HTTPError as e:
            if e.code in NOT_FOUND_CODES:
                data, last_err = None, None
                break
            last_err = f"HTTP {e.code}"
        except Exception as e:
            last_err = repr(e)
    if last_err is not None:
        raise RuntimeError(f"GBIF request failed after retries: {url}: {last_err}")
    os.makedirs(GBIF_CACHE, exist_ok=True)
    with open(fn, "w", encoding="utf-8") as f:
        json.dump({"url": url, "data": data}, f)
    return data


def _gbif_match_v1(name, kingdom, phylum, rank=None):
    """GBIF Backbone name match (v1 API, strict mode). Kingdom/phylum/rank hints avoid matching a homonym in another group."""
    p = {"name": name, "strict": "true", "verbose": "false"}
    if rank:
        p["rank"] = rank
    if kingdom:
        p["kingdom"] = kingdom
    if phylum:
        p["phylum"] = phylum
    return gbif("v1/species/match", p)


def _gbif_match_v2(name, kingdom, phylum, rank=None):
    """Fallback for when the v1 match API fails: same match through the v2 API, reshaped to look like a v1 answer."""
    p = {"scientificName": name}
    if rank:
        p["taxonRank"] = rank
    if kingdom:
        p["kingdom"] = kingdom
    if phylum:
        p["phylum"] = phylum
    d = gbif("v2/species/match", p)
    if not d:
        return None
    u, dg = d.get("usage") or {}, d.get("diagnostics") or {}
    acc = d.get("acceptedUsage") or {}
    return {"usageKey": int(u["key"]) if u.get("key") else None, "acceptedUsageKey": int(acc["key"]) if acc.get("key") else None,
            "scientificName": u.get("name"), "canonicalName": u.get("canonicalName"), "rank": u.get("rank"),
            "status": u.get("status"), "matchType": dg.get("matchType", "NONE"), "confidence": dg.get("confidence")}


_gbif_cache_mem: dict[int, dict] = {}


def gbif_for(aid: int) -> dict:
    """GBIF Backbone match for a WoRMS accepted AphiaID. Returns dict with key/name/rank/match_type/confidence/note.

    Steps: (1) match the WoRMS accepted name in GBIF, with WoRMS kingdom+phylum as hints, retrying with kingdom only;
    (2) fill in the key only for an EXACT match or a FUZZY match with confidence >= GBIF_FUZZY_MIN_CONF, using the
    accepted key if GBIF matched a synonym; (3) cross-check: look the AphiaID up in GBIF's own copy of the WoRMS
    checklist and compare the backbone key GBIF links it to (xcheck = agrees / MISMATCH / no link)."""
    if aid in _gbif_cache_mem:   # each AphiaID is matched once per run (species rows and habitat key species share it)
        return _gbif_cache_mem[aid]
    rec = record(aid) or {}
    name, kingdom, phylum = rec.get("scientificname") or "", rec.get("kingdom") or "", rec.get("phylum") or ""
    rank = (rec.get("rank") or "").upper() or None   # WoRMS rank (SPECIES, GENUS, ...) disambiguates uninomials
    notes, hints = [], "kingdom+phylum"
    m = None
    # Try with kingdom+phylum first; WoRMS and GBIF sometimes put a taxon in different phyla, so retry with kingdom only.
    for k, ph, h in ((kingdom, phylum, "kingdom+phylum"), (kingdom, None, "kingdom only")):
        try:
            m = _gbif_match_v1(name, k, ph, rank)
        except RuntimeError:
            m = None
        if m is None:  # v1 unavailable/deprecated -> v2
            m = _gbif_match_v2(name, k, ph, rank)
        if m and m.get("matchType") not in (None, "NONE"):
            hints = h
            break
    mt = (m or {}).get("matchType") or "NONE"
    conf = (m or {}).get("confidence")
    key = None
    if mt == "EXACT" or (mt == "FUZZY" and (conf or 0) >= GBIF_FUZZY_MIN_CONF):
        key = m.get("acceptedUsageKey") or m.get("usageKey")
    elif mt == "FUZZY":
        notes.append(f"GBIF FUZZY match '{m.get('scientificName')}' (confidence {conf}) below {GBIF_FUZZY_MIN_CONF}: key left empty")
    elif mt == "HIGHERRANK":
        notes.append(f"GBIF HIGHERRANK match only ('{m.get('scientificName')}', {m.get('rank')}): key left empty")
    gname, grank = "", ""
    if key:
        if m.get("acceptedUsageKey") and m["acceptedUsageKey"] != m.get("usageKey"):
            a = gbif(f"v1/species/{key}") or {}
            gname, grank = a.get("scientificName", ""), a.get("rank", "")
            notes.append(f"GBIF matched synonym '{m.get('scientificName')}' (usageKey {m.get('usageKey')}); accepted key used")
        else:
            gname, grank = m.get("scientificName", ""), m.get("rank", "")
        if hints != "kingdom+phylum":
            notes.append(f"GBIF match needed {hints} hint (phylum differs between WoRMS and GBIF)")
    # cross-check: backbone key that GBIF's own copy of the WoRMS checklist links this AphiaID to
    xk = None
    lst = gbif("v1/species", {"datasetKey": GBIF_WORMS_DATASET, "sourceId": f"{WORMS_LSID_PREFIX}{aid}"}) or {}
    for r in lst.get("results") or []:
        if r.get("nubKey"):
            nk = r["nubKey"]
            nu = gbif(f"v1/species/{nk}") or {}
            xk = nu.get("acceptedKey") if nu.get("taxonomicStatus") not in (None, "ACCEPTED") and nu.get("acceptedKey") else nk
            break
    xcheck = "no WoRMS-checklist link in GBIF" if xk is None else ("agrees" if key == xk else "MISMATCH")
    if xk is not None and key != xk:
        xn = (gbif(f"v1/species/{xk}") or {}).get("scientificName", "?")
        notes.append(f"GBIF cross-check: GBIF's WoRMS checklist links AphiaID {aid} to backbone key {xk} ({xn})"
                     + (f", not {key}" if key else "; not filled in because the name match was not accepted"))
    out = {"gbif_taxon_key": key or "", "gbif_scientific_name": gname, "gbif_rank": grank, "gbif_match_type": mt,
           "gbif_confidence": conf if conf is not None else "", "xcheck": xcheck, "xkey": xk, "notes": notes}
    _gbif_cache_mem[aid] = out
    return out


# --------------------------------------------------------------------------------------------- OBIS + Catalogue of Life
OBIS = "https://api.obis.org/v3/"
OBIS_CACHE = os.path.join(RAW, "obis_cache")
CLB = "https://api.checklistbank.org/"
COL_CACHE = os.path.join(RAW, "col_cache")
COL_DATASET = "3LR"        # alias of the latest Catalogue of Life release (resolved once to a numeric key and cached)
COL_XR_DATASET = "3LXR"    # latest COL eXtended Release, queried only when the base release has no usable match
COL_ACCEPT = ("exact", "variant", "canonical")   # ChecklistBank match types that count as the same name
COL_ACCEPTED_STATUSES = ("accepted", "provisionally accepted")   # other statuses are synonyms -> use their parent
# COL source datasets whose ids are known to WoRMS as external ids (AphiaExternalIDByAphiaID?type=...)
COL_SOURCE_WORMS_XREF = {"ITIS": "tsn", "AlgaeBase": "algaebase", "FishBase": "fishbase"}


def _cached_get(url: str, cache_dir: str, label: str, none_codes=NOT_FOUND_CODES):
    """GET a JSON endpoint with an on-disk cache (key = sha1(url)), shared polite delay and retries."""
    fn = os.path.join(cache_dir, hashlib.sha1(url.encode("utf-8")).hexdigest() + ".json")
    if os.path.exists(fn):
        with open(fn, encoding="utf-8") as f:
            return json.load(f)["data"]
    data, last_err = None, None
    for attempt in range(MAX_ATTEMPTS):
        time.sleep(_DELAY * (1 + 2 * attempt))
        try:
            req = urllib.request.Request(url, headers=HTTP_HEADERS)
            with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as r:
                body = r.read()
            data, last_err = (json.loads(body) if body.strip() else None), None
            break
        except urllib.error.HTTPError as e:
            if e.code in none_codes:
                data, last_err = None, None
                break
            last_err = f"HTTP {e.code}"
        except Exception as e:
            last_err = repr(e)
    if last_err is not None:
        raise RuntimeError(f"{label} request failed after retries: {url}: {last_err}")
    os.makedirs(cache_dir, exist_ok=True)
    with open(fn, "w", encoding="utf-8") as f:
        json.dump({"url": url, "data": data}, f)
    return data


def obis(path: str, params: dict | None = None):
    """GET an OBIS API v3 endpoint (cached in raw/obis_cache)."""
    return _cached_get(OBIS + path + ("?" + urllib.parse.urlencode(params) if params else ""), OBIS_CACHE, "OBIS")


def clb(path: str, params: dict | None = None):
    """GET a ChecklistBank API endpoint (cached in raw/col_cache). ChecklistBank hosts the Catalogue of Life releases."""
    return _cached_get(CLB + path + ("?" + urllib.parse.urlencode(params) if params else ""), COL_CACHE, "ChecklistBank")


def pick_obis(results: list, aid: int) -> dict | None:
    """Choose the OBIS taxon among the results of a name lookup: the one whose accepted id is the AphiaID, else the first
    accepted one, else the first one (homonyms across kingdoms come back as several results)."""
    if not results:
        return None
    for r in results:
        if r.get("acceptedNameUsageID") == aid or r.get("taxonID") == aid:
            return r
    acc = [r for r in results if r.get("taxonomicStatus") == "accepted"]
    return (acc or results)[0]


_obis_mem: dict[int, dict] = {}


def obis_for(aid: int) -> dict:
    """OBIS taxon for a WoRMS accepted AphiaID, looked up by the accepted name (GET /v3/taxon/{name}).

    OBIS uses WoRMS as its backbone, so the OBIS taxonID of the accepted name should equal the AphiaID: anything else is
    flagged MISMATCH. When the name is unknown to OBIS, /v3/taxon/{aphiaid} is tried (match type BY_ID). obis_records is the
    number of OBIS occurrence records of that taxon (GET /v3/statistics?taxonid=..., children included)."""
    if aid in _obis_mem:
        return _obis_mem[aid]
    rec = record(aid) or {}
    name = rec.get("scientificname") or ""
    notes = []
    res = (obis("taxon/" + urllib.parse.quote(name)) or {}).get("results") or [] if name else []
    hit, mt = pick_obis(res, aid), ""
    if hit:
        mt = "EXACT" if hit.get("taxonomicStatus") == "accepted" else "SYNONYM"
        if mt == "SYNONYM":
            notes.append(f"OBIS lists '{name}' as {hit.get('taxonomicStatus')} (taxonID {hit.get('taxonID')}); "
                         f"its accepted id {hit.get('acceptedNameUsageID')} is used")
    else:
        byid = (obis(f"taxon/{aid}") or {}).get("results") or []
        hit = byid[0] if byid else None
        if hit:
            mt = "BY_ID"
            notes.append(f"OBIS has no taxon named '{name}'; found by AphiaID as '{hit.get('scientificName')}'")
    tid = (hit.get("acceptedNameUsageID") or hit.get("taxonID")) if hit else None
    oname = ""
    if tid:
        if tid != hit.get("taxonID"):
            acc = ((obis(f"taxon/{tid}") or {}).get("results") or [{}])[0]
            oname = acc.get("scientificName") or hit.get("acceptedNameUsage") or ""
        else:
            oname = hit.get("scientificName") or ""
    nrec = ""
    if tid:
        st = obis("statistics", {"taxonid": tid}) or {}
        nrec = st.get("records", "")
    xcheck = "no OBIS taxon" if not tid else ("agrees" if int(tid) == aid else "MISMATCH")
    if xcheck == "MISMATCH":
        notes.append(f"OBIS cross-check: OBIS taxonID {tid} ({oname}) differs from the WoRMS accepted AphiaID {aid}")
    if not tid:
        notes.append(f"OBIS: no taxon for '{name}' or AphiaID {aid} (no OBIS occurrence records indexed under it)")
    out = {"obis_taxon_id": tid or "", "obis_scientific_name": oname, "obis_match_type": mt or "NONE", "obis_records": nrec,
           "obis_xcheck": xcheck, "notes": notes}
    _obis_mem[aid] = out
    return out


_col_ds: dict[str, dict] = {}


def col_dataset(alias: str) -> dict:
    """Resolve a ChecklistBank release alias (3LR / 3LXR) to {key, alias, version, doi}. Cached, so a build keeps using the
    release it first saw until raw/col_cache is deleted."""
    if alias not in _col_ds:
        d = clb(f"dataset/{alias}") or {}
        if not d.get("key"):
            raise RuntimeError(f"ChecklistBank dataset {alias} could not be resolved")
        _col_ds[alias] = {"key": d["key"], "alias": d.get("alias") or alias, "version": d.get("version") or "",
                          "doi": d.get("doi") or "", "title": d.get("title") or ""}
    return _col_ds[alias]


def col_decision(m: dict | None) -> tuple[str, str | None, str | None]:
    """From a ChecklistBank match response return (match_type, matched usage id, ACCEPTED usage id or None).
    Only exact/variant/canonical matches are accepted; a synonym usage resolves to its parent (the accepted usage)."""
    if not m:
        return "none", None, None
    mt = (m.get("type") or "none").lower()
    u = m.get("usage") or {}
    if mt not in COL_ACCEPT or not u.get("id"):
        return mt, u.get("id"), None
    st = (u.get("status") or "").lower()
    if st in COL_ACCEPTED_STATUSES:
        return mt, u["id"], u["id"]
    return mt, u["id"], u.get("parentId")   # synonyms: parentId is the accepted name usage


_source_ds: dict[int, dict] = {}


def col_source_check(ds_key: int, col_id: str, aid: int) -> tuple[str, str, list]:
    """Cross-check a COL taxon against WoRMS through COL's own provenance (GET /dataset/{key}/taxon/{id}/source).
    WoRMS-hosted source datasets carry the AphiaID; ITIS/AlgaeBase/FishBase source ids are compared with the external ids
    WoRMS stores for the AphiaID. Returns (col_source, xcheck, notes)."""
    src = clb(f"dataset/{ds_key}/taxon/{urllib.parse.quote(col_id)}/source") or {}
    sk, sid = src.get("sourceDatasetKey"), str(src.get("sourceId") or "")
    if not sk:
        return "", "no source record", []
    if sk not in _source_ds:
        d = clb(f"dataset/{sk}") or {}
        _source_ds[sk] = {"alias": d.get("alias") or d.get("title") or str(sk), "url": d.get("url") or ""}
    s = _source_ds[sk]
    label = s["alias"]
    if "marinespecies.org" in s["url"] or label.startswith("WoRMS") or "marinespecies.org:taxname:" in sid:
        num = sid.rsplit(":", 1)[-1]
        if num.isdigit() and int(num) == aid:
            return label, "agrees (WoRMS AphiaID)", []
        syn = synonym_ids(aid) if num.isdigit() else set()
        if num.isdigit() and int(num) in syn:
            return label, "agrees (WoRMS synonym)", [f"COL cross-check: COL source record is WoRMS AphiaID {num}, a synonym of {aid}"]
        return label, "MISMATCH", [f"COL cross-check: COL taxon {col_id} comes from {label} id {sid}, not AphiaID {aid}"]
    xt = COL_SOURCE_WORMS_XREF.get(label)
    if xt:
        ext = [str(x) for x in (worms(f"AphiaExternalIDByAphiaID/{aid}", {"type": xt}) or [])]
        if not ext:
            return label, f"no WoRMS {xt} id", []
        if sid in ext:
            return label, f"agrees ({label} {xt})", []
        return label, "MISMATCH", [f"COL cross-check: COL taxon {col_id} comes from {label} id {sid}; WoRMS links AphiaID "
                                   f"{aid} to {xt} {', '.join(ext)}"]
    return label, "no cross-reference", []


_col_mem: dict[int, dict] = {}


def col_for(aid: int) -> dict:
    """Catalogue of Life match for a WoRMS accepted AphiaID (ChecklistBank GET /dataset/{key}/match/nameusage with the
    accepted name, its WoRMS authority, rank and kingdom). Base release first, then COL XR; kingdom-free retry like GBIF."""
    if aid in _col_mem:
        return _col_mem[aid]
    rec = record(aid) or {}
    name, auth = rec.get("scientificname") or "", rec.get("authority") or ""
    rank, kingdom = (rec.get("rank") or "").lower(), rec.get("kingdom") or ""
    notes, best = [], None
    # Try 4 lookups in order and stop at the first one that gives an accepted usage:
    # base release with kingdom, base release without kingdom, then the same two in the eXtended Release.
    # `best` keeps the first answer, replaced only by one that does give an accepted id, so a failed match is still
    # reported with its match type.
    for alias in (COL_DATASET, COL_XR_DATASET):
        ds = col_dataset(alias)
        for k in (kingdom, None):
            p = {"q": name, "rank": rank}
            if auth:
                p["authorship"] = auth
            if k:
                p["kingdom"] = k
            m = clb(f"dataset/{ds['key']}/match/nameusage", p)
            mt, uid, acc = col_decision(m)
            if best is None or (acc and not best[3]):
                best = (ds, m, mt, acc, uid, k)
            if acc:
                break
        if best and best[3]:
            break
    ds, m, mt, acc, uid, k = best
    u = (m or {}).get("usage") or {}
    cname, crank, src, xcheck = "", "", "", "no COL id"
    if acc:
        if acc != uid:
            an = (clb(f"dataset/{ds['key']}/taxon/{urllib.parse.quote(acc)}") or {}).get("name") or {}
            cname = " ".join(x for x in (an.get("scientificName"), an.get("authorship")) if x)
            crank = an.get("rank") or ""
            notes.append(f"COL matched synonym '{u.get('label') or u.get('name')}' ({uid}); accepted id {acc} used")
        else:
            cname, crank = u.get("label") or u.get("name") or "", u.get("rank") or ""
        if ds["alias"] != col_dataset(COL_DATASET)["alias"]:
            notes.append(f"COL id from the eXtended Release ({ds['alias']}): not in the base Catalogue of Life")
        if k is None and kingdom:
            notes.append(f"COL match needed no kingdom hint (kingdom differs between WoRMS and COL)")
        if (u.get("name") or "") and u.get("name") != name and acc == uid:
            notes.append(f"COL accepted name is the variant '{u.get('name')}' of WoRMS '{name}'")
        src, xcheck, xn = col_source_check(ds["key"], acc, aid)
        notes.extend(xn)
    else:
        notes.append(f"COL: no accepted match for '{name}' ({mt}" + (f" -> {u.get('label')}" if u.get("label") else "") +
                     "): col_id left empty")
    out = {"col_id": acc or "", "col_scientific_name": cname, "col_rank": crank, "col_match_type": mt,
           "col_dataset": ds["alias"] if acc else "", "col_source": src, "col_xcheck": xcheck, "notes": notes}
    _col_mem[aid] = out
    return out


# --------------------------------------------------------------------------------------------- name parsing
# The legal texts print names with authors, symbols and remarks, e.g. "*Pinna nobilis (Linnaeus, 1758) (V)".
# parse_entry() strips these so that only the binomial (or trinomial) is sent to WoRMS.
AUTHOR_PAREN = re.compile(r"\((?:[^()]*\d{4}[^()]*)\)")            # "(Linnaeus, 1758)"
QUALIFIER = re.compile(r"\((?:o|V|\+)\)")                             # HD symbols
SUBGENUS = re.compile(r"^([A-Z][a-z]+) \(([A-Z][a-z]+)\) ")          # "Hydromantes (Speleomantes) ambrosii"
BINOMIAL = re.compile(r"\b([A-Z][a-z]+) ([a-z][a-z-]{2,})\b")        # "Genus epithet"
INFRA_MARKERS = ("ssp.", "subsp.")                                   # "Genus epithet subsp. x"
# Lower-case words after "Genus epithet" that belong to an author string or remark, not a subspecies epithet.
NOT_INFRA_EPITHETS = ("ex", "et", "in", "sp", "spp", "and")


def parse_entry(entry: str) -> dict:
    """Return {'query': binomial/trinomial, 'alts': [...], 'priority': bool, 'infra': str|None}.

    query    the name to look up in WoRMS, e.g. "Phoca vitulina" or "Phoca hispida botnica"
    alts     other names to try if query is not found: binomials given in parentheses (old names / synonyms) and,
             for a trinomial, the species binomial
    priority True if the entry starts with "*" (HD priority species)
    infra    the subspecies/variety epithet, if any

    Example: "*Pinna nobilis (Linnaeus, 1758)" -> query "Pinna nobilis", priority True."""
    e = entry.replace("\xa0", " ").strip()
    priority = e.startswith("*")
    e = e.lstrip("* ").strip()
    e = QUALIFIER.sub("", e)
    e = AUTHOR_PAREN.sub("", e)
    m = SUBGENUS.match(e)
    if m:
        e = f"{m.group(1)} " + e[m.end():]
    e = re.sub(r"\s+", " ", e).strip()
    # alternates: binomials inside parentheses / after 'synonym'
    alts = []
    for par in re.findall(r"\(([^()]*)\)", e):
        for g, s in BINOMIAL.findall(par):
            alts.append(f"{g} {s}")
    # The name itself is the text before the first "(", "," or " - " (the rest is a remark).
    head = re.split(r"\s*[\(,]|\s+-\s+|\s+–\s+", e)[0].strip()
    toks = head.split()
    if len(toks) < 2:
        return {"query": head, "alts": alts, "priority": priority, "infra": None}
    genus, epithet = toks[0], toks[1].lower().rstrip(".")
    infra = None
    rest = toks[2:]
    # A third word is a subspecies epithet if it is written "ssp. x" / "subsp. x", or is a plain lower-case word
    # (not a connector of an author string such as "ex", "et", "in").
    if rest and rest[0].lower().startswith(INFRA_MARKERS):
        r0 = rest[0].split(".", 1)[1]
        infra = (r0 or (rest[1] if len(rest) > 1 else "")).lower() or None
    elif rest and re.fullmatch(r"[a-z][a-z-]+", rest[0]) and rest[0] not in NOT_INFRA_EPITHETS:
        infra = rest[0]
    q = f"{genus} {epithet}" + (f" {infra}" if infra else "")
    if infra:
        alts.append(f"{genus} {epithet}")
    return {"query": q, "alts": [a for a in alts if a != q], "priority": priority, "infra": infra}


# Higher-taxon listings. expand=True only where the legal text covers ALL species of the taxon.
# Key = the entry exactly as it appears in the source listing. Values:
#   taxon    the WoRMS genus/family/order name the listing refers to
#   expand   True: replace the listing by every accepted marine species of the taxon found in European waters
#            (see resolve_higher); False: keep one row at genus rank
#   exclude  species the legal text explicitly leaves out (e.g. "all species not mentioned in Annex IV")
#   note     explanation copied to the `notes` column of every resulting row
# A listing that looks like a higher taxon but is missing here stops the build (see resolve_listings).
# "Looks like a higher taxon" = a one-word name, or one of these words in the entry:
HIGHER_TAXON_WORDS = re.compile(r"\bspp\.|sp\. plur\.|All species|genus\b")
HIGHER = {
    # Habitats Directive
    "CETACEA All species": dict(taxon="Cetacea", expand=True, exclude=[], note="HD Annex IV lists 'CETACEA: All species'"),
    "Phocidae All species not mentioned in Annex IV": dict(taxon="Phocidae", expand=True, exclude=["Monachus monachus"],
                                                          note="HD Annex V lists 'Phocidae: All species not mentioned in Annex IV'"),
    "Acipenseridae All species not mentioned in Annex IV": dict(taxon="Acipenseridae", expand=True,
                                                               exclude=["Acipenser naccarii", "Acipenser sturio"],
                                                               note="HD Annex V lists 'Acipenseridae: All species not mentioned in Annex IV'"),
    "Alosa spp.": dict(taxon="Alosa", expand=True, exclude=[], note="'Alosa spp.' (spp. = all species of the genus, HD annex preamble)"),
    "Alosa spp. (V)": dict(taxon="Alosa", expand=True, exclude=[], note="'Alosa spp.' (spp. = all species of the genus, HD annex preamble)"),
    "Coregonus spp. (except Coregonus oxyrhynchus - anadromous populations in certain sectors of the North Sea)":
        dict(taxon="Coregonus", expand=True, exclude=["Coregonus oxyrinchus", "Coregonus oxyrhynchus"],
             note="'Coregonus spp. (except C. oxyrhynchus anadromous North Sea populations)'"),
    "Barbus spp.": dict(taxon="Barbus", expand=True, exclude=[], note="'Barbus spp.'"),
    "Eudontomyzon spp. (o)": dict(taxon="Eudontomyzon", expand=True, exclude=[], note="'Eudontomyzon spp.'"),
    "Phoxinellus spp. (o)": dict(taxon="Phoxinellus", expand=True, exclude=[], note="'Phoxinellus spp.'"),
    "Zingel spp. ((o) except Zingel asper and Zingel zingel (V))": dict(taxon="Zingel", expand=True, exclude=[], note="'Zingel spp.'"),
    # Barcelona SPA/BD
    "Cystoseira genus (except Cystoseira compressa)": dict(taxon="Cystoseira", expand=True, exclude=["Cystoseira compressa"],
        note="Barcelona Annex II 'Cystoseira genus (except C. compressa)'; expanded to the CURRENT WoRMS genus Cystoseira only - "
             "species since moved to Ericaria/Gongolaria (Cystoseira s.l.) are NOT expanded: check manually"),
    "Aplysina sp. plur.": dict(taxon="Aplysina", expand=False, note="Barcelona Annex II 'Aplysina sp. plur.' (several species, not stated as all): kept at genus rank"),
    "Tethya sp. plur.": dict(taxon="Tethya", expand=False, note="Barcelona Annex II 'Tethya sp. plur.' (several species, not stated as all): kept at genus rank"),
    "Antipathes sp. plur.": dict(taxon="Antipathes", expand=False, note="Barcelona Annex III 'Antipathes sp. plur.' (several species, not stated as all): kept at genus rank"),
    "Neophrissospongia spp.": dict(taxon="Neophrissospongia", expand=True, exclude=[], note="Barcelona Annex II (IG.27/7) 'Neophrissospongia spp.'"),
    "Leiodermatium spp.": dict(taxon="Leiodermatium", expand=True, exclude=[], note="Barcelona Annex II (IG.27/7) 'Leiodermatium spp.'"),
    "Centrophorus spp.": dict(taxon="Centrophorus", expand=True, exclude=[], note="Barcelona Annex II (IG.27/7) 'Centrophorus spp.' (moved from Annex III)"),
    # Reg. 2019/1241
    "Rhinobatidae": dict(taxon="Rhinobatidae", expand=True, exclude=[], note="Reg. 2019/1241 Annex I 'guitarfishes (Rhinobatidae)', ICES 1-10 and 12; "
                         "expanded to current WoRMS Rhinobatidae (Glaucostegidae not included)"),
    "Palinurus spp.": dict(taxon="Palinurus", expand=True, exclude=[], note="Reg. 2019/1241 Annex I 'berried female crawfish (Palinurus spp.)', Mediterranean"),
}

# --------------------------------------------------------------------------------------------- source loaders
# One loader per source list. Each returns a list of "listings" made by L(): one dict per name printed in the source,
# saying which output column it sets (field) and to what (value). Merging per species happens later in build_species.
def read_tsv(path):
    """Read a tab-separated transcription from raw/ (lines starting with '#' are comments) into a list of dicts."""
    with open(path, encoding="utf-8") as f:
        lines = [l for l in f if not l.startswith("#")]
    return list(csv.DictReader(lines, delimiter="\t"))


def L(source, field, value, entry, common="", note="", extra=None):
    """Make one listing dict.

    source  short source code: HD, BD, OSPAR, BARC, HELCOM or EU1241
    field   species CSV column this listing sets (hd_annex, bd_annex_i, ospar, barcelona_annex, helcom_category, other_lists)
    value   the value for that column (annex number, True, Red List category, ...)
    entry   the name exactly as printed in the source
    common  English common name from the source, if given
    note    remark copied to the `notes` column
    extra   more keys, normally {"src": <label for the `sources` column>}"""
    d = dict(source=source, field=field, value=value, entry=entry, common=common, note=note)
    d.update(extra or {})
    return d


def load_hd():
    """Habitats Directive Annexes II, IV and V (all species; non-marine ones are dropped later via WoRMS flags)."""
    out = []
    for r in read_tsv(HD_SPECIES_TSV):
        e = r["entry"]
        note = ""
        m = re.search(r"\((?:except|only|natural|anadromous|including)[^)]*\)", e)
        if m:
            note = f"HD Annex {r['annex']} qualifier: {m.group(0)}"
        if e.strip().startswith("*") and r["annex"] == "II":
            note = (note + "; " if note else "") + "HD priority species (*)"
        out.append(L("HD", "hd_annex", r["annex"], e, note=note, extra={"src": SRC["HD"].format(annex=r["annex"])}))
        if r["annex"] == "II" and "(V)" in e:   # '(V)' = also listed in Annex V
            out.append(L("HD", "hd_annex", "V", e, note=note, extra={"src": SRC["HD"].format(annex="V")}))
    return out


def load_bd():
    """Birds Directive Annex I (all birds; only seabirds and other marine/brackish birds survive the WoRMS filter)."""
    return [L("BD", "bd_annex_i", True, r["entry"], extra={"src": SRC["BD"]})
            for r in read_tsv(BD_TSV)]


def load_ospar():
    """OSPAR List of Threatened and/or Declining Species and Habitats. Returns (species listings, habitat rows)."""
    out, habs = [], []
    for r in read_tsv(OSPAR_TSV):
        if r["part"] == "species":
            note = f"OSPAR regions occurs: {r['regions_occurs']}; threatened/declining: {r['regions_threat_decline']}"
            if "population" in r["entry"] or "sub-species" in r["entry"]:
                note += f"; OSPAR lists only: {r['entry'].lstrip('*')}"
            if r["entry"].startswith("*"):
                note += "; OSPAR '*' = fish species affected by fishing"
            out.append(L("OSPAR", "ospar", True, r["entry"], common=r["common_name_en"], note=note, extra={"src": SRC["OSPAR"]}))
        else:
            habs.append(r)
    return out, habs


# ---- Barcelona Convention SPA/BD Protocol: settings used by load_barcelona() -------------------------------------
# Group headings printed between the species in the annex text (they are not species names).
BARC_SPECIES_GROUPS = {"Magnoliophyta", "Chlorophyta", "Heterokontophyta", "Rhodophyta", "Porifera", "Cnidaria", "Bryozoa",
                       "Mollusca", "Crustacea", "Echinodermata", "Pisces", "Reptiles", "Aves", "Mammalia"}
# Species added to Annex II by Decision IG.27/7 (COP24, Dec 2025), as (group, name as printed).
BARC_IG277_ADD_TO_ANNEX_II = [
    ("Pisces", "Centrophorus uyato (Rafinesque, 1810)"), ("Pisces", "Dalatias licha (Bonnaterre, 1788)"),
    ("Pisces", "Echinorhinus brucus (Bonnaterre, 1788)"), ("Porifera", "Neophrissospongia spp."),
    ("Porifera", "Foraminospongia balearica Díaz, Ramírez-Amaro & Ordines, 2021"),
    ("Porifera", "Haliclona poecillastroides (Vacelet, 1969)"), ("Porifera", "Leiodermatium spp."),
    ("Porifera", "Pheronema carpenteri (Thomson, 1869)"), ("Porifera", "Poecillastra compressa (Bowerbank, 1866)"),
    ("Pisces", "Alopias vulpinus (Bonnaterre, 1788)"), ("Pisces", "Carcharhinus plumbeus (Nardo, 1827)"),
    ("Pisces", "Centrophorus spp."), ("Pisces", "Prionace glauca (Linnaeus, 1758)")]
# Species IG.27/7 moved from Annex III to Annex II: their old Annex III listing is dropped.
BARC_IG277_REMOVE_FROM_ANNEX_III = {"Alopias vulpinus", "Carcharhinus plumbeus", "Prionace glauca", "Centrophorus granulosus"}
# Reservations by Contracting Parties (name prefix -> note). The listing still counts; the reservation is noted on the row.
BARC_RESERVATIONS = {
    "Myliobatis aquila": "EU reservation on this Annex II listing (IG.26/4 footnote 1)",
    "Carcharhinus plumbeus": "Tunisia reservation (IG.27/7)", "Prionace glauca": "Tunisia reservation (IG.27/7)",
    "Centrophorus spp.": "Tunisia reservation (IG.27/7)", "Centrophorus uyato": "Tunisia reservation (IG.27/7)",
}


def load_barcelona():
    """Annex II/III from Decision IG.26/4 (COP23, 2023: full amended annexes) + amendments of Decision IG.27/7 (COP24, 2025)."""
    txt = open(BARC_SPECIES_TXT, encoding="utf-8").read()
    lines = [re.sub(r"\s+", " ", l).strip() for l in txt.splitlines()]
    # The text (extracted from the PDF) is a sequence of "Annex II:" / "Annex III:" headings, group headings
    # (BARC_SPECIES_GROUPS) and one species per line; page headers/footers are skipped.
    groups = BARC_SPECIES_GROUPS
    annex, group, entries = None, None, []
    first_heading = next(iter(BARC_ANNEX_HEADINGS))   # the species list starts at the first annex heading
    start = next(i for i, l in enumerate(lines) if l == first_heading)
    for l in lines[start:]:
        if not l or l.startswith(PDF_PAGE_HEADER_PREFIX) or PDF_PAGE_NUMBER.fullmatch(l) or l.startswith("List of "):
            continue
        if l in BARC_ANNEX_HEADINGS:
            annex = BARC_ANNEX_HEADINGS[l]; continue
        if l in groups:
            group = l; continue
        entries.append((annex, group, l))
    # IG.27/7 (COP24, December 2025) amendments, verified against the cached decision text below.
    ig277 = open(BARC_AMENDMENT_TXT, encoding="utf-8").read()
    add_ii = BARC_IG277_ADD_TO_ANNEX_II
    # Safety check: every hard-coded addition must really appear in the cached decision text.
    flat = re.sub(r"\s+", " ", ig277)
    for _, n in add_ii:
        key = n.split(" (")[0].split(" spp")[0].split(" Díaz")[0]
        if key not in flat:
            raise SystemExit(f"IG.27/7 amendment check failed: '{key}' not found in decision text")
    remove_iii = BARC_IG277_REMOVE_FROM_ANNEX_III
    out = []
    for annex, group, e in entries:
        base = parse_entry(e)["query"]
        if annex == "III" and " ".join(base.split()[:2]) in remove_iii:
            LOG["warnings"].append(f"Barcelona: {e} moved from Annex III to Annex II by IG.27/7 (2025)")
            continue
        out.append(L("BARC", "barcelona_annex", annex, e, extra={"src": SRC["BARC"].format(annex=annex)}))
    for group, e in add_ii:
        out.append(L("BARC", "barcelona_annex", "II", e, note="added to Barcelona Annex II by Decision IG.27/7 (COP24, Dec 2025)",
                     extra={"src": SRC["BARC"].format(annex="II")}))
    for d in out:
        for k, v in BARC_RESERVATIONS.items():
            if d["entry"].lower().startswith(k.lower()):
                d["note"] = (d["note"] + "; " if d["note"] else "") + v
    return out


# HELCOM Red List II species files in HELCOM_DIR: annex number -> XLSX file (one per organism group).
HELCOM_SPECIES_FILES = {"1": "Annex-1_Macrophyte-threat-categories-2024.xlsx",
                        "2": "Annex-2_Fish-and-lamprey-threat-categories-2024.xlsx",
                        "3": "Annex-3_Benthic-invertebrate-threat-categories-2024.xlsx",
                        "4": "Annex-4_Seabird-threat-categories-2024.xlsx",
                        "5": "Annex-5_Marine-mammal-threat-categories-2024.xlsx"}
HELCOM_BIRD_SECTIONS = ("Breeding birds", "Wintering birds")   # section heading rows in the seabird file


def load_helcom():
    """HELCOM Red List II (2024) species, one XLSX per organism group. Only the threatened categories
    (HELCOM_THREATENED: CR, EN, VU) are kept; all assessed rows are counted for VALIDATION.md. Column layout:
    0 = category, 1 = criteria, 2 = scientific name, 3 = common name; the bird file also has section rows."""
    import openpyxl
    category_re = re.compile(r"^(" + "|".join(HELCOM_ALL_CATEGORIES) + r")\b")
    out, allrows = [], 0
    for ann, fn in HELCOM_SPECIES_FILES.items():
        ws = openpyxl.load_workbook(os.path.join(HELCOM_DIR, fn), read_only=True, data_only=True).worksheets[0]
        section = ""
        for row in ws.iter_rows(values_only=True):
            if not row or row[0] is None:
                continue
            c0 = str(row[0]).replace("\xa0", " ").strip()
            if c0 in HELCOM_BIRD_SECTIONS:
                section = c0.lower(); continue
            m = category_re.match(c0)
            if not m or len(row) < 3 or not row[2]:
                continue
            allrows += 1
            cat = m.group(1)
            if cat not in HELCOM_THREATENED:
                continue
            name = str(row[2]).replace("\xa0", " ").strip()
            common = str(row[3]).replace("\xa0", " ").strip() if len(row) > 3 and row[3] else ""
            # A trailing "(...)" that is neither an author+year nor a binomial names the assessment unit
            # (e.g. a population or sub-basin); keep it in the note.
            unit = ""
            mu = re.search(r"\(([^)]*)\)\s*$", name)
            if mu and not re.search(r"\d{4}", mu.group(1)) and not BINOMIAL.search(mu.group(1)):
                unit = mu.group(1)
            note = f"HELCOM 2024 {cat} ({str(row[1] or '').strip()})" + (f", assessment unit: {unit}" if unit else "") + \
                   (f", {section}" if section else "")
            out.append(L("HELCOM", "helcom_category", cat, name.replace("*", "").strip(), common=common.split(";")[0].strip(),
                         note=note, extra={"src": SRC["HELCOM"].format(annex=ann)}))
    LOG["counts"]["helcom_rows_read"] = allrows
    return out


def load_eu1241():
    """Regulation (EU) 2019/1241 Annex I: species that may not be fished, kept or landed. Goes to `other_lists`."""
    out = []
    for r in read_tsv(EU1241_TSV):
        out.append(L("EU1241", "other_lists", "EU 2019/1241 Annex I (prohibited)", r["entry"], common=r["common_name_en"],
                     note=f"Reg. 2019/1241 Annex I item ({r['item']}): {r['scope']}", extra={"src": SRC["EU1241"]}))
    return out


# --------------------------------------------------------------------------------------------- resolution
def _similar(a: str, b: str) -> float:
    """Text similarity between 0 (nothing in common) and 1 (identical), case-insensitive."""
    import difflib
    return difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio()


def choose(cands: list, query: str | None = None) -> tuple[dict | None, str]:
    """Best WoRMS candidate. Fuzzy 'near_2'/'near_3' matches are accepted only when the genus is >=
    FUZZY_GENUS_MIN_SIMILARITY and the epithet >= FUZZY_EPITHET_MIN_SIMILARITY similar to the query (rejects e.g. 'Sylvia sarda' -> 'Syllis sardai', 'Tetrax tetrax' -> 'Tetrao tetrix')."""
    if not cands:
        return None, ""
    # Ranking, most important first: exact match, exact-ish match, marine/brackish, accepted name.
    def score(c):
        mt = c.get("match_type") or ""
        return (mt == "exact", mt.startswith("exact"), is_marine(c), c.get("status") == "accepted")
    for best in sorted(cands, key=score, reverse=True):
        mt = best.get("match_type") or ""
        if query and mt.startswith("near_") and mt != "near_1":
            q, m = query.split(), (best.get("scientificname") or "").split()
            if len(q) < 2 or len(m) < 2 or _similar(q[0], m[0]) < FUZZY_GENUS_MIN_SIMILARITY \
                    or _similar(q[1], m[1]) < FUZZY_EPITHET_MIN_SIMILARITY:
                LOG["rejected_fuzzy"].append({"query": query, "candidate": best.get("scientificname"), "match_type": mt})
                continue
        return best, mt
    return None, ""


# Name corrections and exclusions that the data cannot settle on its own (each is flagged in `notes`).
ALIASES = {
    "Geodia hydronium": ("Geodia cydonium", "UNCERTAIN: Barcelona Annex II prints 'Geodia hydronium (Jameson, 1811)', not a WoRMS "
                                            "name; resolved to Geodia cydonium (Jameson, 1811), same author/year - verify"),
    "Lithothamnium coralloides": ("Lithothamnion corallioides", "HD Annex V prints the historical spelling 'Lithothamnium "
                                  "coralloides Crouan frat.'; resolved via Lithothamnion corallioides (P.Crouan & H.Crouan)"),
    "Amblyrayes radiata": ("Amblyraja radiata", "HELCOM 2024 Annex 2 XLSX prints 'Amblyrayes radiata' (common name Starry ray/"
                                                "Thorny skate); treated as a misspelling of Amblyraja radiata - verify"),
}
# Listed subspecies that are not marine although their species is: the listing must not be credited to the species.
INFRA_NOT_MARINE = {
    "Phoca hispida saimensis": "Saimaa ringed seal, endemic to the freshwater Lake Saimaa (Finland); subspecies not in WoRMS, "
                               "so the species Pusa hispida is not credited with this listing",
}


def resolve_listings(listings: list[dict], mpa: dict) -> list[dict]:
    """Attach accepted WoRMS records to listings; expand/keep higher taxa. Returns resolved listings (one per taxon).

    Each returned dict is the listing plus: rec (accepted WoRMS record, at species rank where possible), matched (the
    WoRMS record the listed name matched, maybe a synonym) and notes (list of remarks for the `notes` column).
    Listings that cannot be resolved are recorded in LOG["unresolved"] and dropped."""
    parsed = []
    names = set()
    # Pass 1: parse every entry and collect all names to look up, so WoRMS can be asked in batches of 50.
    for d in listings:
        e = d["entry"]
        key = e.strip()
        if key in HIGHER or HIGHER_TAXON_WORDS.search(e) or len(parse_entry(e)["query"].split()) == 1:
            h = HIGHER.get(key)
            if h is None:
                raise SystemExit(f"Unhandled higher-taxon entry (add it to HIGHER): {e!r}")
            d["higher"] = h
            names.add(h["taxon"])
        else:
            p = parse_entry(e)
            d["parsed"] = p
            names.add(p["query"]); names.update(p["alts"])
    matches = match_names(sorted(names))
    resolved = []
    # Pass 2: pick the WoRMS match for every listing.
    for d in listings:
        if "higher" in d:
            resolved.extend(resolve_higher(d, matches, mpa))
            continue
        p = d["parsed"]
        if p["query"] in INFRA_NOT_MARINE:
            LOG["non_marine_excluded"].append({"source": d["source"], "entry": d["entry"], "accepted": p["query"],
                                               "why": INFRA_NOT_MARINE[p["query"]]})
            continue
        # Try the listed name first, then the alternative names given in the listing, then a manual alias (ALIASES).
        rec, mt, used = None, "", None
        tried = [p["query"]] + p["alts"]
        for q in tried:
            rec, mt = choose(matches.get(q, []), q)
            if rec:
                used = q
                break
        if not rec and p["query"] in ALIASES:
            q, why = ALIASES[p["query"]]
            rec, mt = choose(match_names([q]).get(q, []), q)
            if rec:
                used = p["query"]  # suppress the 'alternative name' note; the alias note below explains it
                d = dict(d, note=(d["note"] + "; " if d["note"] else "") + why)
                LOG["warnings"].append(f"{d['source']}: '{d['entry']}' resolved via alias {q} (see row notes)")
                tried.append(q)
        if not rec:
            LOG["unresolved"].append({"source": d["source"], "entry": d["entry"], "tried": tried})
            continue
        if mt != "exact":
            LOG["fuzzy_matches"].append({"source": d["source"], "entry": d["entry"], "matched": rec.get("scientificname"),
                                         "match_type": mt})
        # If the listed name is a synonym, switch to the accepted name (valid_AphiaID).
        acc = record(rec["valid_AphiaID"]) if rec.get("valid_AphiaID") and rec.get("valid_AphiaID") != rec["AphiaID"] else rec
        acc = acc or rec
        # A listed subspecies that WoRMS says is not marine (e.g. a freshwater population) is dropped, so that its
        # species is not credited with the listing.
        infra = (acc.get("rank") or "").lower() in INFRA_RANKS
        if infra and any(acc.get(k) is not None for k in ("isMarine", "isBrackish", "isFreshwater", "isTerrestrial")) \
                and not is_marine(acc):
            LOG["non_marine_excluded"].append({"source": d["source"], "entry": d["entry"], "accepted": acc.get("scientificname"),
                                               "isMarine": acc.get("isMarine"), "isBrackish": acc.get("isBrackish"),
                                               "isFreshwater": acc.get("isFreshwater"), "isTerrestrial": acc.get("isTerrestrial"),
                                               "why": "listed infraspecific taxon is not marine/brackish; species not credited"})
            continue
        sp, infra_note = species_of(acc)   # the output has one row per species: subspecies roll up to their species
        notes = [d["note"]] if d["note"] else []
        if used != p["query"]:
            notes.append(f"'{p['query']}' not found in WoRMS; matched via alternative name '{used}' given in the listing")
            LOG["warnings"].append(f"{d['source']}: '{d['entry']}' matched via alternative name '{used}'")
        if infra_note:
            notes.append(infra_note)
        if rec["AphiaID"] != sp["AphiaID"] and not infra_note:
            notes.append(f"listed name {rec['scientificname']} (AphiaID {rec['AphiaID']}, {rec.get('status')}) -> accepted {sp['scientificname']}")
        if mt != "exact":
            notes.append(f"WoRMS fuzzy match ({mt}) for '{d['entry']}'")
        if (sp.get("rank") or "").lower() != "species":
            notes.append(f"taxon resolved at rank {sp.get('rank')}")
        resolved.append(dict(d, rec=sp, matched=rec, notes=notes))
    return resolved


def resolve_higher(d, matches, mpa):
    """Resolve a genus/family listing (see HIGHER). Returns one resolved listing at genus rank (expand=False), or one per
    accepted marine species of the taxon that has a WoRMS distribution record in European waters (expand=True)."""
    h = d["higher"]
    rec, mt = choose([c for c in matches.get(h["taxon"], []) if (c.get("scientificname") == h["taxon"])])
    if not rec:
        LOG["unresolved"].append({"source": d["source"], "entry": d["entry"], "tried": [h["taxon"]]})
        return []
    acc = record(rec["valid_AphiaID"]) if rec.get("valid_AphiaID") and rec["valid_AphiaID"] != rec["AphiaID"] else rec
    if not h["expand"]:
        LOG["higher_taxa"].append({"source": d["source"], "entry": d["entry"], "kept_as": acc["scientificname"], "rank": acc.get("rank")})
        notes = [x for x in [d["note"], h["note"], f"higher-taxon listing kept at rank {acc.get('rank')} (not expanded): "
                             f"no species-level SDM key"] if x]
        return [dict(d, rec=acc, matched=rec, notes=notes)]
    kids = species_descendants(acc["AphiaID"])
    excl = set(h.get("exclude", []))
    keep, dropped = [], []
    for k in kids:
        if k["scientificname"] in excl:
            continue
        (keep if in_european_waters(k["AphiaID"]) else dropped).append(k)
    LOG["expansions"][f"{d['source']}: {d['entry']}"] = {
        "taxon": acc["scientificname"], "taxon_aphiaid": acc["AphiaID"], "marine_species_in_worms": len(kids),
        "kept_european": [k["scientificname"] for k in keep], "excluded": sorted(excl),
        "not_european": [k["scientificname"] for k in dropped]}
    if not keep:
        LOG["higher_taxa"].append({"source": d["source"], "entry": d["entry"], "kept_as": "(no European marine species found)",
                                   "rank": acc.get("rank")})
    out = []
    for k in keep:
        sp = record(k["AphiaID"]) or k
        notes = [x for x in [d["note"], h["note"] + f"; expanded to European marine species (WoRMS accepted marine species under "
                             f"{acc['scientificname']} with a WoRMS distribution record in European seas/EEZs)"] if x]
        out.append(dict(d, rec=sp, matched=k, notes=notes))
    return out


# --------------------------------------------------------------------------------------------- species table
# WoRMS classification -> `group` column (checked in the order of group_of below).
MAMMAL_CLASS = "Mammalia"
BIRD_CLASS = "Aves"
REPTILE_CLASSES = ("Reptilia", "Testudines")
TURTLE_ORDER = "Testudines"            # turtles: WoRMS sometimes gives the order without a reptile class
FISH_CLASSES = ("Actinopteri", "Actinopterygii", "Elasmobranchii", "Holocephali", "Petromyzonti", "Myxini", "Teleostei",
                "Chondrichthyes", "Cephalaspidomorphi", "Sarcopterygii")
ANIMAL_KINGDOM = "Animalia"            # any other animal -> invertebrate
PLANT_KINGDOM, VASCULAR_PLANT_PHYLUM = "Plantae", "Tracheophyta"   # seagrasses and other flowering plants -> plant
ALGAE_KINGDOMS = ("Plantae", "Chromista", "Bacteria", "Protozoa")   # other plants (algae), brown algae, cyanobacteria


def group_of(rec):
    """Broad organism group for the `group` column (mammal, bird, reptile, fish, invertebrate, plant, algae), from the
    WoRMS classification."""
    k, p, c = rec.get("kingdom") or "", rec.get("phylum") or "", rec.get("class") or ""
    if c == MAMMAL_CLASS:
        return "mammal"
    if c == BIRD_CLASS:
        return "bird"
    if c in REPTILE_CLASSES or rec.get("order") == TURTLE_ORDER:
        return "reptile"
    if c in FISH_CLASSES:
        return "fish"
    if k == ANIMAL_KINGDOM:
        return "invertebrate"
    if k == PLANT_KINGDOM and p == VASCULAR_PLANT_PHYLUM:
        return "plant"
    if k in ALGAE_KINGDOMS:
        return "algae"
    return ""


HELCOM_RANK = {"CR": 3, "EN": 2, "VU": 1}             # to pick the worst category when a species has several
ANNEX_ORDER = {"II": 2, "III": 3, "IV": 4, "V": 5}    # to sort annex numbers ("II;IV;V") in the output


def build_species(resolved, mpa_ids, mpa_names, mpa_lic):
    """Merge the resolved listings into one row per accepted AphiaID and return the rows of the species CSV.

    mpa_ids    AphiaIDs that have an MPA Europe SDM; mpa_names: {species name: AphiaID}; mpa_lic: {AphiaID: licence}.
    Rows are sorted by group, then scientific name. Column meanings are documented in README.md."""
    rows: dict[int, dict] = OrderedDict()
    # Step 1: merge. Listings of the same accepted taxon from different sources end up in one row.
    for d in resolved:
        rec = d["rec"]
        if not is_marine(rec):
            LOG["non_marine_excluded"].append({"source": d["source"], "entry": d["entry"], "accepted": rec.get("scientificname"),
                                               "isMarine": rec.get("isMarine"), "isBrackish": rec.get("isBrackish"),
                                               "isFreshwater": rec.get("isFreshwater"), "isTerrestrial": rec.get("isTerrestrial")})
            continue
        aid = int(rec["AphiaID"])
        # First listing of this taxon creates the working row; `aliases` collects every AphiaID the listed names
        # matched (synonyms too), used below to find the MPA Europe SDM.
        r = rows.setdefault(aid, dict(aphiaid=aid, scientific_name=rec.get("scientificname"), names=[], commons=[],
                                       kingdom=rec.get("kingdom") or "", phylum=rec.get("phylum") or "", **{"class": rec.get("class") or ""},
                                       order=rec.get("order") or "", family=rec.get("family") or "", group=group_of(rec),
                                       hd=set(), bd=False, ospar=False, barc=set(), helcom=[], other=set(), sources=[],
                                       notes=[], rank=rec.get("rank"), env=[], aliases={aid}))
        if d["entry"] not in r["names"]:
            r["names"].append(d["entry"])
        if d.get("common"):
            r["commons"].append(d["common"])
        r["aliases"].add(int(d["matched"]["AphiaID"]))
        f, v = d["field"], d["value"]
        if f == "hd_annex":
            r["hd"].add(v)
        elif f == "bd_annex_i":
            r["bd"] = True
        elif f == "ospar":
            r["ospar"] = True
        elif f == "barcelona_annex":
            r["barc"].add(v)
        elif f == "helcom_category":
            r["helcom"].append(v)
        elif f == "other_lists":
            r["other"].add(v)
        if d["src"] not in r["sources"]:
            r["sources"].append(d["src"])
        for n in d["notes"]:
            if n and n not in r["notes"]:
                r["notes"].append(n)
    # Step 2: finish each row: habitat note, MPA Europe link, common name, GBIF/OBIS/COL ids, output columns.
    out = []
    for aid, r in rows.items():
        if rec_flags := record(aid):
            env = []
            if rec_flags.get("isMarine") == 1:
                env.append("marine")
            if rec_flags.get("isBrackish") == 1:
                env.append("brackish")
            if rec_flags.get("isFreshwater") == 1:
                env.append("freshwater")
            if rec_flags.get("isTerrestrial") == 1:
                env.append("terrestrial")
            if "marine" not in env:
                r["notes"].append("WoRMS: brackish but not flagged marine")
        # Find the MPA Europe SDM (species only): by the accepted AphiaID, then by any synonym / matched AphiaID,
        # then by name. mpa_hit is the taxonid the SDM is published under on S3 (may differ from the AphiaID).
        is_species = (r["rank"] or "").lower() == "species"
        mpa_hit = None
        if is_species:
            ids = set(r["aliases"])
            if aid not in mpa_ids:
                ids |= synonym_ids(aid)
            for i in [aid] + sorted(ids - {aid}):
                if i in mpa_ids:
                    mpa_hit = i
                    break
            if mpa_hit is None:
                for n in [r["scientific_name"]] + r["names"]:
                    pn = parse_entry(n)["query"] if n not in mpa_names else n
                    if pn in mpa_names:
                        mpa_hit = mpa_names[pn]
                        r["notes"].append(f"MPA Europe entry matched by name ({pn})")
                        break
        if mpa_hit is not None and mpa_hit != aid:
            r["notes"].append(f"MPA Europe SDM is published under taxonid={mpa_hit} (not the accepted AphiaID): use mpaeu_taxonid")
        helcom = ""
        if r["helcom"]:
            helcom = max(r["helcom"], key=lambda c: HELCOM_RANK[c])
            if len(set(r["helcom"])) > 1:
                r["notes"].append("HELCOM: several assessment units/sections, worst category given")
        common = r["commons"][0] if r["commons"] else english_vernacular(aid)
        # Ids in the other taxonomic systems; their notes go to the row, their match details to build_log.json.
        g = gbif_for(aid)
        r["notes"].extend(g["notes"])
        LOG.setdefault("gbif", []).append({"aphiaid": aid, "name": r["scientific_name"], "match_type": g["gbif_match_type"],
                                           "confidence": g["gbif_confidence"], "key": g["gbif_taxon_key"],
                                           "gbif_name": g["gbif_scientific_name"], "xcheck": g["xcheck"], "xkey": g["xkey"]})
        o, cl = obis_for(aid), col_for(aid)
        r["notes"].extend(o["notes"] + cl["notes"])
        LOG.setdefault("obis", []).append({"aphiaid": aid, "name": r["scientific_name"], "match_type": o["obis_match_type"],
                                           "id": o["obis_taxon_id"], "obis_name": o["obis_scientific_name"],
                                           "records": o["obis_records"], "xcheck": o["obis_xcheck"]})
        LOG.setdefault("col", []).append({"aphiaid": aid, "name": r["scientific_name"], "match_type": cl["col_match_type"],
                                          "id": cl["col_id"], "col_name": cl["col_scientific_name"], "dataset": cl["col_dataset"],
                                          "source": cl["col_source"], "xcheck": cl["col_xcheck"],
                                          "synonym": any(n.startswith("COL matched synonym") for n in cl["notes"])})
        out.append(OrderedDict([
            ("aphiaid", aid),
            ("scientific_name", r["scientific_name"]),
            ("name_as_listed", " | ".join(r["names"])),
            ("common_name_en", common),
            ("kingdom", r["kingdom"]), ("phylum", r["phylum"]), ("class", r["class"]), ("order", r["order"]),
            ("family", r["family"]), ("group", r["group"]),
            ("hd_annex", ";".join(sorted(r["hd"], key=ANNEX_ORDER.get))),
            ("bd_annex_i", r["bd"]),
            ("ospar", r["ospar"]),
            ("barcelona_annex", ";".join(sorted(r["barc"], key=ANNEX_ORDER.get))),
            ("helcom_category", helcom),
            ("other_lists", ";".join(sorted(r["other"]))),
            ("has_mpaeu_sdm", mpa_hit is not None),
            ("mpaeu_license", mpa_lic.get(mpa_hit, "") if mpa_hit is not None else ""),
            ("sources", " | ".join(r["sources"])),
            ("notes", "; ".join(r["notes"])),
            ("mpaeu_taxonid", mpa_hit if mpa_hit is not None else ""),
            ("gbif_taxon_key", g["gbif_taxon_key"]),
            ("gbif_scientific_name", g["gbif_scientific_name"]),
            ("gbif_rank", g["gbif_rank"]),
            ("gbif_match_type", g["gbif_match_type"]),
            ("gbif_confidence", g["gbif_confidence"]),
            ("obis_taxon_id", o["obis_taxon_id"]),
            ("obis_scientific_name", o["obis_scientific_name"]),
            ("obis_match_type", o["obis_match_type"]),
            ("obis_records", o["obis_records"]),
            ("obis_xcheck", o["obis_xcheck"]),
            ("col_id", cl["col_id"]),
            ("col_scientific_name", cl["col_scientific_name"]),
            ("col_rank", cl["col_rank"]),
            ("col_match_type", cl["col_match_type"]),
            ("col_dataset", cl["col_dataset"]),
            ("col_source", cl["col_source"]),
            ("col_xcheck", cl["col_xcheck"]),
        ]))
    out.sort(key=lambda x: (x["group"], x["scientific_name"]))
    return out


# --------------------------------------------------------------------------------------------- habitats
def load_eunis():
    """Read the CSVs written by export_eunis_crosswalk.R. Returns ({Annex I code: [EUNIS 2022 codes]},
    {EUNIS 2022 code: name})."""
    cw = defaultdict(list)
    with open(EUNIS_CROSSWALK_CSV, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["to"]:
                cw[r["from"]].append(r["to"])
    codes = {}
    with open(EUNIS_CODES_CSV, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            codes[r["code"]] = r["name"]
    return cw, codes


def top_codes(codes):
    """Drop codes whose ancestor (code prefix) is also listed, to keep the crosswalk compact."""
    s = sorted(set(codes), key=lambda c: (len(c), c))
    keep = []
    for c in s:
        if not any(c != k and c.startswith(k) for k in keep):
            keep.append(c)
    return sorted(keep)


# Habitat names often name their structuring species, e.g. "Sabellaria spinulosa reefs" or "Zostera spp. beds".
# TAXON_IN_NAME finds "Genus epithet" / "Genus spp." in a name; NOT_GENUS lists capitalised words that look like a
# genus but are not (place names, habitat words at the start of a name).
TAXON_IN_NAME = re.compile(r"\b([A-Z][a-z]+)(?: \(([A-Z][a-z]+)\))? (spp\.|[a-z]{3,})")
NOT_GENUS = {"Baltic", "Mediterranean", "Facies", "Association", "Atlantic", "Annual", "Vegetated", "Large", "Sea", "Coral",
             "Deep", "Intertidal", "Littoral", "Oceanic", "Carbonate", "Kelp", "Maerl", "Coastal", "Submarine", "Sandbanks",
             "Mudflats", "Perennial", "Submerged", "Estuaries", "Reefs", "Seamounts", "Haploops", "Wracks", "Banks", "Beaches",
             "Deposit", "Habitats", "Natural", "Fine", "Well", "Moderately", "Lower", "Upper", "Offshore", "Coralligenous",
             "Invertebrate", "Algal", "Reefs", "Thanatocoenosis", "Shelf", "Semi", "Walls", "Ceilings", "Detritic", "Brackish",
             "Muddy", "Coastal", "Abyssal", "Sandy", "Caves", "Infralittoral", "Circalittoral", "Supralittoral", "Mediolittoral",
             "Posidonia beds", "See", "Lophelia"}


def taxa_in_name(name: str) -> list[str]:
    """Taxon names mentioned in a habitat name ("Genus epithet", or "Genus" for "Genus spp."), in order, no duplicates.
    KEY_OVERRIDES wins for habitats whose name gives only a genus or a common name."""
    if name in KEY_OVERRIDES:
        return list(KEY_OVERRIDES[name])
    out = []
    for g, sg, ep in TAXON_IN_NAME.findall(name.replace("(e.g.", "( ").replace("e.g.", " ")):
        if g in NOT_GENUS or g.endswith(("ales", "aceae", "idae", "inae", "phyta")):
            continue
        out.append(f"{g} {ep}" if ep != "spp." else g)
    if re.search(r"Lophelia pertusa", name):
        out.append("Lophelia pertusa")
    if re.search(r"\bHaploops\b", name):
        out.append("Haploops")
    return list(OrderedDict.fromkeys(out))


def resolve_key_taxa(names: list[str]) -> dict[str, int]:
    """Exact WoRMS matches only; 'Genus word' that is not a binomial falls back to the genus."""
    genera = sorted({n.split()[0] for n in names})
    m = match_names(sorted(set(names) | set(genera)))
    out = {}
    for n in names:
        rec, mt = choose([c for c in m.get(n, []) if (c.get("match_type") or "").startswith("exact")])
        if not rec and " " in n:
            g = n.split()[0]
            rec, mt = choose([c for c in m.get(g, []) if (c.get("match_type") or "") == "exact" and c.get("rank") == "Genus"])
            if rec:
                LOG["warnings"].append(f"habitat key-taxon '{n}' not a WoRMS name; genus {g} used")
        if rec:
            out[n] = int(rec.get("valid_AphiaID") or rec["AphiaID"])
        else:
            LOG["warnings"].append(f"habitat key-taxon name not resolved exactly in WoRMS: {n}")
    return out


# Words in a (lower-cased) habitat name that link it to an MPA Europe habitat product. Checked in this order; a name can
# match several products.
PRODUCT_NAME_PATTERNS = [
    ("seagrass", r"posidonia|cymodocea|zostera|eelgrass|marine angiosperm|seagrass"),
    ("maerl", r"ma[eë]rl|rhodolith"),
    ("kelp", r"laminariales|kelp"),
    ("corals", r"lophelia|desmophyllum pertusum|madrepora|solenosmilia|coral gardens"),
    ("polychaete_reefs", r"sabellaria"),
    ("bivalves_beds", r"mytilus|modiolus|ostrea"),
]
# Habitat names starting with this are dead-shell deposits, never mapped to a living-habitat product.
NO_PRODUCT_PREFIX = "thanatocoenosis"


def product_rules(name: str) -> tuple[list[str], str]:
    """Map a habitat name to MPA Europe products by the structuring taxa each product is stacked from
    (seagrass: Posidonia/Cymodocea/Zostera; kelp: Laminariales; corals: D. pertusum/M. oculata/S. variabilis;
    bivalves_beds: Mytilus/Modiolus/Ostrea; maerl: Lithothamnion/Phymatolithon maerl; polychaete_reefs: Sabellaria).
    The words looked for are in PRODUCT_NAME_PATTERNS.
    Returns (products, match_kind) with match_kind 'direct' (one product) or 'partial' (several)."""
    n = name.lower()
    if n.startswith(NO_PRODUCT_PREFIX):
        return [], ""
    p = [product for product, pattern in PRODUCT_NAME_PATTERNS if re.search(pattern, n)]
    return p, ("direct" if len(p) == 1 else ("partial" if p else ""))


# Habitats whose name gives a genus or vernacular only: structuring species stated by the habitat definition itself.
KEY_OVERRIDES = {
    "Posidonia beds (Posidonion oceanicae)": ["Posidonia oceanica"],
    "Cymodocea meadows": ["Cymodocea nodosa"],
    "Zostera beds": ["Zostera marina", "Zostera noltei"],
    "Lophelia pertusa reefs": ["Desmophyllum pertusum"],
    "Haploops habitat": ["Haploops"],
}

# HD Annex I types whose product mapping cannot come from the name: code -> (products, match kind, note).
HD_PRODUCT_OVERRIDES = {
    "1170": (["corals", "bivalves_beds", "polychaete_reefs", "kelp"], "partial",
             "interpretive mapping: 'Reefs' covers biogenic reefs (cold-water coral, mussel/oyster/horse-mussel, Sabellaria) and "
             "rocky reefs with kelp; each product covers only part of 1170"),
}
# `regions` column for HD Annex I types limited to some regions; all other types get HD_DEFAULT_REGION.
HD_REGIONS = {"1120": "Mediterranean", "1240": "Mediterranean", "1250": "Macaronesia", "1230": "Atlantic; Baltic"}
HD_DEFAULT_REGION = "EU marine regions"


def build_habitats(mpa_ids):
    """Return the rows of the habitat CSV: HD Annex I marine/coastal types, OSPAR habitats, the Barcelona Reference List
    and HELCOM threatened (CR/EN/VU) habitats/biotope complexes. For each habitat: EUNIS 2022 codes (where a crosswalk
    exists), matching MPA Europe habitat product(s) (product_rules) and key species with their WoRMS/GBIF/OBIS/COL ids."""
    cw, eunis_names = load_eunis()
    rows = []
    # product taxa -> accepted AphiaIDs
    prod_taxa = {}
    for prod, ids in MPAEU_PRODUCTS.items():
        acc = []
        for i in ids:
            r = record(i)
            acc.append(int(r.get("valid_AphiaID") or i) if r else i)
        prod_taxa[prod] = acc

    def add(hid, name, fw, code, prio, eunis, regions, products, kind, keytaxa, sources, notes):
        """Append one habitat row. The key_species_* columns are semicolon lists aligned 1:1 with key_species_aphiaids
        (an empty slot where GBIF/OBIS/COL has no id for that AphiaID)."""
        rows.append(OrderedDict([("habitat_id", hid), ("name", name), ("framework", fw), ("code_original", code),
                                 ("priority", prio), ("eunis_codes", ";".join(eunis)), ("regions", regions),
                                 ("mpaeu_habitat_product", ";".join(products)),
                                 ("key_species_aphiaids", ";".join(str(x) for x in OrderedDict.fromkeys(keytaxa))),
                                 ("key_species_gbif_keys", ";".join(str(gbif_for(int(x))["gbif_taxon_key"])
                                                                    for x in OrderedDict.fromkeys(keytaxa))),
                                 ("key_species_obis_ids", ";".join(str(obis_for(int(x))["obis_taxon_id"])
                                                                  for x in OrderedDict.fromkeys(keytaxa))),
                                 ("key_species_col_ids", ";".join(str(col_for(int(x))["col_id"])
                                                                 for x in OrderedDict.fromkeys(keytaxa))),
                                 ("sources", " | ".join(sources)), ("notes", "; ".join(n for n in notes if n))]))

    # --- HD Annex I
    hd = read_tsv(HD_HABITATS_TSV)
    hd_overrides = HD_PRODUCT_OVERRIDES
    # habitat-name taxa
    all_names = []
    ospar_tsv = [r for r in read_tsv(OSPAR_TSV) if r["part"] == "habitat"]
    barc = load_barcelona_habitats()
    helc = load_helcom_habitats()
    for n in [r["name"] for r in hd] + [r["entry"] for r in ospar_tsv] + [b[1] for b in barc] + [h["name"] for h in helc]:
        all_names += taxa_in_name(n)
    keymap = resolve_key_taxa(sorted(set(all_names)))

    def keys_for(name, products, kind):
        """Key species of a habitat: the taxa named in the habitat name, or else (if the habitat maps to exactly one
        MPA Europe product) the taxa that product is stacked from. Returns (AphiaIDs, note)."""
        ks = [keymap[t] for t in taxa_in_name(name) if t in keymap]
        note = ""
        if ks:
            note = "key_species from taxa named in the habitat name"
        elif kind == "direct":
            ks = prod_taxa[products[0]]
            note = f"key_species = taxa of the MPA Europe '{products[0]}' product"
        return ks, note

    for r in hd:
        code = r["code"]
        nm = r["name"].lstrip("* ").strip()
        prio = r["name"].strip().startswith("*")
        prods, kind = product_rules(nm)
        extra = ""
        if code in hd_overrides:
            prods, kind, extra = hd_overrides[code]
        ks, kn = keys_for(nm, prods, kind)
        regions = HD_REGIONS.get(code, HD_DEFAULT_REGION)
        eun = top_codes(cw.get(code, []))
        notes = [f"section {r['section']}", extra, kn,
                 ("EUNIS 2022 crosswalk (top-level codes only; descendants implied)" if eun else "no EUNIS marine 2022 crosswalk in EEA data"),
                 ("coastal supralittoral/terrestrial type, not modelled by marine SDMs" if code.startswith("12") else "")]
        if prods:
            notes.append(f"product match: {kind}")
        add(f"HD{code}", nm, "HD Annex I", code, prio, eun, regions, prods, kind, ks, [SRC["HD_I"]] + ([SRC["EUNIS"]] if eun else []), notes)

    # --- OSPAR
    for i, r in enumerate(ospar_tsv, 1):
        nm = r["entry"]
        prods, kind = product_rules(nm)
        if nm == "Coral Gardens":
            kind = "partial"
        ks, kn = keys_for(nm, prods, kind)
        notes = [f"OSPAR regions occurs: {r['regions_occurs']}; threatened/declining: {r['regions_threat_decline']}", kn,
                 (f"product match: {kind}" if prods else ""),
                 ("Coral gardens are mostly gorgonian/black-coral/soft-coral assemblages; the 'corals' product models reef-forming "
                  "scleractinians (D. pertusum, M. oculata, S. variabilis)" if nm == "Coral Gardens" else ""),
                 ("Kelp forests defined by specific kelp species in decline per Region (case report)" if nm == "Kelp forests" else ""),
                 "EUNIS codes: OSPAR habitat definitions (Agreement 2008-07) give EUNIS 2004 codes; not crosswalked here"]
        add(f"OSPAR_{i:02d}", nm, "OSPAR", nm, False, [], f"OSPAR Region(s) {r['regions_occurs']}", prods, kind, ks, [SRC["OSPAR"]], notes)

    # --- Barcelona reference list
    for code, nm in barc:
        prods, kind = product_rules(nm)
        ks, kn = keys_for(nm, prods, kind)
        lvl3 = re.match(r"(M[A-G])(\d)\.5", code)
        eun = []
        if lvl3:
            c3 = f"{lvl3.group(1)}{lvl3.group(2)}5"
            if c3 in eunis_names:
                eun = [c3]
        notes = [kn, (f"product match: {kind}" if prods else ""),
                 (f"EUNIS 2022 level-3 parent {eun[0]} ({eunis_names[eun[0]]}) derived from the Barcelona code structure "
                  "(IG.24/7 Annex VI follows the revised EUNIS marine scheme: zone letter + substrate digit + region 5)" if eun else "")]
        add(f"BARC_{code}", nm, "Barcelona", code, False, eun, "Mediterranean", prods, kind, ks, [SRC["BARC_HAB"]], notes)

    # --- HELCOM
    for h in helc:
        prods, kind = product_rules(h["name"])
        ks, kn = keys_for(h["name"], prods, kind)
        hid = f"HELCOM_{h['code']}" if not h["code"].isdigit() else f"HELCOM_BC{h['code']}"
        notes = [f"HELCOM Red List II 2024: {h['cat']} ({h['crit']}); 2013: {h['cat13']}", kn, (f"product match: {kind}" if prods else ""),
                 ("biotope complex = HD Annex I type " + h["code"] if h["code"].isdigit() else "HELCOM HUB code"),
                 "no EUNIS crosswalk for HUB in the sources used"]
        add(hid, h["name"], "HELCOM", h["code"], False, [], "Baltic Sea", prods, kind, ks,
            [SRC["HELCOM_HAB"].format(annex=h["annex"])], notes)
    return rows


# ---- Barcelona Reference List of Marine Habitat Types: settings used by load_barcelona_habitats() -----------------
# The list sits between these two lines of the decision text (the start marker keeps the typo of the original).
BARC_HAB_START_MARKER = "pdated Reference List of Marine Habitat Types for the for the Selection"
BARC_HAB_END_MARKER = "There are some geomorphologic"
# Depth-zone headings printed between the habitats (not habitat names).
BARC_HAB_ZONE_HEADINGS = ("LITTORAL", "INFRALITTORAL", "CIRCALITTORAL", "OFFSHORE CIRCALITTORAL", "UPPER BATHYAL",
                          "LOWER BATHYAL", "ABYSSAL")
# Words broken by the PDF text extraction: (broken text, fixed text), applied in this order.
BARC_HAB_PDF_FIXES = [
    ("Assoc iation", "Association"), ("Associa tion", "Association"), ("Scle ractinia", "Scleractinia"),
    ("mead ow", "meadow"), ("Supralittora l", "Supralittoral"), ("Uppe r", "Upper"), ("F acies", "Facies"),
    ("Crinoi dea", "Crinoidea"), ("Ax inella", "Axinella"), ("Pennat ulacea", "Pennatulacea"),
    ("O ffshore", "Offshore"), ("Semi- dark", "Semi-dark"), ("Invertebrate- dominated", "Invertebrate-dominated"),
    ("Circalittoralbiogenic", "Circalittoral biogenic"), ("Madraci spharensis", "Madracis pharensis")]


def load_barcelona_habitats():
    """Parse the Barcelona Reference List of Marine Habitat Types (Decision IG.24/7) from the PDF text.
    Returns [(code, name)], e.g. ("MB1.51a", "Association with ..."). Most of the code repairs PDF-extraction damage:
    codes split across page breaks and words broken by stray spaces."""
    txt = open(BARC_HABITATS_TXT, encoding="utf-8").read()
    lines = txt.splitlines()
    s = next(i for i, l in enumerate(lines) if BARC_HAB_START_MARKER in l)
    e = next(i for i, l in enumerate(lines) if i > s and BARC_HAB_END_MARKER in l)
    body = []
    for l in lines[s + 2:e]:
        t = l.strip()
        if not t or t.startswith(PDF_PAGE_HEADER_PREFIX) or PDF_PAGE_NUMBER.fullmatch(t) or t in BARC_HAB_ZONE_HEADINGS:
            continue
        body.append(t)
    # re-join page-break splits such as "M" + "A4.52a ..." and "MD" + "5.5 ...", "S" + "ee ..."
    joined, i = [], 0
    while i < len(body):
        t = body[i]
        if re.fullmatch(r"[A-Z]{1,2}", t) and i + 1 < len(body):
            joined.append(t + body[i + 1]); i += 2; continue
        joined.append(t); i += 1
    # A line starting with a code (MA..MG + digit + "." + ...) starts a new habitat; other lines continue the name.
    out = []
    for t in joined:
        m = re.match(r"^(M[A-G]\d\.\d+[0-9A-Za-z]*)\s*(.*)$", t)
        if m:
            out.append([m.group(1), m.group(2).strip()])
        elif t.startswith("See "):
            if out:
                out[-1][1] += f" [{t}]"
        elif out:
            out[-1][1] += " " + t
    clean = []
    for c, n in out:
        n = re.sub(r"\s+", " ", n)
        n = re.sub(r"(\w) (\w{1,3})\b(?=[a-z])", r"\1 \2", n)  # no-op guard
        # Words broken by the PDF text extraction, fixed one by one.
        for a, b in BARC_HAB_PDF_FIXES:
            n = n.replace(a, b)
        clean.append((c, n.strip()))
    LOG["counts"]["barcelona_reference_list_entries"] = len(clean)
    return clean


# HELCOM Red List II habitat files in HELCOM_DIR: (label used in `sources`, XLSX file).
HELCOM_HABITAT_FILES = [("Annex 1 benthic", "HUB_Annex-1.-Benthic-habitat-threat-categories.xlsx"),
                        ("Annex 2 pelagic", "HUB_Annex-2.-Pelagic-habitat-threat-categories.xlsx"),
                        ("Annex 3 biotope complexes", "HUB_Annex-3.-Biotope-complexes-threat-categories.xlsx")]


def load_helcom_habitats():
    """HELCOM Red List II (2024) habitats: benthic and pelagic HUB habitats and biotope complexes, CR/EN/VU only
    (HELCOM_THREATENED). Columns: 0 = category, 1 = criteria, 2 = HUB code (or HD Annex I code for biotope complexes),
    3 = name, 4 = 2013 category."""
    import openpyxl
    threatened_re = re.compile(r"^(" + "|".join(HELCOM_THREATENED) + r")\b")
    out = []
    for ann, fn in HELCOM_HABITAT_FILES:
        ws = openpyxl.load_workbook(os.path.join(HELCOM_DIR, fn), read_only=True, data_only=True).worksheets[0]
        for row in ws.iter_rows(values_only=True):
            if not row or not row[0]:
                continue
            m = threatened_re.match(str(row[0]).replace("\xa0", " ").strip())
            if not m or not row[2]:
                continue
            out.append(dict(annex=ann, cat=m.group(1), crit=str(row[1] or "").strip(), code=str(row[2]).strip(),
                            name=str(row[3]).strip(), cat13=str(row[4] or "").strip()))
    return out


# --------------------------------------------------------------------------------------------- main
def main():
    """Run the whole build (see the module docstring for the steps)."""
    global _DELAY, COL_DATASET, COL_XR_DATASET
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mpaeu-csv", default=os.environ.get("MPAEU_SPECIES_CSV", DEFAULT_MPAEU_CSV))
    ap.add_argument("--delay", type=float, default=float(os.environ.get("PROTECTED_LISTS_DELAY", DEFAULT_DELAY)),
                    help="seconds between uncached WoRMS/GBIF/OBIS/ChecklistBank requests (env PROTECTED_LISTS_DELAY)")
    ap.add_argument("--col-dataset", default=os.environ.get("COL_DATASET", COL_DATASET),
                    help="ChecklistBank dataset (alias or key) of the Catalogue of Life release (env COL_DATASET; default 3LR)")
    ap.add_argument("--col-xr-dataset", default=os.environ.get("COL_XR_DATASET", COL_XR_DATASET),
                    help="ChecklistBank dataset of the COL eXtended Release used as fallback (env COL_XR_DATASET; default 3LXR)")
    a = ap.parse_args()
    _DELAY = a.delay
    COL_DATASET, COL_XR_DATASET = a.col_dataset, a.col_xr_dataset
    os.makedirs(CACHE, exist_ok=True)

    # Step 1: MPA Europe species list (subgenus "subg. X" removed from names so they match WoRMS binomials).
    mpa_ids, mpa_names, mpa_lic = set(), {}, {}
    with open(a.mpaeu_csv, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            i = int(r["AphiaID"])
            mpa_ids.add(i); mpa_lic[i] = r["possibleLicense"]
            nm = re.sub(r" subg\. \w+", "", r["species"]).strip()
            mpa_names.setdefault(nm, i)
    LOG["counts"]["mpaeu_species"] = len(mpa_ids)

    # Step 2: read all source listings.
    ospar_sp, _ = load_ospar()
    listings = load_hd() + load_bd() + ospar_sp + load_barcelona() + load_helcom() + load_eu1241()
    per_source = defaultdict(int)
    for d in listings:
        per_source[d["source"]] += 1
    LOG["counts"]["listing_entries_per_source"] = dict(per_source)
    print(f"[build] {len(listings)} listing entries: {dict(per_source)}", flush=True)

    # Steps 3-4: WoRMS resolution, then one row per species with GBIF/OBIS/COL ids.
    resolved = resolve_listings(listings, mpa_ids)
    print(f"[build] resolved {len(resolved)} taxon listings; unresolved {len(LOG['unresolved'])}", flush=True)
    species = build_species(resolved, mpa_ids, mpa_names, mpa_lic)
    print(f"[build] {len(species)} marine species/taxa rows", flush=True)

    cols = list(species[0].keys())
    with open(SPECIES_CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(species)

    # Step 5: habitats.
    habitats = build_habitats(mpa_ids)
    with open(HABITAT_CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(habitats[0].keys()))
        w.writeheader()
        w.writerows(habitats)
    print(f"[build] {len(habitats)} habitat rows", flush=True)

    # Step 6: build log (validate_lists.py turns it into VALIDATION.md).
    LOG["counts"]["species_rows"] = len(species)
    LOG["counts"]["habitat_rows"] = len(habitats)
    LOG["build_date"] = BUILD_DATE
    LOG["col_releases"] = {k: v for k, v in _col_ds.items()}
    with open(BUILD_LOG_JSON, "w", encoding="utf-8") as f:
        json.dump(LOG, f, indent=1, ensure_ascii=False)
    print("[build] done", flush=True)


def _run() -> int:
    """Call main() and turn errors into the documented exit codes (2 = bad input file, 1 = API or other error)."""
    try:
        main()
    except (FileNotFoundError, KeyError, ValueError) as e:
        print(f"ERROR invalid input: {e!r}", file=sys.stderr)
        return 2
    except RuntimeError as e:
        print(f"ERROR {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(_run())
