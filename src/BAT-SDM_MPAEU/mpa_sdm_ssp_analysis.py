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

How it works (top to bottom in this file):

1. ``parse_args``   - read CLI flags / MPA_* env vars and check them all
                      *before* anything is downloaded (bad input -> exit 2).
2. ``plan_runs``    - turn the selection into a list of runs, e.g.
                      current, ssp126_dec50, ssp126_dec100, ..., ssp585_dec100.
3. ``run_all``      - call ``mpa_sdm_analysis.run()`` once per run, each with
                      its own output sub-folder; record ok / not_found / error.
4. ``write_summaries`` / ``overview_png`` - combine all runs into one table,
                      one JSON file and one chart.
5. ``exit_code``    - map the run statuses to the process exit code.

Examples::

    # all 11 layers for one species in the North Sea
    python mpa_sdm_ssp_analysis.py --taxonid 151324 --aoi=-4,51,9,61

    # only SSP1-2.6 and SSP5-8.5 by 2100, set through environment variables
    MPA_TAXONID=151324 MPA_SCENARIOS=ssp126,ssp585 MPA_DECADES=dec100 \
        python mpa_sdm_ssp_analysis.py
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

# The single-scenario tool lives next to this file. Everything that touches the
# rasters (URLs, windowed reads, masks, thresholds, statistics, COG/PNG output)
# is done there; this script only loops over scenarios and combines results.
import mpa_sdm_analysis as sdm

__version__ = "1.0.0"
LOG = logging.getLogger("mpa_sdm_ssp")

# --------------------------------------------------------------------------
# Scenario metadata
# --------------------------------------------------------------------------
# Future scenarios published by MPA Europe: ssp126, ssp245, ssp370, ssp460, ssp585
# (taken from the core tool so both scripts always agree).
FUTURE_SCENARIOS = [s for s in sdm.SCENARIOS if s != sdm.CURRENT]
# CLI code -> (scenario name, SSP narrative), see README "SSP scenarios".
# Only used for labels in the summary table and chart, not for file names.
SCENARIO_INFO = {
    "current": ("Current", "Present-day baseline"),
    "ssp126": ("SSP1-2.6", "Sustainability"),
    "ssp245": ("SSP2-4.5", "Middle of the road"),
    "ssp370": ("SSP3-7.0", "Regional rivalry"),
    "ssp460": ("SSP4-6.0", "Inequality"),
    "ssp585": ("SSP5-8.5", "Fossil-fuelled development"),
}
# Years behind each period token. The upstream pipeline
# (mpaeu_sdm/codes/get_env_data.R) averages two Bio-ORACLE v3 decades per period,
# e.g. dec50 = mean of 2030-2040 and 2040-2050.
PERIODS = {"current": "2000-2020", "dec50": "2030-2050", "dec100": "2080-2100"}
# keywords accepted by --scenarios / --decades
ALL_KEYWORD = "all"
NONE_KEYWORD = "none"     # --scenarios none = run current only

# --------------------------------------------------------------------------
# Output files
# --------------------------------------------------------------------------
SSP_SUMMARY_CSV = "ssp_summary.csv"
SSP_SUMMARY_JSON = "ssp_summary.json"
SSP_OVERVIEW_PNG = "ssp_overview.png"
# parameters left out of ssp_summary.json because they do not affect results
NON_RESULT_PARAMS = ("output_dir", "log_level")

# --------------------------------------------------------------------------
# Overview chart (ssp_overview.png)
# --------------------------------------------------------------------------
CHART_INK = "#0b0b0b"          # titles and tick labels
CHART_INK_MUTED = "#52514e"    # axes, reference lines, secondary text
CHART_GRID = "#e4e3df"
CHART_SURFACE = "#fcfcfb"      # figure / panel background
# one colour per period (a colourblind-safe pair: blue = 2050, orange = 2100)
PERIOD_COLOURS = {"dec50": "#2a78d6", "dec100": "#eb6834"}
CHART_PANEL_SIZE = (5.2, 4.6)  # inches (width, height) per panel
CHART_BAR_GROUP_WIDTH = 0.8    # total width of the bars of one SSP
CHART_TITLE_SPACE = 0.93       # top of the plot area, leaves room for title/legend
CHART_DPI = 130
# font sizes (points)
CHART_FONT_TITLE = 11          # figure title
CHART_FONT_PANEL = 10          # panel titles
CHART_FONT_LABEL = 9           # scenario names on x, legend
CHART_FONT_SMALL = 8           # y tick labels, "current" annotation
# line widths (points)
CHART_BAR_EDGE = 2             # gap between neighbouring bars (edge in the background colour)
CHART_CURRENT_LINE = 1.2       # dashed line for the current value
CHART_THIN_LINE = 0.8          # zero line and grid
# panel titles per summary column (a panel is drawn only when its column has values)
PANEL_TITLES = {
    "suitable_area_km2": "Suitable area (km²)",
    "pct_change": "Change in suitable area vs current (%)",
    "mean": "Mean habitat suitability (0-100)",
}

