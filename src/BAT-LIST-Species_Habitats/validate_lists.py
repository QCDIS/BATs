#!/usr/bin/env python
"""Validate the two CSVs produced by build_lists.py and write VALIDATION.md with the real results.

Usage:  python validate_lists.py [--mpaeu-csv PATH] [--no-s3]
Needs pandas (the check that matters to users is that pandas.read_csv loads the files) and, for the optional
S3 spot check, the AWS CLI (anonymous access, --no-sign-request).

What it does, in order:
    1. Structure checks on both CSVs: columns, data types, unique ids, allowed values.
    2. GBIF / OBIS / Catalogue of Life columns: allowed match types, ids filled only for accepted matches,
       cross-check columns consistent, habitat key-species lists aligned with the species CSV.
    3. MPA Europe consistency: has_mpaeu_sdm / mpaeu_taxonid / mpaeu_license agree with species-details.csv,
       and (unless --no-s3) a sample of SDM folders really exists on S3.
    4. Spot checks of well-known protected species and habitats.
    5. Cross-check with the conservation tags WoRMS itself keeps (HD, BD, OSPAR, HELCOM).
    6. Write VALIDATION.md: a PASS/FAIL table, then coverage numbers and review lists taken from build_log.json.
Exit code: 0 if every check passes, 1 if any check fails.
"""
import argparse
import json
import os
import random
import subprocess
import sys
import warnings
from collections import Counter
from datetime import datetime, timezone

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_lists as B  # noqa: E402  (reuses the cached WoRMS client)

import pandas as pd  # noqa: E402

PRODUCTS = set(B.MPAEU_PRODUCTS)   # the 6 MPA Europe habitat product ids (seagrass, kelp, ...)
# Species CSV columns that say "this species is on list X" (one per source list)
LISTS = ["hd_annex", "bd_annex_i", "ospar", "barcelona_annex", "helcom_category", "other_lists"]

# ---- Files (same paths build_lists.py writes) ----------------------------------------------------------------------
SPECIES_CSV = B.SPECIES_CSV
HABITAT_CSV = B.HABITAT_CSV
BUILD_LOG_JSON = B.BUILD_LOG_JSON
VALIDATION_MD = os.path.join(HERE, "VALIDATION.md")

# ---- Expected structure --------------------------------------------------------------------------------------------
# Columns that must come first, in this order (the species CSV may have more columns after these).
REQUIRED_SPECIES_COLUMNS = [
    "aphiaid", "scientific_name", "name_as_listed", "common_name_en", "kingdom", "phylum", "class", "order", "family",
    "group", "hd_annex", "bd_annex_i", "ospar", "barcelona_annex", "helcom_category", "other_lists", "has_mpaeu_sdm",
    "mpaeu_license", "sources", "notes"]
# The habitat CSV must have exactly these columns.
REQUIRED_HABITAT_COLUMNS = [
    "habitat_id", "name", "framework", "code_original", "priority", "eunis_codes", "regions", "mpaeu_habitat_product",
    "key_species_aphiaids", "key_species_gbif_keys", "key_species_obis_ids", "key_species_col_ids", "sources", "notes"]
BOOLEAN_SPECIES_COLUMNS = ("bd_annex_i", "ospar", "has_mpaeu_sdm")
GBIF_COLUMNS = ("gbif_taxon_key", "gbif_scientific_name", "gbif_rank", "gbif_match_type", "gbif_confidence")
OBIS_COLUMNS = ("obis_taxon_id", "obis_scientific_name", "obis_match_type", "obis_records", "obis_xcheck")
COL_COLUMNS = ("col_id", "col_scientific_name", "col_rank", "col_match_type", "col_dataset", "col_source", "col_xcheck")

# ---- Allowed values ------------------------------------------------------------------------------------------------
HD_ANNEX_VALUES = {"II", "IV", "V"}
BARCELONA_ANNEX_VALUES = {"II", "III"}
HELCOM_CATEGORY_VALUES = set(B.HELCOM_THREATENED)          # CR, EN, VU
GBIF_MATCH_TYPES = {"EXACT", "FUZZY", "HIGHERRANK", "NONE"}
OBIS_MATCH_TYPES = {"EXACT", "SYNONYM", "BY_ID", "NONE"}
OBIS_XCHECK_VALUES = {"agrees", "MISMATCH", "no OBIS taxon"}
COL_MATCH_TYPES = {"exact", "variant", "canonical", "ambiguous", "none", "unsupported", "higherrank"}
COL_XCHECK_VALUES = ("no COL id", "no source record", "no cross-reference", "MISMATCH")
COL_XCHECK_PREFIXES = ("agrees", "no WoRMS ")              # e.g. "agrees (WoRMS AphiaID)", "no WoRMS tsn id"
COL_ID_PATTERN = r"[0-9A-Za-z]+"                           # a COL id is letters and digits only, e.g. "4QHKG"

