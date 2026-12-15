#!/usr/bin/env python3
"""Independent checks of BAT-CAPTAIN outputs. Prints PASS/FAIL lines; exit 0 only if all pass.

Does not import captain_planning or CAPTAIN. For every run folder it recomputes, from the written
files alone, what summary.json and policy_comparison.csv claim:

* empirical: from inputs/{pu,planning_units,puvsp}.csv and selections.csv -> cost spent <= budget,
  no locked-in or repeated unit, units, protected area share (locked-in included), species meeting
  the target, the replicate means in summary.json, selection frequencies, the priority COG;
* simulated: from selections.csv and trajectory.csv -> cost spent <= budget, units, steps after
  --start-protecting, trajectory length and monotonicity, species lost = initial - extant;
* both: required summary.json keys, listed output files, and the objective block (best baseline,
  improvement) recomputed from the results.

Usage: python validate_outputs.py RUN_DIR [RUN_DIR ...]
"""
import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

REQUIRED = ["tool", "version", "schema_version", "run", "parameters", "inputs", "budget", "model", "results",
            "objective", "warnings", "outputs", "licence", "citation"]
METRIC_DIR = {"species_lost": "min", "value_lost_fraction": "min", "area_protected_fraction": "max",
              "cost_spent": "min", "species_target_met": "max"}
EPS = 1e-6
N_PASS = N_FAIL = 0


def check(cond, msg):
    global N_PASS, N_FAIL
    if cond:
        N_PASS += 1
        print(f"PASS {msg}")
    else:
        N_FAIL += 1
        print(f"FAIL {msg}")


