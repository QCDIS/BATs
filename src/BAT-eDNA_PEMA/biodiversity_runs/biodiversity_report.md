# edna_biodiversity.py validation report

9 runs, 188 checks passed, 0 failed: **ALL CHECKS PASSED**


### 16S_swarm_rdp

Input `/pema_runs/16S_swarm_rdp`; detection rank genus, min_reads 2, min_relative_abundance 0.0 %, rarefy None, diversity level asv; 2.6 s

| check | result | detail |
|---|---|---|
| 16S_swarm_rdp: rank_totals_match_sample_totals | PASS | built-in consistency check (summary.json) |
| 16S_swarm_rdp: relative_abundance_sums_to_100 | PASS | built-in consistency check (summary.json) |
| 16S_swarm_rdp: beta_matrices_symmetric_and_in_range | PASS | built-in consistency check (summary.json) |
| 16S_swarm_rdp: alpha_richness_not_above_units | PASS | built-in consistency check (summary.json) |
| 16S_swarm_rdp: detection_reads_not_above_sample_totals | PASS | built-in consistency check (summary.json) |
| 16S_swarm_rdp: occurrences_match_detections | PASS | built-in consistency check (summary.json) |
| 16S_swarm_rdp: total_reads_match_pema_run_summary | PASS | built-in consistency check (summary.json) |
| 16S_swarm_rdp: units and reads | PASS | 269 ASVs/OTUs, 9323 reads |
| 16S_swarm_rdp: composition sums | PASS | 8 ranks; counts = sample totals, relative abundance 100 % (max dev. 8.0e-05) |
| 16S_swarm_rdp: alpha diversity recomputed | PASS | richness, Shannon, Simpson, Chao1 for 2 samples (max rel. dev. 5.2e-07); S1: S=269, H=4.879, S2: S=269, H=4.902 |
| 16S_swarm_rdp: braycurtis recomputed | PASS | 2 x 2 matrix (max abs. dev. 5.9e-08) |
| 16S_swarm_rdp: jaccard recomputed | PASS | 2 x 2 matrix (max abs. dev. 0.0e+00) |
| 16S_swarm_rdp: PCoA embedding | PASS | 1 axes, explained [100.0]; correlation of PCoA distances with Bray-Curtis 1.0000 |
| 16S_swarm_rdp: detection thresholds | PASS | 33 genus names, 33 detected, 66 detections |
| 16S_swarm_rdp: occurrences = detections | PASS | 66 records; reads in records match genus_reads.tsv: True |
| 16S_swarm_rdp: plots/composition_phylum.png | PASS | 51796 bytes |
| 16S_swarm_rdp: plots/composition_genus.png | PASS | 47967 bytes |
| 16S_swarm_rdp: plots/alpha_diversity.png | PASS | 31684 bytes |
| 16S_swarm_rdp: plots/pcoa_braycurtis.png | PASS | 30667 bytes |
| 16S_swarm_rdp: plots/rarefaction_curves.png | PASS | 39732 bytes |

### 16S_swarm_rdp_genus_rarefied

Input `/pema_runs/16S_swarm_rdp`; detection rank genus, min_reads 2, min_relative_abundance 0.0 %, rarefy min, diversity level genus; 2.8 s