# ---- Spot checks ---------------------------------------------------------------------------------------------------
# A species whose OBIS id must equal its AphiaID, and must have a COL id.
SPOT_OBIS_SPECIES, SPOT_OBIS_ID = "Phocoena phocoena", 137117
# Well-known protected taxa -> a list column that must be set for them (one example per source list).
EXPECTED_SPECIES_FLAGS = {
    "Pinna nobilis": "hd_annex", "Phocoena phocoena": "hd_annex", "Caretta caretta": "hd_annex",
    "Acipenser sturio": "ospar", "Corallium rubrum": "hd_annex", "Posidonia oceanica": "barcelona_annex",
    "Desmophyllum pertusum": "barcelona_annex", "Phymatolithon calcareum": "hd_annex", "Puffinus mauretanicus": "bd_annex_i",
    "Arctica islandica": "ospar", "Anguilla anguilla": "helcom_category", "Squatina squatina": "other_lists"}
# Habitats -> an MPA Europe product they must be mapped to.
EXPECTED_HABITAT_PRODUCTS = [("HD1120", "seagrass"), ("OSPAR_11", "maerl"), ("OSPAR_08", "kelp"),
                             ("OSPAR_15", "polychaete_reefs")]

# ---- S3 spot check (MPA Europe outputs in the public obis-maps bucket) ---------------------------------------------
S3_SPECIES_PREFIX = "s3://obis-maps/sdm/species/taxonid={taxonid}/"
S3_HABITAT_PREFIX = "s3://obis-maps/sdm/habitat/model=mpaeu/"
S3_MODEL_FOLDER = "model=mpaeu/"     # must appear in the species listing
S3_SAMPLE_SIZE = 8                   # random has_mpaeu_sdm rows to check
S3_SAMPLE_DIFF_KEY = 4               # plus up to this many rows whose mpaeu_taxonid differs from the AphiaID
S3_SAMPLE_SEED = 42                  # fixed seed: the same sample on every run
S3_LIST_TIMEOUT = 120                # seconds for one species listing
S3_HABITAT_LIST_TIMEOUT = 300        # seconds for the recursive habitat listing

# ---- WoRMS conservation-attribute cross-check ----------------------------------------------------------------------
# (WoRMS attribute type id, our column, label in VALIDATION.md)
WORMS_ATTRIBUTE_CHECKS = [(26, "hd_annex", "Habitats Directive Annex"), (27, "bd_annex_i", "Birds Directive Annex"),
                          (25, "ospar", "OSPAR threatened/declining"), (131, "helcom_category", "HELCOM Red List Category")]
MAX_ATTRIBUTE_REVIEW = 400           # look up at most this many tagged taxa that are missing from our CSV

