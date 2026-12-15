# BAT-CAPTAIN: conservation prioritisation under a budget

## Overview

BAT-CAPTAIN answers a planning question for marine managers: with a given budget, which sea areas should be
protected, and in what order, so that one policy objective is met as well as possible? The objectives are:
- protect a minimum share of every protected species' habitat;
- reach an area target such as 30 % coverage;
- maximise protected area;
- or, in simulations, minimise species or value loss.

The decisions come from CAPTAIN, a published reinforcement-learning method (Silvestro et al. 2022). Its pretrained
policies are compared, at the same budget, with simple rules a planner could also use: random choice, best value
for money, and a complementarity rule that keeps adding the units that complete the most species' targets.

## Current status

Version 1.0.0 is available as the Docker image `bmd-bat-captain:1.0.0`. It was validated on 15 December 2026 (see
[VALIDATION.md](VALIDATION.md)) on:
- simulated systems;
- a synthetic sample;
- the CAPTAIN authors' Madagascar dataset;
- real MPA Europe habitat maps of 21 EU-protected taxa (33 requested, 30 published, 21 with habitat in the area)
  around the Doggersbank Natura 2000 site, with the site locked in as existing protection.

In the simulations, CAPTAIN lost slightly fewer species and less value than the simple rules, though within the
variation between replicates. For species targets on fixed habitat maps, the complementarity rule met the target for
clearly more species (for example 22.6 vs 16.1 of 30 on the sample). For area targets, CAPTAIN and the cheapest-first
rule chose almost the same units. The tool therefore always reports all of them.

It has no Argo manifest yet. CAPTAIN's licence (non-commercial, no derivatives) still has to be checked before a
public image is released.

## Methods

Planning units are grid cells (0.1° by default) over the area of interest. Each unit gets:
- the amount of suitable habitat of every species (from BAT-SDM_MPAEU);
- a cost (its area by default, or any cost layer such as fishing effort);
- a flag if it already lies in a protected site.

CAPTAIN's network scores every unit from its features (unprotected species, rare species, cost) and protects units
one by one until the budget is spent. Several replicates resample the species data to show how stable the choice
is. In simulation mode, CAPTAIN's own simulator adds dispersal, growing human pressure and climate change, and the
result is the number of species lost after 20 time steps.

## Inputs and outputs

Inputs:
- BAT-SDM_MPAEU output folders, or Marxan-style tables;
- a budget, an objective and a target;
- optionally an area of interest, a cost layer and existing protected areas, for example from BAT-Policy.

Outputs:
- the selected units with their selection frequency and protection order (CSV, GeoJSON, GeoTIFF);
- per-species outcomes;
- a policy comparison table;
- a quick-look map;
- a `summary.json` with the budget spent, whether the target was met, and how much more budget it would need.

## Policy relevance

The tool supports the EU Biodiversity Strategy's 30 % protection target and the extension of Natura 2000 and MPA
networks. It shows what an existing site already achieves, which units would add the most for the budget, and the
cost of reaching a target. It gives decision support only: costs, habitat maps and targets must be set with the
competent authority.

## Planned updates

- Feed a "where to extend protection" section into the BAT-Policy briefs.
- An Argo workflow step.
- Policies trained on marine-like simulations.
- Planning on future (SSP) habitat maps for climate-smart network design.
