"""Offline tests for the legal-text parsing and name cleaning in build_eu_directives.py (no network).

Run:  python -m pytest -q tests
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import build_eu_directives as E  # noqa: E402


@pytest.mark.parametrize("entry,kingdom,name,rank,prio,symbol", [
    ("* Canis lupus (except the Estonian population)", "Animalia", "Canis lupus", "species", True, ""),
    ("Halichoerus grypus (V)", "Animalia", "Halichoerus grypus", "species", False, "V"),
    ("Hydromantes (Speleomantes) ambrosii", "Animalia", "Hydromantes ambrosii", "species", False, ""),
    ("* Callimorpha (Euplagia, Panaxia) quadripunctaria (o)", "Animalia", "Callimorpha quadripunctaria", "species", True, "o"),
    ("Marmota marmota latirostris", "Animalia", "Marmota marmota latirostris", "subspecies", False, ""),
    ("Narcissus pseudonarcissus L. subsp. nobilis (Haw.) A. Fernandes", "Plantae", "Narcissus pseudonarcissus subsp. nobilis", "subspecies", False, ""),
    ("Asplenium jahandiezii (Litard.) Rouy", "Plantae", "Asplenium jahandiezii", "species", False, ""),
    ("* Aconitum corsicum Gayer (Aconitum napellus subsp. corsicum)", "Plantae", "Aconitum corsicum", "species", True, ""),
    ("Saxifraga osloënsis Knaben", "Plantae", "Saxifraga osloensis", "species", False, ""),
    ("Alosa spp. (V)", "Animalia", "Alosa", "genus", False, "V"),
    ("Moehringia jankae Griseb. ex Janka", "Plantae", "Moehringia jankae", "species", False, ""),
])
def test_clean_entry(entry, kingdom, name, rank, prio, symbol):
    p = E.clean_entry(entry, kingdom)
    assert (p["name"], p["rank"], p["priority"], p["symbol"]) == (name, rank, prio, symbol)


def test_clean_entry_alternatives_and_qualifier():
    p = E.clean_entry("* Rupicapra pyrenaica ornata (Rupicapra rupicapra ornata)", "Animalia")
    assert p["alts"] == ["Rupicapra rupicapra ornata"]      # old name kept whole; no fallback to the species
    assert E.clean_entry("Triturus carnifex (Triturus cristatus carnifex)", "Animalia")["alts"] == ["Triturus cristatus carnifex"]
    q = E.clean_entry("Salmo salar (only in fresh water) (V) (except the Finnish populations)", "Animalia")
    assert "only in fresh water" in q["qualifier"] and "except the Finnish" in q["qualifier"]


def test_eunis_key():
    assert E.eunis_key("Canis lupus Linnaeus, 1758") == "canis lupus"
    assert E.eunis_key("Dianthus arenarius subsp. bohemicus (Novak) O. Schwarz") == "dianthus arenarius bohemicus"
    assert E.eunis_key("Marmota marmota latirostris Kratochvil, 1961") == "marmota marmota latirostris"


@pytest.fixture(scope="module")
def taxa():
    return E.merge(E.parse_hd() + E.parse_bd() + E.parse_1241())


def test_parsed_annexes(taxa):
    bd1 = [t for t in taxa.values() if "I" in t["bd"]]
    assert len(bd1) == 193                                   # BD Annex I entries (same as the hand transcription)
    t = taxa["Lutra lutra"]
    assert {"II", "IV"} <= t["hd"]
    assert taxa["Phoca vitulina"]["hd"] == {"II", "V"}       # '(V)' and not in Annex IV
    assert "IV" in taxa["Woodwardia radicans"]["hd"]         # plants of Annex II(b) without (o)/(V) are in Annex IV(b)
    assert "IV" not in taxa["Bruchia vogesiaca"]["hd"]       # bryophyte marked (o)
    assert taxa["Cetacea"]["rank_listed"] == "infraorder"
    assert taxa["Salmo salar"]["eu1241"] and "II" in taxa["Salmo salar"]["hd"]
    assert {"IIA", "IIIA"} <= taxa["Lagopus lagopus hibernicus"]["bd"]
    assert "Cerastium dinaricum" in taxa and "Cerastium alsinifolium" in taxa
