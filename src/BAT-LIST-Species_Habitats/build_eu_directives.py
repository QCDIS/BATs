#!/usr/bin/env python3
"""
build_eu_directives.py - every species listed in the EU nature directives (all taxa, not only marine ones), with the
listed names mapped to WoRMS, OBIS, GBIF, Catalogue of Life (COL) and EUNIS.

Sources (all in raw/):
  * Habitats Directive 92/43/EEC, Annexes II, IV and V (animals and plants), consolidated text 2025-07-14
  * Birds Directive 2009/147/EC, Annexes I, II (parts A/B) and III (parts A/B), consolidated text 2019-06-26
  * Regulation (EU) 2019/1241 (technical measures), Annex I "prohibited species" (the EU fisheries act that lists
    protected species; transcription shared with build_lists.py)

Output: eu_directives.csv, one row per taxon listed (names merged across annexes and acts). Higher taxa that the acts
list as a whole ("CETACEA: All species", "Barbus spp.") stay one row at their own rank; they are NOT expanded to species.

How the names are mapped (each registry is matched with the name as listed, then synonyms are resolved to the accepted
name of that registry):
  WoRMS  AphiaRecordsByMatchNames (TAXAMATCH, marine_only=false), best candidate chosen as in build_lists.py
  OBIS   /v3/taxon/{accepted AphiaID} (OBIS uses the WoRMS backbone: no AphiaID -> no OBIS taxon) + record count
  GBIF   Backbone /v1/species/match (strict, kingdom hint); FUZZY matches are kept only at confidence >= 90
  COL    ChecklistBank /dataset/{3LR}/match/nameusage, then the COL eXtended Release (3LXR) if the base release fails
  EUNIS  EUNIS species checklist (EEA, DwC-A in raw/eunis_species/, offline): canonical-name lookup

The HTTP clients, on-disk caches (raw/worms_cache, gbif_cache, obis_cache, col_cache) and the WoRMS candidate choice
are reused from build_lists.py, so repeated runs are offline.

Usage:
  python build_eu_directives.py               # build eu_directives.csv
  python build_eu_directives.py --parse-only  # only parse the legal texts and print the listings (no network)
Options: --delay (PROTECTED_LISTS_DELAY), --out (EU_DIRECTIVES_CSV). Exit codes: 0 ok, 1 API/other error, 2 bad input.
"""
import argparse
import csv
import io
import os
import re
import sys
import unicodedata
import urllib.parse
import zipfile
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor

import build_lists as bl

# ----------------------------------------------------------------------------------------------- settings
HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
OUT_CSV = os.path.join(HERE, "eu_directives.csv")
HD_TXT = os.path.join(RAW, "hd_92-43-EEC_consolidated_2025-07-14_eurlex.txt")
BD_TXT = os.path.join(RAW, "bd_2009-147-EC_consolidated_2019-06-26_eurlex.txt")
EU1241_TSV = os.path.join(RAW, "eu_2019-1241_annex_I_prohibited_species_transcribed.tsv")
EUNIS_ZIP = os.path.join(RAW, "eunis_species", "eunis_dwca_gbif_2015-02-23.zip")
EUNIS_MEMBER = "listofeunisspecies.txt"
EUNIS_URL = "https://eunis.eea.europa.eu/species/{}"
GBIF_FUZZY_MIN_CONF = 90           # a FUZZY GBIF match is only trusted at this confidence or higher
THREADS = 3                        # registries queried in parallel (WoRMS+OBIS, GBIF, COL)
WORMS_FUZZY_GENUS_MIN = 0.9        # non-exact WoRMS matches: genus similarity (0.85 let 'Sciurus' -> 'Silurus' through)

SRC_HD = "Habitats Directive 92/43/EEC (consolidated 2025-07-14)"
SRC_BD = "Birds Directive 2009/147/EC (consolidated 2019-06-26)"
SRC_1241 = "Regulation (EU) 2019/1241 Annex I (consolidated 2026-01-01)"

