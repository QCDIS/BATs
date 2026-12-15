# Pretrained CAPTAIN models

Files in this folder are copied **unchanged** from `trained_models.zip` of the Zenodo record
*Supplementary data for: Improving biodiversity protection through artificial intelligence*
(Silvestro et al., <https://doi.org/10.5281/zenodo.5643665>), licence **CC BY 4.0**.
Downloaded 2026-12-15 from `https://zenodo.org/records/5643665/files/trained_models.zip`
(2,205,767 bytes, md5 `dec55065a390e8024bc909955192dcde`, the checksum published by Zenodo).

Each `.log` is a CAPTAIN training log: one row per epoch (1,000 epochs), `coeff_*` = network weights,
`threshold_0` = the learned rarity threshold. BAT-CAPTAIN uses the last epoch. `models.json` records, per
model, the monitoring mode (`obs_mode`), the network shape (`n_nodes`), the protection schedule and reward used
in training, and the sha256 of each file. The network shapes were checked against the number of `coeff_*`
columns (CAPTAIN `get_NN_model_prm`): 30 = [4,2] with 5 features, 22 = [4,2] with 3, 26 = [4,2] with 4,
12 = [4,0] with 2, 48 = [8,0] with 5.

Two files of the zip are not copied because the BAT does not use them: `one_time_monitoring_d4_n4-2.log`
and `one_time_monitoring-all_sp-4-2.log`.

Cite: Silvestro D, Goria S, Sterner T, Antonelli A (2022). Improving biodiversity protection through
artificial intelligence. *Nature Sustainability* 5, 415–424. https://doi.org/10.1038/s41893-022-00851-6
