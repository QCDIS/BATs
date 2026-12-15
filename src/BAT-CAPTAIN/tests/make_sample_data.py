#!/usr/bin/env python3
"""Generate the small synthetic empirical sample in data/sample_empirical/ (deterministic).

Planning units: a 12 x 12 grid of 0.1 deg cells over 3.0-4.2 E, 54.0-55.2 N (North Sea, Dogger Bank
area, coordinates only). 30 synthetic species with clumped ranges of different size; amounts are km2 of
habitat (>= 1). Cost = PU area x (1 + an east-west "fishing effort" gradient). One polygon in the
north-west corner plays an existing protected area (locked in).

Run inside the image (writes to the folder given, default data/sample_empirical):
    python tests/make_sample_data.py data/sample_empirical
"""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

SEED = 20261215
NX = NY = 12
X0, Y0, SIZE = 3.0, 54.0, 0.1
N_SPECIES = 30


def main(out="data/sample_empirical"):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    ids, lon, lat, area = [], [], [], []
    for r in range(NY):
        for c in range(NX):
            ids.append(r * NX + c + 1)
            lon.append(X0 + (c + 0.5) * SIZE)
            lat.append(Y0 + (r + 0.5) * SIZE)
            area.append((111.32 * SIZE) ** 2 * math.cos(math.radians(lat[-1])))
    lon, lat, area = np.array(lon), np.array(lat), np.array(area)
    cx, cy = (lon - X0) / SIZE, (lat - Y0) / SIZE
    rows = []
    for s in range(N_SPECIES):
        sx, sy = rng.uniform(0, NX), rng.uniform(0, NY)
        radius = rng.choice([1.0, 2.0, 3.5, 6.0], p=[0.35, 0.3, 0.2, 0.15])   # many rare, few widespread
        d = np.hypot(cx - sx, cy - sy)
        suit = np.clip(1 - d / radius, 0, 1) * rng.uniform(0.6, 1.0, len(d))
        amt = np.round(suit * area, 2)
        for i in np.nonzero(amt >= 1)[0]:
            rows.append((1001 + s, ids[i], amt[i]))
    with open(out / "puvsp.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["species", "pu", "amount"])
        w.writerows(rows)
    effort = 0.2 + 1.6 * (lon - lon.min()) / (lon.max() - lon.min())      # east is fished more
    cost = np.round(area * (1 + effort), 3)
    with open(out / "pu.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "cost"])
        w.writerows(zip(ids, cost))
    with open(out / "planning_units.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "lon", "lat", "area_km2"])
        w.writerows(zip(ids, np.round(lon, 4), np.round(lat, 4), np.round(area, 3)))
    poly = [[3.0, 54.85], [3.32, 54.85], [3.32, 55.2], [3.0, 55.2], [3.0, 54.85]]
    with open(out / "locked_in.geojson", "w") as fh:
        json.dump({"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"name": "MPA"},
                   "geometry": {"type": "Polygon", "coordinates": [poly]}}]}, fh)
    print(f"{len(ids)} PUs, {N_SPECIES} species, {len(rows)} puvsp rows -> {out}")


if __name__ == "__main__":
    main(*sys.argv[1:])