| check | result | detail |
|---|---|---|
| 16S_swarm_rdp_genus_rarefied: rank_totals_match_sample_totals | PASS | built-in consistency check (summary.json) |
| 16S_swarm_rdp_genus_rarefied: relative_abundance_sums_to_100 | PASS | built-in consistency check (summary.json) |
| 16S_swarm_rdp_genus_rarefied: beta_matrices_symmetric_and_in_range | PASS | built-in consistency check (summary.json) |
| 16S_swarm_rdp_genus_rarefied: alpha_richness_not_above_units | PASS | built-in consistency check (summary.json) |
| 16S_swarm_rdp_genus_rarefied: rarefied_samples_have_equal_depth | PASS | built-in consistency check (summary.json) |
| 16S_swarm_rdp_genus_rarefied: detection_reads_not_above_sample_totals | PASS | built-in consistency check (summary.json) |
| 16S_swarm_rdp_genus_rarefied: occurrences_match_detections | PASS | built-in consistency check (summary.json) |
| 16S_swarm_rdp_genus_rarefied: total_reads_match_pema_run_summary | PASS | built-in consistency check (summary.json) |
| 16S_swarm_rdp_genus_rarefied: units and reads | PASS | 269 ASVs/OTUs, 9323 reads |
| 16S_swarm_rdp_genus_rarefied: composition sums | PASS | 8 ranks; counts = sample totals, relative abundance 100 % (max dev. 8.0e-05) |
| 16S_swarm_rdp_genus_rarefied: alpha/beta recomputation | skipped | rarefied or genus level: checked by the built-in checks |
| 16S_swarm_rdp_genus_rarefied: rarefied depth | PASS | every sample at 1888 reads; dropped: [] |
| 16S_swarm_rdp_genus_rarefied: PCoA embedding | PASS | 1 axes, explained [100.0]; correlation of PCoA distances with Bray-Curtis 1.0000 |
| 16S_swarm_rdp_genus_rarefied: detection thresholds | PASS | 26 genus names, 26 detected, 52 detections |
| 16S_swarm_rdp_genus_rarefied: occurrences = detections | PASS | 52 records; reads in records match genus_reads.tsv: True |
| 16S_swarm_rdp_genus_rarefied: plots/composition_phylum.png | PASS | 51796 bytes |
| 16S_swarm_rdp_genus_rarefied: plots/composition_genus.png | PASS | 47967 bytes |
| 16S_swarm_rdp_genus_rarefied: plots/alpha_diversity.png | PASS | 34305 bytes |
| 16S_swarm_rdp_genus_rarefied: plots/pcoa_braycurtis.png | PASS | 29517 bytes |
| 16S_swarm_rdp_genus_rarefied: plots/rarefaction_curves.png | PASS | 42253 bytes |

### 16S_vsearch_crest

Input `/pema_runs/16S_vsearch_crest`; detection rank genus, min_reads 2, min_relative_abundance 0.0 %, rarefy None, diversity level asv; 2.8 s

| check | result | detail |
|---|---|---|
| 16S_vsearch_crest: rank_totals_match_sample_totals | PASS | built-in consistency check (summary.json) |
| 16S_vsearch_crest: relative_abundance_sums_to_100 | PASS | built-in consistency check (summary.json) |
| 16S_vsearch_crest: beta_matrices_symmetric_and_in_range | PASS | built-in consistency check (summary.json) |
| 16S_vsearch_crest: alpha_richness_not_above_units | PASS | built-in consistency check (summary.json) |
| 16S_vsearch_crest: detection_reads_not_above_sample_totals | PASS | built-in consistency check (summary.json) |
| 16S_vsearch_crest: occurrences_match_detections | PASS | built-in consistency check (summary.json) |
| 16S_vsearch_crest: total_reads_match_pema_run_summary | PASS | built-in consistency check (summary.json) |
| 16S_vsearch_crest: units and reads | PASS | 251 ASVs/OTUs, 4540 reads |
| 16S_vsearch_crest: composition sums | PASS | 8 ranks; counts = sample totals, relative abundance 100 % (max dev. 5.5e-05) |
| 16S_vsearch_crest: alpha diversity recomputed | PASS | richness, Shannon, Simpson, Chao1 for 2 samples (max rel. dev. 1.2e-06); S1: S=221, H=3.669, S2: S=204, H=3.615 |
| 16S_vsearch_crest: braycurtis recomputed | PASS | 2 x 2 matrix (max abs. dev. 4.1e-07) |
| 16S_vsearch_crest: jaccard recomputed | PASS | 2 x 2 matrix (max abs. dev. 9.2e-08) |
| 16S_vsearch_crest: PCoA embedding | PASS | 1 axes, explained [100.0]; correlation of PCoA distances with Bray-Curtis 1.0000 |
| 16S_vsearch_crest: detection thresholds | PASS | 16 genus names, 13 detected, 20 detections |
| 16S_vsearch_crest: occurrences = detections | PASS | 20 records; reads in records match genus_reads.tsv: True |
| 16S_vsearch_crest: plots/composition_phylum.png | PASS | 51373 bytes |
| 16S_vsearch_crest: plots/composition_family.png | PASS | 52824 bytes |
| 16S_vsearch_crest: plots/alpha_diversity.png | PASS | 37946 bytes |
| 16S_vsearch_crest: plots/pcoa_braycurtis.png | PASS | 30659 bytes |
| 16S_vsearch_crest: plots/pcoa_jaccard.png | PASS | 29871 bytes |
| 16S_vsearch_crest: plots/rarefaction_curves.png | PASS | 47403 bytes |