# Lines of the legal texts that hold two names, or names the generic parser cannot read. entry -> list of entries.
SPLIT_ENTRIES = {
    "* Cerastium alsinifolium Tausch Cerastium dinaricum G. Beck & Szysz.":
        ["* Cerastium alsinifolium Tausch", "* Cerastium dinaricum G. Beck & Szysz."],
    "Lagopus lagopus scoticus et hibernicus": ["Lagopus lagopus scoticus", "Lagopus lagopus hibernicus"],
    "Lagopus lagopus lagopus, scoticus et hibernicus":
        ["Lagopus lagopus lagopus", "Lagopus lagopus scoticus", "Lagopus lagopus hibernicus"],
}
# Entries for a whole higher taxon: (heading, entry) or entry -> (taxon name for the registries, rank, note).
HIGHER_ENTRIES = {
    ("MICROCHIROPTERA", "All species"): ("Microchiroptera", "suborder", "HD Annex IV lists 'MICROCHIROPTERA: All species' (all bats except Pteropodidae)"),
    ("Gliridae", "All species except Glis glis and Eliomys quercinus"): ("Gliridae", "family", "HD Annex IV: all Gliridae except Glis glis and Eliomys quercinus"),
    ("CETACEA", "All species"): ("Cetacea", "infraorder", "HD Annex IV lists 'CETACEA: All species'"),
    ("Phocidae", "All species not mentioned in Annex IV"): ("Phocidae", "family", "HD Annex V: all Phocidae not in Annex IV"),
    ("Acipenseridae", "All species not mentioned in Annex IV"): ("Acipenseridae", "family", "HD Annex V: all Acipenseridae not in Annex IV"),
    "Cladonia L. subgenus Cladina (Nyl.) Vain.": ("Cladina", "subgenus", "HD Annex V 'Cladonia L. subgenus Cladina (Nyl.) Vain.' (reindeer lichens); looked up as Cladina"),
    "Sphagnum L. spp. (except Sphagnum pylaisii Brid.)": ("Sphagnum", "genus", "HD Annex V 'Sphagnum L. spp.' except Sphagnum pylaisii (Annex II)"),
}
# Listed names that need a manual reading (spelling in the act -> name looked up; note for the row).
NAME_FIXES = {
    "Callimorpha quadripunctaria": ("Euplagia quadripunctaria", "HD prints 'Callimorpha (Euplagia, Panaxia) quadripunctaria'; looked up as Euplagia quadripunctaria"),
    "Euphydryas aurinia": ("Euphydryas aurinia", "HD prints 'Euphydryas (Eurodryas, Hypodryas) aurinia'"),
    "Lithothamnium coralloides": ("Lithothamnion corallioides", "HD Annex V prints 'Lithothamnium coralloides Crouan frat.' (historical spelling)"),
    "Phymatholithon calcareum": ("Phymatolithon calcareum", "HD Annex V prints 'Phymatholithon calcareum' (misspelling)"),
    "Rutilus friesii meidingeri": ("Rutilus frisii meidingeri", "HD Annex V prints 'Rutilus friesii meidingeri', Annex II 'Rutilus frisii meidingeri'"),
    "Lethenteron zanandrai": ("Lethenteron zanandreai", "HD Annex V prints 'Lethenteron zanandrai', Annex II 'Lethenteron zanandreai'"),
}
# Extra names to try (before the species binomial) when the listed name has no exact match, and listed names for which
# a fuzzy GBIF match is refused because it points to a different taxon.
EXTRA_ALTS = {"Agriades glandon aquilo": ["Agriades aquilo"],         # Arctic blue, now treated as a species
              "Phoca hispida bottnica": ["Pusa hispida botnica"],      # ringed seals: genus Pusa in current checklists
              "Phoca hispida saimensis": ["Pusa hispida saimensis"]}
GBIF_NO_FUZZY = {"Agriades glandon aquilo"}                            # GBIF FUZZY -> A. glandon aquilina (another taxon)
# Kingdom per top section of the HD annexes / per act, used as a hint for GBIF and COL.
MAJOR_PLANT_GROUPS = ("LICHENES", "BRYOPHYTA", "PTERIDOPHYTA", "GYMNOSPERMAE", "ANGIOSPERMAE", "ALGAE")  # lichens -> Fungi

# Name parsing --------------------------------------------------------------------------------------------------
MARKERS = re.compile(r"[▼►◄]\s*[A-Z]?\d*")                    # EUR-Lex amendment markers (▼B, ►M5, ◄)
SYMBOLS = re.compile(r"\((?:o|V)\)")                         # HD symbols (o) and (V)
LEADING_SUBGENUS = re.compile(r"^([A-Z][a-z]+) \(([A-Z][a-z]+(?:, [A-Z][a-z]+)*)\) ")   # "Genus (Sub[, Sub]) epithet"
INFRA_MARK = re.compile(r"\b(subsp|ssp|var)\.\s*([a-z][a-z-]+)")
CONNECTORS = {"ex", "et", "in", "and", "de", "von", "van", "du", "le", "la", "sp", "spp", "subsp", "ssp", "var", "f"}
SPECIES_LINE = re.compile(r"^(?:\* ?)?[A-Z][a-z]+(?: \([A-Z][^)]*\))? (?:[a-z]|L\. (?:spp\.|subgenus))")
HEADING_LINE = re.compile(r"^[A-Z][A-Z ()—\-,]+$|^[A-Z][a-z]+(?: \([A-Z][a-z]+\))?$")


