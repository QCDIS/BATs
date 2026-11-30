# Graph Report - BATs  (2026-11-30)

## Corpus Check
- Large corpus: 360 files · ~1,330,976 words. Semantic extraction will be expensive (many Claude tokens). Consider running on a subfolder.

## Summary
- 3463 nodes · 5649 edges · 242 communities (139 shown, 103 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 257 edges (avg confidence: 0.87)
- Token cost: 905,939 input · 0 output

## Community Hubs (Navigation)
- Freshwater IAS SDM Script
- Bootstrap Carousel JS
- Freshwater Env Preprocessing
- STAC Catalog Generation
- PEMA eDNA BAT Wrapper
- BMD BAT Portfolio
- SDM QC R Dependencies
- Bootstrap Core JS
- eDNA BAT Pipeline Concepts
- Leaflet VectorGrid Bundle
- MPA SDM Analysis CLI
- Bootstrap Tooltip JS
- PEMA v3 Nextflow Pipeline
- Diversity Richness Postproc
- OBIS Data Access R Deps
- PEMA v2 Docs & Inputs
- Raster Processing R Deps
- eDNA Test Data Generator
- Terrestrial SDM RO-Crate
- Model Eval & Plot R Deps
- Protected Lists Plan & Rules
- Map Platform Reactive Maps
- CREST DB Builder
- SDM BAT Unit Tests
- Bootstrap Dropdown/Modal JS
- Real-Species Pre-tests
- PEMA In-a-Nutshell Figure
- Map Platform Server Start
- Biogenic Habitat Postproc
- Freshwater SDM Download
- Parquet/DuckDB Data Layer
- Map Platform Pre-render
- COG Optimisation & Filters
- OBIS vs GBIF Analysis
- DADA2 Denoising Script
- ESM Model Fitting
- Parallel Futures Helpers
- Protected Lists Builders
- MPA Europe Model Fitting
- Spatial Blocking & CV
- Species Modelling Components
- Contextual Info Panel
- Zonation Layer Prep
- Species Name Matching
- vanAI-seagrass_mapping cluster
- downloads cluster
- otu_contingency_table cluster
- sdm_modules cluster
- cog_leaflet cluster
- model_monitor cluster
- activate cluster
- bootstrap.min cluster
- get_add_env_data cluster
- vanAI-species_habitat_suitability_model cluster
- post_bootstrap cluster
- get_env_data cluster
- sdm_addons cluster
- bootstrap.min cluster 2
- crest_training_files cluster
- quarto cluster
- pre_tests_gen_vsp cluster
- check_gbif_species cluster
- mapreactive_functions cluster
- get_species_data cluster
- validate_outputs cluster
- README cluster
- post_gen_ds_list cluster
- sdm_example cluster
- pre_tests_vsp cluster
- pre_tests_gen_gaussian cluster
- README cluster 2
- index cluster
- bmd_functions cluster
- download_handlers_species cluster
- activate cluster 2
- export_eunis_crosswalk cluster
- bootstrap.min cluster 3
- status_14jun24 cluster
- activate cluster 3
- rdp_training_files cluster
- rasterize-euseamap cluster
- mp_prepare_blocks cluster
- extrainfo cluster
- bootstrap.min cluster 4
- get_habitat_information cluster
- prepare_envdata cluster
- sdm_addons cluster 2
- outqc_get_info cluster
- sdm_modules cluster 2
- check_obis_species cluster
- bootstrap.min cluster 5
- NEWS cluster
- workflow cluster
- training_crest_classifier cluster
- model_thermal cluster
- sdm_tools cluster
- masks_fix cluster
- tabcontexts cluster
- index cluster 2
- _species cluster
- training_rdpclassifier cluster
- post_restrict cluster
- activate cluster 4
- README cluster 3
- index cluster 3
- model_subset cluster
- general_functions cluster
- barcelona_decision_IG24-7_COP21_2019 cluster
- ospar_agreement_2008-06_list_current cluster
- barcelona_spabd_protocol_publication942 cluster
- README cluster 4
- 2.running_general cluster
- 2021-12-04-PEMA-v.2.1.4-released cluster
- run_sanity_check cluster
- remove_oligotons cluster
- mapreactive_functions cluster 2
- bmd_functions cluster 2
- generate_figures_emodnet cluster
- selectinfo cluster
- tabactions cluster
- bootstrap.min cluster 6
- rdp_tax_table cluster
- README cluster 5
- zzz_functions cluster
- download_aws_model cluster
- bmd_functions cluster 3
- activate cluster 5
- sdm_addons cluster 3
- activate cluster 6
- extrainfomaps cluster
- map_output_model cluster
- requirements cluster
- ncbi_taxonomy_table cluster
- p2_download_data cluster
- model_monitor cluster 2
- post_tools cluster
- server copy cluster
- build_lists cluster
- run_all_scenarios cluster
- bootstrap.min cluster 7
- classify_raster cluster
- bmd_functions cluster 4
- fit_locally_model cluster
- 3.pema_output cluster
- hash_fasta cluster
- activate cluster 7
- save_reduced_tif cluster
- updateoptions cluster
- zzz_functions cluster 2
- post_div_richness cluster
- save_simple_eez cluster
- run_validation cluster
- run_validation cluster 2
- dataloaders cluster
- plotly_fullscreen cluster
- post-render cluster
- requirements cluster 2
- customTreeInput cluster
- README cluster 6
- execute_models_wwf cluster
- mp_dup_check cluster
- bmd_functions cluster 5
- to_cogtif cluster
- layerStyleInput cluster
- sdmdata cluster
- environment cluster
- env.data.preprocessing cluster
- deploy cluster
- maprenders cluster
- run_runtime cluster
- asv_contingency_table cluster
- contingency_table cluster
- makePhyloseqForCoiCase cluster
- env.data.preprocessing cluster 2
- _extension cluster

## God Nodes (most connected - your core abstractions)
1. `un` - 41 edges
2. `hi` - 37 edges
3. `README.md (EU protected marine lists BAT)` - 32 edges
4. `pema_edna.py (single-file PEMA re-implementation)` - 31 edges
5. `occurrence_gbif_db()` - 29 edges
6. `st` - 27 edges
7. `run()` - 25 edges
8. `fi` - 23 edges
9. `mp_standardize()` - 23 edges
10. `PemaError` - 22 edges

## Surprising Connections (you probably didn't know these)
- `SDM Example (annotated R workflow)` --semantically_similar_to--> `sdm-terrestrial Argo workflow`  [INFERRED] [semantically similar]
  src/Example-BMD-SDMExample/sdm_example.md → src/Example-BMD-bat-workflow-manifests-main/sdm-terrestrial/workflow.yaml
- `Workflow B: Biogenic habitat stacked SDM` --semantically_similar_to--> `BAT-SDM_MPAEU`  [INFERRED] [semantically similar]
  docs/PLAN-Marine SDM for BMD in the NaaVRE-20261125.html → README.md
- `select_uncorrelated_features()` --semantically_similar_to--> `Predictor variable hypotheses (basevars, coastal, complexity)`  [INFERRED] [semantically similar]
  src/Example-BMD-SDMExample/sdm_example.md → src/BIO-MPA-mpaeu_sdm-main/sdm_conf.yml
- `vre-bio-pema conda environment` --semantically_similar_to--> `PEMA runtime requirements.txt`  [INFERRED] [semantically similar]
  src/BIO-PEMA/runtime/environment.yml → src/BIO-PEMA/runtime/requirements.txt
- `BATs repository README` --references--> `Principe et al. 2026 - Mapping marine species distributions to inform the design of protected areas in Europe`  [EXTRACTED]
  README.md → docs/Mapping marine species distributions to inform the design of protected areas in Europe-s41597-026-08549-6_reference.pdf

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **MPA Europe SDM code ecosystem** — docs_bio_mpa_mpaeu_scan_report_obissdm, docs_bio_mpa_mpaeu_scan_report_mpaeu_sdm_pipeline, docs_bio_mpa_mpaeu_scan_report_mpaeu_map_platform, docs_bio_mpa_mpaeu_scan_report_mpaeu_maps, docs_bio_mpa_mpaeu_scan_report_obis_maps_s3_bucket [EXTRACTED 1.00]
- **BMD marine BATs** — bmd_slack_marine_species_distribution_habitat_suitability, bmd_slack_temporal_trends_marine_biodiversity, bmd_slack_marine_habitat_diversity, bmd_slack_marine_edna [EXTRACTED 1.00]
- **BAT-SDM_MPAEU analysis flow** — src_bat_sdm_mpaeu_readme_cog_window_read_vsicurl, src_bat_sdm_mpaeu_readme_mask_bands, src_bat_sdm_mpaeu_readme_thresholds_p10_mtp_maxsss, src_bat_sdm_mpaeu_readme_area_of_interest_clip, src_bat_sdm_mpaeu_readme_gain_loss_stable_change [EXTRACTED 1.00]
- **PEMA eDNA processing flow (primers, QC/merge, derep, cluster, classify)** — src_bat_edna_pema_readme_cutadapt, src_bat_edna_pema_readme_fastp, src_bat_edna_pema_readme_vsearch_dereplication, src_bat_edna_pema_readme_swarm, src_bat_edna_pema_readme_oligoton_removal, src_bat_edna_pema_readme_crest4, src_bat_edna_pema_readme_rdpclassifier, src_bat_edna_pema_readme_tax_assigned_table [EXTRACTED 1.00]
- **In-Docker validation harness** — src_bat_edna_pema_readme_run_validation_sh, src_bat_edna_pema_tests_make_test_data, src_bat_edna_pema_readme_validate_outputs_py, src_bat_edna_pema_validation_validation_results, src_bat_edna_pema_readme_bmd_bat_edna_pema_image [EXTRACTED 1.00]
- **Marker-gene mock tests (12S/16S/18S/COI/ITS)** — src_bat_edna_pema_tests_configs_markers_12s_swarm_crest, src_bat_edna_pema_tests_configs_markers_12s_swarm_rdp, src_bat_edna_pema_tests_configs_markers_16s_swarm_crest, src_bat_edna_pema_tests_configs_markers_16s_vsearch_rdp, src_bat_edna_pema_tests_configs_markers_18s_swarm_crest, src_bat_edna_pema_tests_configs_markers_coi_swarm_crest, src_bat_edna_pema_tests_configs_markers_its_swarm_crest, src_bat_edna_pema_tests_configs_markers_its_vsearch_rdp, src_bat_edna_pema_validation_marker_mock_communities [INFERRED 0.95]
- **Barcelona SPA/BD species annexes as amended (IG.26/4 + IG.27/7)** — src_bat_eu_protected_marine_lists_raw_barcelona_spabd_protocol_publication942_spa_bd_protocol, src_bat_eu_protected_marine_lists_raw_barcelona_spabd_protocol_publication942_annex_ii_endangered_threatened, src_bat_eu_protected_marine_lists_raw_barcelona_spabd_protocol_publication942_annex_iii_exploitation_regulated, src_bat_eu_protected_marine_lists_raw_barcelona_decision_ig26_4_cop23_2023_amendments_annexes_ii_iii_2023, src_bat_eu_protected_marine_lists_raw_barcelona_decision_ig27_7_amendments_annexes_ii_iii_2025 [EXTRACTED 1.00]
- **Species name resolution pipeline** — src_bat_eu_protected_marine_lists_implementation_plan_parse_entry, src_bat_eu_protected_marine_lists_implementation_plan_resolve_listings, src_bat_eu_protected_marine_lists_implementation_plan_worms_client, src_bat_eu_protected_marine_lists_readme_fuzzy_match_similarity_gate, src_bat_eu_protected_marine_lists_implementation_plan_aliases, src_bat_eu_protected_marine_lists_readme_marine_filter, src_bat_eu_protected_marine_lists_implementation_plan_build_species [EXTRACTED 1.00]
- **Protected marine list sources merged into species CSV** — src_bat_eu_protected_marine_lists_readme_habitats_directive_92_43_eec, src_bat_eu_protected_marine_lists_readme_birds_directive_2009_147_ec, src_bat_eu_protected_marine_lists_raw_ospar_agreement_2008_06_list_current_ospar_list, src_bat_eu_protected_marine_lists_raw_barcelona_spabd_protocol_publication942_spa_bd_protocol, src_bat_eu_protected_marine_lists_raw_helcom_red_list_ii_species_2025_helcom_red_list_ii_species, src_bat_eu_protected_marine_lists_readme_regulation_eu_2019_1241_annex_i, src_bat_eu_protected_marine_lists_readme_eu_protected_marine_species_csv [EXTRACTED 1.00]
- **Map platform tab sections included by index.qmd** — src_bio_mpa_mpaeu_map_platform_main_index, src_bio_mpa_mpaeu_map_platform_main_quarto_components__species, src_bio_mpa_mpaeu_map_platform_main_quarto_components__thermal, src_bio_mpa_mpaeu_map_platform_main_quarto_components__habitat, src_bio_mpa_mpaeu_map_platform_main_quarto_components__diversity, src_bio_mpa_mpaeu_map_platform_main_quarto_components__atlas, src_bio_mpa_mpaeu_map_platform_main_quarto_components__modelinfo, src_bio_mpa_mpaeu_map_platform_main_quarto_components__footer [EXTRACTED 1.00]
- **Local model refit via obissdm env download from Bio-ORACLE** — src_bio_mpa_mpaeu_map_platform_main_scripts_fit_locally_model, src_bio_mpa_mpaeu_map_platform_main_scripts_fit_locally_model_get_env_data, src_bio_mpa_mpaeu_map_platform_main_scripts_fit_locally_model_bio_oracle, src_bio_mpa_mpaeu_map_platform_main_scripts_fit_locally_model_model_log_json, src_bio_mpa_mpaeu_map_platform_main_scripts_fit_locally_model_ssp_scenarios [EXTRACTED 1.00]
- **SDM output distribution channels** — src_bio_mpa_mpaeu_maps_main_readme_obis_maps_s3, src_bio_mpa_mpaeu_maps_main_readme_stac_catalogue, src_bio_mpa_mpaeu_maps_main_readme_mpaeu_map_plat_static, src_bio_mpa_mpaeu_maps_main_readme_zenodo_doi, src_bio_mpa_mpaeu_maps_main_readme_mpaeu_sdm_dataset [INFERRED 0.85]
- **Two-step Argo SDM pattern: download occurrences then run SDM** — src_example_bmd_bat_workflow_manifests_main_readme_argo_workflows, src_example_bmd_bat_workflow_manifests_main_sdm_terrestrial_workflow_download_occurrences, src_example_bmd_bat_workflow_manifests_main_sdm_terrestrial_workflow_run_sdm, src_example_bmd_freshwater_sdm_ias_ro_crate_workflow_download_occurences, src_example_bmd_freshwater_sdm_ias_ro_crate_workflow_run_sdm [INFERRED 0.85]
- **MPA Europe SDM pipeline p1-p5** — src_bio_mpa_mpaeu_sdm_main_readme_p1_prepare_wd, src_bio_mpa_mpaeu_sdm_main_readme_p2_download_data, src_bio_mpa_mpaeu_sdm_main_readme_p3_prepare_data, src_bio_mpa_mpaeu_sdm_main_readme_p4_model_distribution, src_bio_mpa_mpaeu_sdm_main_readme_p5_stack_habitats [EXTRACTED 1.00]
- **Annotated SDM example workflow steps** — src_example_bmd_sdmexample_sdm_example_sample_background, src_example_bmd_sdmexample_sdm_example_extract_predictors, src_example_bmd_sdmexample_sdm_example_select_predictors, src_example_bmd_sdmexample_sdm_example_tune_hyperparameters, src_example_bmd_sdmexample_sdm_example_fit_full_model, src_example_bmd_sdmexample_sdm_example_predict_model, src_example_bmd_sdmexample_sdm_example_attribute_changes [EXTRACTED 1.00]
- **PEMA v3 read-to-taxonomy processing flow** — src_bio_pema_readme_cutadapt, src_bio_pema_readme_fastp, src_bio_pema_readme_vsearch, src_bio_pema_readme_sequence_hashing, src_bio_pema_readme_swarm, src_bio_pema_readme_dada2, src_bio_pema_readme_oligoton_removal, src_bio_pema_readme_crest4, src_bio_pema_readme_rdpclassifier, src_bio_pema_readme_ncbi_datasets [EXTRACTED 1.00]
- **Interchangeable ASV/OTU clustering algorithms** — src_bio_pema_pema_clustering_algo, src_bio_pema_readme_swarm, src_bio_pema_readme_dada2, src_bio_pema_readme_vsearch [EXTRACTED 1.00]
- **Single-module test configs** — src_bio_pema_tests_readme, src_bio_pema_tests_configs_crest, src_bio_pema_tests_configs_fastp, src_bio_pema_tests_configs_swarm [EXTRACTED 1.00]
- **PEMA processing steps: primer removal, QC/merge, dereplication, clustering, taxonomy, NCBI mapping** — src_bio_pema_docs_index_cutadapt, src_bio_pema_docs_index_fastp, src_bio_pema_docs_index_vsearch, src_bio_pema_docs_index_swarm, src_bio_pema_docs_index_dada2, src_bio_pema_docs_index_crest4, src_bio_pema_docs_index_rdpclassifier, src_bio_pema_docs_index_ncbi_datasets [EXTRACTED 1.00]
- **PEMA-provided reference databases downloaded from Zenodo** — src_bio_pema_docs_running_12s_zenodo_pema_databases, src_bio_pema_docs_running_12s_rdp_12s_v200, src_bio_pema_docs_running_coi_midori, src_bio_pema_docs_running_its_unite2025 [EXTRACTED 1.00]
- **Two-step custom reference database training** — src_bio_pema_docs_training_crest_classifier_crest_db_training, src_bio_pema_docs_training_rdpclassifier_rdp_training, src_bio_pema_docs_training_crest_classifier_nds_taxonomy_file, src_bio_pema_docs_training_crest_classifier_make_new_crest_db, src_bio_pema_docs_index_crest4, src_bio_pema_docs_index_rdpclassifier [INFERRED 0.85]
- **PEMA read preprocessing chain (FASTQC to UCHIME)** — src_bio_pema_docs_public_pema_in_a_nutshell_fastqc, src_bio_pema_docs_public_pema_in_a_nutshell_cutadapt, src_bio_pema_docs_public_pema_in_a_nutshell_trimmomatic, src_bio_pema_docs_public_pema_in_a_nutshell_bayeshammer, src_bio_pema_docs_public_pema_in_a_nutshell_pandaseq, src_bio_pema_docs_public_pema_in_a_nutshell_obitools, src_bio_pema_docs_public_pema_in_a_nutshell_vsearch_uchime [EXTRACTED 1.00]
- **Reference tree build and phylogenetic placement flow** — src_bio_pema_docs_public_ref_tree_silva_132, src_bio_pema_docs_public_ref_tree_gappa_phat, src_bio_pema_docs_public_ref_tree_raxml_ng, src_bio_pema_docs_public_ref_tree_reference_tree, src_bio_pema_docs_public_ref_tree_papara, src_bio_pema_docs_public_ref_tree_epa_ng [EXTRACTED 1.00]
- **MPA Europe map platform UI evolution (2023-2025)** — src_bio_mpa_mpaeu_map_platform_main_readme_files_status_23nov23_screenshot, src_bio_mpa_mpaeu_map_platform_main_readme_files_status_14jun24_screenshot, src_bio_mpa_mpaeu_map_platform_main_readme_files_status_22oct25_screenshot [INFERRED 0.85]
- **PEMA analysis_directory input bundle** — src_bio_pema_docs_v2_2_running_general_analysis_directory, src_bio_pema_docs_v2_2_running_general_mydata, src_bio_pema_docs_v2_2_running_general_parameters_tsv, src_bio_pema_docs_v2_2_running_general_metadata_csv, src_bio_pema_docs_v2_2_running_general_phyloseq_in_pema_r, src_bio_pema_docs_v2_2_running_general_custom_ref_db [EXTRACTED 1.00]
- **PEMA output flow: pre-processing to final taxonomy table** — src_bio_pema_docs_v2_3_pema_output_preprocessing_output, src_bio_pema_docs_v2_3_pema_output_final_all_samples_fasta, src_bio_pema_docs_v2_3_pema_output_gene_dependent, src_bio_pema_docs_v2_3_pema_output_final_table_tsv [EXTRACTED 1.00]
- **PEMA OTU/ASV clustering options** — src_bio_pema_docs_v2_running_16_18s_vsearch, src_bio_pema_docs_v2_running_16_18s_swarm, src_bio_pema_docs_v2_running_coi_crop [INFERRED 0.85]

## Communities (242 total, 103 thin omitted)

### Community 0 - "Freshwater IAS SDM Script"
Cohesion: 0.02
Nodes (115): accuracy, aoi, aoi_proj, aoi_rast, aoi_subcIDs, aoi_vect, aoi_wkt, args (+107 more)

### Community 1 - "Bootstrap Carousel JS"
Cohesion: 0.05
Nodes (58): st, c(), e(), h(), o(), p(), r(), v() (+50 more)

### Community 2 - "Freshwater Env Preprocessing"
Cohesion: 0.02
Nodes (92): bio01_2041_2070, bio01_2071_2100, bio01_current, bio02_2041_2070, bio02_2071_2100, bio02_current, bio03_2041_2070, bio03_2071_2100 (+84 more)

### Community 3 - "STAC Catalog Generation"
Cohesion: 0.03
Nodes (76): asset_explanation, asset_file_type, asset_title, asset_type, base_file_path, catalog_output, com, div_ranges (+68 more)

### Community 4 - "PEMA eDNA BAT Wrapper"
Cohesion: 0.07
Nodes (52): apply_set(), as_bool(), build_config(), build_parser(), build_tax_table(), _classification(), _clean_id(), count_fastq_reads() (+44 more)

### Community 5 - "BMD BAT Portfolio"
Cohesion: 0.06
Nodes (65): BMD-Slack: freshwater and marine BAT list, Freshwater eDNA BAT, Freshwater habitat diversity and river network characteristics BAT, Freshwater species habitat suitability BAT, Marine eDNA BAT, Marine habitat diversity BAT (planned), Marine species distribution and habitat suitability BAT, Temporal trends in freshwater biodiversity BAT (+57 more)

### Community 6 - "SDM QC R Dependencies"
Cohesion: 0.06
Nodes (20): mp_standardize(), min_max_year(), per_cell(), outqc_env(), outqc_geo(), outqc_dist_tords(), to_rds(), outqc_dist_tozarr() (+12 more)

### Community 7 - "Bootstrap Core JS"
Cohesion: 0.08
Nodes (44): ae(), ce(), D(), de(), ee(), F(), getDataAttributes(), Gt() (+36 more)

### Community 8 - "eDNA BAT Pipeline Concepts"
Cohesion: 0.13
Nodes (47): bmd-bat-edna-pema Docker image, crest4 taxonomy classifier, crest4 database midori253darn, crest4 database mitofish, crest4 database silvamod138pr2, crest4 database unite2025 (PEMA Zenodo), cutadapt primer removal, DADA2 ASV denoising (+39 more)

### Community 9 - "Leaflet VectorGrid Bundle"
Cohesion: 0.06
Nodes (30): a(), c(), classifyRings(), d(), e(), f(), h(), l() (+22 more)

### Community 10 - "MPA SDM Analysis CLI"
Cohesion: 0.08
Nodes (29): AOI, _aoi_from_file(), aoi_mask(), build_parser(), build_urls(), change_stats(), configure_gdal_env(), detect_scale() (+21 more)

### Community 11 - "Bootstrap Tooltip JS"
Cohesion: 0.08
Nodes (4): gn, un, d(), Yi()

### Community 12 - "PEMA v3 Nextflow Pipeline"
Cohesion: 0.09
Nodes (44): PEMA CHANGELOG, EPA-ng phylogeny assignment and phyloseq (not in v3), GitHub Actions CI (lint and partial run), PEMA v2.x (BigDataScript), PEMA v3.0.0 Nextflow rewrite, PEMA reference databases on Zenodo (unite2025, 12S_v200, midori_1, midori_2), PEMA containers README, BioContainers images (quay.io) (+36 more)

### Community 13 - "Diversity Richness Postproc"
Cohesion: 0.04
Nodes (48): av_species, base_f, beta_div, bin_layers, bin_richness, blank_m, blank_raster, cells (+40 more)

### Community 14 - "OBIS Data Access R Deps"
Cohesion: 0.06
Nodes (11): gen_vsp(), get_env_data(), check_file_exist(), mp_get_ecoinfo(), mp_get_gbif(), mp_get_local(), save_fun(), mp_get_obis() (+3 more)

### Community 15 - "PEMA v2 Docs & Inputs"
Cohesion: 0.08
Nodes (43): Get PEMA (v2 docs), PEMA Docker Image (hariszaf/pema), PEMA Singularity Container, Basics for running PEMA, analysis_directory (mounted input dir), custom_ref_db folder, EnaData parameter, metadata.csv (+35 more)

### Community 16 - "Raster Processing R Deps"
Cohesion: 0.08
Nodes (12): retrieve(), outqc_get_base(), split_dataset(), proc_layers(), retrieve(), proc_layers(), proc_maps(), raw_processing() (+4 more)

### Community 17 - "eDNA Test Data Generator"
Cohesion: 0.10
Nodes (24): crest_lineages(), ensure_crest_db(), fasta(), iupac_rc(), iupac_regex(), marker_mock(), mock_coi(), mutate() (+16 more)

### Community 18 - "Terrestrial SDM RO-Crate"
Cohesion: 0.05
Nodes (41): all_species, background_points, climate_current, climate_future, download_cmd, extrapolation, extrapolation_nt1, file_id (+33 more)

### Community 19 - "Model Eval & Plot R Deps"
Cohesion: 0.10
Nodes (9): build_catalogue(), mp_prepare_data(), print.sdm_dat(), model_sp(), pred_save(), fit_model_vsp(), fit_parallel(), model_species_esm() (+1 more)

### Community 20 - "Protected Lists Plan & Rules"
Cohesion: 0.10
Nodes (33): IMPLEMENTATION_PLAN.md (EU protected marine lists), ALIASES (flagged name corrections), build_species, EUROPEAN_LOCALITY regex, gbif_for() GBIF matcher, INFRA_NOT_MARINE exclusion (Saimaa ringed seal), parse_entry name parser, post_habitat.R (biogenic_groups, MPA Europe) (+25 more)

### Community 21 - "Map Platform Reactive Maps"
Cohesion: 0.05
Nodes (35): alt_palette, atlas_styles, atlas_values, avmasks, bands_list, binary_palette, binary_palette_alt, boot (+27 more)

### Community 22 - "CREST DB Builder"
Cohesion: 0.08
Nodes (5): AccessionTSV, MapFile, NamesFile, OutputFile, TreeFile

### Community 23 - "SDM BAT Unit Tests"
Cohesion: 0.11
Nodes (24): _authalic_q(), cell_area_km2(), main(), parse_args(), test_s3_current_and_future(), test_s3_unknown_taxon(), _run(), test_bad_cli_choice_exits() (+16 more)

### Community 25 - "Real-Species Pre-tests"
Cohesion: 0.06
Nodes (30): back, base, bath_mask, curr, dates, depth_env, depth_lim, depth_sp (+22 more)

### Community 26 - "PEMA In-a-Nutshell Figure"
Cohesion: 0.07
Nodes (35): Stage 2: ASV inference / OTU clustering, BayesHammer, PEMA images on Docker and Singularity, CREST (alignment-based, 16S/18S/ITS), CROP (Bayesian clustering, COI OTUs), cutadapt (ITS lengths and primers), EPA-NG (phylogenetic placement, 16S), FASTQC (+27 more)

### Community 27 - "Map Platform Server Start"
Cohesion: 0.06
Nodes (24): atlas_data, av_div_groups, available_ids, cit_general_ds, cit_species_ds, classes, common_names, div_sp_list (+16 more)

### Community 28 - "Biogenic Habitat Postproc"
Cohesion: 0.06
Nodes (30): av_species, base_f, bin_layers, bin_richness, biogenic_groups, cont_richness, decade, group_points (+22 more)

### Community 29 - "Freshwater SDM Download"
Cohesion: 0.06
Nodes (28): args, args_list, aws_access_key_id, aws_secret_access_key, aws_session_token, bucket, eu_subc_local_tif, eu_subc_tif_https (+20 more)

### Community 30 - "Parquet/DuckDB Data Layer"
Cohesion: 0.07
Nodes (20): cells, con, gbif_keys, id_batches, species, species_list, species_list_final, species_list_or (+12 more)

### Community 31 - "Map Platform Pre-render"
Cohesion: 0.06
Nodes (28): all_sp_data, common_names, final_common, force, h3_list, iho_h3, iho_seas, iho_seas_path (+20 more)

### Community 32 - "COG Optimisation & Filters"
Cohesion: 0.09
Nodes (18): cogeo_optim_alt(), filter_opts(), filter_opts_thermal(), gen_configuration(), get_conf(), get_envofgroup(), get_listbygroup(), cogeo_optim() (+10 more)

### Community 33 - "OBIS vs GBIF Analysis"
Cohesion: 0.08
Nodes (22): both_lists, breaks, counts_full, counts_obis, gbif_list, not_gbif, not_obis, not_obis_phylum (+14 more)

### Community 34 - "DADA2 Denoising Script"
Cohesion: 0.07
Nodes (24): args, chimera_method, dadaFs, dadaRs, empty, errF, errR, fnFs (+16 more)

### Community 35 - "ESM Model Fitting"
Cohesion: 0.07
Nodes (23): algo_opts, algos, assess_bias, depth_buffer, destroy_storr, esm_to_do, limit_by_depth, max_mem (+15 more)

### Community 36 - "Parallel Futures Helpers"
Cohesion: 0.08
Nodes (5): occurrence_gbif(), occurrence_gbif_db(), check_folder_size(), download_data(), get_gbif_keys()

### Community 37 - "Protected Lists Builders"
Cohesion: 0.15
Nodes (18): build_habitats(), keys_for(), L(), load_barcelona(), load_barcelona_habitats(), load_bd(), load_eu1241(), load_eunis() (+10 more)

### Community 38 - "MPA Europe Model Fitting"
Cohesion: 0.08
Nodes (22): algo_opts, algos, assess_bias, depth_buffer, destroy_storr, limit_by_depth, max_mem, n_cores (+14 more)

### Community 40 - "Spatial Blocking & CV"
Cohesion: 0.10
Nodes (4): get_block_grid(), manual_block(), mp_prepare_blocks(), biasgrid_tg_kd()

### Community 41 - "Species Modelling Components"
Cohesion: 0.12
Nodes (10): get_masked(), get_thermrange(), pmod(), check_model(), bootstrap_model(), bootstrap_sp(), fix_boot_json(), predict_bootstrap() (+2 more)

### Community 42 - "Contextual Info Panel"
Cohesion: 0.08
Nodes (24): areas, atlas_values, context_file, continfo, files_atlas, hab_eez, hab_sel_species, limits (+16 more)

### Community 43 - "Zonation Layer Prep"
Cohesion: 0.09
Nodes (17): base_file, global_mask, max_mem, n_cores, out_folder, parallel, post_grid, proc_result (+9 more)

### Community 44 - "Species Name Matching"
Cohesion: 0.12
Nodes (17): build_species(), choose(), score(), english_vernacular(), group_of(), in_european_waters(), is_marine(), match_names() (+9 more)

### Community 45 - "vanAI-seagrass_mapping cluster"
Cohesion: 0.14
Nodes (12): calculate_seagrass_area(), classify_image(), create_training_polygons(), download_sentinel2(), extract_training_pixels(), find_sentinel_tiff(), main(), read_sentinel_image() (+4 more)

### Community 46 - "downloads cluster"
Cohesion: 0.09
Nodes (19): addr, all_files, basepath, batch_ids, dest_files, directories, download_result, downloadFiles (+11 more)

### Community 47 - "otu_contingency_table cluster"
Cohesion: 0.16
Nodes (13): str2bool(), find_id_column(), load_and_merge(), main(), parse_args(), clean_id(), main(), parse_args() (+5 more)

### Community 48 - "sdm_modules cluster"
Cohesion: 0.18
Nodes (10): sdm_fit(), sdm_module_brt(), sdm_module_esm(), sdm_module_gam(), sdm_module_glm(), sdm_module_maxent(), sdm_module_rf(), sdm_module_xgboost() (+2 more)

### Community 49 - "cog_leaflet cluster"
Cohesion: 0.10
Nodes (14): base_url, brks, image_url, js_scale, max_scale, min_scale, myCustomJSFunc, pal (+6 more)

### Community 50 - "model_monitor cluster"
Cohesion: 0.10
Nodes (18): all, all_read, failed, good, i, low, outacro, runing (+10 more)

### Community 51 - "activate cluster"
Cohesion: 0.12
Nodes (17): ansify(), cfg, diagnostics, elapsed, enabled, heredoc(), libpath, prefix (+9 more)

### Community 53 - "get_add_env_data cluster"
Cohesion: 0.10
Nodes (20): all_siconc, base, base_file, coast, coast_agg, coast_dist, coast_mask, distestuary_mean (+12 more)

### Community 54 - "vanAI-species_habitat_suitability_model cluster"
Cohesion: 0.22
Nodes (13): add_predictors(), calculate_variable_importance(), create_geodataframe(), create_prediction_grid(), download_gbif_occurrences(), estimate_habitat_area(), generate_background_points(), main() (+5 more)

### Community 55 - "post_bootstrap cluster"
Cohesion: 0.10
Nodes (17): acro, boot_mode, done_boot_codes, fit_size, max_mem, max_retry, n_cores, p (+9 more)

### Community 56 - "get_env_data cluster"
Cohesion: 0.10
Nodes (14): base, datasets, edit_r, future_scenarios, new_names, time_steps, to_remove, to_rename (+6 more)

### Community 57 - "sdm_addons cluster"
Cohesion: 0.12
Nodes (8): signature(object = "sdm_result"), predict(), ensemble_eval(), ensemble_models(), ensemble_respcurves(), plot.sdm_respcur(), resp_curves(), variable_importance_esm()

### Community 59 - "crest_training_files cluster"
Cohesion: 0.18
Nodes (6): main(), fail(), main(), parse_args(), read_fasta(), read_taxonomy()

### Community 60 - "quarto cluster"
Cohesion: 0.16
Nodes (12): findAndActivateCategories(), findSelectorsToSyncByLanguage(), getMeta(), getTabSettings(), offsetAbsoluteUrl(), offsetRelativeUrl(), sectionChanged, setTabSettings() (+4 more)

### Community 61 - "pre_tests_gen_vsp cluster"
Cohesion: 0.11
Nodes (16): bias_layer, curr, env_vars, exp_starea, future_list, future_list_2, gaus_rast, layers_1 (+8 more)

### Community 62 - "check_gbif_species cluster"
Cohesion: 0.11
Nodes (16): block_list, blocks, counts, counts_list, grid, marine, marine_list, marine_list_final (+8 more)

### Community 63 - "mapreactive_functions cluster"
Cohesion: 0.12
Nodes (7): add_atlas_layer(), clean_proxy(), extract_div(), extract_hab(), extract_sp(), previous_state, state_debug()

### Community 64 - "get_species_data cluster"
Cohesion: 0.11
Nodes (17): acipenseridae, all_sp, alosa, cetaceans, cetaceans_acc, gbif_names, missing_det, new_names (+9 more)

### Community 65 - "validate_outputs cluster"
Cohesion: 0.21
Nodes (7): extract_raster_values(), fake_bucket(), _write_tif(), check(), geod_row_areas(), independent(), validate()

### Community 66 - "README cluster"
Cohesion: 0.18
Nodes (11): pre-render.R / post-render.R hooks, Model validation phase, Citation: OBIS (2024) Species distribution dashboard for MPA Europe, doi:10.5281/zenodo.14524781, README.md (map platform), app_bundle.zip (pre-render output), MPA Europe maps platform, MPA Europe project, OBIS (Ocean Biodiversity Information System) (+3 more)

### Community 67 - "post_gen_ds_list cluster"
Cohesion: 0.12
Nodes (15): cur_date, final_context, final_context_simp, final_list, gbif_ds, gbif_ds_context, gbif_keys, gbif_list (+7 more)

### Community 68 - "sdm_example cluster"
Cohesion: 0.18
Nodes (10): SDMExample raster data download note, raster_data Google Drive folder, BMD SDMExample README, Google Colab version of SDM example, SDM Example (annotated R workflow), CHELSA 19 bioclimatic variables, ExDet extrapolation detection (Mesgaran et al. 2014), fastshap (SHAP values) (+2 more)

### Community 69 - "pre_tests_vsp cluster"
Cohesion: 0.13
Nodes (9): combinations, env_vars, lf, n_workers, outfolder, result, results, species (+1 more)

### Community 70 - "pre_tests_gen_gaussian cluster"
Cohesion: 0.12
Nodes (11): boundary, curr, gaus_rast, matern_fine, mesh_fine, true_field, true_q, true_range (+3 more)

### Community 71 - "README cluster 2"
Cohesion: 0.17
Nodes (14): mpaeu_msdm README, MPA Europe documentation (iobis.github.io/mpaeu_docs), mpaeu_sdm README, MPAEU results AWS S3 bucket, Bio-ORACLE environmental data, model_subset.R (model a subset of species), p1_prepare_wd.R (install requirements, check folders), p2_download_data.R (download data) (+6 more)

### Community 72 - "index cluster"
Cohesion: 0.19
Nodes (16): clustering_algo parameter (swarm/dada2/vsearch), SHA1 sequence hashing of unique sequences, PEMA at Microbiome Data Analyses Workshop post, Microbiome Data Analyses Workshop, cutadapt, DADA2, fastp, 16S/18S rRNA marker (+8 more)

### Community 74 - "download_handlers_species cluster"
Cohesion: 0.30
Nodes (5): report_download_modal(), species_code_download(), species_download_modal(), filterSpeciesModal(), filterThermalModal()

### Community 75 - "activate cluster 2"
Cohesion: 0.14
Nodes (14): renv_bootstrap_hash_text(), renv_bootstrap_library_root(), renv_bootstrap_library_root_impl(), renv_bootstrap_library_root_name(), renv_bootstrap_path_absolute(), renv_bootstrap_paths_renv(), renv_bootstrap_profile_get(), renv_bootstrap_profile_load() (+6 more)

### Community 76 - "export_eunis_crosswalk cluster"
Cohesion: 0.13
Nodes (14): a, b, ct, cw, d, e, fr, h (+6 more)

### Community 78 - "status_14jun24 cluster"
Cohesion: 0.21
Nodes (15): Leaflet interactive map with drawing tools, MAXENT SDM algorithm, Model metrics table (mean of 5 folds, AUC), Pachygrapsus marmoratus (AphiaID 107455), Response curves panel (environmental predictors), MPA Europe map platform status screenshot (14 Jun 2024), Species distribution model viewer (map + species panel), Ensemble SDM model (+7 more)

### Community 79 - "activate cluster 3"
Cohesion: 0.15
Nodes (15): bootstrap(), catf(), header(), renv_bootstrap_cache_version(), renv_bootstrap_cache_version_previous(), renv_bootstrap_download(), renv_bootstrap_download_tarball(), renv_bootstrap_find() (+7 more)

### Community 80 - "rdp_training_files cluster"
Cohesion: 0.25
Nodes (8): clean(), fail(), main(), parse_args(), read_taxonomy(), resolve_duplicates(), write_sequences(), write_taxonomy()

### Community 81 - "rasterize-euseamap cluster"
Cohesion: 0.14
Nodes (12): all_list, euseamap, extent_eusea, features_list, frac, frac_all, frac_all_max, frac_crop (+4 more)

### Community 83 - "extrainfo cluster"
Cohesion: 0.14
Nodes (13): bias, cl, cl_mess, k, l, mess, model_log, shape (+5 more)

### Community 85 - "get_habitat_information cluster"
Cohesion: 0.14
Nodes (13): done, f, fam_i, families, family_info, g, gen_i, genus (+5 more)

### Community 86 - "prepare_envdata cluster"
Cohesion: 0.14
Nodes (13): all_results, check_res, clip_area, depth_env, env_layers, groups, mask_area, nams (+5 more)

### Community 87 - "sdm_addons cluster 2"
Cohesion: 0.24
Nodes (5): print.sdm_esm_result(), print.sdm_mult_result(), print.sdm_options(), print.sdm_result(), summary.sdm_result()

### Community 88 - "outqc_get_info cluster"
Cohesion: 0.17
Nodes (4): gen_quarto_report(), outqc_query_distances(), extract_dist(), extract_from_zarr()

### Community 89 - "sdm_modules cluster 2"
Cohesion: 0.18
Nodes (4): model_bootstrap(), sdm_module_lasso(), sdm_module_lgbm(), fit_rf()

### Community 90 - "check_obis_species cluster"
Cohesion: 0.15
Nodes (11): breaks, dat, final_list, grid, info, is_ext, sp_list, st (+3 more)

### Community 92 - "NEWS cluster"
Cohesion: 0.18
Nodes (13): mpaeu_msdm LICENSE (MIT), MIT License, obissdm NEWS, obissdm quality control structure, obissdm tuning and model fitting modules, OBIS (Ocean Biodiversity Information System), obissdm R package, EMODnet 2023 conference analysis README (+5 more)

### Community 93 - "workflow cluster"
Cohesion: 0.23
Nodes (13): GBIF, Freshwater SDM docker-compose, ghcr.io/lenipe/freshwater-sdm image, r_gbif compose service, r_sdm compose service, Freshwater SDM IAS README, Habitat suitability raster outputs, presence_subcatchments.csv (occurrences deduplicated in subcatchments) (+5 more)

### Community 94 - "training_crest_classifier cluster"
Cohesion: 0.19
Nodes (13): Train CREST with any Silva version post, SILVA database, crest4, 12S rRNA marker, 12S analysis, MitoFish crest4 database, silvamod138pr2 crest4 database (SILVA 138 + PR2), ssuome crest4 SSU database (+5 more)

### Community 95 - "model_thermal cluster"
Cohesion: 0.17
Nodes (8): alt_kde(), mem_frac, model_acro, output_format, parallel_workers, results, results_folder, tg_species

### Community 96 - "sdm_tools cluster"
Cohesion: 0.17
Nodes (4): as_cell(), plot_leaflet(), save_log(), view_log()

### Community 97 - "masks_fix cluster"
Cohesion: 0.17
Nodes (9): all_masks, base, r, r_base, result, classified, mins, test_r (+1 more)

### Community 98 - "tabcontexts cluster"
Cohesion: 0.17
Nodes (11): context_file, context_tags, data_sources, evalinfo, modinfo, neval, nrec, selinf (+3 more)

### Community 99 - "index cluster 2"
Cohesion: 0.18
Nodes (9): quarto_test.qmd (draft), shiny_busy() (draft), index.qmd (map platform), mainMap leaflet output, shiny_busy(), Split map viewer (sideSelect), Diversity tab (diversitySelect, diversityGroup, threshold, mode), Habitat tab (habitatSelect, habitatBin, habitatBinaryFull) (+1 more)

### Community 100 - "_species cluster"
Cohesion: 0.18
Nodes (5): Atlas tab (atlasSelector, atlasLayerStyle), downloadDataSpecies action, runModelSpecies action (fit locally), Species tab (speciesSelect, modelSelect, scenarioSelect, periodSelect), Thermal range tab (speciesSelectThermal, scenario/period)

### Community 101 - "training_rdpclassifier cluster"
Cohesion: 0.21
Nodes (12): classifier parameter (crest/rdp), COI marker, RDPClassifier, 12S_v200 PEMA-trained RDP database, Zenodo PEMA reference databases record, COI analysis, MIDORI reference (midori_1 / midori_2) for RDPClassifier, unite2025 crest4 database (UNITE) (+4 more)

### Community 102 - "post_restrict cluster"
Cohesion: 0.18
Nodes (9): good_models, model_acro, models, out_rast, outf, results_folder, scenarios, species (+1 more)

### Community 103 - "activate cluster 4"
Cohesion: 0.22
Nodes (10): renv_bootstrap_download_augment(), renv_bootstrap_download_cran_archive(), renv_bootstrap_download_cran_latest(), renv_bootstrap_download_cran_latest_find(), renv_bootstrap_download_custom_headers(), renv_bootstrap_download_github(), renv_bootstrap_download_impl(), renv_bootstrap_git_extract_sha1_tar() (+2 more)

### Community 104 - "README cluster 3"
Cohesion: 0.20
Nodes (11): model_fit.R / model_fit_esm.R (model fit and prediction), post_bootstrap.R (bootstrap models), post_div_richness.R (diversity metrics), post_generate_stac.R (STAC catalogue), post_habitat.R (biogenic habitat layers, SSDM), post_prep_layers_zonation.R (Zonation layers), prepare_env_data.R, sdm_conf.yml (MPAEU SDM config) (+3 more)

### Community 105 - "index cluster 3"
Cohesion: 0.18
Nodes (11): PEMA docs Jekyll config, Haris Zafeiropoulos (author), DNAQUANET 2021 conference, PEMA at DNAQUANET 2021 post, PEMA new architecture post, PEMA documentation home, Zafeiropoulos et al. 2020, PEMA, GigaScience 9(3):giaa022, PEMA v2.x (BigDataScript, Docker/Singularity image) (+3 more)

### Community 106 - "model_subset cluster"
Cohesion: 0.20
Nodes (7): outacro, outfolder, sel_species, spf, spl, wwf_1, wwf_2

### Community 107 - "general_functions cluster"
Cohesion: 0.22
Nodes (4): add_obis_basemap(), citation_mod(), evaluation_modal(), s3_exists()

### Community 108 - "barcelona_decision_IG24-7_COP21_2019 cluster"
Cohesion: 0.24
Nodes (9): build_habitats, KEY_OVERRIDES key species, Barcelona Decision IG.24/7 (COP 21, 2019), Classification of Benthic Marine Habitat Types for the Mediterranean (Annex VI), Reference List of Marine and Coastal Habitat Types in the Mediterranean (Annex VII), Updated Classification of Benthic Marine Habitat Types for the Mediterranean (SPA/RAC 2019), HELCOM HUB habitat classification codes, HELCOM Red List II biotopes/habitats/biotope complexes (Annexes 1-3: benthic, pelagic, biotope complexes) (+1 more)

### Community 109 - "ospar_agreement_2008-06_list_current cluster"
Cohesion: 0.22
Nodes (8): Superseded OSPAR 2008-6 List (2014 text), HELCOM Red List II habitats, biotopes and biotope complexes (BSEP 206, 2025), HELCOM Red List II species (BSEP 205, 2025), HELCOM Red List II species 2024 assessment (Annexes 1-5: macrophytes, fish, benthic invertebrates, seabirds, marine mammals), OSPAR Agreement 2008-06 List of Threatened and/or Declining Species and Habitats (current), OSPAR Convention Annex V (ecosystems and biodiversity), OSPAR List of Threatened and/or Declining Species and Habitats, Texel/Faial criteria

### Community 110 - "barcelona_spabd_protocol_publication942 cluster"
Cohesion: 0.27
Nodes (10): Barcelona Decision IG.26/4 (COP 23, 2023), Amendments to SPA/BD Annexes II and III (2023), Barcelona Decision IG.27/7 (COP 24, 2025), Amendments to SPA/BD Annexes II and III (2025), Common Criteria for proposing amendments to Annexes II and III, SPA/BD Protocol text (publication 942), SPA/BD Annex I (common criteria for SPAMI selection), SPA/BD Annex II (endangered or threatened species) (+2 more)

### Community 111 - "README cluster 4"
Cohesion: 0.36
Nodes (10): index.qmd (mpaeu_maps), README.md (mpaeu_maps), mpaeu_docs documentation, Static maps platform (mpaeu_map_plat_static), iobis/mpaeu_msdm (obissdm), iobis/mpaeu_sdm pipeline, MPA Europe SDM dataset (12,039 species, 6 biogenic habitats), obis-maps S3 bucket (+2 more)

### Community 112 - "2.running_general cluster"
Cohesion: 0.27
Nodes (9): Container engine (Docker, Singularity/Apptainer, Podman), Get PEMA, Basics for running PEMA, Nextflow -resume, Paired-end fastq sample naming (1/2, R1/R2), Running on HPC, SLURM scheduler / Nextflow executors, Nextflow (+1 more)

### Community 113 - "2021-12-04-PEMA-v.2.1.4-released cluster"
Cohesion: 0.20
Nodes (10): Sanity check (run_sanity_check.sh), 12S Vertebrate Classifier v2.0.0-ref, ARMS-MBON project (ASSEMBLE Plus), PEMA v2.1.4 release post, ncbi-taxonomist, PR2 database, NCBI Datasets, Mapping to NCBI Taxonomy (+2 more)

### Community 114 - "run_sanity_check cluster"
Cohesion: 0.27
Nodes (9): check_outputs(), CLASSIFIER, CLUSTERING, DATABASE, make_params(), MARKER, READS, run_sanity_check.sh script (+1 more)

### Community 115 - "remove_oligotons cluster"
Cohesion: 0.44
Nodes (6): fasta_iter(), main(), new_filename(), parse_args(), run_swarm(), run_vsearch()

### Community 116 - "mapreactive_functions cluster 2"
Cohesion: 0.25
Nodes (4): gen_context_boxes(), add_layer_div(), add_layer_hab(), add_layer_sp()

### Community 117 - "bmd_functions cluster 2"
Cohesion: 0.22
Nodes (4): clean_gbif_data(), fit_maxent(), remove_duplicates_per_cell(), select_uncorrelated_features()

### Community 119 - "generate_figures_emodnet cluster"
Cohesion: 0.22
Nodes (6): both_lists, dat, gbif_list, not_gbif, not_obis, obis_list

### Community 120 - "selectinfo cluster"
Cohesion: 0.22
Nodes (8): available_models, context_param, db_info, model_inuse, names_options, priority, sel_obj, select_params

### Community 121 - "tabactions cluster"
Cohesion: 0.22
Nodes (8): active_tab, atlas_active, atlas_message, atlas_modal_shown, base_list, base_list_mod, input_state, title_state

### Community 123 - "rdp_tax_table cluster"
Cohesion: 0.33
Nodes (5): clean_name(), load_assignments(), main(), parse_args(), rdp_taxonomy()

### Community 124 - "README cluster 5"
Cohesion: 0.31
Nodes (9): BAT workflow manifests README, Argo Workflows engine, Argo exit handler (argo-connector), FAIR-workflow-platform-argo-connector, ro-crate-metadata.json workflow metadata, sdm-terrestrial Argo workflow, download-occurrences step (01_download.R), taimurhk/gbif-maxent:v5 image (+1 more)

### Community 126 - "download_aws_model cluster"
Cohesion: 0.25
Nodes (5): bucket, output_folder, s3_folder, s3_objects, species

### Community 127 - "bmd_functions cluster 3"
Cohesion: 0.32
Nodes (3): attribution_df(), extrapolation_exdet(), tune_model()

### Community 128 - "activate cluster 5"
Cohesion: 0.25
Nodes (7): renv_bootstrap_repos_lockfile(), renv_json_read(), renv_json_read_default(), renv_json_read_envir(), renv_json_read_jsonlite(), renv_json_read_patterns(), renv_json_read_remap()

### Community 130 - "activate cluster 6"
Cohesion: 0.25
Nodes (7): renv_bootstrap_platform_os(), renv_bootstrap_platform_os_via_os_release(), renv_bootstrap_platform_os_via_redhat_release(), renv_bootstrap_platform_prefix(), renv_bootstrap_platform_prefix_auto(), renv_bootstrap_platform_prefix_default(), renv_bootstrap_platform_prefix_impl()

### Community 131 - "extrainfomaps cluster"
Cohesion: 0.25
Nodes (7): continfo_leaf, coords, p, vals, vect_obj, vsi_file, wkt

### Community 133 - "requirements cluster"
Cohesion: 0.25
Nodes (6): bioc_packages, git_packages, git_packages_source, is_polar_inst, req_packages, special_packages

### Community 134 - "ncbi_taxonomy_table cluster"
Cohesion: 0.39
Nodes (6): clean_tax(), get_ncbi_filtered_tax(), last_taxon(), longest_common_prefix(), pick_best_taxonomy(), taxonomy_similarity()

### Community 137 - "post_tools cluster"
Cohesion: 0.29
Nodes (4): deband(), find_file(), parquet_to(), recent_file()

### Community 138 - "server copy cluster"
Cohesion: 0.33
Nodes (3): button_fullscreen(), dirty_js(), icons

### Community 139 - "build_lists cluster"
Cohesion: 0.38
Nodes (5): add(), gbif(), gbif_for(), _gbif_match_v1(), _gbif_match_v2()

### Community 140 - "run_all_scenarios cluster"
Cohesion: 0.29
Nodes (6): AOIS, MSYS_NO_PATHCONV, run_all_scenarios.sh script, BAT-SDM_MPAEU validation record, Test taxon AphiaID 151324, tests/validate_outputs.py

### Community 144 - "fit_locally_model cluster"
Cohesion: 0.47
Nodes (5): Bio-ORACLE environmental layers, obissdm::get_env_data(), mpaeu_sdm model_fit.R / model_species.R, obissdm (iobis/mpaeu_msdm), SSP future scenarios (ssp126-ssp585) and dec50/dec100 periods

### Community 145 - "3.pema_output cluster"
Cohesion: 0.33
Nodes (6): min_oligotons abundance filter, pema.yaml parameters file, asvs_contingency_table.tsv, PEMA output, otus_contingency_table.tsv, tax_assigned_table.tsv (final ASV/OTU table with taxonomy)

### Community 147 - "activate cluster 7"
Cohesion: 0.50
Nodes (4): renv_bootstrap_exec(), renv_bootstrap_load(), renv_bootstrap_run(), renv_bootstrap_run_impl()

### Community 148 - "save_reduced_tif cluster"
Cohesion: 0.40
Nodes (4): nam, outf, r, r_temp

### Community 153 - "post_div_richness cluster"
Cohesion: 0.50
Nodes (3): name_and_save(), save_raster(), save_raster()

### Community 155 - "run_validation cluster"
Cohesion: 0.67
Nodes (3): MSYS_NO_PATHCONV, run(), run_validation.sh script

### Community 156 - "run_validation cluster 2"
Cohesion: 0.67
Nodes (3): MSYS_NO_PATHCONV, run(), run_validation.sh script

### Community 157 - "dataloaders cluster"
Cohesion: 0.50
Nodes (3): habitatpts, speciespts, threshold_table

### Community 158 - "plotly_fullscreen cluster"
Cohesion: 0.67
Nodes (3): button_fullscreen(), dirty_js(), icons

### Community 159 - "post-render cluster"
Cohesion: 0.50
Nodes (3): htmlf, log_file, tr_line

### Community 160 - "requirements cluster 2"
Cohesion: 0.50
Nodes (3): git_packages, git_packages_source, req_packages

### Community 162 - "README cluster 6"
Cohesion: 0.67
Nodes (4): Rasterized EUSeaMap 2025 README, EUNIS habitat classification (EUNIScomb / EUNIS2019C), EUSeaMap 2023 (EMODnet seabed habitat map), rasterize-euseamap.R (0.05 deg majority-cover rasterization)

### Community 172 - "environment cluster"
Cohesion: 0.67
Nodes (3): PEMA runtime environment.yml, vre-bio-pema conda environment, PEMA runtime requirements.txt

### Community 173 - "env.data.preprocessing cluster"
Cohesion: 0.67
Nodes (3): list_hydro_tiles(), process_hydro_variable(), process_strahler()

## Knowledge Gaps
- **102 isolated node(s):** `MSYS_NO_PATHCONV`, `AOIS`, `MSYS_NO_PATHCONV`, `MSYS_NO_PATHCONV`, `READS` (+97 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1807 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **103 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `retrieve()` connect `Raster Processing R Deps` to `map_output_model cluster`, `SDM QC R Dependencies`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **What connects `MSYS_NO_PATHCONV`, `AOIS`, `MSYS_NO_PATHCONV` to the rest of the system?**
  _102 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Freshwater IAS SDM Script` be split into smaller, more focused modules?**
  _Cohesion score 0.017094017094017096 - nodes in this community are weakly interconnected._
- **Why does `Model log JSON (taxonid=..._what=log.json)` connect `map_output_model cluster` to `fit_locally_model cluster`?**
  _High betweenness centrality (0.020) - this node is a cross-community bridge._
- **Should `Bootstrap Carousel JS` be split into smaller, more focused modules?**
  _Cohesion score 0.05153576582148011 - nodes in this community are weakly interconnected._
- **Should `Freshwater Env Preprocessing` be split into smaller, more focused modules?**
  _Cohesion score 0.02040816326530612 - nodes in this community are weakly interconnected._
- **Should `STAC Catalog Generation` be split into smaller, more focused modules?**
  _Cohesion score 0.02564102564102564 - nodes in this community are weakly interconnected._