### COI_mock_swarm_crest

Input `/pema_runs/COI_mock_swarm_crest`; detection rank species, min_reads 2, min_relative_abundance 0.0 %, rarefy None, diversity level asv; 2.9 s

| check | result | detail |
|---|---|---|
| COI_mock_swarm_crest: rank_totals_match_sample_totals | PASS | built-in consistency check (summary.json) |
| COI_mock_swarm_crest: relative_abundance_sums_to_100 | PASS | built-in consistency check (summary.json) |
| COI_mock_swarm_crest: beta_matrices_symmetric_and_in_range | PASS | built-in consistency check (summary.json) |
| COI_mock_swarm_crest: alpha_richness_not_above_units | PASS | built-in consistency check (summary.json) |
| COI_mock_swarm_crest: detection_reads_not_above_sample_totals | PASS | built-in consistency check (summary.json) |
| COI_mock_swarm_crest: occurrences_match_detections | PASS | built-in consistency check (summary.json) |
| COI_mock_swarm_crest: total_reads_match_pema_run_summary | PASS | built-in consistency check (summary.json) |
| COI_mock_swarm_crest: units and reads | PASS | 12 ASVs/OTUs, 19456 reads |
| COI_mock_swarm_crest: composition sums | PASS | 8 ranks; counts = sample totals, relative abundance 100 % (max dev. 6.7e-05) |
| COI_mock_swarm_crest: alpha diversity recomputed | PASS | richness, Shannon, Simpson, Chao1 for 2 samples (max rel. dev. 2.1e-06); A: S=11, H=1.958, B: S=11, H=2.110 |
| COI_mock_swarm_crest: braycurtis recomputed | PASS | 2 x 2 matrix (max abs. dev. 1.2e-07) |
| COI_mock_swarm_crest: jaccard recomputed | PASS | 2 x 2 matrix (max abs. dev. 3.3e-07) |
| COI_mock_swarm_crest: PCoA embedding | PASS | 1 axes, explained [100.0]; correlation of PCoA distances with Bray-Curtis 1.0000 |
| COI_mock_swarm_crest: detection thresholds | PASS | 12 species names, 12 detected, 22 detections |
| COI_mock_swarm_crest: occurrences = detections | PASS | 22 records; reads in records match species_reads.tsv: True |
| COI_mock_swarm_crest: coordinates joined | PASS | 22 records with the metadata's latitude, longitude, date; 22 SDM points |
| COI_mock_swarm_crest: WoRMS IDs | info | 18/22 records with a scientificNameID; protected detected: []; MPA Europe SDM taxonids: ['101864', '124913', '129884', '130515', '130544', '136546', '138999', '146950', '148592', '152302'] |
| COI_mock_swarm_crest: detections vs ground truth (species) | PASS | 22/22 true (sample, species) pairs detected (recall 100%); false positives: none |
| COI_mock_swarm_crest: plots/composition_phylum.png | PASS | 35063 bytes |
| COI_mock_swarm_crest: plots/composition_class.png | PASS | 37300 bytes |
| COI_mock_swarm_crest: plots/alpha_diversity.png | PASS | 33980 bytes |
| COI_mock_swarm_crest: plots/pcoa_braycurtis.png | PASS | 34646 bytes |
| COI_mock_swarm_crest: plots/pcoa_jaccard.png | PASS | 35610 bytes |
| COI_mock_swarm_crest: plots/rarefaction_curves.png | PASS | 29726 bytes |