def drop_name_parens(s: str) -> str:
    """Remove top-level '(...)' groups (nested ones included) that hold a Latin binomial or a remark, keeping author
    citations such as '(Haw.)'. 'X (Coincya cintrana (P. Cout.) Pinto da Silva)' -> 'X'."""
    out, depth, buf = [], 0, ""
    for ch in s:
        if ch == "(":
            depth += 1
        if depth:
            buf += ch
        else:
            out.append(ch)
        if ch == ")" and depth:
            depth -= 1
            if depth == 0:
                if not re.search(r"[A-Z][a-z]+ [a-z]{3,}|\b(?:except|only|including|natural)\b", buf):
                    out.append(buf)
                buf = ""
    return re.sub(r"\s+", " ", "".join(out) + buf).strip()


def clean_entry(entry: str, kingdom: str) -> dict:
    """Parse one entry as printed into {name, rank, alts, priority, symbol, qualifier}.

    name  binomial / trinomial without authors (plants: 'Genus ep subsp. x'; animals: 'Genus ep x'),
          or the genus for 'Genus spp.'
    alts  names printed in parentheses (old names). A subspecies is NOT looked up under its species name."""
    e = MARKERS.sub("", entry).replace("\xa0", " ").strip()
    priority = e.startswith("*")
    e = e.lstrip("* ").strip().rstrip(".") if e.endswith(").") else e.lstrip("* ").strip()
    symbol = ";".join(sorted(set(re.findall(r"\((o|V)\)", e))))
    e = SYMBOLS.sub("", e)
    qual = "; ".join(m.strip() for m in re.findall(r"\((?:except|only|natural|anadromous|including|Finnish|Hungarian|Estonian)[^()]*(?:\([^()]*\)[^()]*)*\)", e))
    e = re.sub(r"\s+", " ", e).strip()
    e_printed = e
    # Diacritics in epithets ('osloënsis', 'mendonçae') are dropped, as the nomenclature codes require.
    e = "".join(c for c in unicodedata.normalize("NFKD", e) if not unicodedata.combining(c))
    m = LEADING_SUBGENUS.match(e)
    if m:
        e = f"{m.group(1)} " + e[m.end():]
    toks = e.split()
    alts = []
    for par in re.findall(r"\(([^()]*)\)", e):          # old names printed in parentheses, kept whole (trinomials too)
        for mm in re.finditer(r"\b([A-Z][a-z]+) ([a-z][a-z-]{2,})(?: ([a-z][a-z-]{2,}))?", par):
            if mm.group(2) not in CONNECTORS:
                alts.append(" ".join(x for x in mm.groups() if x and x not in CONNECTORS))
    if len(toks) >= 2 and toks[1] == "spp.":
        return dict(name=toks[0], rank="genus", alts=[], priority=priority, symbol=symbol, qualifier=qual)
    if len(toks) < 2 or not re.fullmatch(r"[a-z][a-z-]+\.?", toks[1]):
        return dict(name=toks[0] if toks else e, rank="", alts=alts, priority=priority, symbol=symbol, qualifier=qual)
    genus, ep = toks[0], toks[1].rstrip(".")
    infra, marker = None, ""
    mi = INFRA_MARK.search(re.sub(r"\([^()]*\)", "", e))   # not inside a parenthesised old name
    if mi:
        infra, marker = mi.group(2), {"ssp": "subsp", "subsp": "subsp", "var": "var"}[mi.group(1)]
    elif kingdom == "Animalia" and len(toks) > 2 and re.fullmatch(r"[a-z][a-z-]+", toks[2]) and toks[2] not in CONNECTORS:
        infra = toks[2]
    if infra and infra == ep and kingdom == "Plantae":
        name = f"{genus} {ep} {marker}. {infra}"            # autonym, e.g. Dianthus arenarius subsp. arenarius
    elif infra:
        name = f"{genus} {ep} {marker}. {infra}" if marker and kingdom != "Animalia" else f"{genus} {ep} {infra}"
    else:
        name = f"{genus} {ep}"
    rank = ("variety" if marker == "var" else "subspecies") if infra else "species"
    # Authorship as printed (plants only; the animal annexes print no authors): the text after the last name part,
    # without remarks / old names in parentheses that are not author citations.
    author = ""
    if kingdom != "Animalia":
        s = drop_name_parens(LEADING_SUBGENUS.sub(r"\1 ", e_printed))
        ms = INFRA_MARK.search(s)
        rest = s[ms.end():] if ms else " ".join(s.split()[2:])
        author = re.sub(r"\s+", " ", rest).strip(" ;,")
    return dict(name=name, rank=rank, alts=[a for a in alts if a != name], priority=priority, symbol=symbol, qualifier=qual,
                author=author)


def read_lines(path: str) -> list[str]:
    with open(path, encoding="utf-8") as f:
        txt = f.read()
    out = []
    for l in txt.replace("\t", " ").splitlines():
        if l.startswith("# "):
            continue
        l = MARKERS.sub("", l).replace("\xa0", " ").strip()
        if l:
            out.append(l)
    return out


