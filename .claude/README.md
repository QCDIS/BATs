# `.claude/`: Claude Code project configuration

This folder holds the Claude Code project skills for the BATs repository.
Claude Code loads them automatically when it runs in the repository root (`C:\DockerShare\BATs`).
It picks a skill when a request matches the skill's `description`.
You can also call one by name, e.g. `/sdm-mpaeu-run`.

Each skill is one `skills/<name>/SKILL.md` file.
The file has a YAML front matter (`name`, `description`) and the instructions.
The skills point to each BAT's `README.md`, `REPORT.md` and `VALIDATION.md` rather than repeating them, so those files remain the reference.

## Skills

### Running a BAT

| Skill | BAT | Use it to |
|---|---|---|
| [sdm-mpaeu-run](skills/sdm-mpaeu-run/SKILL.md) | `src/BAT-SDM_MPAEU` | Read the published MPA Europe SDMs for one or many species, one or all SSP scenarios (`mpa_sdm_ssp_analysis.py`) and an area of interest. Check which species and models are published (`data/mpaeu_sdm_species.csv`). Run batches over the protected species list. |
| [edna-pema-run](skills/edna-pema-run/SKILL.md) | `src/BAT-eDNA_PEMA` | Turn amplicon reads (16S/18S, COI, ITS, 12S) into an ASV/OTU table with `pema_edna.py`. Then get composition, diversity, protected-species detections and Darwin Core occurrences with `edna_biodiversity.py`. |
| [habitat-diversity-run](skills/habitat-diversity-run/SKILL.md) | `src/BAT-marine_habitat_diversity` | Map seabed morphology, EUSeaMap habitats and seafloor conditions for an area. Compute habitat richness, Shannon and Simpson diversity. Compare areas. |
| [viewer-run](skills/viewer-run/SKILL.md) | `src/BAT-Viewer` | Species records, habitat types, listed and non-indigenous species of a marine Natura 2000 site; site brief, dashboard and PDF (prototype). |
| [temporal-trends-run](skills/temporal-trends-run/SKILL.md) | `src/BAT-temporal_trends` | Analyse change over time from OBIS, GBIF or Darwin Core data: richness corrected for sampling effort, trend tests, turnover, and species winners and losers. |
| [protected-lists](skills/protected-lists/SKILL.md) | `src/BAT-LIST-Species_Habitats` | Query the EU protected marine species and habitat lists, with WoRMS, GBIF, OBIS and Catalogue of Life ids. Rebuild or extend them. |
| [policy-brief](skills/policy-brief/SKILL.md) | `src/BAT-Policy` | Combine the BAT outputs for Natura 2000 sites into area briefs, indicators, Art. 17 and MSFD support tables and GIS layers. Add a site to the pilot. |

### Maintaining the BATs

| Skill | Use it to |
|---|---|
| [bat-validate](skills/bat-validate/SKILL.md) | Build a BAT in Docker, run its validation script and update its `VALIDATION.md` from the real results. It lists the expected results for every BAT. |
| [bundled-data-sync](skills/bundled-data-sync/SKILL.md) | Check and refresh the copies of the protected lists and the SDM species list that other BATs bundle in their `data/` folders. Use it after any rebuild of those lists. |
| [new-bat](skills/new-bat/SKILL.md) | Scaffold a new BAT under `src/BAT-<name>/` following the repository's conventions. These cover the CLI and environment variables, exit codes, Docker, tests, validation, README and REPORT. The skill also says how to connect the new BAT to BAT-Policy. |
| [argo-manifest](skills/argo-manifest/SKILL.md) | Write an Argo `workflow.yaml` and RO-Crate metadata so BAT images run as a BMD workflow, or plan a NaaVRE workflow. |

## How the skills connect

```
protected-lists ──(rebuild)──► bundled-data-sync ──► bat-validate
      │
      ▼ ids (AphiaID, GBIF, OBIS)
sdm-mpaeu-run   habitat-diversity-run   temporal-trends-run   edna-pema-run   viewer-run
      └───────────────┴──────────────────────┴───────────────────────┘
                                   ▼
                             policy-brief ──► argo-manifest (BAT-Policy/argo)

new-bat ──► adds a <bat>-run skill, a bat-validate row, and a row in the tables above
```

## Adding or changing a skill

1. Create `skills/<name>/SKILL.md` with front matter:
   - `name`: the folder name;
   - `description`: what the skill does and when to use it, written so Claude can match it to requests.
2. Keep the instructions short. Point to the BAT's own docs instead of copying them.
3. Add the skill to the tables above and to the "Claude Code skills" table in the root [README.md](../README.md).

## `worktrees/`

`worktrees/` holds git worktrees that Claude Code creates when a session works on its own branch, for example `claude/bat-temporal-trends-…`. Each one is a full checkout, including an older copy of `skills/`. Those copies are only used by a session opened inside that worktree. The folder is excluded from Git in `.git/info/exclude`. A worktree can be removed once its branch is merged:

```powershell
git worktree remove .claude/worktrees/<name>
```

```powershell
git branch -d claude/<name>
```
