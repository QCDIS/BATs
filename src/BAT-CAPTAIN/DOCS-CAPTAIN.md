# CAPTAIN v0.1.15: a reference to the original code

This document describes the **original CAPTAIN library** (Conservation Area Prioritization Through Artificial
INtelligence) as it is kept in this repository, in [`../BIO-captain-project-main`](../BIO-captain-project-main).
That folder holds upstream reference code and is not modified here. The example notebooks are in
[`../BIO-captain-notebooks-main`](../BIO-captain-notebooks-main).

This document is for readers who want to understand CAPTAIN itself before reading the BAT plan,
[`PLAN.md`](PLAN.md).

Every statement below comes from reading the source. Paths are relative to `src/BIO-captain-project-main/`, and
line numbers refer to the files as vendored. Nothing was run. Where the notebooks and the code disagree, this
document follows the code and says so (§11).

![CAPTAIN v0.1.15 workflows and data flow](DOCS-CAPTAIN.drawio.png)

The diagram is [`DOCS-CAPTAIN.drawio`](DOCS-CAPTAIN.drawio) (draw.io / diagrams.net); the PNG above is its export.
It shows the four workflows (simulate, train, apply to simulations, apply to empirical data) and the per-step loop
they all share.

Contents:
[1 Purpose](#1-purpose) ·
[2 Repository layout](#2-repository-layout) ·
[3 Core concepts](#3-core-concepts) ·
[4 The simulated biodiversity system](#4-the-simulated-biodiversity-system) ·
[5 Environments](#5-environments) ·
[6 Policy and features](#6-policy-and-features) ·
[7 Training](#7-training-evolution-strategies) ·
[8 Applying a policy](#8-applying-a-policy) ·
[9 Parameter reference](#9-parameter-reference) ·
[10 Inputs, outputs, dependencies, licence](#10-inputs-outputs-dependencies-licence) ·
[11 Known issues and notebooks vs code](#11-known-issues-and-notebooks-vs-code) ·
[12 Mapping to BAT-CAPTAIN](#12-mapping-to-bat-captain)

---

## 1. Purpose

CAPTAIN decides **which protection units to protect, and when**, with a limited budget, so that **one policy
objective** is optimised. The objectives are: minimise species loss, minimise the loss of species value, maximise
protected area, or minimise phylogenetic-diversity loss.

- Method paper: Silvestro D, Goria S, Sterner T, Antonelli A (2022), *Improving biodiversity protection through
  artificial intelligence*, Nature Sustainability 5:415–424, doi:10.1038/s41893-022-00851-6.
  `captain/__init__.py` still cites it as 2021.
- Version: `__version__ = "0.1.15"` (`captain/__init__.py:1`). The upstream README points to a newer **dev**
  branch, which is not vendored here.
- Idea: a small neural-network policy is **trained by reinforcement learning on simulated** spatial
  biodiversity systems. The systems have species, individuals, dispersal, anthropogenic disturbance and climate
  change. The trained policy is then applied to new simulations or to **empirical** species × planning-unit
  data in Marxan format.

## 2. Repository layout

| Path | Lines | Content |
|---|---|---|
| `captain/__init__.py` | 27 | Version and citation. Star-imports every sub-module, so the whole API is `import captain as cn; cn.<name>` |
| `captain/biodivinit/SimulatorInit.py` | 220 | `init_simulated_system()`: builds and pickles a simulated system |
| `captain/biodivinit/PhyloGenerator.py` | 135 | `SimRandomPhylo` (dendropy birth–death tree), `ReadRandomPhylo` (reads trees from `data_dependencies/phylo/`), `get_ED` (evolutionary distinctiveness via baltic) |
| `captain/biodivinit/SimulatorPhyloInit.R` | 48 | Stand-alone R script (TreeSim, picante) to simulate phylogenies. It is not called from Python |
| `captain/biodivsim/CellClass.py` | 186 | `CellClass` (one grid cell: individuals per species, capacity, temperature) and numba-jitted helpers for distances, coordinates and initial propagation |
| `captain/biodivsim/StateInitializer.py` | 218 | Loads pickled systems into a species × x × y array: `PickleInitializer` (one file), `PickleInitializerBatch`, `PickleInitializerSequential`, `RandomPickleInitializer` (a folder of `init_cell*` files) |
| `captain/biodivsim/SimGrid.py` | 629 | `SimGrid`: the population dynamics (mortality, disturbance, climate, dispersal, carrying capacity, phylogenetic diversity) |
| `captain/biodivsim/DisturbanceGenerator.py` | 648 | Generators of anthropogenic disturbance maps; `get_disturbance(mode)` |
| `captain/biodivsim/ClimateGenerator.py` | 136 | Climate-change generators; `get_climate(mode)` |
| `captain/biodivsim/BioDivEnv.py` | 805 | `BioDivEnv(gym.Env)`: the simulated environment (actions, budget, cost, reward). Also `Action`, `ActionType`, `RunMode` |
| `captain/biodivsim/EmpiricalGrid.py` | 223 | `EmpiricalGrid`: static species × PU data read from Marxan-style files |
| `captain/biodivsim/EmpiricalBioDivEnv.py` | 300 | `BioDivEnvEmpirical`: the empirical environment (budget, PU cost, conservation target) |
| `captain/agents/state_monitor.py` | 686 | Feature extraction per protection unit (`extract_features`), feature sets per monitoring mode (`get_feature_indx`) |
| `captain/agents/policy.py` | 187 | `PolicyNN` (the policy network), `get_NN_model_prm` |
| `captain/algorithms/reinforce.py` | 91 | State and action adaptors (`RichStateAdaptor`, `RichProtectActionAdaptor`) |
| `captain/algorithms/env_setup.py` | 196 | `EnvInput`, `buildEnv`, `simulate_biodiv_env`, `init_sp_values`, `init_sp_sensitivities` |
| `captain/algorithms/geneticStrategies.py` | 545 | Training: `train_model` → `runBatchGeneticStrategyRichPolicy` (evolution strategies) |
| `captain/algorithms/runOptimizedPolicy.py` | 1204 | Applying a policy on simulations: `run_policy` → `runOptimPolicy`, `EVOLUTIONBoltzmannPredict`. Also `*_generator` variants for step-wise use |
| `captain/algorithms/empirical_env_setup.py` | 154 | `build_empirical_env`, `load_policy_empirical` |
| `captain/algorithms/runPolicyEmpirical.py` | 200 | `run_policy_empirical`, `EvolutionPredictEmpirical` |
| `captain/algorithms/marxan_setup.py` | 123 | Writes Marxan input files from a simulated grid and reads a Marxan solution back (needs an external Marxan run) |
| `captain/plot/plot_env.py` | 552 | `plot_env_state`, `plot_biodiv_env`, `plot_species_ranges_list`: PDF figures |
| `pyproject.toml`, `environment.yml`, `Makefile` | | Packaging (hatchling, PyPI name `captain-project`), conda environment, build/publish targets |
| `LICENSE.md` | | CC BY-NC-ND 4.0 |

There are **no tests, data or trained models** in the repository. They are on Zenodo (§10).

## 3. Core concepts

| Concept | Meaning in the code |
|---|---|
| **Cell** | Smallest spatial unit of a simulated square grid (`length × length`, typically 50×50). Holds individuals of each species up to a carrying capacity `K_max` |
| **Protection unit (PU, "quadrant")** | The unit of action. Simulated: a block of `resolution` cells (default 5×5, `BioDivEnv.num_quadrants`). Empirical: one Marxan planning unit |
| **State** | Species × cell abundance array `h` (`SimGrid._h`), disturbance and selective-disturbance matrices, climate layer, protection matrix |
| **Disturbance** | Anthropogenic pressure in [0,1] per cell. It raises mortality by `sensitivity × disturbance` and lowers carrying capacity. **Protection cancels it** (`× (1 − protection)`) |
| **Selective disturbance** | A second pressure (for example hunting or fishing) with its own species sensitivities. It is also cancelled by protection |
| **Climate** | A temperature-like layer that changes over time. Species die outside their tolerance. **Protection does not help against climate** |
| **Budget / cost** | Each protection costs money. Simulated cost grows with disturbance, so used land is more expensive. Empirical cost comes from the user's `pu.csv` |
| **Monitoring (`obsMode`)** | Which information the agent sees per PU (full species counts, citizen science, value, area/cost only, …). Selects the feature set |
| **Protection schedule (`observePolicy` / `RunMode`)** | When the agent observes and protects: one PU per time step (dynamic), or everything at once after a monitoring period |
| **Objective (`rewardMode`)** | Reward the policy is trained to maximise: species loss, value loss, protected area, PD loss |
| **Policy** | `PolicyNN`. It scores every PU from its features with shared weights; a softmax gives the probability of protecting each PU next |

## 4. The simulated biodiversity system

### 4.1 Initialisation: `init_simulated_system()` (`biodivinit/SimulatorInit.py:108`)

Arguments: `seed=0` (0 = random), `disp_rate=0.3`, `grid_size=50`, `n_species=100`, `cell_capacity=100`,
`out_dir="./sim_data"`.

1. Species relative abundances come from a sorted **truncated Weibull(0.75)** (lines 147–150). The total number
   of individuals is `cell_capacity × grid_size²` (the grid starts full) and is split among species by
   multinomial sampling.
2. Cells are created with a north–south **temperature gradient** (`lat_steepness = 0.1`, `init_cell_objects`).
3. Species are placed one by one in random order. Each starts in a random cell that still has space and
   spreads to neighbouring cells (`init_propagate_species`, dispersal `disp_rate`) until all its individuals are
   placed. This gives spatially clumped ranges of different sizes.
4. The list of `CellClass` objects is pickled to
   `<out_dir>/pickles/init_cell_<seed>_c<grid>_s<n_species>_d<disp>_t0.25.pkl`, and the absolute path is returned.

The paper's training and test sets are 100 systems with `n_species=500, grid_size=50, cell_capacity=1000`, seeds
1000–1099 (`Biodiversity_simulation.ipynb`). They are on Zenodo as `data_dependencies.zip`.

### 4.2 One time step: `SimGrid.step()` (`biodivsim/SimGrid.py:466`)

1. **Disturbance:** the generator updates the disturbance map. The mortality histogram is
   `α_dist = sensitivity_s × disturbance_ij × (1 − protection_ij)` (`updateAlphaHistogram`, 261). It is
   density-adjusted (`get_alpha_K`, 70) and applied: `h ← h × (1 − α)`.
2. **Carrying capacity:** `K_ij = (1 − disturbance × (1 − protection)) × K_disturbance_coeff × K_max`
   (`updateKcells`, 354).
3. **Selective disturbance**, if species sensitivities were given: same form, using the selective map (or the
   general map if there is no selective generator) (`updateSelectiveAlphaHistogram`, 336).
4. **Climate**, if a model is set. In *climate-as-disturbance* mode,
   `death_rate = C / tolerance − 1` (floored at 0) and `p = 1 − exp(−death_rate)`. Otherwise mortality grows with
   the distance from each species' climatic optimum beyond its tolerated range.
5. **Natural mortality** `alpha` (default 0.01). Optionally there is random spatial variation
   (`rnd_alpha_species`).
6. **Replacement by dispersal:** free space `K − N` in each cell is filled by offspring. Offspring come from all
   cells, weighted by a distance kernel (`_dumping_dist`, rate `dispersal_rate`) and `growth_rate`, and are
   divided among species in proportion to the candidates.

A species is **extant** while its total abundance is above `species_threshold` (`numberOfSpecies`, 422). The
setup in `env_setup.py` uses 10.

### 4.3 Drivers

**Disturbance modes** (`get_disturbance(mode, seed)`, `DisturbanceGenerator.py:507`):

| mode | General disturbance | Selective disturbance |
|---|---|---|
| −1 | Time-incremental Gaussian peaks, peak 0 | = general |
| 0 | Linear uniform increase (0.2 per step) | = general |
| 1 | Diffusion from one seed event (max 0.95) | = general |
| 2 | Time-linear Gaussian (mean 0.95 over 10 steps) | = general |
| 3 | Diffusion | Second, slower diffusion |
| **4** (default) | Time-incremental Gaussian peaks (350 peaks, σ 5, peak 0.9, 6 new per step) | = general |
| 5 | Diffusion | Time-incremental Gaussian (8 per step) |
| 6 | Like 4 with 4 peaks per step, stops at step 25 | = general |
| 7 | Diffusion, max 0.5 | Diffusion, max 0.95 |
| 8 | Time-incremental Gaussian (σ 2.5, 8 per step) | Time-incremental Gaussian (σ 5) |

**Climate modes** (`get_climate(mode)`, `ClimateGenerator.py:120`): 0 none; 1 `SimpleGradientClimateGenerator`
(steady warming); 2 `RegionalClimateGenerator` (an expanding regional anomaly, used as a disturbance);
**3** `GradientClimateGeneratorRnd` (warming plus random anomalies, `peak_anomaly=2`; this is the default).

**Species traits** (`init_sp_sensitivities`, `env_setup.py:72`): disturbance sensitivity ~ U(0,1), selective
~ Beta(0.2, 0.7), climate ~ Beta(2, 2).

**Species values** (`BioDivEnv._initEnv`, lines 418–450): each species is worth 0.1 (p = 0.8) or 10 (p = 0.2).
The value is then divided by the squared distance of the species' range centre from a random "value hotspot", and
values are rescaled to sum to the number of species.

**Phylogeny**: `SimRandomPhylo` simulates a birth–death tree with dendropy (or reads a tree from
`data_dependencies/phylo/` if it exists). PD of extant species is `totalPDextantSpecies`.

## 5. Environments

### 5.1 Simulated: `BioDivEnv` (`biodivsim/BioDivEnv.py:189`)

A `gym.Env`. It is built from a pickled system by `simulate_biodiv_env()` / `buildEnv()` (`algorithms/env_setup.py`)
or internally by training and `run_policy`.

**Actions** (`ActionType`, line 16): `Protect` (value = list of cells of one PU), `Observe`, `NoObserve`,
`NoAction`, `Disturb` (not implemented). The action space is `num_quadrants + 1`.

**Run modes** (`RunMode`, line 148; chosen by `observePolicy` = index into `[NOUPDATEOBS, ORACLE, PROTECTATONCE]`):

| observePolicy | RunMode | Behaviour |
|---|---|---|
| 0 | `NOUPDATEOBS` | Protect only. Observations are not refreshed after the start |
| **1** | `ORACLE` | One protection per step. The system is re-observed **every step** (full recurrent monitoring, "dynamic protection") |
| 2 | `PROTECTATONCE` | Monitor for `start_protecting` steps, then protect units **without time passing** until the budget is spent, then let the system run on |
| – | `STANDARD` | Allows explicit `Observe` actions that cost `OBSERVE_COST`. Not used by the high-level functions |

Before step `start_protecting` (default 3) every action is turned into `NoAction`, because some features (trends)
need two observations.

**Budget and cost** (lines 276–281, 522–549, 607–626):

- `budget < 1` means a fraction: `initial budget = budget × PROTECT_COST × length²`, with `PROTECT_COST = 0.2`
  per cell. On 50×50 this gives `0.11 → 55`, which is the absolute default of `train_model(budget=55)`.
- Price of one PU = `baseline + 0.4 × Σ disturbance in the PU`, with `baseline = 0.2 × cells per PU` (5 for 5×5).
  The disturbance term applies only when `use_protection_cost=1`. Already protected cells cost 0.
- So `budget=0.11` buys at most 11% of the area if everything were undisturbed, and less where disturbance makes
  land expensive.
- `max_fraction_protected` caps the protected share (`_canProtect`).
- With `buffer_zone > 0` (`edge_effect`) the outer ring of a protected block gets protection 0.5 instead of 1.

**Reward per step** (lines 688–702), given as the change since the previous step:

| rewardMode | Objective | Reward |
|---|---|---|
| **0** | Minimise species loss | Δ number of extant species |
| 1 | Minimise value loss | Δ summed value of extant species |
| 2 | Maximise protected area | Δ protected cells / cells per PU (= PUs added) |
| 3 | Minimise PD loss (marked "untested") | Δ PD of extant species |

The sum of the rewards over an episode is therefore *final − initial* (for example −species lost).

**End of an episode:** after `iterations` (= `steps`) grid updates. `info` (`_getInfo`, 760) gives
`NumberOfProtectedCells`, `budget_left`, `time_last_protect`, `CostOfProtection`, and the shares of initial
species, value and PD still extant.

### 5.2 Empirical: `BioDivEnvEmpirical` (`biodivsim/EmpiricalBioDivEnv.py:35`)

It is **not** a gym environment, and the system is **static** (`static_system = True`): there is no dispersal,
climate or disturbance dynamics.

- **Data:** `EmpiricalGrid.initGrid` (`EmpiricalGrid.py:46`) reads `puvsp` (`species,pu,amount`, CSV with header)
  into `h[species, pu, 1]`. It saves `hist.npy`, `pu_id.npy` and `sp_id.npy` next to the input for fast reloading.
  `pu_info_file` (`Planning_Units.csv`) gives coordinates for plotting and summaries.
- **Cost** (`build_empirical_env`, `empirical_env_setup.py:25`): `pu.csv` column `cost`, subset to the PUs present
  in `puvsp`. Zeros become 1% of the cheapest non-zero cost. Costs are divided by their mean.
- **Budget:** relative, `budget × min(cost) × n_PUs` (line 80; `set_budget`, 272). `budget=0.1` is enough to buy 10%
  of the PUs if all cost the minimum.
- **Uncertainty:** a pseudo-disturbance `max_disturbance (0.95) × cost / max(cost)` is set on the grid. At each
  reset `subsample_sp_h` (`EmpiricalGrid.py:196`) removes each species from each PU with probability
  `disturbance × species sensitivity` (sensitivity U(0,1) unless given). Replicates with different seeds
  therefore see different presence maps.
- **Target:** `protect_fraction` (default 0.1) sets `min_pop_requirement = ceil(protect_fraction × total amount per
  species)`. A species "meets the target" when its protected amount exceeds that (`get_species_met_target`, 257).
  By default `DynamicConservationTarget` raises the requirement by 1% whenever all species meet it, so the
  agent keeps improving coverage.
- **Step** (159): protect one PU if `cost[pu] ≤ budget`, append it to `protection_sequence` (the priority order)
  and update the protection matrix. The reward is always `None`, because empirical runs never train.
- **Stopping:** `stop_at_end_budget` (budget below the cheapest PU; the default), or `stop_at_target_met`, or
  `iterations`.

## 6. Policy and features

### 6.1 Features (`agents/state_monitor.py`)

`extract_features()` (line 306) calls `get_quadrant_coord_species_clean()` (29) to list, for each PU, the species
present (abundance ≥ `sp_threshold`, optional observation error) and which species are already "protected". It
then computes about 29 statistics per PU:

- non-protected species and non-protected *rare* species;
- species with decreasing population or range;
- non-protected value;
- PU cost, and cost relative to budget;
- climate disturbance;
- ratio features such as non-protected species / cost (`delta_VC_species`);
- already-protected flag.

"Rare" is defined with a quantile that the network **learns** as a meta-parameter (`get_thresholds`, a logistic
of the last coefficient, line 211). The cost feature is 0 for PUs that are protected or cost more than the
remaining budget (line 538). All features are **min–max normalised across PUs** (lines 656–670).

`get_feature_indx(obsMode)` (230) then keeps one subset:

| obsMode | Name | Features kept |
|---|---|---|
| 0 | protected-only | protected flag |
| **1** | full-species-monitoring | Δ mean pop size, non-protected species, non-protected rare species, cost, protected |
| 2 | citizen-science | non-protected species, cost, protected |
| 3 | one-time full monitoring | non-protected rare, non-protected species, cost, protected |
| 4 | value-monitoring | non-protected value, non-protected rare value, cost, protected |
| 5 | area-monitoring | cost, protected |
| 6 | return_deltaVC_sp | non-protected species / cost (a greedy cost-effectiveness score) |
| 7 | return_deltaVC_val | non-protected value / cost |
| 8 | comb-value | value, combined pop/value, cost, budget-cost, protected |
| −1 | all | all |

### 6.2 `PolicyNN` (`agents/policy.py:7`)

- **Shared weights:** the same small network scores each PU from its own feature vector. One model therefore
  works for **any number of PUs**, which is what makes the empirical application possible.
- **Architecture** from `n_nodes = [l1, l2]`. `[1, 0]` is a linear score. `[4, 0]` is one ReLU layer of 4 nodes.
  `[4, 2]` has two ReLU layers (4, then 2). The final weights reduce each PU to one scalar. The number of
  parameters is `F·l1 + l1·l2 + l3` (`get_NN_model_prm`, 159), plus 1 meta-feature (the rarity threshold).
- **Output:** `softmax(temperature × score)` over PUs. Protected PUs are set to 0 and the rest renormalised
  (`probs`, 66–153). A higher temperature makes the policy greedier.
- **Action:** sample from the probabilities, or take the argmax when `deterministic_policy=1`.

## 7. Training (evolution strategies)

`train_model()` (`algorithms/geneticStrategies.py:428`) sets up climate and run mode, then calls
`runBatchGeneticStrategyRichPolicy()` (111). Although the paper calls this reinforcement learning, the optimiser is
**evolution strategies** (no gradients, no deep-learning framework):

1. Load simulated systems from `wd` (default `data_dependencies/pickles`): random file per episode
   (`random_training=1`), the first file (0) or sequential (2).
2. Initialise the weights ~ N(0, 0.1), or start from `wNN`.
3. For each epoch:
   - draw a batch of noise vectors `ε_i ~ N(0, σ²)`;
   - run one full episode per noise vector with the perturbed weights (in a `ProcessPoolExecutor` when
     `batchSize > 1`);
   - take the episode reward `R_i`.
4. Update `θ ← θ + lr_e / (n σ) · Σ (R_i − R̄) ε_i` (`computeEvolutionaryUpdate`, 80). Here `R̄` is a running
   reward (exponential average with `eps_running_reward`) and `lr_e = max(0.05, lr · exp(−lr_adapt · epoch))`.
5. The temperature rises by `increase_temp` per epoch up to `max_temperature` (10).
6. Append one row per epoch to `outfile` (tab-separated). Columns: `epoch, reward, protected_cells, budget_left,
   time_last_protect, running_reward, avg_cost, extant_sp, extant_sp_value, extant_sp_pd, coeff_0…coeff_k,
   threshold_0`.

**This `.log` file is the trained model.** To load it, read the header and take the `coeff_*` and threshold
columns of the last epoch, or of the best-reward epoch after `burnin` (`_run_policy_init`,
`runOptimizedPolicy.py:928`; `load_policy_empirical`, `empirical_env_setup.py:105`). The network shape (`n_nodes`)
and `obsMode` are **not stored** in the file and must be passed again by the user.

## 8. Applying a policy

### 8.1 On simulations: `run_policy()` (`algorithms/runOptimizedPolicy.py:1013`)

`run_policy(simulations, steps, budget, trained_model, obsMode, observePolicy, rewardMode, n_nodes, wd, …)` →
`runOptimPolicy()` (698) → `EVOLUTIONBoltzmannPredict` (29).

- `trained_model=None` gives a **random policy**: a random permutation of PUs, protected in that order while the
  budget lasts. `marxan_policy=1` takes the PU set from a Marxan solution.
- `random_sim=0` gives fixed, replicable simulations from the pickles in `wd`.
- `deterministic_policy=1` (the default) uses the argmax. The default temperature is 100.
- Outputs:
  - `outfile`: one row per simulation, with the same columns as the training log (reward, protected cells,
    budget left, extant species/value/PD, species loss, value loss %, PD loss %; `_write_epoch_data`, 323);
  - `outfile_steps.log`: per step, `simulation, step, protected_cells, species, value, pd, disturbance`;
  - optionally a pickle per step (`save_pkls`) and plots (`plot_sim`).
- `run_policy_generator()` / `runOptimPolicy_generator()` give the same run step by step, for interactive use.

### 8.2 On empirical data: `run_policy_empirical()` (`algorithms/runPolicyEmpirical.py:126`)

1. `build_empirical_env(wd, puvsp_file, pu_file, pu_info_file, budget, protect_fraction, observePolicy, seed)`
   creates the environment (or reloads it from `hist.npy`, `pu_id.npy` and `sp_id.npy`).
2. `run_policy_empirical(env, trained_model, obsMode, observePolicy=2, n_nodes=[8,0], budget, protection_target,
   stop_at_end_budget, seed, update_features=10, replicates, result_file)` does the following:
   - deep-copies the environment for each replicate and reseeds it (`seed + rep`), so the presences are resampled;
   - loads the policy with `load_policy_empirical`;
   - runs `EvolutionPredictEmpirical.run_episode` for every copy (in a `ProcessPoolExecutor`). Every
     `update_features` steps the features are recomputed. Between updates only the protected flag is updated, to
     save time. Already protected and unaffordable PUs are masked out;
   - pickles each final environment as `<result_file>_<seed>.pkl` and returns `(env_list, file_list)`.
3. The result is the final environment: `bioDivGrid.protection_matrix` (selected PUs), `protection_sequence`
   (order of selection), `budget`, and `_sp_target_met`. Averaging over replicates gives a per-PU selection
   frequency ("Priority" in the notebook).

### 8.3 The shared step loop

Training, `run_policy` and `run_policy_empirical` all repeat the same loop, shown in the middle band of the
diagram:

**observe** (snapshot of the grid) → `extract_features` → `PolicyNN.probs` → choose a PU → `env.step`. The step
pays the cost, protects the PU and, in simulations, advances `SimGrid.step`, then computes the reward → back to
observe, until the episode ends.

## 9. Parameter reference

Main public functions, with their defaults as in the code:

| Function | Key parameters (default) |
|---|---|
| `init_simulated_system` | `seed=0, disp_rate=0.3, grid_size=50, n_species=100, cell_capacity=100, out_dir="./sim_data"` |
| `simulate_biodiv_env` | `sim_file, budget=0.1, dispersal_rate=0.1, alpha=0.01, time_steps=25, observePolicy=0, obsMode=0, use_protection_cost=1, random_sim=1, disturbance_mode=4, rewardMode=0, resolution=[5,5], climate_mode=3, max_fraction_protected=1, edge_effect=1, start_protecting=0, seed=0` |
| `train_model` | `rnd_seed=1234, obsMode=0, batchSize=3, steps=10, epochs=100, observePolicy=1, disturbance=4, protection_cost=1, n_nodes=[4,0], random_training=1, rewardMode=0, obs_error=0, resolution=[5,5], budget=55, dispersal_rate=0.1, use_climate=0, climate_change_magnitude=0.1, sigma=1, temperature=1, increase_temp=0.01, lr=0.5, lr_adapt=0.01, eps_running_reward=0.25, wd="data_dependencies/pickles", grid_size=50, growth_rates=[0.1], edge_effect=0, max_temperature=10, start_protecting=3, outfile="training_output.log"` |
| `run_policy` | `rnd_seed=1234, obsMode=0, steps=10, simulations=100, observePolicy=1, disturbance=4, edge_effect=1, protection_cost=1, n_nodes=[4,0], random_sim=0, rewardMode=0, resolution=[5,5], grid_size=50, budget=0.11, use_climate=3, climate_change_magnitude=0.05, trained_model=None, temperature=100, deterministic_policy=1, wd="data_dependencies/pickles", burnin=0, load_best_epoch=0, start_protecting=3, outfile="policy_output.log"` |
| `build_empirical_env` | `wd, puvsp_file, pu_file, pu_info_file, hist_file, puid_file, spid_file, budget=1, protect_fraction=0.1, max_disturbance=0.95, observePolicy=2, seed=1234, species_sensitivities=None` |
| `run_policy_empirical` | `env, trained_model, obsMode, observePolicy=2, n_nodes=[8,0], budget=None, protection_target=0.1, n_steps=25, stop_at_end_budget=True, stop_at_target_met=False, seed=0, update_features=10, temperature=1, deterministic_policy=0, replicates=1, max_workers=None, result_file="out"` |

Codes used throughout:

- `obsMode` 0–8 (§6.1).
- `observePolicy` 0/1/2 (§5.1).
- `rewardMode` 0–3 (§5.1).
- `disturbance` / `disturbance_mode` −1–8 (§4.3).
- `use_climate` / `climate_mode` 0–3 (§4.3).
- `random_training` / `random_sim`: 0 fixed, 1 random, 2 sequential.

## 10. Inputs, outputs, dependencies, licence

**Inputs**

| Workflow | Input |
|---|---|
| Simulation | Nothing external; `init_simulated_system` writes `init_cell_*.pkl` |
| Training / `run_policy` | A folder of `init_cell_*.pkl` (paper set: Zenodo 5643665 `data_dependencies.zip`) |
| Pretrained models | Zenodo 5643665 `trained_models.zip`. The notebooks use `full_species_monitoring_n4-2.log`, `citizen_science_d4_n4-2.log`, `full_monitor_protect_at_once_d4_n8-0.log`, `value_d4_n4-2.log`, `area_d4_n4-0.log` |
| Empirical | `puvsp.csv` (`species,pu,amount`), `pu.csv` (`id,cost`, optionally `status`, which the code ignores), `Planning_Units.csv` (PU id and coordinates) |

**Outputs**

- Training `.log` (the model).
- `run_policy` `.log` and `_steps.log`.
- Pickled environments (`*.pkl`).
- `hist.npy`, `pu_id.npy`, `sp_id.npy` (empirical cache).
- PDF plots from `plot_env_state` (richness, density, phylogeny, rank abundance, climate and disturbance maps,
  species ranges).

There is no machine-readable summary; results are read from the pickled objects.

**Dependencies** (`pyproject.toml`): `numpy ~= 1.21.0`, `numba ~= 0.55.0`, `pandas ~= 1.3.5`,
`scipy ~= 1.7.3`, `matplotlib ~= 3.5.1`, `seaborn ~= 0.11.2`, `gym ~= 0.21.0`, `dendropy ~= 4.5.2`,
`baltic ~= 0.1.6`; Python ≥ 3.8. `environment.yml` adds aiohttp, python-socketio and pyinstaller, which the
library does not use (they are probably for a GUI). **There is no TensorFlow or PyTorch:** the network and the
optimiser are plain numpy. numba accelerates the cell initialisation and the disturbance kernels.

**Licence:** **Creative Commons Attribution-NonCommercial-NoDerivatives 4.0** (`LICENSE.md`, `pyproject.toml`
`license = "CC-BY-NC-ND-4.0"`), held by Silvestro, Goria, Sterner and Antonelli.
- *NonCommercial:* use is allowed only for non-commercial purposes.
- *NoDerivatives:* modified versions must not be shared.
- Other uses need permission from the CAPTAIN team (address in `README.md`).

## 11. Known issues and notebooks vs code

**Code issues**

- `np.int` is used (`geneticStrategies.py:171`, `runOptimizedPolicy.py:534`, `StateInitializer.py:39,75`). It
  fails with numpy ≥ 1.24, so numpy must stay at 1.21–1.23.
- `gym 0.21` cannot be built with recent pip and setuptools. It is used only for the `gym.Env` base class and
  `spaces`.
- `marxan_setup.py:10` inserts a developer's local path into `sys.path` and writes to a fixed `./captain/marxan`
  folder.
- In `run_policy_empirical`, `if rep == 1:` (line 197) is probably meant to be `replicates == 1`. As written, a
  single replicate returns lists.
- `EmpiricalGrid.length = sqrt(n_PUs)` (lines 69, 120) assumes a square layout. It is harmless with `flattened=True`, but
  it is misleading.
- `build_empirical_env` ignores the Marxan `status` column, so already protected PUs are not locked in. The
  environment does have a `starting_protection_matrix` argument.
- A seed of 0 means "random" in several places (`init_simulated_system`, `subsample_sp_h`, `get_disturbance`). The
  global `np.random` state is reseeded inside library functions, which together with process pools makes exact
  reproducibility fragile.
- Progress is printed to stdout throughout, and there is no logging switch.
- `rewardMode=3` (PD) is labelled untested.
- `OBSERVE_COST` / `NOOBSERVE_COST` are marked "currently not used".

Found while implementing BAT-CAPTAIN. Each is confirmed by a test in `tests/test_unit.py`; the workarounds are in
the wrapper, see [REPORT.md](REPORT.md) §4:

- `load_policy_empirical` (`empirical_env_setup.py:105`) takes every column from the first `coeff_` onwards,
  which includes `threshold_0`, and then appends the threshold again. The empirical policy's last-layer weights are
  therefore shifted by one column. The simulation loader `_run_policy_init` does this correctly.
- `EmpiricalGrid.update_protection_matrix` uses `if indx:`, which is false for PU index 0. In
  `run_policy_empirical`, PU 0 is then "protected" and paid for again and again until the budget runs out.
- `PolicyNN.probs` returns a flat distribution when all probability underflows on already protected units. The
  runners also add 1e-20 before masking unaffordable units. In both cases argmax then picks units in index order.
- `simulate_biodiv_env` passes `observePolicy` as an int to `BioDivEnv`. `BioDivEnv` compares it with the
  `RunMode` enum, so none of the ORACLE / PROTECTATONCE branches run.
- `runOptimPolicy` does not mask unaffordable units. A deterministic policy whose top unit is too expensive wastes
  its steps.

**Notebooks vs code**

- `Analysis_empirical_data.ipynb` uses `summarize_policy_empirical`, `FractionConservationTarget`,
  `RangeConservationTarget`, `plot_target` and the `conservation_target=` argument of `run_policy_empirical`.
  **None of these exist in v0.1.15.** They are from the dev branch, as the notebook itself notes.
- `Policy_implementation.ipynb` runs `value_d4_n4-2.log` with `n_nodes=[8,0]`. The file name suggests `[4,2]`, and
  a wrong shape loads the weights into the wrong layers.
- `Policy_optimization.ipynb` says `budget=0.1` means "up to 10% of the cells can be protected". In the code it is
  10% of `0.2 × cells` cost units, and disturbance raises prices, so the protected share is usually lower. The
  notebook says the latter too.
- The notebooks call `os.chdir("path_to_captain_library")` instead of installing the package.

## 12. Mapping to BAT-CAPTAIN

| CAPTAIN | BAT-CAPTAIN (see [PLAN.md](PLAN.md)) |
|---|---|
| `rewardMode` 0 / 1 / 2 | `--objective species_loss / value_loss / area` |
| Empirical `protect_fraction`, `get_species_met_target` | `--objective species_target --target` |
| `budget` (fraction, mode-specific units) | `--budget` + `--budget-mode`, reported as absolute and internal values |
| `observePolicy` 1 / 2 | `--schedule dynamic / at_once` |
| `trained_model=None` (random policy), `obsMode=6` (Δspecies/cost) | `random` and `greedy` baselines |
| `puvsp.csv` / `pu.csv` / `Planning_Units.csv` | Built from BAT-SDM_MPAEU suitability COGs, the protected-species list, and a cost layer; Natura 2000 sites from BAT-Policy as locked-in units |
| Pickled final environment | `selected_units.csv` / `.geojson`, `priority_cog.tif`, `species_outcomes.csv`, `summary.json` |