def _section(lines, start_pat, end_pat):
    """Lines from the first line matching start_pat (exclusive) to the next matching end_pat (exclusive)."""
    s = next(i for i, l in enumerate(lines) if re.fullmatch(start_pat, l))
    e = next(i for i in range(s + 1, len(lines)) if re.fullmatch(end_pat, lines[i]))
    return lines[s + 1:e]


def parse_hd() -> list[dict]:
    """HD Annexes II, IV, V -> listings {act, annex, entry, kingdom, heading, path, macaronesia}."""
    lines = read_lines(HD_TXT)
    out = []
    for annex, end in (("II", r"ANNEX III"), ("IV", r"ANNEX V"), ("V", r"ANNEX VI")):
        body = _section(lines, rf"ANNEX {annex}", end)
        start = next(i for i, l in enumerate(body) if re.match(r"\(a\)\s*ANIMALS", l))
        kingdom, path, macaronesia = "Animalia", [], False
        for l in body[start + 1:]:
            if re.match(r"\(b\)\s*PLANTS", l):
                kingdom, path = "Plantae", []
                continue
            if l.startswith("Annex IV (b) contains"):
                continue
            if l == "SPECIES FOR MACARONESIA":
                macaronesia, path = True, []
                continue
            heading = path[-1] if path else ""
            if l.startswith("All species"):
                taxon, rank, note = HIGHER_ENTRIES[(heading, l)]
                out.append(dict(act="HD", annex=annex, entry=f"{heading}: {l}", kingdom=kingdom, heading=heading,
                                path=" > ".join(path), macaronesia=macaronesia, higher=(taxon, rank, note)))
                continue
            if HEADING_LINE.fullmatch(l) or re.fullmatch(r"[A-Z]+ — [A-Z]+", l):
                path = (path + [l])[-4:]
                continue
            if not SPECIES_LINE.match(l):
                raise SystemExit(f"HD Annex {annex}: cannot read line {l!r}")
            major = [h for h in path if h in MAJOR_PLANT_GROUPS]
            k = "Fungi" if major and major[-1] == "LICHENES" else kingdom
            for ent in SPLIT_ENTRIES.get(l, [l]):
                d = dict(act="HD", annex=annex, entry=ent, kingdom=k, heading=heading, path=" > ".join(path),
                         macaronesia=macaronesia)
                if ent in HIGHER_ENTRIES:
                    d["higher"] = HIGHER_ENTRIES[ent]
                out.append(d)
    return out


def parse_bd() -> list[dict]:
    """BD Annex I, II/A, II/B, III/A, III/B -> listings. Annex II is followed by a Member State table (stops at 'BE')."""
    lines = read_lines(BD_TXT)
    out = []
    for annex, end in (("I", r"ANNEX II"), ("II", r"ANNEX III"), ("III", r"ANNEX IV")):
        body = _section(lines, rf"ANNEX {annex}", end)
        part, path = "", []
        for l in body:
            if l == "BE":          # start of the Annex II/B Member State table: no more species
                break
            if re.fullmatch(r"PART [AB]", l):
                part, path = l[-1], []
                continue
            if HEADING_LINE.fullmatch(l):
                path = (path + [l])[-2:]
                continue
            if not SPECIES_LINE.match(l):
                raise SystemExit(f"BD Annex {annex}: cannot read line {l!r}")
            for ent in SPLIT_ENTRIES.get(l, [l]):
                out.append(dict(act="BD", annex=annex + part, entry=ent, kingdom="Animalia",
                                heading=path[-1] if path else "", path=" > ".join(path), macaronesia=False))
    return out


def parse_1241() -> list[dict]:
    out = []
    for r in bl.read_tsv(EU1241_TSV):
        d = dict(act="EU1241", annex="I", entry=r["entry"], kingdom="Animalia", heading="", path="", macaronesia=False,
                 note1241=f"item ({r['item']}) {r['common_name_en']}: {r['scope']}")
        if r["entry"] == "Rhinobatidae":
            d["higher"] = ("Rhinobatidae", "family", "Reg. 2019/1241 Annex I 'guitarfishes (Rhinobatidae)'")
        out.append(d)
    return out