### markers_12S_swarm_crest

Input `/pema_runs/markers_12S_swarm_crest`; detection rank species, min_reads 2, min_relative_abundance 0.0 %, rarefy None, diversity level asv; 2.9 s

| check | result | detail |
|---|---|---|
| markers_12S_swarm_crest: rank_totals_match_sample_totals | PASS | built-in consistency check (summary.json) |
| markers_12S_swarm_crest: relative_abundance_sums_to_100 | PASS | built-in consistency check (summary.json) |
| markers_12S_swarm_crest: beta_matrices_symmetric_and_in_range | PASS | built-in consistency check (summary.json) |
| markers_12S_swarm_crest: alpha_richness_not_above_units | PASS | built-in consistency check (summary.json) |
| markers_12S_swarm_crest: detection_reads_not_above_sample_totals | PASS | built-in consistency check (summary.json) |
| markers_12S_swarm_crest: occurrences_match_detections | PASS | built-in consistency check (summary.json) |
| markers_12S_swarm_crest: total_reads_match_pema_run_summary | PASS | built-in consistency check (summary.json) |
| markers_12S_swarm_crest: units and reads | PASS | 12 ASVs/OTUs, 19752 reads |
| markers_12S_swarm_crest: composition sums | PASS | 8 ranks; counts = sample totals, relative abundance 100 % (max dev. 1.0e-04) |
| markers_12S_swarm_crest: alpha diversity recomputed | PASS | richness, Shannon, Simpson, Chao1 for 2 samples (max rel. dev. 1.6e-06); A: S=11, H=1.962, B: S=11, H=2.111 |
| markers_12S_swarm_crest: braycurtis recomputed | PASS | 2 x 2 matrix (max abs. dev. 7.6e-09) |
| markers_12S_swarm_crest: jaccard recomputed | PASS | 2 x 2 matrix (max abs. dev. 3.3e-07) |
| markers_12S_swarm_crest: PCoA embedding | PASS | 1 axes, explained [100.0]; correlation of PCoA distances with Bray-Curtis 1.0000 |
| markers_12S_swarm_crest: detection thresholds | PASS | 9 species names, 9 detected, 18 detections |
| markers_12S_swarm_crest: occurrences = detections | PASS | 18 records; reads in records match species_reads.tsv: True |
| markers_12S_swarm_crest: coordinates joined | PASS | 18 records with the metadata's latitude, longitude, date; 18 SDM points |
| markers_12S_swarm_crest: WoRMS IDs | info | 0/18 records with a scientificNameID; protected detected: []; MPA Europe SDM taxonids: [] |
| markers_12S_swarm_crest: detections vs ground truth (species) | PASS | 18/22 true (sample, species) pairs detected (recall 82%); false positives: none |
| markers_12S_swarm_crest: plots/composition_phylum.png | PASS | 29536 bytes |
| markers_12S_swarm_crest: plots/composition_genus.png | PASS | 44700 bytes |
| markers_12S_swarm_crest: plots/alpha_diversity.png | PASS | 33980 bytes |
| markers_12S_swarm_crest: plots/pcoa_braycurtis.png | PASS | 34643 bytes |
| markers_12S_swarm_crest: plots/pcoa_jaccard.png | PASS | 35610 bytes |
| markers_12S_swarm_crest: plots/rarefaction_curves.png | PASS | 29731 bytes |

### markers_12S_swarm_rdp