# ---- Report --------------------------------------------------------------------------------------------------------
LOW_OBIS_RECORDS = 100               # VALIDATION.md counts species with an OBIS id but fewer records than this


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mpaeu-csv", default=os.environ.get("MPAEU_SPECIES_CSV", B.DEFAULT_MPAEU_CSV))
    ap.add_argument("--no-s3", action="store_true")
    a = ap.parse_args()
    res, fails = [], []   # res: every check as (name, PASS/FAIL, detail); fails: names of the failed checks

    def check(name, ok, detail=""):
        """Record one check result. Checks never stop the script: all results go to the table in VALIDATION.md."""
        res.append((name, "PASS" if ok else "FAIL", detail))
        if not ok:
            fails.append(name)

    # ---------------------------------------------------------------- 1. structure of both CSVs
    sp_path = SPECIES_CSV
    hb_path = HABITAT_CSV
    sp = pd.read_csv(sp_path, encoding="utf-8")
    hb = pd.read_csv(hb_path, encoding="utf-8")
    check("species CSV loads with pandas.read_csv", True, f"{sp.shape[0]} rows x {sp.shape[1]} columns")
    check("habitat CSV loads with pandas.read_csv", True, f"{hb.shape[0]} rows x {hb.shape[1]} columns")

    req_sp = REQUIRED_SPECIES_COLUMNS
    req_hb = REQUIRED_HABITAT_COLUMNS
    check("species CSV has all required columns in order", list(sp.columns[:len(req_sp)]) == req_sp,
          "extra column(s): " + ", ".join(sp.columns[len(req_sp):]))
    check("habitat CSV has all required columns in order", list(hb.columns) == req_hb)
    check("aphiaid dtype is integer", pd.api.types.is_integer_dtype(sp["aphiaid"]), str(sp["aphiaid"].dtype))
    check("aphiaid has no missing values", sp["aphiaid"].notna().all())
    dup = sp["aphiaid"][sp["aphiaid"].duplicated()].tolist()
    check("aphiaid values are unique", not dup, f"duplicates: {dup}" if dup else f"{sp['aphiaid'].nunique()} unique")
    for c in BOOLEAN_SPECIES_COLUMNS:
        check(f"{c} is boolean", sp[c].dtype == bool, str(sp[c].dtype))
    check("priority (habitats) is boolean", hb["priority"].dtype == bool, str(hb["priority"].dtype))

    # A species is only in the CSV because some list protects it, so every row needs at least one list column set.
    flag = (sp["hd_annex"].notna() | sp["bd_annex_i"] | sp["ospar"] | sp["barcelona_annex"].notna() |
            sp["helcom_category"].notna() | sp["other_lists"].notna())
    check("every species row has at least one list flag", bool(flag.all()),
          f"rows without a flag: {sp.loc[~flag, 'scientific_name'].tolist()}" if not flag.all() else "")
    check("hd_annex values only II/IV/V", set(";".join(sp["hd_annex"].dropna()).split(";")) <= HD_ANNEX_VALUES)
    check("barcelona_annex values only II/III", set(";".join(sp["barcelona_annex"].dropna()).split(";")) <= BARCELONA_ANNEX_VALUES)
    check("helcom_category values only CR/EN/VU", set(sp["helcom_category"].dropna()) <= HELCOM_CATEGORY_VALUES)
    dup_h = hb["habitat_id"][hb["habitat_id"].duplicated()].tolist()
    check("habitat_id values are unique", not dup_h, f"duplicates: {dup_h}" if dup_h else f"{hb['habitat_id'].nunique()} unique")
    prods = set(";".join(hb["mpaeu_habitat_product"].dropna()).split(";")) - {""}
    check("mpaeu_habitat_product values are the 6 published product IDs", prods <= PRODUCTS, f"used: {sorted(prods)}")
    bad_keys = [k for k in ";".join(hb["key_species_aphiaids"].dropna().astype(str)).split(";") if k and not k.isdigit()]
    check("key_species_aphiaids are semicolon-separated integers", not bad_keys, str(bad_keys[:5]))

    # ---------------------------------------------------------------- 2. GBIF / OBIS / COL columns
    # GBIF columns
    for c in GBIF_COLUMNS:
        check(f"species CSV has column {c}", c in sp.columns)
    # Re-read with the nullable Int64 type: it raises if any non-empty key is not an integer.
    gk = pd.read_csv(sp_path, encoding="utf-8", dtype={"gbif_taxon_key": "Int64"})["gbif_taxon_key"]
    check("gbif_taxon_key: non-empty values are integers (read with dtype Int64)", True, f"{int(gk.notna().sum())} keys")
    check("gbif_match_type values in EXACT/FUZZY/HIGHERRANK/NONE",
          set(sp["gbif_match_type"].dropna()) <= GBIF_MATCH_TYPES,str(sorted(set(sp["gbif_match_type"].dropna()))))
    bad_rule = sp[sp["gbif_taxon_key"].notna() & ~(
        (sp["gbif_match_type"] == "EXACT") | ((sp["gbif_match_type"] == "FUZZY") & (sp["gbif_confidence"] >= B.GBIF_FUZZY_MIN_CONF)))]
    check(f"gbif_taxon_key filled only for EXACT or FUZZY>={B.GBIF_FUZZY_MIN_CONF} matches", bad_rule.empty,
          ", ".join(bad_rule["scientific_name"]))
    # In the habitat CSV, the n-th GBIF key must belong to the n-th AphiaID: both lists need the same length.
    align_bad = []
    for r in hb.itertuples():
        ka = "" if pd.isna(r.key_species_aphiaids) else str(r.key_species_aphiaids)
        kg = "" if pd.isna(r.key_species_gbif_keys) else str(r.key_species_gbif_keys)
        if len(ka.split(";")) != len(kg.split(";")) or any(x and not x.isdigit() for x in kg.split(";")):
            align_bad.append(r.habitat_id)
    check("key_species_gbif_keys aligned 1:1 with key_species_aphiaids (integers or empty slots)", not align_bad, str(align_bad[:5]))

    # OBIS columns
    obis_cols = OBIS_COLUMNS
    col_cols = COL_COLUMNS
    for c in obis_cols + col_cols:
        check(f"species CSV has column {c}", c in sp.columns)
    ok = pd.read_csv(sp_path, encoding="utf-8", dtype={"obis_taxon_id": "Int64", "obis_records": "Int64"})
    check("obis_taxon_id / obis_records: non-empty values are integers (dtype Int64)", True,
          f"{int(ok['obis_taxon_id'].notna().sum())} OBIS ids")
    check("obis_match_type values in EXACT/SYNONYM/BY_ID/NONE", set(sp["obis_match_type"]) <= OBIS_MATCH_TYPES,
          str(sorted(set(sp["obis_match_type"]))))
    check("obis_taxon_id empty exactly when obis_match_type is NONE",
          bool(((sp["obis_match_type"] == "NONE") == sp["obis_taxon_id"].isna()).all()))
    check("obis_xcheck values in agrees/MISMATCH/no OBIS taxon", set(sp["obis_xcheck"]) <= OBIS_XCHECK_VALUES)
    # OBIS uses WoRMS ids, so recompute "agrees" (OBIS id == AphiaID) and compare it with what the build wrote.
    has_o = ok["obis_taxon_id"].notna()
    bad_x = sp[has_o & ((ok["obis_taxon_id"] == sp["aphiaid"]).fillna(False) != (sp["obis_xcheck"] == "agrees"))]
    check("obis_xcheck = 'agrees' exactly when obis_taxon_id == aphiaid (recomputed)", bad_x.empty, ", ".join(bad_x["scientific_name"]))
    check("obis_records is a non-negative integer wherever obis_taxon_id is filled (0 = taxon indexed without records)",
          bool((ok.loc[has_o, "obis_records"].notna() & (ok.loc[has_o, "obis_records"] >= 0)).all()))
    # COL columns
    check("col_match_type values are ChecklistBank match types",
          set(sp["col_match_type"]) <= COL_MATCH_TYPES,
          str(sorted(set(sp["col_match_type"]))))
    bad_c = sp[sp["col_id"].notna() & ~sp["col_match_type"].isin(B.COL_ACCEPT)]
    check("col_id filled only for exact/variant/canonical matches", bad_c.empty, ", ".join(bad_c["scientific_name"]))
    # COL releases the build actually used (alias, ChecklistBank key, version, DOI), saved by build_lists.py.
    rel = json.load(open(BUILD_LOG_JSON, encoding="utf-8")).get("col_releases", {})
    aliases = {v["alias"] for v in rel.values()}
    check("col_dataset is one of the COL releases recorded in build_log.json (and set iff col_id)",
          bool((sp["col_id"].notna() == sp["col_dataset"].notna()).all()) and set(sp["col_dataset"].dropna()) <= aliases,
          f"releases: {sorted(aliases)}")
    check("col_id values look like COL ids (alphanumeric, no spaces)",
          bool(sp["col_id"].dropna().astype(str).str.fullmatch(COL_ID_PATTERN).all()))
    xv = set(sp["col_xcheck"])
    check("col_xcheck values are known", all(v in COL_XCHECK_VALUES or v.startswith(COL_XCHECK_PREFIXES) for v in xv),
          str(sorted(xv)))
    # habitat key-species alignment for OBIS/COL, and agreement with the species rows of the same AphiaID
    by_aid = sp.set_index("aphiaid")
    al_bad, agree_bad = [], []
    for r in hb.itertuples():
        ka = "" if pd.isna(r.key_species_aphiaids) else str(r.key_species_aphiaids)
        for colname, spcol in (("key_species_obis_ids", "obis_taxon_id"), ("key_species_col_ids", "col_id")):
            v = getattr(r, colname)
            kv = "" if pd.isna(v) else str(v)
            if len(ka.split(";")) != len(kv.split(";")):
                al_bad.append(f"{r.habitat_id}:{colname}")
                continue
            for a_, k_ in zip(ka.split(";"), kv.split(";")):
                if a_ and int(a_) in by_aid.index:
                    sv = by_aid.loc[int(a_), spcol]
                    sv = "" if pd.isna(sv) else str(int(sv) if isinstance(sv, float) else sv)
                    if sv != k_:
                        agree_bad.append(f"{r.habitat_id}:{a_}:{colname}")
    check("key_species_obis_ids / key_species_col_ids aligned 1:1 with key_species_aphiaids", not al_bad, str(al_bad[:5]))
    check("habitat key-species OBIS/COL ids equal those of the same AphiaID in the species CSV", not agree_bad, str(agree_bad[:5]))
    pp = sp[sp["scientific_name"] == SPOT_OBIS_SPECIES]
    check(f"spot check: {SPOT_OBIS_SPECIES} -> OBIS {SPOT_OBIS_ID} (= AphiaID) and a COL id",
          len(pp) == 1 and int(ok.loc[pp.index[0], "obis_taxon_id"]) == SPOT_OBIS_ID and bool(pp["col_id"].notna().all()),
          f"COL {pp['col_id'].iloc[0] if len(pp) else '?'}")

    # ---------------------------------------------------------------- 3. MPA Europe consistency
    mpa = pd.read_csv(a.mpaeu_csv, encoding="utf-8")
    mpa_ids = set(mpa["AphiaID"].astype(int))
    lic = dict(zip(mpa["AphiaID"].astype(int), mpa["possibleLicense"]))
    t = sp[sp["has_mpaeu_sdm"]]
    ok_ids = t["mpaeu_taxonid"].astype(int).isin(mpa_ids).all()
    check("every has_mpaeu_sdm=True row has mpaeu_taxonid in species-details.csv", bool(ok_ids))
    ok_lic = all(lic[int(r.mpaeu_taxonid)] == r.mpaeu_license for r in t.itertuples())
    check("mpaeu_license equals species-details.csv possibleLicense", ok_lic)
    f_ = sp[~sp["has_mpaeu_sdm"]]
    check("has_mpaeu_sdm=False rows: accepted aphiaid not in species-details.csv", not f_["aphiaid"].isin(mpa_ids).any())
    # species whose SDM is published under another taxonid than their accepted AphiaID (listed in VALIDATION.md)
    diff_key = t[t["mpaeu_taxonid"].astype(int) != t["aphiaid"]]

    # S3 spot check: the SDM prefix exists for a random sample of has_mpaeu_sdm rows
    # (8 random rows + up to 4 rows with a different taxonid; fixed seed so the sample is the same on every run)
    s3_lines = []
    if not a.no_s3:
        random.seed(S3_SAMPLE_SEED)
        sample = random.sample(list(t["mpaeu_taxonid"].astype(int)), min(S3_SAMPLE_SIZE, len(t))) \
            + list(diff_key["mpaeu_taxonid"].astype(int))[:S3_SAMPLE_DIFF_KEY]
        okc = 0
        for tid in sample:
            try:
                out = subprocess.run(["aws", "s3", "ls", "--no-sign-request", S3_SPECIES_PREFIX.format(taxonid=tid)],
                                     capture_output=True, text=True, timeout=S3_LIST_TIMEOUT).stdout
                hit = S3_MODEL_FOLDER in out
            except Exception as e:  # pragma: no cover
                hit, out = False, repr(e)
            okc += hit
            s3_lines.append(f"taxonid={tid}: {'found ' + S3_MODEL_FOLDER if hit else 'NOT FOUND'}")
        check("S3 spot check: sdm/species/taxonid=<mpaeu_taxonid>/model=mpaeu/ exists", okc == len(sample),
              f"{okc}/{len(sample)} prefixes found")
        try:
            out = subprocess.run(["aws", "s3", "ls", "--no-sign-request", "--recursive", S3_HABITAT_PREFIX],
                                 capture_output=True, text=True, timeout=S3_HABITAT_LIST_TIMEOUT).stdout
            found = {l.split("habitat=")[1].split("_model=")[0] for l in out.splitlines() if "habitat=" in l}
            check("S3: the 6 habitat product IDs exist under sdm/habitat/model=mpaeu/", found == PRODUCTS, f"found {sorted(found)}")
        except Exception as e:  # pragma: no cover
            check("S3: habitat product listing", False, repr(e))

    # ---------------------------------------------------------------- 4. spot checks of well-known listings
    expect = EXPECTED_SPECIES_FLAGS
    miss = []
    for n, col in expect.items():
        r = sp[sp["scientific_name"] == n]
        v = r[col].iloc[0] if len(r) else None
        if r.empty or v is None or (isinstance(v, float) and pd.isna(v)) or v is False:
            miss.append(f"{n} ({col})")
    check(f"spot check: {len(expect)} well-known protected taxa present with the expected list flag", not miss,
          "missing: " + ", ".join(miss))
    for hid, prod in EXPECTED_HABITAT_PRODUCTS:
        r = hb[hb["habitat_id"] == hid]
        check(f"spot check: {hid} ({r['name'].iloc[0] if len(r) else '?'}) -> {prod}",
              len(r) == 1 and prod in str(r["mpaeu_habitat_product"].iloc[0]))

    log = json.load(open(BUILD_LOG_JSON, encoding="utf-8"))

    # ---------------------------------------------------------------- 5. WoRMS attribute cross-check
    # WoRMS' own 'Habitats Directive Annex' / 'Birds Directive Annex' / OSPAR / HELCOM tags. For each tag (WoRMS attribute
    # type id 26, 27, 25, 131): list every AphiaID WoRMS tags, then name the accepted marine taxa that are tagged but not
    # in our CSV. These are review candidates for VALIDATION.md, not check failures.
    xchk = []
    for key, col, label in WORMS_ATTRIBUTE_CHECKS:
        ids, offset, err = set(), 1, ""
        try:
            while True:
                page = B.worms(f"AphiaIDsByAttributeKeyID/{key}", {"offset": offset}) or []
                ids |= {int(x["AphiaID"]) for x in page}
                if len(page) < B.WORMS_PAGE_SIZE:
                    break
                offset += B.WORMS_PAGE_SIZE
        except Exception as e:
            err = f" (listing incomplete: {e})"
        ours = set(sp.loc[sp[col].notna() & (sp[col] != False), "aphiaid"].astype(int))  # noqa: E712
        not_in_ours = sorted(ids - set(sp["aphiaid"]))
        names = []
        for i in not_in_ours[:MAX_ATTRIBUTE_REVIEW]:
            r = B.record(i)
            if r and B.is_marine(r) and r.get("status") == "accepted":
                # Read the tag value (e.g. annex "II") from the taxon's attribute tree, which can be nested.
                vals = set()
                try:
                    stack = list(B.worms(f"AphiaAttributesByAphiaID/{i}") or [])
                    while stack:
                        x = stack.pop()
                        if x.get("measurementTypeID") == key:
                            vals.add(str(x.get("measurementValue")))
                        stack.extend(x.get("children") or [])
                except Exception:
                    pass
                names.append(f"{r['scientificname']} [{'/'.join(sorted(vals)) or '?'}]")
        xchk.append((label, len(ids), len(ids & ours), names, err))

    # ---------------------------------------------------------------- 6. write VALIDATION.md
    # L collects the Markdown lines; each section below appends to it. Lists that are empty print "- none".
    c = log["counts"]
    sp_l = {k: int((sp[k].notna() & (sp[k] != False)).sum()) for k in LISTS}  # noqa: E712
    sdm_l = {k: int(((sp[k].notna() & (sp[k] != False)) & sp["has_mpaeu_sdm"]).sum()) for k in LISTS}  # noqa: E712
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    L = [f"# VALIDATION", "", f"Generated by `validate_lists.py` on {now} against the CSVs written by `build_lists.py`.",
         f"Overall: **{'ALL CHECKS PASS' if not fails else str(len(fails)) + ' CHECK(S) FAILED'}**", "", "## Checks", "",
         "| Check | Result | Detail |", "|---|---|---|"]
    L += [f"| {n} | {s} | {d.replace('|', '/')} |" for n, s, d in res]
    L += ["", "## Coverage", "", f"- Species rows: **{len(sp)}** ({int((sp['group'] != '').sum())} with a group); "
          f"habitat rows: **{len(hb)}**.",
          f"- Species rows with an MPA Europe SDM (`has_mpaeu_sdm`): **{int(sp['has_mpaeu_sdm'].sum())}**; of which "
          f"{len(diff_key)} are published under a taxonid that differs from the accepted AphiaID (use `mpaeu_taxonid`).",
          "", "| List | species rows | with MPA Europe SDM |", "|---|---|---|"]
    L += [f"| `{k}` | {sp_l[k]} | {sdm_l[k]} |" for k in LISTS]
    L += ["", "| group | rows | with SDM |", "|---|---|---|"]
    for g, sub in sp.groupby(sp["group"].fillna("(none)")):
        L.append(f"| {g} | {len(sub)} | {int(sub['has_mpaeu_sdm'].sum())} |")
    L += ["", "| habitat framework | rows | mapped to an MPA Europe product |", "|---|---|---|"]
    for g, sub in hb.groupby("framework"):
        L.append(f"| {g} | {len(sub)} | {int(sub['mpaeu_habitat_product'].notna().sum())} |")
    L += ["", "Listing entries read per source (before WoRMS resolution, marine filtering and merging): " +
          ", ".join(f"{k}: {v}" for k, v in c["listing_entries_per_source"].items()) +
          f". HELCOM rows read (all categories): {c.get('helcom_rows_read')}. Barcelona Reference List habitat entries: "
          f"{c.get('barcelona_reference_list_entries')}.", ""]
    # The same name can be unresolved several times (e.g. listed in two annexes): report each source+name once.
    uniq, seen = [], set()
    for u in log["unresolved"]:
        k = (u["source"], u["entry"].lstrip("* "))
        if k not in seen:
            seen.add(k)
            uniq.append(u)
    L += ["## Names that could not be resolved in WoRMS", "",
          f"**{len(uniq)}** distinct listed names had no acceptable WoRMS match and are NOT in the species CSV "
          f"(by source: " + ", ".join(f"{s}: {sum(1 for u in uniq if u['source'] == s)}" for s in sorted({u['source'] for u in uniq})) +
          "). WoRMS registers marine, brackish and selected freshwater/terrestrial taxa only, so absence from WoRMS "
          "is itself strong evidence that a taxon is not marine (land snails of HD Annex II/IV, land birds of BD Annex I).", ""]
    L += [f"- {u['source']}: `{u['entry']}` (tried: {', '.join(u['tried'])})" for u in uniq] or ["- none"]
    L += ["", "## Fuzzy (non-exact) WoRMS matches accepted — check these", ""]
    L += [f"- {u['source']}: `{u['entry']}` -> {u['matched']} ({u['match_type']})" for u in log["fuzzy_matches"]] or ["- none"]
    L += ["", "## Fuzzy WoRMS candidates rejected (genus or epithet < 0.8 similar)", ""]
    L += [f"- `{u['query']}` -x-> {u['candidate']} ({u['match_type']})" for u in log.get("rejected_fuzzy", [])] or ["- none"]
    L += ["", "## Listed taxa excluded as not marine/brackish (WoRMS flags)", "",
          f"{len(log['non_marine_excluded'])} listing entries resolved to taxa that WoRMS does not flag as marine or brackish:", ""]
    L += ["- " + "; ".join(f"{u['source']}: {u['accepted']}" for u in log["non_marine_excluded"])]
    L += ["", "## Higher-taxon listings", "", "Kept at higher rank (not expanded) or expansion found no European marine species:", ""]
    L += [f"- {u['source']}: `{u['entry']}` -> {u['kept_as']} ({u['rank']})" for u in log["higher_taxa"]] or ["- none"]
    L += ["", "Expanded (legal text covers all species of the taxon; species kept = WoRMS accepted marine species with a "
          "WoRMS distribution record in European seas or EU/EEA EEZs, see `EUROPEAN_LOCALITY` in build_lists.py):", ""]
    mpa_names = set(mpa["species"])
    for k, v in log["expansions"].items():
        left_mpa = [x for x in v["not_european"] if x in mpa_names]
        L.append(f"- {k}: {v['taxon']} -> {len(v['kept_european'])} kept ({', '.join(v['kept_european']) or '-'}); "
                 f"{len(v['not_european'])} WoRMS marine species without a European distribution record left out"
                 + (f" — of these, MPA Europe nevertheless models: {', '.join(left_mpa)} (review)" if left_mpa else ""))
    L += ["", "## Cross-check against WoRMS conservation attributes", "",
          "WoRMS tags taxa with list memberships (secondary compilations, not the legal texts). Listed below are accepted "
          "marine taxa WoRMS tags that are NOT in our species CSV — review candidates, not errors by themselves "
          "(e.g. WoRMS tags infraspecific taxa, freshwater-only taxa or outdated listings).", ""]
    for label, n, both, names, err in xchk:
        L.append(f"- **{label}**: WoRMS tags {n} taxa{err}; {both} of them are in our CSV with that flag; marine accepted taxa "
                 f"tagged by WoRMS but absent from our CSV ({len(names)}): {', '.join(names) if names else 'none'}")
    # GBIF statistics
    gl = log.get("gbif", [])
    mtc = Counter(x["match_type"] for x in gl)
    filled = sum(1 for x in gl if x["key"] not in ("", None))
    xc = Counter(x["xcheck"] for x in gl)
    hk = [k for v in hb["key_species_gbif_keys"].dropna().astype(str) for k in v.split(";")]
    L += ["", "## GBIF Backbone matching", "",
          f"Species rows: {len(gl)}; `gbif_taxon_key` filled for **{filled}**, empty for **{len(gl) - filled}**. "
          f"Match types: " + ", ".join(f"{k} {v}" for k, v in sorted(mtc.items())) + ".",
          f"Cross-check against the backbone key that GBIF's own copy of the WoRMS checklist (dataset {B.GBIF_WORMS_DATASET}) "
          f"links each AphiaID to: agrees {xc.get('agrees', 0)}, MISMATCH {xc.get('MISMATCH', 0)}, "
          f"no link {xc.get('no WoRMS-checklist link in GBIF', 0)}. (WoRMS' own AphiaExternalIDByAphiaID has no 'gbif' type: HTTP 400.)",
          f"Habitat key species: {len(hk)} slots, {sum(1 for k in hk if k)} with a GBIF key, {sum(1 for k in hk if not k)} empty.", "",
          "### Species without a GBIF key", ""]
    L += [f"- {x['name']} (AphiaID {x['aphiaid']}): {x['match_type']}"
          + (f" (confidence {x['confidence']})" if x["confidence"] not in ("", None) else "")
          + (f"; GBIF's WoRMS checklist links it to {x['xkey']}" if x["xkey"] else "")
          for x in gl if x["key"] in ("", None)] or ["- none"]
    # Count, per AphiaID, the habitat rows where that key species has no GBIF key.
    empty_hab = {}
    for r in hb.itertuples():
        if pd.isna(r.key_species_aphiaids):
            continue
        for ka, kg in zip(str(r.key_species_aphiaids).split(";"), str(r.key_species_gbif_keys if not pd.isna(r.key_species_gbif_keys) else "").split(";") + [""] * 99):
            if not kg:
                empty_hab[int(ka)] = empty_hab.get(int(ka), 0) + 1
    L += ["", "### Habitat key species without a GBIF key (empty slot in `key_species_gbif_keys`)", ""]
    for ka, n in sorted(empty_hab.items(), key=lambda x: -x[1]):
        gg = B.gbif_for(ka)
        L.append(f"- {(B.record(ka) or {}).get('scientificname')} (AphiaID {ka}, {n} habitat rows): {gg['gbif_match_type']}"
                 + (f"; GBIF's WoRMS checklist links it to {gg['xkey']}" if gg["xkey"] else ""))
    L += ["", "### GBIF key differs from the WoRMS-checklist link (review)", ""]
    L += [f"- {x['name']} (AphiaID {x['aphiaid']}): matched {x['key']} ({x['gbif_name']}), WoRMS-checklist link {x['xkey']}"
          for x in gl if x["xcheck"] == "MISMATCH" and x["key"] not in ("", None)] or ["- none"]
    # OBIS statistics
    ol = log.get("obis", [])
    omt = Counter(x["match_type"] for x in ol)
    oxc = Counter(x["xcheck"] for x in ol)
    hko = [k for v in hb["key_species_obis_ids"].fillna("").astype(str) for k in (v.split(";") if v else [])]
    L += ["", "## OBIS taxon matching", "",
          f"Species rows: {len(ol)}; `obis_taxon_id` filled for **{sum(1 for x in ol if x['id'] not in ('', None))}**, "
          f"empty for **{sum(1 for x in ol if x['id'] in ('', None))}**. Match types: "
          + ", ".join(f"{k} {v}" for k, v in sorted(omt.items())) + ".",
          f"Cross-check OBIS taxonID vs WoRMS accepted AphiaID: agrees **{oxc.get('agrees', 0)}**, MISMATCH **{oxc.get('MISMATCH', 0)}**, "
          f"no OBIS taxon {oxc.get('no OBIS taxon', 0)}. Rows with an OBIS id and fewer than {LOW_OBIS_RECORDS} OBIS records: "
          f"{sum(1 for x in ol if x['records'] not in ('', None) and int(x['records']) < LOW_OBIS_RECORDS)}.",
          f"Habitat key species: {len(hko)} slots, {sum(1 for k in hko if k)} with an OBIS id, {sum(1 for k in hko if not k)} empty.", "",
          "### Species without an OBIS taxon", ""]
    L += [f"- {x['name']} (AphiaID {x['aphiaid']})" for x in ol if x["id"] in ("", None)] or ["- none"]
    L += ["", "### OBIS taxonID differs from the WoRMS accepted AphiaID (review)", ""]
    L += [f"- {x['name']} (AphiaID {x['aphiaid']}): OBIS {x['match_type']} -> {x['id']} ({x['obis_name']})"
          for x in ol if x["xcheck"] == "MISMATCH"] or ["- none"]
    # COL statistics
    cl = log.get("col", [])
    # "agrees (...)" values are counted together in cxc and broken down by kind in cxd
    cmt = Counter(x["match_type"] for x in cl)
    cxc = Counter(("agrees" if x["xcheck"].startswith("agrees") else x["xcheck"]) for x in cl)
    cxd = Counter(x["xcheck"] for x in cl if x["xcheck"].startswith("agrees"))
    csrc = Counter(x["source"] for x in cl if x["id"])
    cds = Counter(x["dataset"] for x in cl if x["id"])
    hkc = [k for v in hb["key_species_col_ids"].fillna("").astype(str) for k in (v.split(";") if v else [])]
    rel_txt = "; ".join(f"{v['alias']} = ChecklistBank dataset {v['key']} (version {v['version']}, DOI {v['doi']})" for v in rel.values())
    L += ["", "## Catalogue of Life matching", "",
          f"Releases: {rel_txt}.",
          f"Species rows: {len(cl)}; `col_id` filled for **{sum(1 for x in cl if x['id'])}** "
          f"({', '.join(f'{k}: {v}' for k, v in sorted(cds.items()))}), empty for **{sum(1 for x in cl if not x['id'])}**. "
          "Match types: " + ", ".join(f"{k} {v}" for k, v in sorted(cmt.items())) +
          f". Matched a COL synonym (accepted id used): {sum(1 for x in cl if x.get('synonym'))}.",
          "COL source of the matched taxa: " + ", ".join(f"{k} {v}" for k, v in csrc.most_common()) + ".",
          "Cross-check through COL's provenance (source record id vs AphiaID for WoRMS-hosted sources; vs WoRMS' external "
          "tsn/algaebase/fishbase ids for ITIS/AlgaeBase/FishBase sources): " + ", ".join(f"{k} {v}" for k, v in sorted(cxc.items()))
          + " (agrees = " + ", ".join(f"{k} {v}" for k, v in sorted(cxd.items())) + ").",
          f"Habitat key species: {len(hkc)} slots, {sum(1 for k in hkc if k)} with a COL id, {sum(1 for k in hkc if not k)} empty.", "",
          "### Species without a COL id", ""]
    L += [f"- {x['name']} (AphiaID {x['aphiaid']}): {x['match_type']}" for x in cl if not x["id"]] or ["- none"]
    L += ["", "### COL name differs from the WoRMS accepted name (variant spelling or synonym; review)", ""]
    L += [f"- {x['name']} (AphiaID {x['aphiaid']}) -> {x['col_name']} ({x['match_type']}{', via synonym' if x.get('synonym') else ''})"
          for x in cl if x["id"] and not (x["col_name"] or "").startswith(x["name"] + " ") and x["col_name"] != x["name"]] or ["- none"]
    L += ["", "### COL cross-check MISMATCH (review)", ""]
    L += [f"- {x['name']} (AphiaID {x['aphiaid']}): COL {x['id']} from {x['source']}; see the row's `notes`"
          for x in cl if x["xcheck"] == "MISMATCH"] or ["- none"]
    L += ["", "## Taxa whose MPA Europe SDM uses a different taxonid", ""]
    L += [f"- {r.scientific_name}: aphiaid {r.aphiaid}, mpaeu_taxonid {int(r.mpaeu_taxonid)}" for r in diff_key.itertuples()] or ["- none"]
    if s3_lines:
        L += ["", "## S3 spot check detail", ""] + [f"- {x}" for x in s3_lines]
    L += ["", "## Build warnings", ""] + [f"- {w}" for w in log["warnings"]]
    with open(VALIDATION_MD, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    # Also print the check table to the console.
    print(f"[validate] {len(res) - len(fails)}/{len(res)} checks pass; VALIDATION.md written")
    for n, s, d in res:
        print(f"  {s}  {n}  {d}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
