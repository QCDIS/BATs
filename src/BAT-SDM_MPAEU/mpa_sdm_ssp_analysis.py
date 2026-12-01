#!/usr/bin/env python3
"""MPA Europe marine SDM analysis over all SSP scenarios (BAT step).

Runs the single-scenario analysis of ``mpa_sdm_analysis.py`` for one species
and model on the ``current`` layer and on every selected SSP scenario x future
period published by MPA Europe (default: ssp126, ssp245, ssp370, ssp460,
ssp585 x dec50, dec100 = 11 runs), then combines the results:

* one sub-folder per run (``current``, ``ssp126_dec50``, ...) with the usual
  COGs, summary.json / summary.csv and quick-look PNG,
* ``ssp_summary.csv``: one row per run (statistics, change vs current, status),
* ``ssp_summary.json``: parameters, species, scenario metadata and all rows,
* ``ssp_overview.png``: suitable area, % change and mean suitability by
  scenario and period.

All parameters of mpa_sdm_analysis.py are accepted, except ``--scenario`` /
``--decade``, which are replaced by ``--scenarios`` / ``--decades``. Every
flag can also be set via an ``MPA_*`` environment variable (CLI wins over env,
env wins over default). See README.md, section "SSP scenarios".

Exit codes: 0 all runs ok, 2 invalid input, 3 at least one run failed because
a remote file / species was not found (and no other error), 1 any other error.
The combined outputs are written whenever at least one run was attempted.
"""
from __future__ import annotations

import argparse
import csv
import json
import logging
import math
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import mpa_sdm_analysis as sdm

__version__ = "1.0.0"
LOG = logging.getLogger("mpa_sdm_ssp")

FUTURE_SCENARIOS = [s for s in sdm.SCENARIOS if s != "current"]
# CLI code -> (scenario name, SSP narrative), see README "SSP scenarios"
SCENARIO_INFO = {
    "current": ("Current", "Present-day baseline"),
    "ssp126": ("SSP1-2.6", "Sustainability"),
    "ssp245": ("SSP2-4.5", "Middle of the road"),
    "ssp370": ("SSP3-7.0", "Regional rivalry"),
    "ssp460": ("SSP4-6.0", "Inequality"),
    "ssp585": ("SSP5-8.5", "Fossil-fuelled development"),
}
# periods as averaged by the upstream pipeline (mpaeu_sdm/codes/get_env_data.R)
PERIODS = {"current": "2000-2020", "dec50": "2030-2050", "dec100": "2080-2100"}

# parameters shared with mpa_sdm_analysis.py (all but scenario / decade) ...
_SHARED = [p for p in sdm.PARAMS if p[0] not in ("scenario", "decade")]
# ... plus the multi-scenario ones. (dest, flag, env, type, default, help, choices)
PARAMS = _SHARED[:2] + [
    ("scenarios", "--scenarios", "MPA_SCENARIOS", str, "all",
     f"Comma-separated future scenarios or 'all' ({','.join(FUTURE_SCENARIOS)}); "
     "'none' runs current only", None),
    ("decades", "--decades", "MPA_DECADES", str, "all",
     f"Comma-separated future periods or 'all' ({','.join(sdm.DECADES)})", None),
    ("include_current", "--include-current", "MPA_INCLUDE_CURRENT", sdm.str2bool, True,
     "Also run (and report) the current layer", None),
    ("continue_on_error", "--continue-on-error", "MPA_CONTINUE_ON_ERROR", sdm.str2bool, True,
     "Keep going when one scenario fails (e.g. not published for this species)", None),
] + _SHARED[2:]

SUMMARY_FIELDS = [
    "run", "status", "error", "scenario", "scenario_name", "narrative", "decade", "period",
    "taxonid", "scientific_name", "model", "aoi", "mask", "threshold_label", "threshold",
    "n_cells", "mean", "median", "sd", "suitable_area_km2", "suitable_fraction",
    "gain_area_km2", "loss_area_km2", "stable_area_km2", "pct_change", "mean_suitability_change",
    "runtime_s", "output_dir",
]


# --------------------------------------------------------------------------
# Parameter parsing
# --------------------------------------------------------------------------
def build_parser(env=None) -> argparse.ArgumentParser:
    """Build the parser from PARAMS (CLI flag > MPA_* env var > default).

    Same mechanics as mpa_sdm_analysis.build_parser. Raises InputError if an
    environment value cannot be converted to the parameter's type.
    """
    env = os.environ if env is None else env
    p = argparse.ArgumentParser(
        prog="mpa_sdm_ssp_analysis",
        description="Analyse published MPA Europe SDMs for current and all SSP scenarios / periods.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
        # no prefix matching: --scenario / --decade must not silently mean --scenarios / --decades
        allow_abbrev=False,
    )
    for dest, flag, envname, typ, default, hlp, choices in PARAMS:
        if envname in env and env[envname] != "":
            try:
                default = typ(env[envname])
            except (ValueError, argparse.ArgumentTypeError) as exc:
                raise sdm.InputError(f"bad value for {envname}={env[envname]!r}: {exc}") from exc
        kw = dict(dest=dest, type=typ, default=default, help=f"{hlp} [env {envname}]")
        if choices:
            kw["choices"] = choices
        if typ is sdm.str2bool:
            kw["metavar"] = "BOOL"
        p.add_argument(flag, **kw)
    p.add_argument("--version", action="version", version=__version__)
    return p