# ----------------------------------------------------------------------------------------------- merge to taxa
def merge(listings: list[dict]) -> "OrderedDict[str, dict]":
    """One row per looked-up name. Fills the per-act columns."""
    taxa: "OrderedDict[str, dict]" = OrderedDict()
    for d in listings:
        if "higher" in d:
            taxon, rank, hnote = d["higher"]
            p = dict(name=taxon, rank=rank, alts=[], priority=False, symbol="", qualifier="")
            notes = [hnote]
        else:
            p = clean_entry(d["entry"], d["kingdom"])
            notes = []
            fix = NAME_FIXES.get(p["name"])
            if fix:
                if fix[0] != p["name"]:
                    p["alts"] = [p["name"]] + p["alts"]
                p["name"] = fix[0]
                notes.append(fix[1])
        key = p["name"]
        t = taxa.get(key)
        if t is None:
            t = taxa[key] = dict(scientific_name=key, rank_listed=p["rank"], kingdom_hint=d["kingdom"], alts=[], author="",
                                 names_as_printed=[], groups=[], hd=set(), hd_priority=False, hd_macaronesia=False,
                                 hd_symbols=set(), bd=set(), eu1241=[], qualifiers=[], notes=[])
        for a in EXTRA_ALTS.get(key, []):
            if a not in t["alts"]:
                t["alts"].insert(0, a)
        if p.get("author") and not t["author"]:
            t["author"] = p["author"]
        for a in p["alts"]:
            if a not in t["alts"]:
                t["alts"].append(a)
        ent = MARKERS.sub("", d["entry"]).strip()
        if ent not in t["names_as_printed"]:
            t["names_as_printed"].append(ent)
        if d["path"] and d["path"] not in t["groups"]:
            t["groups"].append(d["path"])
        if d["act"] == "HD":
            t["hd"].add(d["annex"])
            if d["annex"] == "II":
                t["hd_symbols"].update(x for x in p["symbol"].split(";") if x)
                t["hd_priority"] |= p["priority"]
                if "V" in p["symbol"]:
                    t["hd"].add("V")              # '(V)': also in Annex V
                if d["kingdom"] != "Animalia" and not p["symbol"]:
                    t["hd"].add("IV")             # Annex IV(b) contains all Annex II(b) plants except (o)/(V) ones
            t["hd_macaronesia"] |= d["macaronesia"]
        elif d["act"] == "BD":
            t["bd"].add(d["annex"])
        else:
            t["eu1241"].append(d["note1241"])
        if p["qualifier"]:
            q = f"{d['act']} Annex {d['annex']}: {p['qualifier']}"
            if q not in t["qualifiers"]:
                t["qualifiers"].append(q)
        for n in notes:
            if n not in t["notes"]:
                t["notes"].append(n)
    return taxa


# ----------------------------------------------------------------------------------------------- registries
def _parts(name: str) -> list[str]:
    """Name parts without subgenus and rank markers: 'Carex (Carex) x subsp. y' -> ['Carex', 'x', 'y']."""
    s = re.sub(r"\([^()]*\)", "", name)
    return [w for w in s.split() if w not in ("subsp.", "ssp.", "var.", "f.")]


def worms_choose(cands: list, query: str, kingdom: str) -> tuple[dict | None, str]:
    """WoRMS candidate for a listed name. Stricter than build_lists.choose() because most names here are not marine:
    the kingdom must agree with the act (animal vs plant/fungus), and a non-exact match (near_1/2/3, phonetic) must have the
    same number of name parts with genus >= 0.85 and every epithet >= 0.8 similar (rejects 'Sciurus anomalus' ->
    'Scirpus anomalus', 'Lycopodium' -> 'Leucopodum', a subspecies -> its species)."""
    def score(c):
        mt = c.get("match_type") or ""
        return (mt == "exact", mt.startswith("exact"), c.get("status") == "accepted")
    q = _parts(query)
    for c in sorted(cands, key=score, reverse=True):
        if (c.get("kingdom") == "Animalia") != (kingdom == "Animalia"):
            continue
        mt = c.get("match_type") or ""
        if not mt.startswith("exact"):
            m = _parts(c.get("scientificname") or "")
            if len(m) != len(q) or bl._similar(q[0], m[0]) < WORMS_FUZZY_GENUS_MIN or \
                    any(bl._similar(a, b) < bl.FUZZY_EPITHET_MIN_SIMILARITY for a, b in zip(q[1:], m[1:])):
                continue
        return c, mt
    return None, ""


def worms_and_obis(taxa) -> dict:
    """WoRMS match for every name (alternates tried when the name has no acceptable match), then OBIS by AphiaID."""
    names = list(taxa)
    matches = bl.match_names(names)
    alts = sorted({a for k in names for a in taxa[k]["alts"]} - set(names))
    matches.update(bl.match_names(alts))
    out = {}
    for k in names:
        rec, mt, via = None, "", k
        for q in [k] + taxa[k]["alts"]:
            rec, mt = worms_choose(matches.get(q) or [], q, taxa[k]["kingdom_hint"])
            if rec:
                via = q
                break
        r = dict(worms_aphiaid="", worms_scientific_name="", worms_status="", worms_match_type=mt or "none",
                 worms_accepted_aphiaid="", worms_accepted_name="", worms_rank="", worms_environment="",
                 obis_taxon_id="", obis_scientific_name="", obis_records="", notes=[])
        if rec:
            acc_id = rec.get("valid_AphiaID") or rec["AphiaID"]
            acc = bl.record(acc_id) if acc_id != rec["AphiaID"] else rec
            acc = acc or rec
            env = [lab for f, lab in (("isMarine", "marine"), ("isBrackish", "brackish"), ("isFreshwater", "freshwater"),
                                      ("isTerrestrial", "terrestrial")) if acc.get(f) == 1]
            r.update(worms_aphiaid=rec["AphiaID"], worms_scientific_name=rec.get("scientificname", ""),
                     worms_status=rec.get("status", ""), worms_accepted_aphiaid=acc_id,
                     worms_accepted_name=acc.get("scientificname", ""), worms_rank=acc.get("rank", ""),
                     worms_environment=";".join(env))
            if via != k:
                r["notes"].append(f"WoRMS matched via the alternative name '{via}'")
            if not (mt or "").startswith("exact"):
                r["notes"].append(f"WoRMS {mt} match '{rec.get('scientificname')}' for '{via}' (check)")
            o = (bl.obis(f"taxon/{int(acc_id)}") or {}).get("results") or []
            if o:
                tid = o[0].get("acceptedNameUsageID") or o[0].get("taxonID")
                st = bl.obis("statistics", {"taxonid": tid}) or {}
                r.update(obis_taxon_id=tid, obis_scientific_name=o[0].get("acceptedNameUsage") or o[0].get("scientificName", ""),
                         obis_records=st.get("records", ""))
        out[k] = r
    return out