# --------------------------------------------------------------------------
# Run status (column "status" of ssp_summary.csv)
# --------------------------------------------------------------------------
STATUS_OK = "ok"                  # the run finished
STATUS_NOT_FOUND = "not_found"    # scenario / model not published for this species
STATUS_ERROR = "error"            # any other failure (network, GDAL, ...)

# --------------------------------------------------------------------------
# Parameters
# --------------------------------------------------------------------------
# Re-use every parameter of mpa_sdm_analysis.py (same flag, env var, default
# and help) except scenario / decade, which select ONE layer there ...
_SINGLE_LAYER_PARAMS = ("scenario", "decade")
_SHARED = [p for p in sdm.PARAMS if p[0] not in _SINGLE_LAYER_PARAMS]
# ... and add the multi-scenario ones. Each row is
# (dest, flag, env, type, default, help, choices). They are inserted after
# taxonid and model (_SHARED[:2]) so --help lists them near the top.
PARAMS = _SHARED[:2] + [
    ("scenarios", "--scenarios", "MPA_SCENARIOS", str, ALL_KEYWORD,
     f"Comma-separated future scenarios or '{ALL_KEYWORD}' ({','.join(FUTURE_SCENARIOS)}); "
     f"'{NONE_KEYWORD}' runs current only", None),
    ("decades", "--decades", "MPA_DECADES", str, ALL_KEYWORD,
     f"Comma-separated future periods or '{ALL_KEYWORD}' ({','.join(sdm.DECADES)})", None),
    ("include_current", "--include-current", "MPA_INCLUDE_CURRENT", sdm.str2bool, True,
     "Also run (and report) the current layer", None),
    ("continue_on_error", "--continue-on-error", "MPA_CONTINUE_ON_ERROR", sdm.str2bool, True,
     "Keep going when one scenario fails (e.g. not published for this species)", None),
] + _SHARED[2:]

# Column order of ssp_summary.csv (and the keys of each entry in
# ssp_summary.json "runs"). Statistics are None/empty for runs that failed;
# change columns are empty for `current` and when --compare-current is false.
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
        # A set env var replaces the built-in *default*; a CLI flag given on
        # the command line still overrides it. An empty env var counts as unset.
        if envname in env and env[envname] != "":
            try:
                default = typ(env[envname])
            except (ValueError, argparse.ArgumentTypeError) as exc:
                raise sdm.InputError(f"bad value for {envname}={env[envname]!r}: {exc}") from exc
        # the env var name is shown in --help so users can find it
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
    # e.g. "SSP585, ssp126,ssp585" -> ["ssp126", "ssp585"]
    s = str(text).strip().lower()
    if s == ALL_KEYWORD:
        return list(allowed)
    if allow_none and s == NONE_KEYWORD:
        return []
    items = [x.strip() for x in s.split(",") if x.strip()]
    bad = [x for x in items if x not in allowed]
    if bad or not items:
        raise sdm.InputError(f"{what} must be 'all' or a comma list of {allowed}, got {text!r}")
    # iterate over `allowed` (not `items`) so the run order is always
    # ssp126 -> ssp585 and dec50 -> dec100, whatever order the user typed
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
        if argv[i] in sdm.NEGATIVE_VALUE_OPTIONS and argv[i + 1].startswith("-"):
            argv[i:i + 2] = [f"{argv[i]}={argv[i + 1]}"]
    args = p.parse_args(argv)
    # argparse checks `choices` only for values typed on the CLI, not for
    # defaults that came from env vars -> check them all here
    for dest, _flag, envname, _t, _d, _h, choices in PARAMS:
        if choices and getattr(args, dest) not in choices:
            raise sdm.InputError(f"{dest}={getattr(args, dest)!r} not in {choices} (check {envname})")
    # Everything below is validated up front, so a typo fails in a second
    # with exit code 2 instead of after several runs have been downloaded.
    if args.taxonid is None:
        raise sdm.InputError("taxonid is required (--taxonid or MPA_TAXONID)")
    if args.taxonid <= 0:
        raise sdm.InputError(f"taxonid must be a positive AphiaID, got {args.taxonid}")
    kind, value = sdm.parse_threshold(args.threshold)
    # gain / loss / stable need a threshold; the core tool would only notice
    # this inside the first future run, so catch it here for all runs at once
    if args.compare_current and kind == "named" and value == "none":
        raise sdm.InputError("compare-current needs a threshold (not 'none'); "
                             "set --compare-current false or choose a threshold")
    sdm.resolve_aoi(args.aoi)  # validate bbox / polygon file early
    # the expanded selections, used by plan_runs() and stored in ssp_summary.json
    args.scenario_list = parse_list(args.scenarios, FUTURE_SCENARIOS, "scenarios", allow_none=True)
    args.decade_list = parse_list(args.decades, sdm.DECADES, "decades")
    if not args.scenario_list and not args.include_current:
        raise sdm.InputError("nothing to run: no future scenarios and --include-current false")
    return args