Input `/pema_runs/markers_12S_swarm_rdp`; detection rank species, min_reads 2, min_relative_abundance 0.0 %, rarefy None, diversity level asv; 2.8 s

| check | result | detail |
|---|---|---|
| markers_12S_swarm_rdp: rank_totals_match_sample_totals | PASS | built-in consistency check (summary.json) |
| markers_12S_swarm_rdp: relative_abundance_sums_to_100 | PASS | built-in consistency check (summary.json) |
| markers_12S_swarm_rdp: beta_matrices_symmetric_and_in_range | PASS | built-in consistency check (summary.json) |
| markers_12S_swarm_rdp: alpha_richness_not_above_units | PASS | built-in consistency check (summary.json) |
| markers_12S_swarm_rdp: detection_reads_not_above_sample_totals | PASS | built-in consistency check (summary.json) |
| markers_12S_swarm_rdp: occurrences_match_detections | PASS | built-in consistency check (summary.json) |
| markers_12S_swarm_rdp: total_reads_match_pema_run_summary | PASS | built-in consistency check (summary.json) |
| markers_12S_swarm_rdp: units and reads | PASS | 12 ASVs/OTUs, 19752 reads |
| markers_12S_swarm_rdp: composition sums | PASS | 8 ranks; counts = sample totals, relative abundance 100 % (max dev. 5.0e-05) |
| markers_12S_swarm_rdp: alpha diversity recomputed | PASS | richness, Shannon, Simpson, Chao1 for 2 samples (max rel. dev. 1.6e-06); A: S=11, H=1.962, B: S=11, H=2.111 |
| markers_12S_swarm_rdp: braycurtis recomputed | PASS | 2 x 2 matrix (max abs. dev. 7.6e-09) |
| markers_12S_swarm_rdp: jaccard recomputed | PASS | 2 x 2 matrix (max abs. dev. 3.3e-07) |
| markers_12S_swarm_rdp: PCoA embedding | PASS | 1 axes, explained [100.0]; correlation of PCoA distances with Bray-Curtis 1.0000 |
| markers_12S_swarm_rdp: detection thresholds | PASS | 5 species names, 5 detected, 9 detections |
| markers_12S_swarm_rdp: occurrences = detections | PASS | 9 records; reads in records match species_reads.tsv: True |
| markers_12S_swarm_rdp: coordinates joined | PASS | 9 records with the metadata's latitude, longitude, date; 9 SDM points |
| markers_12S_swarm_rdp: detections vs ground truth (genus) | PASS | 9/22 true (sample, genus) pairs detected (recall 41%); false positives: none; species-level disagreements of the classifier: [('A', 'Naso lopezi'), ('B', 'Naso lopezi')] |
| markers_12S_swarm_rdp: plots/composition_phylum.png | PASS | 29536 bytes |
| markers_12S_swarm_rdp: plots/composition_genus.png | PASS | 43966 bytes |
| markers_12S_swarm_rdp: plots/alpha_diversity.png | PASS | 33980 bytes |
| markers_12S_swarm_rdp: plots/pcoa_braycurtis.png | PASS | 34643 bytes |
| markers_12S_swarm_rdp: plots/pcoa_jaccard.png | PASS | 35610 bytes |
| markers_12S_swarm_rdp: plots/rarefaction_curves.png | PASS | 29731 bytes |

### synthetic

Input `/data/biodiversity_synthetic/synthetic_run`; detection rank species, min_reads 2, min_relative_abundance 0.0 %, rarefy None, diversity level asv; 3.0 s