def gbif_all(taxa) -> dict:
    out = {}
    for k, t in taxa.items():
        r = dict(gbif_usage_key="", gbif_scientific_name="", gbif_match_type="NONE", gbif_confidence="", gbif_status="",
                 gbif_accepted_key="", gbif_accepted_name="", gbif_kingdom="", gbif_phylum="", gbif_class="",
                 gbif_order="", gbif_family="", notes=[])
        rank = t["rank_listed"].upper() if t["rank_listed"] in ("species", "subspecies", "variety", "genus", "family") else None
        for q in [k] + t["alts"]:
            m, first = None, None
            # Attempts: kingdom hint, no hint, then (homonyms with several authors come back as HIGHERRANK) with the
            # authorship printed in the act, and finally the v2 match API (accepts spelling VARIANTs).
            tries = [("v1", t["kingdom_hint"], ""), ("v1", None, "")]
            if t["author"] and q == k:
                tries.append(("v1", t["kingdom_hint"], t["author"]))
            tries.append(("v2", t["kingdom_hint"], ""))
            for api, kg, au in tries:
                if api == "v2":
                    m = bl._gbif_match_v2(q, kg, None, rank if q == k else None)
                else:
                    p = {"name": q, "strict": "true", "verbose": "false"}
                    if kg:
                        p["kingdom"] = kg
                    if rank and q == k:
                        p["rank"] = rank
                    if au:
                        p["authorship"] = au
                    m = bl.gbif("v1/species/match", p)
                first = first or m
                if m and m.get("matchType") not in (None, "NONE", "HIGHERRANK"):
                    if au:
                        r["notes"].append(f"GBIF match used the authorship printed in the act ('{au}')")
                    break
            else:
                m = first
            mt, conf = (m or {}).get("matchType") or "NONE", (m or {}).get("confidence")
            ok = mt in ("EXACT", "VARIANT") or (mt == "FUZZY" and (conf or 0) >= GBIF_FUZZY_MIN_CONF and q not in GBIF_NO_FUZZY)
            ok = ok and not (q in GBIF_NO_FUZZY and mt != "EXACT")
            if ok:
                acc_key = m.get("acceptedUsageKey") or m.get("usageKey")
                acc_name = m.get("scientificName", "")
                if m.get("acceptedUsageKey") and m["acceptedUsageKey"] != m.get("usageKey"):
                    acc_name = (bl.gbif(f"v1/species/{acc_key}") or {}).get("scientificName", "")
                if not m.get("kingdom"):          # v2 answers carry no classification: take it from the accepted usage
                    m = dict(m, **{x: (bl.gbif(f"v1/species/{acc_key}") or {}).get(x, "")
                                   for x in ("kingdom", "phylum", "class", "order", "family")})
                r.update(gbif_usage_key=m.get("usageKey", ""), gbif_scientific_name=m.get("scientificName", ""),
                         gbif_match_type=mt, gbif_confidence=conf if conf is not None else "", gbif_status=m.get("status", ""),
                         gbif_accepted_key=acc_key, gbif_accepted_name=acc_name, gbif_kingdom=m.get("kingdom", ""),
                         gbif_phylum=m.get("phylum", ""), gbif_class=m.get("class", ""), gbif_order=m.get("order", ""),
                         gbif_family=m.get("family", ""))
                if q != k:
                    r["notes"].append(f"GBIF matched via the alternative name '{q}'")
                if mt != "EXACT":
                    r["notes"].append(f"GBIF {mt} match '{m.get('scientificName')}' (confidence {conf}) for '{q}' (check)")
                break
            if q == k:
                r["gbif_match_type"], r["gbif_confidence"] = mt, conf if conf is not None else ""
                if mt in ("FUZZY", "HIGHERRANK"):
                    r["notes"].append(f"GBIF {mt} match '{(m or {}).get('scientificName')}'"
                                      + (f" (confidence {conf})" if conf is not None else "") + " not accepted")
        out[k] = r
    return out


