# BATs agent guidance

## Start here

- Read [README.md](README.md) for the repository map. Treat `src/BAT-*` as maintained tools, `src/BIO-*` as upstream/reference code, and `src/Example-*` as BMD examples.
- Before working in a BAT, read its `README.md`, `REPORT.md`, and `VALIDATION.md`. Link to these sources instead of duplicating their details here.
- For established BAT-running or maintenance workflows, follow the matching skill in [.claude/skills/](.claude/skills/); notably `bat-validate`, `bundled-data-sync`, `new-bat`, and `argo-manifest`.
- Use [graphify-out/GRAPH_REPORT.md](graphify-out/GRAPH_REPORT.md) for architecture navigation when file relationships are unclear.

## Implementation conventions

- Keep each BAT self-contained and its main executable in a small, clearly bounded set of Python files. Place tunable defaults and filenames in the settings block near the top of the relevant script.
- Preserve the BAT interface: arguments override environment variables, which override defaults; keep documented exit codes and machine-readable `summary.json` output stable.
- For bbox values beginning with `-`, pass the CLI argument in glued form: `--aoi=-4,51,9,61`.
- Prefer offline/unit fixtures for normal tests. Live API/S3 checks are opt-in and use the BAT-specific `*_RUN_INTEGRATION=1` flag.
- Do not edit generated validation outputs, vendored/upstream `BIO-*` trees, or cached data merely to make a test pass. Update source logic and regenerate through the documented validation workflow when needed.

## Validation

- Build and run tests in Docker from the affected BAT folder. The authoritative full commands are in that BAT's `run_validation.sh` (`run_validation_py.sh` / `run_validation_r.sh` in BAT-SDM_MPAEU); on Windows, run them with Git Bash.
- Offline container tests use `--network none`. Run networked integration tests only when the change affects external data access.
- Rebuild the image after source or dependency changes; do not accidentally validate a stale image.
- After changing behavior or results, update `VALIDATION.md` from actual validation output and retain the generated run evidence where the BAT's workflow expects it.
- For interactive HTML/map changes, verify behavior in a browser at all relevant breakpoints (especially zoom, clustering, and data-loading transitions), not only by reading the source.

## Shared data and documentation

- Keep protected species/habitat lists and MPA Europe species-list copies synchronized using [.claude/skills/bundled-data-sync/SKILL.md](.claude/skills/bundled-data-sync/SKILL.md). Never edit a single bundled copy in isolation.
- When adding or changing a BAT, update its `README.md`, `REPORT.md`, `VALIDATION.md`, tests, Docker/validation assets, the matching project skill, and the root [README.md](README.md) as applicable.
- Do not change ignored reference databases, `graphify-out/cache/`, archive exports, or other local-only artifacts unless the task explicitly targets them.