# --------------------------------------------------------------------------
# Runs
# --------------------------------------------------------------------------
def plan_runs(args) -> list:
    """Return the list of (run_name, scenario, decade or None) to execute.

    run_name is also the output sub-folder and matches the file token in the
    bucket, e.g. ("ssp245_dec50", "ssp245", "dec50") reads
    ..._scen=ssp245_dec50_cog.tif. `current` has no period (decade None).
    """
    # current first, so its row heads the summary table
    runs = [(sdm.CURRENT, sdm.CURRENT, None)] if args.include_current else []
    # every selected scenario x every selected period
    for scen in args.scenario_list:
        for dec in args.decade_list:
            runs.append((f"{scen}_{dec}", scen, dec))
    return runs


def single_args(args, scenario, decade, out_dir) -> argparse.Namespace:
    """Namespace for one mpa_sdm_analysis.run() call.

    It looks exactly like the result of mpa_sdm_analysis.parse_args(): all
    shared settings (model, AOI, mask, threshold, ...) are copied unchanged,
    only scenario, decade and output_dir differ per run.
    """
    d = {p[0]: getattr(args, p[0]) for p in _SHARED}
    # decade must be a valid value even for current (it is ignored there)
    d.update(scenario=scenario, decade=decade or sdm.DECADES[0], output_dir=str(out_dir))
    return argparse.Namespace(**d)


def summary_row(name, scenario, decade, status, error, result, out_dir) -> dict:
    """One row of ssp_summary.csv from a run's summary dict (or None if it failed)."""
    sname, narrative = SCENARIO_INFO[scenario]
    # start with every column empty (None), so failed runs still give a full row
    row = dict.fromkeys(SUMMARY_FIELDS)
    # columns known without running anything
    row.update(run=name, status=status, error=error, scenario=scenario, scenario_name=sname,
               narrative=narrative, decade=decade or "", period=PERIODS[decade or sdm.CURRENT],
               output_dir=name)
    if result:
        # copy from the run's summary.json content: "statistics" is the
        # selected layer; "change" (future runs only) compares it with current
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
    # `first` keeps the first successful result: species, threshold and AOI
    # are the same for every run, so the combined outputs take them from it
    rows, first = [], None
    for i, (name, scen, dec) in enumerate(runs, start=1):
        LOG.info("=== run %d/%d: %s", i, len(runs), name)
        status, error, result = STATUS_OK, None, None
        try:
            # the actual analysis; writes COGs, summary.json/csv and PNG
            # into <output_dir>/<name>/ and returns the summary dict
            result = sdm.run(single_args(args, scen, dec, out / name))
            first = first or result
        except sdm.InputError:
            # bad input is the same for every run -> stop everything (exit 2)
            raise
        except sdm.NotFoundError as e:
            # typical case: this scenario / model is not published for the species
            status, error = STATUS_NOT_FOUND, str(e)
            LOG.error("%s: not found: %s", name, e)
        except Exception as e:  # noqa: BLE001
            # anything else (network, GDAL, ...): keep the message, go on
            status, error = STATUS_ERROR, f"{type(e).__name__}: {e}"
            LOG.exception("%s failed: %s", name, e)
        rows.append(summary_row(name, scen, dec, status, error, result, out / name))
        if status != STATUS_OK and not args.continue_on_error:
            LOG.error("stopping after first failure (--continue-on-error false)")
            break
    return rows, first