def parse_list(text, allowed, what, allow_none=False) -> list:
    """Parse 'all' or a comma-separated subset of ``allowed``.

    Returns the selected values in the canonical order of ``allowed`` without
    duplicates; 'none' (if ``allow_none``) returns []. Raises InputError for
    unknown values or an empty list.
    """
    s = str(text).strip().lower()
    if s == "all":
        return list(allowed)
    if allow_none and s == "none":
        return []
    items = [x.strip() for x in s.split(",") if x.strip()]
    bad = [x for x in items if x not in allowed]
    if bad or not items:
        raise sdm.InputError(f"{what} must be 'all' or a comma list of {allowed}, got {text!r}")
    return [x for x in allowed if x in items]


def parse_args(argv=None, env=None) -> argparse.Namespace:
    """Parse and validate arguments (default: sys.argv) merged with MPA_* env vars.

    Adds ``scenario_list`` and ``decade_list`` to the Namespace. Raises
    InputError for invalid values (exit code 2) before any run starts.
    """
    env = os.environ if env is None else env
    p = build_parser(env)
    argv = list(sys.argv[1:] if argv is None else argv)
    # glue a bbox / value starting with '-' to its option (see mpa_sdm_analysis)
    for i in range(len(argv) - 2, -1, -1):
        if argv[i] in ("--aoi", "--threshold") and argv[i + 1].startswith("-"):
            argv[i:i + 2] = [f"{argv[i]}={argv[i + 1]}"]
    args = p.parse_args(argv)
    for dest, _flag, envname, _t, _d, _h, choices in PARAMS:
        if choices and getattr(args, dest) not in choices:
            raise sdm.InputError(f"{dest}={getattr(args, dest)!r} not in {choices} (check {envname})")
    if args.taxonid is None:
        raise sdm.InputError("taxonid is required (--taxonid or MPA_TAXONID)")
    if args.taxonid <= 0:
        raise sdm.InputError(f"taxonid must be a positive AphiaID, got {args.taxonid}")
    kind, value = sdm.parse_threshold(args.threshold)
    if args.compare_current and kind == "named" and value == "none":
        raise sdm.InputError("compare-current needs a threshold (not 'none'); "
                             "set --compare-current false or choose a threshold")
    sdm.resolve_aoi(args.aoi)  # validate bbox / polygon file early
    args.scenario_list = parse_list(args.scenarios, FUTURE_SCENARIOS, "scenarios", allow_none=True)
    args.decade_list = parse_list(args.decades, sdm.DECADES, "decades")
    if not args.scenario_list and not args.include_current:
        raise sdm.InputError("nothing to run: no future scenarios and --include-current false")
    return args


# --------------------------------------------------------------------------
# Runs
# --------------------------------------------------------------------------
def plan_runs(args) -> list:
    """Return the list of (run_name, scenario, decade or None) to execute."""
    runs = [("current", "current", None)] if args.include_current else []
    for scen in args.scenario_list:
        for dec in args.decade_list:
            runs.append((f"{scen}_{dec}", scen, dec))
    return runs


def single_args(args, scenario, decade, out_dir) -> argparse.Namespace:
    """Namespace for one mpa_sdm_analysis.run() call."""
    d = {p[0]: getattr(args, p[0]) for p in _SHARED}
    # decade must be a valid value even for current (it is ignored there)
    d.update(scenario=scenario, decade=decade or sdm.DECADES[0], output_dir=str(out_dir))
    return argparse.Namespace(**d)


def summary_row(name, scenario, decade, status, error, result, out_dir) -> dict:
    """One row of ssp_summary.csv from a run's summary dict (or None if it failed)."""
    sname, narrative = SCENARIO_INFO[scenario]
    row = dict.fromkeys(SUMMARY_FIELDS)
    row.update(run=name, status=status, error=error, scenario=scenario, scenario_name=sname,
               narrative=narrative, decade=decade or "", period=PERIODS[decade or "current"],
               output_dir=name)
    if result:
        st, ch = result["statistics"], result.get("change") or {}
        row.update(
            taxonid=result["parameters"]["taxonid"], scientific_name=result["species"]["scientific_name"],
            model=result["parameters"]["model"], aoi=result["parameters"]["aoi"],
            mask=result["parameters"]["mask"], threshold_label=result["threshold"]["label"],
            threshold=result["threshold"]["value"], n_cells=st["n_cells"], mean=st["mean"],
            median=st["median"], sd=st["sd"], suitable_area_km2=st["suitable_area_km2"],
            suitable_fraction=st["suitable_fraction"], gain_area_km2=ch.get("gain_area_km2"),
            loss_area_km2=ch.get("loss_area_km2"), stable_area_km2=ch.get("stable_area_km2"),
            pct_change=ch.get("pct_change"), mean_suitability_change=ch.get("mean_suitability_change"),
            runtime_s=result.get("runtime_s"))
    return row