def rows(p):
    with open(p, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def close(a, b, tol=1e-6):
    if a is None or b is None:
        return a is None and b is None
    return abs(float(a) - float(b)) <= tol * max(1.0, abs(float(a)), abs(float(b)))


def mean(xs):
    return sum(xs) / len(xs)


def check_common(run, s, name):
    check(all(k in s for k in REQUIRED), f"{name}: summary.json has all required keys")
    check(s["schema_version"] == 1, f"{name}: schema_version 1")
    missing = [o for o in s["outputs"] if not (run / o.rstrip("/")).exists()]
    check(not missing, f"{name}: all listed outputs exist {missing or ''}")
    ob = s["objective"]
    res = s["results"]
    metric, direction = ob["metric"], ob["direction"]
    check(METRIC_DIR.get(metric) == direction, f"{name}: objective metric {metric} has direction {direction}")
    base = {p: v[metric] for p, v in res.items() if p != "captain" and v.get(metric) is not None}
    if base and "captain" in res:
        best = (min if direction == "min" else max)(base, key=base.get)
        check(close(base[best], ob["best_baseline_value"]), f"{name}: best baseline value recomputed ({best})")
        imp = (base[best] - res["captain"][metric]) if direction == "min" else (res["captain"][metric] - base[best])
        check(close(imp, ob["improvement_vs_best_baseline"]), f"{name}: improvement vs best baseline recomputed")


def check_means(s, comp, name, metrics):
    by = defaultdict(list)
    for r in comp:
        by[r["policy"]].append(r)
    ok = True
    for p, rs in by.items():
        check(len(rs) == s["parameters"]["replicates"], f"{name}: {p} has one row per replicate")
        for m in metrics:
            vals = [float(r[m]) for r in rs if r[m] != ""]
            if vals:
                ok &= close(mean(vals), s["results"][p][m], 1e-6)
    check(ok, f"{name}: summary.json results are the replicate means of policy_comparison.csv")


def check_empirical(run, s, name):
    pu = {r["id"]: r for r in rows(run / "inputs" / "pu.csv")}
    units = {r["id"]: r for r in rows(run / "inputs" / "planning_units.csv")}
    cost = {k: float(v["cost"]) for k, v in pu.items()}
    area = {k: float(v["area_km2"]) for k, v in units.items()}
    locked = {k for k, v in units.items() if v["locked_in"] == "1"}
    check({k for k, v in pu.items() if v["status"] == "2"} == locked, f"{name}: locked-in units agree in pu.csv")
    check(len(locked) == s["inputs"]["n_locked_in"], f"{name}: n_locked_in = {len(locked)}")
    amounts = defaultdict(dict)
    for r in rows(run / "inputs" / "puvsp.csv"):
        amounts[r["species"]][r["pu"]] = float(r["amount"])
    check(len(amounts) == s["inputs"]["n_species"], f"{name}: n_species = {len(amounts)}")
    total_area = sum(area.values())
    total = {sp: sum(v.values()) for sp, v in amounts.items()}
    p = s["parameters"]
    target = p["target"] if p["objective"] == "species_target" else 0.1
    budget = s["budget"]["absolute"]
    unlocked_cost = sum(c for k, c in cost.items() if k not in locked)
    if p["budget_mode"] == "fraction":
        check(close(budget, p["budget"] * unlocked_cost), f"{name}: budget = fraction x cost of unlocked units")
    sel = rows(run / "selections.csv")
    comp = rows(run / "policy_comparison.csv")
    grouped = defaultdict(list)
    for r in sel:
        grouped[(r["policy"], int(r["replicate"]))].append(r)
    all_ok = {"budget": True, "unique": True, "locked": True, "cost": True, "units": True, "area": True,
              "species": True, "rank": True}
    for c in comp:
        g = grouped.get((c["policy"], int(c["replicate"])), [])
        ids = [r["pu_id"] for r in g]
        spent = sum(cost[i] for i in ids)
        all_ok["budget"] &= spent <= budget * (1 + 1e-9) + EPS
        all_ok["unique"] &= len(ids) == len(set(ids))
        all_ok["locked"] &= not (set(ids) & locked)
        all_ok["cost"] &= close(spent, c["cost_spent"], 1e-5)
        all_ok["units"] &= len(ids) == int(c["units_protected"])
        all_ok["rank"] &= sorted(int(r["rank"]) for r in g) == list(range(1, len(g) + 1))
        prot = set(ids) | locked
        all_ok["area"] &= close(sum(area[i] for i in prot) / total_area, c["area_protected_fraction"], 1e-6)
        met = sum(1 for sp, v in amounts.items()
                  if sum(a for u, a in v.items() if u in prot) >= target * total[sp] - 1e-6)
        all_ok["species"] &= met == int(c["species_target_met"])
        if p["objective"] == "area_target":
            pass
    for k, v in all_ok.items():
        check(v, f"{name}: every policy/replicate - {k}")
    if p["objective"] == "area_target" and "captain" in s["results"]:
        cap = s["results"]["captain"]["area_protected_fraction"]
        check(s["objective"]["target_met"] == (cap >= p["target"] - 1e-9), f"{name}: area target_met consistent")
    check_means(s, comp, name, ["cost_spent", "units_protected", "area_protected_fraction", "species_target_met"])
    main = "captain" if "captain" in s["results"] else comp[0]["policy"]
    counts = defaultdict(int)
    for r in sel:
        if r["policy"] == main:
            counts[r["pu_id"]] += 1
    su = rows(run / "selected_units.csv")
    nrep = p["replicates"]
    check(all(close(float(r["selection_frequency"]), counts.get(r["pu_id"], 0) / nrep, 1e-5) for r in su),
          f"{name}: selection frequencies = count / replicates ({main})")
    cog = run / "priority_cog.tif"
    if cog.exists():
        import rasterio
        with rasterio.open(cog) as src:
            vals = [v[0] for v in src.sample([(float(r["x"]), float(r["y"])) for r in su])]
        check(all(int(v) == int(round(float(r["selection_frequency"]) * 100)) for v, r in zip(vals, su)),
              f"{name}: priority_cog.tif = selection frequency x 100 at every PU")


def check_simulated(run, s, name):
    p = s["parameters"]
    budget = s["budget"]["absolute"]
    sel = rows(run / "selections.csv")
    comp = rows(run / "policy_comparison.csv")
    traj = rows(run / "trajectory.csv")
    grouped = defaultdict(list)
    for r in sel:
        grouped[(r["policy"], int(r["replicate"]))].append(r)
    tg = defaultdict(list)
    for r in traj:
        tg[(r["policy"], int(r["replicate"]))].append(r)
    ok = {"budget": True, "cost": True, "units": True, "start": True, "unique": True, "traj_len": True,
          "traj_mono": True, "species": True, "extant_end": True}
    for c in comp:
        key = (c["policy"], int(c["replicate"]))
        g = grouped.get(key, [])
        spent = sum(float(r["cost"]) for r in g)
        ok["budget"] &= spent <= budget + EPS
        ok["cost"] &= close(spent, c["cost_spent"], 1e-5)
        ok["units"] &= len(g) == int(c["units_protected"])
        ok["start"] &= all(int(r["step"]) > p["start_protecting"] for r in g)
        ok["unique"] &= len({r["pu_id"] for r in g}) == len(g)
        t = sorted(tg.get(key, []), key=lambda r: int(r["step"]))
        ok["traj_len"] &= len(t) == p["time_steps"]
        cells = [int(r["protected_cells"]) for r in t]
        bl = [float(r["budget_left"]) for r in t]
        ok["traj_mono"] &= all(b >= a for a, b in zip(cells, cells[1:])) and all(b <= a + EPS for a, b in zip(bl, bl[1:]))
        ok["species"] &= int(c["species_lost"]) == int(c["species_initial"]) - int(c["species_extant_end"])
        ok["extant_end"] &= bool(t) and int(t[-1]["extant_species"]) == int(c["species_extant_end"])
    for k, v in ok.items():
        check(v, f"{name}: every policy/replicate - {k}")
    check_means(s, comp, name, ["cost_spent", "units_protected", "area_protected_fraction", "species_lost",
                                "value_lost_fraction"])


def main(dirs):
    for d in dirs:
        run = Path(d)
        name = run.name
        f = run / "summary.json"
        if not f.exists():
            check(False, f"{name}: summary.json exists")
            continue
        s = json.loads(f.read_text(encoding="utf-8"))
        check_common(run, s, name)
        if s["parameters"]["mode"] == "empirical":
            check_empirical(run, s, name)
        else:
            check_simulated(run, s, name)
    print(f"\n{N_PASS} PASS, {N_FAIL} FAIL")
    return 0 if N_FAIL == 0 and N_PASS > 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