def col_all(taxa) -> dict:
    out = {}
    base = bl.col_dataset(bl.COL_DATASET)
    xr = bl.col_dataset(bl.COL_XR_DATASET)
    for k, t in taxa.items():
        r = dict(col_id="", col_scientific_name="", col_match_type="none", col_status="", col_accepted_id="",
                 col_accepted_name="", col_dataset="", notes=[])
        found = False
        for q in [k] + t["alts"]:
            for ds in (base, xr):
                opts = [(t["kingdom_hint"], ""), (None, "")]
                if t["author"] and q == k:          # homonyms: retry with the authorship printed in the act
                    opts.append((t["kingdom_hint"], t["author"]))
                for kg, au in opts:
                    p = {"q": q}
                    if t["rank_listed"] and q == k:
                        p["rank"] = t["rank_listed"]
                    if kg:
                        p["kingdom"] = kg
                    if au:
                        p["authorship"] = au
                    m = bl.clb(f"dataset/{ds['key']}/match/nameusage", p)
                    mt, uid, acc = bl.col_decision(m)
                    if q == k and ds is base and kg:
                        r["col_match_type"] = mt
                    if acc:
                        u = (m or {}).get("usage") or {}
                        acc_name = u.get("label") or u.get("name") or ""
                        if acc != uid:
                            an = (bl.clb(f"dataset/{ds['key']}/taxon/{urllib.parse.quote(acc)}") or {}).get("name") or {}
                            acc_name = " ".join(x for x in (an.get("scientificName"), an.get("authorship")) if x)
                        r.update(col_id=uid, col_scientific_name=u.get("label") or u.get("name") or "", col_match_type=mt,
                                 col_status=u.get("status", ""), col_accepted_id=acc, col_accepted_name=acc_name,
                                 col_dataset=ds["alias"])
                        if ds is xr:
                            r["notes"].append(f"COL id from the eXtended Release ({xr['alias']}) only")
                        if au:
                            r["notes"].append(f"COL match used the authorship printed in the act ('{au}')")
                        if q != k:
                            r["notes"].append(f"COL matched via the alternative name '{q}'")
                        found = True
                        break
                if found:
                    break
            if found:
                break
        out[k] = r
    return out


def eunis_index() -> dict:
    """{canonical name: [(id, name with author, valid)]} from the EUNIS species checklist (infra markers removed)."""
    idx: dict = {}
    with zipfile.ZipFile(EUNIS_ZIP) as z:
        with z.open(EUNIS_MEMBER) as f:
            rd = csv.DictReader(io.TextIOWrapper(f, encoding="utf-8", errors="replace"), delimiter="\t",
                                quoting=csv.QUOTE_NONE)
            for row in rd:
                name = (row.get("NAME") or "").strip()
                key = eunis_key(name)
                if key:
                    idx.setdefault(key, []).append((int(row["ID_SPECIES"]), name, row.get("VALID_NAME") == "1"))
    return idx


def eunis_key(name: str) -> str:
    """'Genus epithet [infra]' in lower case, without authors and rank markers; '' if not a Latin name."""
    toks = name.replace("\xa0", " ").split()
    if not toks or not re.fullmatch(r"[A-Z][a-z]+", toks[0]):
        return ""
    if len(toks) == 1 or not re.fullmatch(r"[a-z][a-z-]+", toks[1]):
        return toks[0].lower()
    key = [toks[0], toks[1]]
    rest = toks[2:]
    if rest and rest[0].rstrip(".") in ("subsp", "ssp", "var") and len(rest) > 1:
        key.append(rest[1])
    elif rest and re.fullmatch(r"[a-z][a-z-]+", rest[0]) and rest[0] not in CONNECTORS:
        key.append(rest[0])
    return " ".join(key).lower()


def eunis_all(taxa) -> dict:
    idx = eunis_index()
    out = {}
    for k, t in taxa.items():
        r = dict(eunis_species_id="", eunis_scientific_name="", eunis_valid_name="", eunis_url="", notes=[])
        for q in [k] + t["alts"]:
            hits = idx.get(eunis_key(q)) or []
            if hits:
                hits.sort(key=lambda h: (not h[2], h[0]))   # valid names first
                hid, hname, valid = hits[0]
                r.update(eunis_species_id=hid, eunis_scientific_name=hname, eunis_valid_name="yes" if valid else "no",
                         eunis_url=EUNIS_URL.format(hid))
                if q != k:
                    r["notes"].append(f"EUNIS matched via the alternative name '{q}'")
                if len({h[0] for h in hits if h[2] == valid}) > 1:
                    r["notes"].append(f"EUNIS has {len(hits)} records for '{q}'; lowest id of the "
                                      f"{'valid' if valid else 'non-valid'} ones used")
                break
        out[k] = r
    return out