def run_all(args) -> tuple[list, dict | None]:
    """Execute all planned runs. Returns (rows, first successful summary dict).

    InputError from a run is re-raised (it applies to every run). Other errors
    are recorded per run; with --continue-on-error false the loop stops at the
    first failure.
    """
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    runs = plan_runs(args)
    rows, first = [], None
    for i, (name, scen, dec) in enumerate(runs, start=1):
        LOG.info("=== run %d/%d: %s", i, len(runs), name)
        status, error, result = "ok", None, None
        try:
            result = sdm.run(single_args(args, scen, dec, out / name))
            first = first or result
        except sdm.InputError:
            raise
        except sdm.NotFoundError as e:
            status, error = "not_found", str(e)
            LOG.error("%s: not found: %s", name, e)
        except Exception as e:  # noqa: BLE001
            status, error = "error", f"{type(e).__name__}: {e}"
            LOG.exception("%s failed: %s", name, e)
        rows.append(summary_row(name, scen, dec, status, error, result, out / name))
        if status != "ok" and not args.continue_on_error:
            LOG.error("stopping after first failure (--continue-on-error false)")
            break
    return rows, first


# --------------------------------------------------------------------------
# Combined outputs
# --------------------------------------------------------------------------
def write_summaries(args, rows, first, out_dir, runtime_s) -> dict:
    """Write ssp_summary.csv and return the ssp_summary.json content (written by run())."""
    out_dir = Path(out_dir)
    with open(out_dir / "ssp_summary.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=SUMMARY_FIELDS)
        w.writeheader()
        w.writerows(rows)
    params = {p[0]: getattr(args, p[0]) for p in PARAMS if p[0] not in ("output_dir", "log_level")}
    params.update(scenario_list=args.scenario_list, decade_list=args.decade_list)
    summary = {
        "tool": {"name": "mpa_sdm_ssp_analysis", "version": __version__, "core_version": sdm.__version__,
                 "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")},
        "parameters": params,
        "species": first["species"] if first else None,
        "threshold": first["threshold"] if first else None,
        "aoi": ({k: first["parameters"][k] for k in ("aoi", "aoi_kind", "aoi_bounds")} if first else None),
        "scenarios": {k: {"name": v[0], "narrative": v[1]} for k, v in SCENARIO_INFO.items()},
        "periods": PERIODS,
        "n_runs": len(rows),
        "n_ok": sum(r["status"] == "ok" for r in rows),
        "runs": rows,
        "outputs": {"summary_csv": "ssp_summary.csv", "summary_json": "ssp_summary.json"},
        "runtime_s": round(runtime_s, 2),
    }
    return summary