| check | result | detail |
|---|---|---|
| synthetic: rank_totals_match_sample_totals | PASS | built-in consistency check (summary.json) |
| synthetic: relative_abundance_sums_to_100 | PASS | built-in consistency check (summary.json) |
| synthetic: beta_matrices_symmetric_and_in_range | PASS | built-in consistency check (summary.json) |
| synthetic: alpha_richness_not_above_units | PASS | built-in consistency check (summary.json) |
| synthetic: detection_reads_not_above_sample_totals | PASS | built-in consistency check (summary.json) |
| synthetic: occurrences_match_detections | PASS | built-in consistency check (summary.json) |
| synthetic: total_reads_match_pema_run_summary | PASS | built-in consistency check (summary.json) |
| synthetic: units and reads | PASS | 17 ASVs/OTUs, 21710 reads |
| synthetic: composition sums | PASS | 8 ranks; counts = sample totals, relative abundance 100 % (max dev. 9.8e-05) |
| synthetic: alpha diversity recomputed | PASS | richness, Shannon, Simpson, Chao1 for 6 samples (max rel. dev. 2.1e-06); S01: S=12, H=1.926, S02: S=12, H=1.956, S03: S=11, H=1.934, S04: S=12, H=1.816, S05: S=10, H=1.859, S06: S=9, H=1.823 |
| synthetic: braycurtis recomputed | PASS | 6 x 6 matrix (max abs. dev. 4.9e-07) |
| synthetic: jaccard recomputed | PASS | 6 x 6 matrix (max abs. dev. 4.6e-07) |
| synthetic: PCoA embedding | PASS | 4 axes, explained [85.14, 14.14, 0.61, 0.1]; correlation of PCoA distances with Bray-Curtis 0.9999 |
| synthetic: detection thresholds | PASS | 13 species names, 13 detected, 49 detections |
| synthetic: occurrences = detections | PASS | 49 records; reads in records match species_reads.tsv: True |
| synthetic: coordinates joined | PASS | 49 records with the metadata's latitude, longitude, date; 49 SDM points |
| synthetic: WoRMS IDs | info | 49/49 records with a scientificNameID; protected detected: ['Gadus morhua', 'Merlangius merlangus', 'Alosa fallax', 'Raja clavata', 'Anguilla anguilla', 'Phocoena phocoena']; MPA Europe SDM taxonids: ['105883', '126281', '126415', '126417', '126436', '126438', '126555', '126752', '127023', '127143', '127160', '137117', '140480'] |
| synthetic: detections vs ground truth (species) | PASS | 49/50 true (sample, species) pairs detected (recall 98%); false positives: none |
| synthetic: plots/composition_phylum.png | PASS | 38564 bytes |
| synthetic: plots/composition_genus.png | PASS | 51342 bytes |
| synthetic: plots/alpha_diversity.png | PASS | 45530 bytes |
| synthetic: plots/pcoa_braycurtis.png | PASS | 41802 bytes |
| synthetic: plots/pcoa_jaccard.png | PASS | 40741 bytes |
| synthetic: plots/rarefaction_curves.png | PASS | 54246 bytes |

### synthetic_env

Input `/data/biodiversity_synthetic/synthetic_run`; detection rank species, min_reads 2, min_relative_abundance 0.0 %, rarefy None, diversity level species; 0.6 s

| check | result | detail |
|---|---|---|
| synthetic_env: rank_totals_match_sample_totals | PASS | built-in consistency check (summary.json) |
| synthetic_env: relative_abundance_sums_to_100 | PASS | built-in consistency check (summary.json) |
| synthetic_env: beta_matrices_symmetric_and_in_range | PASS | built-in consistency check (summary.json) |
| synthetic_env: alpha_richness_not_above_units | PASS | built-in consistency check (summary.json) |
| synthetic_env: detection_reads_not_above_sample_totals | PASS | built-in consistency check (summary.json) |
| synthetic_env: occurrences_match_detections | PASS | built-in consistency check (summary.json) |
| synthetic_env: total_reads_match_pema_run_summary | PASS | built-in consistency check (summary.json) |
| synthetic_env: units and reads | PASS | 17 ASVs/OTUs, 21710 reads |
| synthetic_env: composition sums | PASS | 8 ranks; counts = sample totals, relative abundance 100 % (max dev. 9.8e-05) |
| synthetic_env: alpha/beta recomputation | skipped | rarefied or species level: checked by the built-in checks |
| synthetic_env: PCoA embedding | PASS | 4 axes, explained [84.18, 15.4, 0.32, 0.09]; correlation of PCoA distances with Bray-Curtis 1.0000 |
| synthetic_env: detection thresholds | PASS | 13 species names, 13 detected, 49 detections |
| synthetic_env: occurrences = detections | PASS | 49 records; reads in records match species_reads.tsv: True |
| synthetic_env: coordinates joined | PASS | 49 records with the metadata's latitude, longitude, date; 49 SDM points |
| synthetic_env: detections vs ground truth (species) | PASS | 49/50 true (sample, species) pairs detected (recall 98%); false positives: none |