# --------------------------------------------------------------------------
# Combined outputs
# --------------------------------------------------------------------------
def write_summaries(args, rows, first, out_dir, runtime_s) -> dict:
    """Write ssp_summary.csv and return the ssp_summary.json content (written by run())."""
    out_dir = Path(out_dir)
    # the table: one row per run, None is written as an empty cell
    with open(out_dir / SSP_SUMMARY_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=SUMMARY_FIELDS)
        w.writeheader()
        w.writerows(rows)
    # the JSON: the settings used (paths and log level are left out because
    # they do not affect the results), shared context, then the same rows
    params = {p[0]: getattr(args, p[0]) for p in PARAMS if p[0] not in NON_RESULT_PARAMS}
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
        "n_ok": sum(r["status"] == STATUS_OK for r in rows),
        "runs": rows,
        "outputs": {"summary_csv": SSP_SUMMARY_CSV, "summary_json": SSP_SUMMARY_JSON},
        "runtime_s": round(runtime_s, 2),
    }
    return summary


def overview_png(path, rows, title) -> bool:
    """Bar charts of suitable area, % change vs current and mean suitability.

    One panel per available metric (each with its own y-axis), SSPs on x,
    dec50 / dec100 as grouped bars, current as a dashed reference line.
    Returns False (and writes nothing) if no run succeeded.
    """
    ok = [r for r in rows if r["status"] == STATUS_OK]
    if not ok:
        return False
    # imported here so the rest of the script works without a display / matplotlib
    import matplotlib
    matplotlib.use("Agg")  # file output only, no window
    import matplotlib.pyplot as plt
    import matplotlib.ticker  # noqa: F401  (FuncFormatter below)

    # short local names for the chart colours (see CHART_* / PERIOD_COLOURS)
    ink, ink2, grid, surface = CHART_INK, CHART_INK_MUTED, CHART_GRID, CHART_SURFACE
    colours = PERIOD_COLOURS
    # look-up of successful runs by (scenario, decade); current has decade None
    by = {(r["scenario"], r["decade"] or None): r for r in ok}
    cur = by.get((sdm.CURRENT, None))
    # only the scenarios / periods that have at least one successful run
    scens = [s for s in FUTURE_SCENARIOS if any(k[0] == s for k in by)]
    decs = [d for d in sdm.DECADES if any(k[1] == d for k in by)]

    def has(key):
        return any(r[key] is not None for r in ok)

    # Panels: (column, title, draw the current value as a reference line?).
    # Area needs a threshold, % change needs --compare-current; mean always exists.
    # Each metric gets its own panel and y-axis, never two scales on one axis.
    panels = []
    if has("suitable_area_km2"):
        panels.append(("suitable_area_km2", PANEL_TITLES["suitable_area_km2"], True))
    if has("pct_change"):
        panels.append(("pct_change", PANEL_TITLES["pct_change"], False))
    panels.append(("mean", PANEL_TITLES["mean"], True))

    pw, ph = CHART_PANEL_SIZE
    fig, axes = plt.subplots(1, len(panels), figsize=(pw * len(panels), ph), facecolor=surface)
    axes = [axes] if len(panels) == 1 else list(axes)
    # grouped bars: one group per SSP (x = 0, 1, ...), one bar per period,
    # the group together CHART_BAR_GROUP_WIDTH wide and centred on its tick
    width = CHART_BAR_GROUP_WIDTH / max(len(decs), 1)
    for ax, (key, label, show_current) in zip(axes, panels):
        ax.set_facecolor(surface)
        for j, dec in enumerate(decs):
            xs, ys = [], []
            for i, s in enumerate(scens):
                r = by.get((s, dec))
                if r is not None and r[key] is not None:  # failed runs leave a gap
                    xs.append(i + (j - (len(decs) - 1) / 2) * width)
                    ys.append(r[key])
            # a 2 px edge in the background colour separates neighbouring bars
            ax.bar(xs, ys, width=width, color=colours.get(dec, ink2), edgecolor=surface, linewidth=CHART_BAR_EDGE,
                   label=f"{dec} ({PERIODS[dec]})", zorder=3)
        # current as a dashed line, labelled at the right end
        if show_current and cur is not None and cur[key] is not None:
            ax.axhline(cur[key], color=ink2, linestyle="--", linewidth=CHART_CURRENT_LINE, zorder=4)
            ax.annotate(f"current ({PERIODS['current']})", xy=(1, cur[key]), xycoords=("axes fraction", "data"),
                        xytext=(-2, 3), textcoords="offset points", ha="right", va="bottom",
                        fontsize=CHART_FONT_SMALL, color=ink2)
        if key == "pct_change":
            # zero line = no change; bars below it are losses
            ax.axhline(0, color=ink2, linewidth=CHART_THIN_LINE, zorder=4)
        # thousands separators (150,000 km²) and quiet axes / grid
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _p: f"{v:,.0f}"))
        ax.set_xticks(range(len(scens)))
        ax.set_xticklabels([SCENARIO_INFO[s][0] for s in scens], fontsize=CHART_FONT_LABEL, color=ink)
        ax.set_title(label, fontsize=CHART_FONT_PANEL, color=ink, loc="left")
        ax.grid(axis="y", color=grid, linewidth=CHART_THIN_LINE, zorder=0)
        ax.tick_params(colors=ink2, labelsize=CHART_FONT_SMALL, length=0)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(ink2)
    # one shared legend (the periods) at the top right, title at the top left
    handles, labels = axes[0].get_legend_handles_labels()
    if handles:  # no future bars when only `current` succeeded
        fig.legend(handles, labels, loc="upper right", ncol=len(labels), frameon=False, fontsize=CHART_FONT_LABEL,
                   labelcolor=ink)
    fig.suptitle(title, x=0.01, ha="left", fontsize=CHART_FONT_TITLE, color=ink)
    fig.tight_layout(rect=(0, 0, 1, CHART_TITLE_SPACE))
    fig.savefig(path, dpi=CHART_DPI, facecolor=surface)
    plt.close(fig)
    return True