def overview_png(path, rows, title) -> bool:
    """Bar charts of suitable area, % change vs current and mean suitability.

    One panel per available metric (each with its own y-axis), SSPs on x,
    dec50 / dec100 as grouped bars, current as a dashed reference line.
    Returns False (and writes nothing) if no run succeeded.
    """
    ok = [r for r in rows if r["status"] == "ok"]
    if not ok:
        return False
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.ticker  # noqa: F401  (FuncFormatter below)

    ink, ink2, grid, surface = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
    colours = {"dec50": "#2a78d6", "dec100": "#eb6834"}  # validated categorical slots 1-2
    by = {(r["scenario"], r["decade"] or None): r for r in ok}
    cur = by.get(("current", None))
    scens = [s for s in FUTURE_SCENARIOS if any(k[0] == s for k in by)]
    decs = [d for d in sdm.DECADES if any(k[1] == d for k in by)]

    def has(key):
        return any(r[key] is not None for r in ok)

    panels = []
    if has("suitable_area_km2"):
        panels.append(("suitable_area_km2", "Suitable area (km²)", True))
    if has("pct_change"):
        panels.append(("pct_change", "Change in suitable area vs current (%)", False))
    panels.append(("mean", "Mean habitat suitability (0-100)", True))

    fig, axes = plt.subplots(1, len(panels), figsize=(5.2 * len(panels), 4.6), facecolor=surface)
    axes = [axes] if len(panels) == 1 else list(axes)
    width = 0.8 / max(len(decs), 1)
    for ax, (key, label, show_current) in zip(axes, panels):
        ax.set_facecolor(surface)
        for j, dec in enumerate(decs):
            xs, ys = [], []
            for i, s in enumerate(scens):
                r = by.get((s, dec))
                if r is not None and r[key] is not None:
                    xs.append(i + (j - (len(decs) - 1) / 2) * width)
                    ys.append(r[key])
            ax.bar(xs, ys, width=width, color=colours.get(dec, ink2), edgecolor=surface, linewidth=2,
                   label=f"{dec} ({PERIODS[dec]})", zorder=3)
        if show_current and cur is not None and cur[key] is not None:
            ax.axhline(cur[key], color=ink2, linestyle="--", linewidth=1.2, zorder=4)
            ax.annotate(f"current ({PERIODS['current']})", xy=(1, cur[key]), xycoords=("axes fraction", "data"),
                        xytext=(-2, 3), textcoords="offset points", ha="right", va="bottom",
                        fontsize=8, color=ink2)
        if key == "pct_change":
            ax.axhline(0, color=ink2, linewidth=0.8, zorder=4)
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _p: f"{v:,.0f}"))
        ax.set_xticks(range(len(scens)))
        ax.set_xticklabels([SCENARIO_INFO[s][0] for s in scens], fontsize=9, color=ink)
        ax.set_title(label, fontsize=10, color=ink, loc="left")
        ax.grid(axis="y", color=grid, linewidth=0.8, zorder=0)
        ax.tick_params(colors=ink2, labelsize=8, length=0)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(ink2)
    handles, labels = axes[0].get_legend_handles_labels()
    if handles:  # no future bars when only `current` succeeded
        fig.legend(handles, labels, loc="upper right", ncol=len(labels), frameon=False, fontsize=9,
                   labelcolor=ink)
    fig.suptitle(title, x=0.01, ha="left", fontsize=11, color=ink)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(path, dpi=130, facecolor=surface)
    plt.close(fig)
    return True


def run(args) -> dict:
    """Run every planned scenario, then write the combined outputs. Returns the summary dict."""
    sdm.configure_gdal_env()
    t0 = time.time()
    out_dir = Path(args.output_dir)
    LOG.info("taxonid=%s model=%s scenarios=%s decades=%s current=%s aoi=%s",
             args.taxonid, args.model, args.scenario_list, args.decade_list, args.include_current, args.aoi)
    # fail fast (NotFoundError, exit 3) for an AphiaID without any published model
    sdm.lookup_species(args.species_csv, args.taxonid)
    rows, first = run_all(args)
    summary = write_summaries(args, rows, first, out_dir, time.time() - t0)
    if args.png and first:
        name = first["species"]["scientific_name"] or f"AphiaID {args.taxonid}"
        title = (f"{name} - {args.model} - mask {args.mask} - threshold {first['threshold']['label']}"
                 f" - AOI {first['parameters']['aoi']}")
        if overview_png(out_dir / "ssp_overview.png", rows, title):
            summary["outputs"]["overview"] = "ssp_overview.png"
    summary["runtime_s"] = round(time.time() - t0, 2)
    with open(out_dir / "ssp_summary.json", "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, default=str)
    for r in rows:
        pct = r["pct_change"]
        LOG.info("%-14s %-9s mean %s area %s km2 change %s%%", r["run"], r["status"],
                 "-" if r["mean"] is None else f"{r['mean']:.2f}",
                 "-" if r["suitable_area_km2"] is None else f"{r['suitable_area_km2']:.0f}",
                 "-" if pct is None or (isinstance(pct, float) and math.isnan(pct)) else f"{pct:.2f}")
    LOG.info("%d/%d runs ok, runtime %.1fs", summary["n_ok"], summary["n_runs"], summary["runtime_s"])
    return summary


def exit_code(summary) -> int:
    """0 if all runs ok; 1 if any run had an unexpected error; else 3 (not found)."""
    statuses = {r["status"] for r in summary["runs"]}
    if statuses <= {"ok"}:
        return sdm.EXIT_OK
    if "error" in statuses:
        return sdm.EXIT_ERROR
    return sdm.EXIT_NOTFOUND


def main(argv=None) -> int:
    """CLI entry point: parse, run all scenarios, map the outcome to an exit code."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stderr)
    try:
        args = parse_args(argv)
        logging.getLogger().setLevel(args.log_level)
        return exit_code(run(args))
    except sdm.InputError as e:
        LOG.error("invalid input: %s", e)
        return sdm.EXIT_INPUT
    except sdm.NotFoundError as e:
        LOG.error("not found: %s", e)
        return sdm.EXIT_NOTFOUND
    except Exception as e:  # noqa: BLE001
        LOG.exception("failed: %s", e)
        return sdm.EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