### synthetic_strict

Input `/data/biodiversity_synthetic/synthetic_run`; detection rank species, min_reads 2, min_relative_abundance 0.1 %, rarefy min, diversity level asv; 3.2 s

| check | result | detail |
|---|---|---|
| synthetic_strict: rank_totals_match_sample_totals | PASS | built-in consistency check (summary.json) |
| synthetic_strict: relative_abundance_sums_to_100 | PASS | built-in consistency check (summary.json) |
| synthetic_strict: beta_matrices_symmetric_and_in_range | PASS | built-in consistency check (summary.json) |
| synthetic_strict: alpha_richness_not_above_units | PASS | built-in consistency check (summary.json) |
| synthetic_strict: rarefied_samples_have_equal_depth | PASS | built-in consistency check (summary.json) |
| synthetic_strict: detection_reads_not_above_sample_totals | PASS | built-in consistency check (summary.json) |
| synthetic_strict: occurrences_match_detections | PASS | built-in consistency check (summary.json) |
| synthetic_strict: total_reads_match_pema_run_summary | PASS | built-in consistency check (summary.json) |
| synthetic_strict: units and reads | PASS | 17 ASVs/OTUs, 21710 reads |
| synthetic_strict: composition sums | PASS | 8 ranks; counts = sample totals, relative abundance 100 % (max dev. 9.8e-05) |
| synthetic_strict: alpha/beta recomputation | skipped | rarefied or asv level: checked by the built-in checks |
| synthetic_strict: rarefied depth | PASS | every sample at 3263 reads; dropped: [] |
| synthetic_strict: PCoA embedding | PASS | 4 axes, explained [85.0, 14.27, 0.57, 0.15]; correlation of PCoA distances with Bray-Curtis 0.9999 |
| synthetic_strict: detection thresholds | PASS | 12 species names, 12 detected, 46 detections |
| synthetic_strict: occurrences = detections | PASS | 46 records; reads in records match species_reads.tsv: True |
| synthetic_strict: coordinates joined | PASS | 46 records with the metadata's latitude, longitude, date; 46 SDM points |
| synthetic_strict: WoRMS IDs | info | 46/46 records with a scientificNameID; protected detected: ['Gadus morhua', 'Merlangius merlangus', 'Alosa fallax', 'Raja clavata', 'Anguilla anguilla', 'Phocoena phocoena']; MPA Europe SDM taxonids: ['105883', '126281', '126415', '126417', '126436', '126438', '126752', '127023', '127143', '127160', '137117', '140480'] |
| synthetic_strict: detections vs ground truth (species) | PASS | 46/50 true (sample, species) pairs detected (recall 92%); false positives: none |
| synthetic_strict: plots/composition_class.png | PASS | 42063 bytes |
| synthetic_strict: plots/composition_family.png | PASS | 52902 bytes |
| synthetic_strict: plots/alpha_diversity.png | PASS | 48921 bytes |
| synthetic_strict: plots/pcoa_braycurtis.png | PASS | 42231 bytes |
| synthetic_strict: plots/pcoa_jaccard.png | PASS | 40741 bytes |
| synthetic_strict: plots/rarefaction_curves.png | PASS | 56600 bytes |