# ----------------------------------------------------------------------------------------------- output
COLUMNS = ["scientific_name", "authorship_as_printed", "rank_listed", "names_as_printed", "group_as_printed", "kingdom",
           "hd_annex_ii", "hd_annex_iv", "hd_annex_v", "hd_priority", "hd_symbol", "hd_macaronesia",
           "bd_annex_i", "bd_annex_ii", "bd_annex_iii", "eu_2019_1241_annex_i", "acts",
           "worms_aphiaid", "worms_scientific_name", "worms_status", "worms_match_type", "worms_accepted_aphiaid",
           "worms_accepted_name", "worms_rank", "worms_environment",
           "obis_taxon_id", "obis_scientific_name", "obis_records",
           "gbif_usage_key", "gbif_scientific_name", "gbif_match_type", "gbif_confidence", "gbif_status",
           "gbif_accepted_key", "gbif_accepted_name", "gbif_kingdom", "gbif_phylum", "gbif_class", "gbif_order", "gbif_family",
           "col_id", "col_scientific_name", "col_match_type", "col_status", "col_accepted_id", "col_accepted_name", "col_dataset",
           "eunis_species_id", "eunis_scientific_name", "eunis_valid_name", "eunis_url",
           "listing_qualifiers", "notes"]


def row_for(t, regs) -> dict:
    yes = lambda b: "yes" if b else ""
    bd = t["bd"]
    acts = [a for a, ok in ((SRC_HD, t["hd"]), (SRC_BD, bd), (SRC_1241, t["eu1241"])) if ok]
    r = dict(scientific_name=t["scientific_name"], authorship_as_printed=t["author"], rank_listed=t["rank_listed"],
             names_as_printed=" | ".join(t["names_as_printed"]), group_as_printed=" | ".join(t["groups"]),
             kingdom=t["kingdom_hint"], hd_annex_ii=yes("II" in t["hd"]), hd_annex_iv=yes("IV" in t["hd"]),
             hd_annex_v=yes("V" in t["hd"]), hd_priority=yes(t["hd_priority"]), hd_symbol=";".join(sorted(t["hd_symbols"])),
             hd_macaronesia=yes(t["hd_macaronesia"]), bd_annex_i=yes("I" in bd),
             bd_annex_ii=";".join(sorted(x for x in bd if x.startswith("II") and not x.startswith("III"))),
             bd_annex_iii=";".join(sorted(x for x in bd if x.startswith("III"))),
             eu_2019_1241_annex_i=" ; ".join(t["eu1241"]), acts=" | ".join(acts),
             listing_qualifiers=" | ".join(t["qualifiers"]))
    notes = list(t["notes"])
    for reg in regs:
        d = dict(reg)
        notes.extend(d.pop("notes"))
        r.update(d)
    r["notes"] = "; ".join(notes)
    return r


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", default=os.environ.get("EU_DIRECTIVES_CSV", OUT_CSV))
    ap.add_argument("--delay", type=float, default=float(os.environ.get("PROTECTED_LISTS_DELAY", bl.DEFAULT_DELAY)))
    ap.add_argument("--parse-only", action="store_true", help="parse the legal texts, print the listings and stop")
    a = ap.parse_args(argv)
    bl._DELAY = a.delay
    for p in (HD_TXT, BD_TXT, EU1241_TSV, EUNIS_ZIP):
        if not os.path.exists(p):
            print(f"missing input: {p}", file=sys.stderr)
            return 2
    listings = parse_hd() + parse_bd() + parse_1241()
    taxa = merge(listings)
    print(f"{len(listings)} listings -> {len(taxa)} taxa", file=sys.stderr)
    if a.parse_only:
        w = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
        for k, t in taxa.items():
            w.writerow([k, t["rank_listed"], t["kingdom_hint"], ";".join(sorted(t["hd"])), ";".join(sorted(t["bd"])),
                        "1241" if t["eu1241"] else "", ";".join(t["alts"]), " | ".join(t["names_as_printed"])])
        return 0
    try:
        with ThreadPoolExecutor(THREADS) as ex:
            fw, fg, fc = ex.submit(worms_and_obis, taxa), ex.submit(gbif_all, taxa), ex.submit(col_all, taxa)
            eu = eunis_all(taxa)
            wo, gb, co = fw.result(), fg.result(), fc.result()
    except RuntimeError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    rows = [row_for(t, (wo[k], gb[k], co[k], eu[k])) for k, t in taxa.items()]
    with open(a.out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    n = len(rows)
    cnt = lambda c: sum(1 for r in rows if r[c] not in ("", None))
    print(f"wrote {a.out}: {n} taxa; WoRMS {cnt('worms_aphiaid')}, OBIS {cnt('obis_taxon_id')}, GBIF {cnt('gbif_accepted_key')}, "
          f"COL {cnt('col_accepted_id')}, EUNIS {cnt('eunis_species_id')}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
