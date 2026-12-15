# BAT-CAPTAIN: conservation prioritisation under a budget

## Overview

BAT-CAPTAIN answers a planning question that marine managers face whenever money for protection is limited: with a
given budget, which sea areas should be protected, and in what order, so that one chosen policy objective is met as
well as possible? The objective may be to protect a minimum share of the habitat of every protected species, to reach
an area target such as 30 % coverage, or simply to maximise the protected area. In simulations it may also be to
minimise the loss of species or of conservation value over time.

The protection decisions come from CAPTAIN, a published reinforcement-learning method (Silvestro et al. 2022), whose
pretrained policies the tool applies without retraining. Because a new method should earn its place, every run also
applies simple rules that a planner could use instead, at the same budget, on the same data and with the same random
seeds. These are random choice, best value for money, and a complementarity rule that keeps adding the units that
complete the most species' targets. The answer is therefore always a comparison, never a single unexplained selection.

## Current status

Version 1.0.0 is available as the Docker image `bmd-bat-captain:1.0.0`. It contains CAPTAIN v0.1.15 unmodified and
runs on a CPU without TensorFlow. It was validated on 15 December 2026 ([VALIDATION.md](VALIDATION.md)) on simulated
systems, a synthetic sample, the CAPTAIN authors' Madagascar dataset and real MPA Europe habitat maps around the
Doggersbank Natura 2000 site (NL2008001). For Doggersbank, 33 EU-protected taxa were requested; 30 have a published
model and 21 have habitat in the area. The site itself was locked in as existing protection. All 35 offline unit tests
and both network tests passed, all 13 validation runs completed, and the independent output checks gave 229 passes and
no failures.

The results are mixed for CAPTAIN. In the simulations it lost slightly fewer species and less value than the simple
rules (19.8 against 20.0 of 100 species), but the difference lies within the variation between replicates. For species
targets on fixed habitat maps, the complementarity rule met the target for clearly more species, 22.6 against 16.1 of
30 on the synthetic sample. For area targets, CAPTAIN and the cheapest-first rule chose almost the same units. Around
Doggersbank, a budget of 10 % on top of the site was far too small for a 30 % species target: every policy ended at
about 21–23 % of the habitat protected. Four bugs in CAPTAIN's own code are worked around in the wrapper, so these
results differ from what CAPTAIN's own runner would give. The tool has no Argo manifest yet, and CAPTAIN's licence
(non-commercial, no derivatives) must be checked before an image is released publicly.

## Features

The tool works in two modes. In the simulated mode it uses CAPTAIN's simulator of species, dispersal, growing human
pressure and climate change, and protects one unit per time step while the budget lasts. In the empirical mode it
works on real planning units, which it builds as a grid from BAT-SDM_MPAEU habitat maps or reads from Marxan-style
tables. Five objectives are available across the two modes, and for each the matching pretrained CAPTAIN policy is
chosen automatically. Existing protected areas, such as Natura 2000 sites, can be locked in so that they start
protected and cost nothing, and the result then shows what the network already achieves as well as what new units
add. Several replicates, each with its own seed, show how stable a selection is, and two runs with the same seed
give identical results. When a target cannot be reached, the tool still completes and reports how much more budget
would be needed. As in the other BATs, every parameter can be set as a command-line flag or as an environment
variable, so the tool can run as a workflow step.

## User inputs

The user always supplies a budget and an objective. The budget is given either as a share of the cost of protecting
every unit or in absolute cost units, and the target is the share of species habitat or of area to reach. In the
empirical mode the species data come from a folder of BAT-SDM_MPAEU outputs, one per AphiaID, or from Marxan-style
tables. By default these are restricted to the bundled list of EU-protected species, and the user may choose a
climate scenario other than the current one. The area of interest can be a named region, a bounding box or a GeoJSON
polygon. The cost of a unit is its area by default, but it can also come from a raster, for example fishing effort,
or from a table. Existing protected areas are given as a GeoJSON file, for example a site boundary prepared by
BAT-Policy. Further settings control the grid size, the number of replicates, the random seed, the time horizon of
simulations and the choice of baselines.

## Methods

Planning units are grid cells, 0.1° by default, over the area of interest. Each unit receives the amount of suitable
habitat of every species, a cost, and a flag that marks whether it already lies in a protected site. CAPTAIN's neural
network scores every unit from features such as the number of species not yet protected, the presence of rare species
and the cost, and the tool protects units one by one, in the order of these scores, until the budget is spent. To
reflect uncertainty in the habitat maps, each replicate randomly removes some species records, more often in costly
units, and the network's features are recomputed at regular intervals as protection grows.

The baselines follow the same budget and data. The greedy rule protects the units with the highest gain in the
objective per unit of cost, and the complementarity rule recomputes that gain after each choice, in the way that
Marxan-like tools do. In the simulated mode, CAPTAIN's simulator lets species disperse, human pressure increase and
the climate change for 20 time steps by default, and the result is the number of species and the share of value lost
at the end. The four upstream defects that the wrapper corrects without editing CAPTAIN are documented, each with its
own test, in [REPORT.md](REPORT.md).

## Outputs

Every run writes a `summary.json` with the parameters, the inputs used, the budget requested and spent, the model and
its checksum, and the results of every policy with their spread between replicates. It also records whether the
target was met, how much extra budget would be needed, and the licences and citations of the data. The same
information is available as a flat table for spreadsheets. The selected units are listed with how often CAPTAIN chose
each one across replicates and in which order. In the empirical mode they are also written as GeoJSON polygons and as
a GeoTIFF priority map for GIS. A policy comparison table, per-species outcomes, a record of every single pick and,
for simulations, a step-by-step trajectory allow the comparison to be checked in detail. A quick-look image combines a
map of the selection with a bar chart of the objective for every policy, and the exact inputs given to CAPTAIN are
kept so that a run can be repeated.

## Planned future updates

The first planned step is to feed a "where to extend protection" section into the BAT-Policy area briefs, so that a
site brief shows not only what a site protects but also which nearby units would add the most for a given budget.
The tool will then receive an Argo workflow step so that it can run on the BMD cluster alongside the other BATs.

Two methodological updates follow from the validation results. CAPTAIN's published policies were trained on
generic simulated systems rather than marine ones, so policies trained on marine-like simulations are needed before CAPTAIN can be
expected to beat the simple rules on marine data. Planning on future (SSP) habitat maps instead of today's will allow
climate-smart network design, in which units that remain suitable under climate change are favoured.

## Policy relevance

The tool supports the target of the EU Biodiversity Strategy for 2030 to protect 30 % of EU seas and the extension of
Natura 2000 and MPA networks that this target requires. It shows what an existing site already achieves for protected
species, which additional units would add the most for the money available, and what it would cost to reach a target
that the current budget cannot reach. The Doggersbank example illustrates this last point: extending protection by
10 % of the area's cost raises the protected share of the 21 protected taxa from about 13 % to about 22 %, well short
of 30 %.

The comparison with simple rules is itself policy-relevant, because it shows when a transparent rule is as good as, or
better than, a complex model, which makes decisions easier to explain to stakeholders. The tool gives decision support
only. Costs, habitat maps and targets must be set together with the competent authority, and the licences of CAPTAIN
(CC BY-NC-ND) and of some species models (CC BY-NC) limit commercial use of the results.
