import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import temporal_trends_analysis as m  # noqa: E402

# Synthetic community, 2000-2017 in six 3-year bins, two classes.
# Records per species and bin (one record per sampling event):
DESIGN = {
    # species: (class, AphiaID, [records in bin 1..6])
    "Gadus morhua":        ("Teleostei", 126436, [60, 50, 40, 30, 20, 10]),   # loser
    "Mullus surmuletus":   ("Teleostei", 126986, [5, 10, 20, 30, 40, 50]),    # winner
    "Clupea harengus":     ("Teleostei", 126417, [30] * 6),                   # stable
    "Sardina pilchardus":  ("Teleostei", 126421, [0, 0, 0, 0, 0, 20]),        # gained (first vs last)
    "Raja clavata":        ("Elasmobranchii", 105883, [25, 20, 15, 10, 5, 0]),  # lost (and loser)
    "Scyliorhinus canicula": ("Elasmobranchii", 105814, [20] * 6),           # stable
}
YEARS = [(y, y + 2) for y in range(2000, 2018, 3)]
NBINS = len(YEARS)


def make_records(seed=1) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    k = 0
    for sp, (cls, aphia, n_bins) in DESIGN.items():
        for (y0, y1), n in zip(YEARS, n_bins):
            for _ in range(n):
                k += 1
                y = int(rng.integers(y0, y1 + 1))
                rows.append({
                    "occurrenceID": f"occ{k}", "eventID": f"ev{k}", "scientificName": sp,
                    "scientificNameID": f"urn:lsid:marinespecies.org:taxname:{aphia}", "taxonRank": "species",
                    "kingdom": "Animalia", "phylum": "Chordata", "class": cls,
                    "eventDate": f"{y}-0{int(rng.integers(1, 10))}-1{int(rng.integers(0, 10))}",
                    "decimalLatitude": round(float(rng.uniform(52, 54)), 4),
                    "decimalLongitude": round(float(rng.uniform(3, 5)), 4),
                    "datasetID": f"ds{k % 3}", "individualCount": int(rng.integers(1, 6)),
                    "occurrenceStatus": "present",
                })
    # noise that must be removed: absence, genus-level, out of period, out of area, no coordinates
    base = dict(kingdom="Animalia", phylum="Chordata", **{"class": "Teleostei"}, taxonRank="species",
                datasetID="ds0", eventDate="2003-05-05", decimalLatitude=53.0, decimalLongitude=4.0,
                scientificNameID="", individualCount=1)
    noise = [
        dict(base, occurrenceID="x1", eventID="x1", scientificName="Gadus morhua", occurrenceStatus="absent"),
        dict(base, occurrenceID="x2", eventID="x2", scientificName="Gadus", taxonRank="genus", occurrenceStatus="present"),
        dict(base, occurrenceID="x3", eventID="x3", scientificName="Gadus morhua", eventDate="1985-01-01",
             occurrenceStatus="present"),
        dict(base, occurrenceID="x4", eventID="x4", scientificName="Gadus morhua", decimalLatitude=40.0,
             occurrenceStatus="present"),
        dict(base, occurrenceID="x5", eventID="x5", scientificName="Gadus morhua", decimalLatitude=None,
             occurrenceStatus="present"),
    ]
    return pd.concat([pd.DataFrame(rows), pd.DataFrame(noise)], ignore_index=True)


@pytest.fixture
def synth_csv(tmp_path):
    p = tmp_path / "occ.csv"
    make_records().to_csv(p, index=False)
    return p


@pytest.fixture
def prot_csv(tmp_path):
    p = tmp_path / "prot.csv"
    pd.DataFrame({"aphiaid": [105883, 999], "scientific_name": ["Raja clavata", "Fakeus fakeus"],
                  "hd_annex": ["", "II"], "ospar": ["True", "False"], "gbif_taxon_key": ["", ""],
                  "mpaeu_taxonid": ["", ""]}).to_csv(p, index=False)
    return p


def run_args(out, *extra, env=None):
    return m.parse_args(["--output-dir", str(out), "--start-year", "2000", "--end-year", "2017",
                         "--bin-years", "3", "--min-records-bin", "20", *extra], env=env or {})