def run(args) -> dict:
    """Run every planned scenario, then write the combined outputs. Returns the summary dict."""
    # GDAL settings for anonymous, efficient HTTPS reads from the S3 bucket
    sdm.configure_gdal_env()
    t0 = time.time()
    out_dir = Path(args.output_dir)
    LOG.info("taxonid=%s model=%s scenarios=%s decades=%s current=%s aoi=%s",
             args.taxonid, args.model, args.scenario_list, args.decade_list, args.include_current, args.aoi)
    # fail fast (NotFoundError, exit 3) for an AphiaID without any published model
    sdm.lookup_species(args.species_csv, args.taxonid)
    # 1) all single-scenario runs, 2) the combined table, 3) the chart
    rows, first = run_all(args)
    summary = write_summaries(args, rows, first, out_dir, time.time() - t0)
    if args.png and first:  # no chart if every run failed
        name = first["species"]["scientific_name"] or f"AphiaID {args.taxonid}"
        title = (f"{name} - {args.model} - mask {args.mask} - threshold {first['threshold']['label']}"
                 f" - AOI {first['parameters']['aoi']}")
        if overview_png(out_dir / SSP_OVERVIEW_PNG, rows, title):
            summary["outputs"]["overview"] = SSP_OVERVIEW_PNG
    # the JSON is written last so it includes the chart and the total runtime
    summary["runtime_s"] = round(time.time() - t0, 2)
    with open(out_dir / SSP_SUMMARY_JSON, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, default=str)
    # short overview in the log: one line per run ("-" = not available)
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
    # one failed run is enough for a non-zero exit, so a workflow engine
    # (e.g. Argo) notices it; the combined outputs are written either way
    statuses = {r["status"] for r in summary["runs"]}
    if statuses <= {STATUS_OK}:
        return sdm.EXIT_OK
    if STATUS_ERROR in statuses:
        return sdm.EXIT_ERROR
    return sdm.EXIT_NOTFOUND


def main(argv=None) -> int:
    """CLI entry point: parse, run all scenarios, map the outcome to an exit code."""
    logging.basicConfig(level=logging.INFO, format=sdm.LOG_FORMAT, stream=sys.stderr)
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
