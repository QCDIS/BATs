# pema_edna test validation

**ALL CHECKS PASSED**

### 16S real data, Swarm + RDP

Run: `16S_swarm_rdp` - 16S, swarm, rdp, 281.1 s

| sample | merged reads | unique amplicons | reads in ASVs/OTUs |
|---|---|---|---|
| S1 | 14909 | 13809 | 4580 |
| S2 | 14718 | 13641 | 4743 |

| check | result | detail |
|---|---|---|
| 16S real data, Swarm + RDP: clusters_not_empty | PASS | built-in consistency check (run_summary.json) |
| 16S real data, Swarm + RDP: representatives_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 16S real data, Swarm + RDP: taxonomy_rows_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 16S real data, Swarm + RDP: taxonomy_counts_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 16S real data, Swarm + RDP: cluster_total_matches_clustering_output | PASS | built-in consistency check (run_summary.json) |
| 16S real data, Swarm + RDP: amplicon_table_matches_merged_reads | PASS | built-in consistency check (run_summary.json) |
| 16S real data, Swarm + RDP: cluster_counts_not_above_merged_reads | PASS | built-in consistency check (run_summary.json) |
| 16S real data, Swarm + RDP: tax_assigned_table exists | PASS | rdp_assignment/tax_assigned_table.tsv |
| 16S real data, Swarm + RDP: ASVs/OTUs > 0 | PASS | 269 clusters, 9323 reads |
| 16S real data, Swarm + RDP: taxonomy assigned | PASS | 269/269 clusters, 9323/9323 reads (100.0 %) |
| 16S: amplicons found in PEMA's hash_all_samples (tests/data/swarm/all_samples.fa) | PASS | 26528/26544 amplicons (99.94 %), 99.95 % of the reads; abundance <= PEMA's multi-sample total for 26527/26528; PEMA file: 57325 amplicons, 67855 reads (more samples) |
| 16S: amplicon names are SHA1 of their sequence | PASS | first 2000 amplicons |
| 16S: reads classified as Bacteria/Archaea | PASS | 9323/9323; top phyla: Bacteroidetes (3418), Proteobacteria (2123), Bacteria (1798), Cyanobacteria/Chloroplast (1147), Acidobacteria (143), Planctomycetes (129) |
| 16S: NCBI Taxonomy mapping | PASS | 248/269 ASVs got an NCBI taxid |

### COI mock, Swarm + crest4

Run: `COI_mock_swarm_crest` - COI, swarm, crest, 12.6 s

| sample | merged reads | unique amplicons | reads in ASVs/OTUs |
|---|---|---|---|
| A | 9959 | 4944 | 9787 |
| B | 9857 | 5038 | 9669 |

| check | result | detail |
|---|---|---|
| COI mock, Swarm + crest4: clusters_not_empty | PASS | built-in consistency check (run_summary.json) |
| COI mock, Swarm + crest4: representatives_match_clusters | PASS | built-in consistency check (run_summary.json) |
| COI mock, Swarm + crest4: taxonomy_rows_match_clusters | PASS | built-in consistency check (run_summary.json) |
| COI mock, Swarm + crest4: taxonomy_counts_match_clusters | PASS | built-in consistency check (run_summary.json) |
| COI mock, Swarm + crest4: cluster_total_matches_clustering_output | PASS | built-in consistency check (run_summary.json) |
| COI mock, Swarm + crest4: amplicon_table_matches_merged_reads | PASS | built-in consistency check (run_summary.json) |
| COI mock, Swarm + crest4: cluster_counts_not_above_merged_reads | PASS | built-in consistency check (run_summary.json) |
| COI mock, Swarm + crest4: tax_assigned_table exists | PASS | crest_assignment/tax_assigned_table.tsv |
| COI mock, Swarm + crest4: ASVs/OTUs > 0 | PASS | 12 clusters, 19456 reads |
| COI mock, Swarm + crest4: taxonomy assigned | PASS | 12/12 clusters, 19456/19456 reads (100.0 %) |

| species | expected A / B | found A / B | clusters | representative = true amplicon |
|---|---|---|---|---|
| Naineris_laevigata | 3000 / 0 | 2962 / 0 | 1 | True |
| Leptopentacta_elongata | 2000 / 100 | 1967 / 98 | 1 | True |
| Galathowenia_oculata | 1500 / 300 | 1479 / 297 | 1 | True |
| Tanais_dulongii | 1000 / 600 | 973 / 592 | 1 | True |
| Owenia_fusiformis | 800 / 900 | 786 / 886 | 1 | True |
| Corbula_gibba | 600 / 1200 | 588 / 1173 | 1 | True |
| Cerastoderma_glaucum | 400 / 1500 | 391 / 1477 | 1 | True |
| Hediste_diversicolor | 300 / 1800 | 293 / 1769 | 1 | True |
| Monocorophium_insidiosum | 200 / 2000 | 197 / 1964 | 1 | True |
| Phtisica_marina | 100 / 400 | 95 / 385 | 1 | True |
| Heteromastus_filiformis | 60 / 60 | 56 / 56 | 1 | True |
| Ophiura_albida | 0 / 1000 | 0 / 972 | 1 | True |

| COI mock, Swarm + crest4: all 12 mock species recovered | PASS | 12/12 |
| COI mock, Swarm + crest4: representative sequence = true amplicon (primers removed) | PASS | 12/12 |
| COI mock, Swarm + crest4: per-sample relative abundances within 5 percentage points of truth | PASS | max difference 0.14 points |
| COI mock, Swarm + crest4: per-species read counts within 15 % of truth | PASS | max deviation 6.7 %; 98.2 % of the simulated reads in the table |
| COI mock, Swarm + crest4: no species-level false positives | PASS | 0 clusters, 0 reads |

### COI mock, VSEARCH + RDP

Run: `COI_mock_vsearch_rdp` - COI, vsearch, rdp, 10.6 s

| sample | merged reads | unique amplicons | reads in ASVs/OTUs |
|---|---|---|---|
| A | 9959 | 4944 | 6134 |
| B | 9857 | 5038 | 5841 |

| check | result | detail |
|---|---|---|
| COI mock, VSEARCH + RDP: clusters_not_empty | PASS | built-in consistency check (run_summary.json) |
| COI mock, VSEARCH + RDP: representatives_match_clusters | PASS | built-in consistency check (run_summary.json) |
| COI mock, VSEARCH + RDP: taxonomy_rows_match_clusters | PASS | built-in consistency check (run_summary.json) |
| COI mock, VSEARCH + RDP: taxonomy_counts_match_clusters | PASS | built-in consistency check (run_summary.json) |
| COI mock, VSEARCH + RDP: cluster_total_matches_clustering_output | PASS | built-in consistency check (run_summary.json) |
| COI mock, VSEARCH + RDP: amplicon_table_matches_merged_reads | PASS | built-in consistency check (run_summary.json) |
| COI mock, VSEARCH + RDP: cluster_counts_not_above_merged_reads | PASS | built-in consistency check (run_summary.json) |
| COI mock, VSEARCH + RDP: tax_assigned_table exists | PASS | rdp_assignment/tax_assigned_table.tsv |
| COI mock, VSEARCH + RDP: ASVs/OTUs > 0 | PASS | 12 clusters, 11975 reads |
| COI mock, VSEARCH + RDP: taxonomy assigned | PASS | 12/12 clusters, 11975/11975 reads (100.0 %) |

| species | expected A / B | found A / B | clusters | representative = true amplicon |
|---|---|---|---|---|
| Naineris_laevigata | 3000 / 0 | 1991 / 0 | 1 | True |
| Leptopentacta_elongata | 2000 / 100 | 1195 / 62 | 1 | True |
| Galathowenia_oculata | 1500 / 300 | 895 / 176 | 1 | True |
| Tanais_dulongii | 1000 / 600 | 577 / 335 | 1 | True |
| Owenia_fusiformis | 800 / 900 | 486 / 539 | 1 | True |
| Corbula_gibba | 600 / 1200 | 374 / 734 | 1 | True |
| Cerastoderma_glaucum | 400 / 1500 | 246 / 920 | 1 | True |
| Hediste_diversicolor | 300 / 1800 | 188 / 1105 | 1 | True |
| Monocorophium_insidiosum | 200 / 2000 | 120 / 1220 | 1 | True |
| Phtisica_marina | 100 / 400 | 40 / 200 | 1 | True |
| Heteromastus_filiformis | 60 / 60 | 22 / 21 | 1 | True |
| Ophiura_albida | 0 / 1000 | 0 / 529 | 1 | True |

| COI mock, VSEARCH + RDP: all 12 mock species recovered | PASS | 12/12 |
| COI mock, VSEARCH + RDP: representative sequence = true amplicon (primers removed) | PASS | 12/12 |
| COI mock, VSEARCH + RDP: per-sample relative abundances within 5 percentage points of truth | PASS | max difference 2.34 points |
| COI mock, VSEARCH + RDP: reads retained (info) | - | 60.4 % of the simulated reads (VSEARCH --minuniquesize 2 drops error-containing singleton amplicons, as in PEMA) |
| COI mock, VSEARCH + RDP: no species-level false positives | PASS | 0 clusters, 0 reads |

### 16S real data, VSEARCH + crest4 silvamod138pr2

Run: `16S_vsearch_crest` - 16S, vsearch, crest, 7857.2 s

| sample | merged reads | unique amplicons | reads in ASVs/OTUs |
|---|---|---|---|
| S1 | 14910 | 13810 | 2291 |
| S2 | 14718 | 13641 | 2249 |

| check | result | detail |
|---|---|---|
| 16S real data, VSEARCH + crest4 silvamod138pr2: clusters_not_empty | PASS | built-in consistency check (run_summary.json) |
| 16S real data, VSEARCH + crest4 silvamod138pr2: representatives_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 16S real data, VSEARCH + crest4 silvamod138pr2: taxonomy_rows_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 16S real data, VSEARCH + crest4 silvamod138pr2: taxonomy_counts_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 16S real data, VSEARCH + crest4 silvamod138pr2: cluster_total_matches_clustering_output | PASS | built-in consistency check (run_summary.json) |
| 16S real data, VSEARCH + crest4 silvamod138pr2: amplicon_table_matches_merged_reads | PASS | built-in consistency check (run_summary.json) |
| 16S real data, VSEARCH + crest4 silvamod138pr2: cluster_counts_not_above_merged_reads | PASS | built-in consistency check (run_summary.json) |
| 16S real data, VSEARCH + crest4 silvamod138pr2: tax_assigned_table exists | PASS | crest_assignment/tax_assigned_table.tsv |
| 16S real data, VSEARCH + crest4 silvamod138pr2: ASVs/OTUs > 0 | PASS | 251 clusters, 4540 reads |
| 16S real data, VSEARCH + crest4 silvamod138pr2: taxonomy assigned | PASS | 251/251 clusters, 4540/4540 reads (100.0 %) |
| 16S/crest: reads classified as Bacteria/Archaea or chloroplast 16S | PASS | Bacteria/Archaea 3777, Chloroplast 597, of 4540 reads (96.3 %); the rest only 'root; Main genome' |

### 16S real data, DADA2 + RDP (DADA2 image)

Run: `16S_dada2_rdp` - 16S, dada2, rdp, 342.4 s

| sample | merged reads | unique amplicons | reads in ASVs/OTUs |
|---|---|---|---|
| S1 | 64184 | None | 16366 |
| S2 | 64201 | None | 15735 |

| check | result | detail |
|---|---|---|
| 16S real data, DADA2 + RDP (DADA2 image): clusters_not_empty | PASS | built-in consistency check (run_summary.json) |
| 16S real data, DADA2 + RDP (DADA2 image): representatives_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 16S real data, DADA2 + RDP (DADA2 image): taxonomy_rows_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 16S real data, DADA2 + RDP (DADA2 image): taxonomy_counts_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 16S real data, DADA2 + RDP (DADA2 image): cluster_total_matches_clustering_output | PASS | built-in consistency check (run_summary.json) |
| 16S real data, DADA2 + RDP (DADA2 image): tax_assigned_table exists | PASS | rdp_assignment/tax_assigned_table.tsv |
| 16S real data, DADA2 + RDP (DADA2 image): ASVs/OTUs > 0 | PASS | 602 clusters, 32101 reads |
| 16S real data, DADA2 + RDP (DADA2 image): taxonomy assigned | PASS | 601/602 clusters, 32088/32101 reads (100.0 %) |
| 16S/DADA2: read tracking written, non-chimeric reads > 0 | PASS | S1: input 64184, denoised_forward 49253, denoised_reverse 49473, merged 27033, non_chimeric 16576; S2: input 64201, denoised_forward 49195, denoised_reverse 51826, merged 26128, non_chimeric 16092 |
| 16S/DADA2: error-rate plots written | PASS | dada2_errors.pdf |

### 16S rRNA (Bacteria), Swarm + crest4 silvamod138pr2

Run: `markers_16S_swarm_crest` - 16S, swarm, crest, 34.2 s

| sample | merged reads | unique amplicons | reads in ASVs/OTUs |
|---|---|---|---|
| A | 9936 | 4310 | 9853 |
| B | 9832 | 4277 | 9721 |

| check | result | detail |
|---|---|---|
| 16S rRNA (Bacteria), Swarm + crest4 silvamod138pr2: clusters_not_empty | PASS | built-in consistency check (run_summary.json) |
| 16S rRNA (Bacteria), Swarm + crest4 silvamod138pr2: representatives_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 16S rRNA (Bacteria), Swarm + crest4 silvamod138pr2: taxonomy_rows_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 16S rRNA (Bacteria), Swarm + crest4 silvamod138pr2: taxonomy_counts_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 16S rRNA (Bacteria), Swarm + crest4 silvamod138pr2: cluster_total_matches_clustering_output | PASS | built-in consistency check (run_summary.json) |
| 16S rRNA (Bacteria), Swarm + crest4 silvamod138pr2: amplicon_table_matches_merged_reads | PASS | built-in consistency check (run_summary.json) |
| 16S rRNA (Bacteria), Swarm + crest4 silvamod138pr2: cluster_counts_not_above_merged_reads | PASS | built-in consistency check (run_summary.json) |
| 16S rRNA (Bacteria), Swarm + crest4 silvamod138pr2: tax_assigned_table exists | PASS | crest_assignment/tax_assigned_table.tsv |
| 16S rRNA (Bacteria), Swarm + crest4 silvamod138pr2: ASVs/OTUs > 0 | PASS | 12 clusters, 19574 reads |
| 16S rRNA (Bacteria), Swarm + crest4 silvamod138pr2: taxonomy assigned | PASS | 12/12 clusters, 19574/19574 reads (100.0 %) |

| truth taxon | expected A / B | found A / B | assigned taxonomy (deepest 3 ranks) | genus | species |
|---|---|---|---|---|---|
| Novosphingobium lentum | 3000 / 0 | 2971 / 0 | Alphaproteobacteria; Sphingomonadales; Sphingomonadaceae | no | no |
| Bizionia sediminis | 2000 / 100 | 1983 / 100 | Bacteroidia; Flavobacteriales; Flavobacteriaceae | no | no |
| Glaciecola punicea | 1500 / 300 | 1476 / 294 | Enterobacterales; Alteromonadaceae; Glaciecola | yes | no |
| Streptomyces phaeochromogenes | 1000 / 600 | 989 / 587 | Streptomycetaceae; Streptomyces; Streptomyces phaeochromogenes | yes | yes |
| Gracilibacillus boraciitolerans | 800 / 900 | 791 / 893 | Bacilli; Bacillales3; Bacillaceae6 | no | no |
| Glutamicibacter bergerei | 600 / 1200 | 594 / 1184 | Micrococcales; Micrococcaceae; Glutamicibacter | yes | no |
| Soonwooa buanensis | 400 / 1500 | 396 / 1483 | Bacteroidia; Flavobacteriales; Weeksellaceae | no | no |
| Williamsia sterculiae | 300 / 1800 | 298 / 1780 | Corynebacteriales; Nocardiaceae; Williamsia | yes | no |
| Aeromonas caviae | 200 / 2000 | 198 / 1975 | Aeromonadaceae; Aeromonas; Aeromonas caviae | yes | yes |
| Salilacibacter albus | 100 / 400 | 99 / 389 | Actinobacteria; Glycomycetales; Glycomycetaceae | no | no |
| Thermostaphylospora chromogena | 60 / 60 | 58 / 56 | Streptosporangiales; Thermomonosporaceae; Thermostaphylospora | yes | no |
| Ruegeria halocynthiae | 0 / 1000 | 0 / 980 | Alphaproteobacteria; Rhodobacterales; Rhodobacteraceae | no | no |

| 16S rRNA (Bacteria), Swarm + crest4 silvamod138pr2: all 12 taxa recovered as an ASV/OTU with the exact true amplicon (primers removed) | PASS | 12/12 |
| 16S rRNA (Bacteria), Swarm + crest4 silvamod138pr2: per-sample relative abundances within 5 percentage points of truth | PASS | max difference 0.08 points |
| 16S rRNA (Bacteria), Swarm + crest4 silvamod138pr2: reads in spurious ASVs/OTUs < 2 % | PASS | 0 reads in 0 other clusters |
| 16S rRNA (Bacteria), Swarm + crest4 silvamod138pr2: per-taxon read counts within 15 % of truth (or 3 SD for < 400 reads) | PASS | max deviation 6.7 % |
| 16S rRNA (Bacteria), Swarm + crest4 silvamod138pr2: no taxonomy conflicting with the truth (deepest assigned rank is in the true lineage) | PASS | 12/12 consistent |
| 16S rRNA (Bacteria), Swarm + crest4 silvamod138pr2: taxonomic resolution (info) | - | genus 6/12, species 2/12 |

### 16S rRNA (Bacteria), VSEARCH + RDP 16S (independent)

Run: `markers_16S_vsearch_rdp` - 16S, vsearch, rdp, 9.1 s

| sample | merged reads | unique amplicons | reads in ASVs/OTUs |
|---|---|---|---|
| A | 9936 | 4310 | 6783 |
| B | 9832 | 4277 | 6607 |

| check | result | detail |
|---|---|---|
| 16S rRNA (Bacteria), VSEARCH + RDP 16S (independent): clusters_not_empty | PASS | built-in consistency check (run_summary.json) |
| 16S rRNA (Bacteria), VSEARCH + RDP 16S (independent): representatives_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 16S rRNA (Bacteria), VSEARCH + RDP 16S (independent): taxonomy_rows_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 16S rRNA (Bacteria), VSEARCH + RDP 16S (independent): taxonomy_counts_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 16S rRNA (Bacteria), VSEARCH + RDP 16S (independent): cluster_total_matches_clustering_output | PASS | built-in consistency check (run_summary.json) |
| 16S rRNA (Bacteria), VSEARCH + RDP 16S (independent): amplicon_table_matches_merged_reads | PASS | built-in consistency check (run_summary.json) |
| 16S rRNA (Bacteria), VSEARCH + RDP 16S (independent): cluster_counts_not_above_merged_reads | PASS | built-in consistency check (run_summary.json) |
| 16S rRNA (Bacteria), VSEARCH + RDP 16S (independent): tax_assigned_table exists | PASS | rdp_assignment/tax_assigned_table.tsv |
| 16S rRNA (Bacteria), VSEARCH + RDP 16S (independent): ASVs/OTUs > 0 | PASS | 12 clusters, 13390 reads |
| 16S rRNA (Bacteria), VSEARCH + RDP 16S (independent): taxonomy assigned | PASS | 12/12 clusters, 13390/13390 reads (100.0 %) |

| truth taxon | expected A / B | found A / B | assigned taxonomy (deepest 3 ranks) | genus | species |
|---|---|---|---|---|---|
| Novosphingobium lentum | 3000 / 0 | 2186 / 0 | Sphingomonadales; Erythrobacteraceae; Novosphingobium | yes | no |
| Bizionia sediminis | 2000 / 100 | 1356 / 72 | Flavobacteriales; Flavobacteriaceae; Bizionia | yes | no |
| Glaciecola punicea | 1500 / 300 | 978 / 200 | Alteromonadales; Alteromonadaceae; Glaciecola | yes | no |
| Streptomyces phaeochromogenes | 1000 / 600 | 666 / 384 | Streptomycetales; Streptomycetaceae; Streptomyces | yes | no |
| Gracilibacillus boraciitolerans | 800 / 900 | 526 / 626 | Bacilli; Bacillales; Bacillaceae 2 | no | no |
| Glutamicibacter bergerei | 600 / 1200 | 391 / 804 | Micrococcales; Micrococcaceae; Glutamicibacter | yes | no |
| Soonwooa buanensis | 400 / 1500 | 256 / 1046 | Flavobacteriales; Weeksellaceae; Chryseobacterium | no | no |
| Williamsia sterculiae | 300 / 1800 | 210 / 1260 | Mycobacteriales; Gordoniaceae; Williamsia | yes | no |
| Aeromonas caviae | 200 / 2000 | 136 / 1378 | Aeromonadales; Aeromonadaceae; Aeromonas | yes | no |
| Salilacibacter albus | 100 / 400 | 51 / 232 | Glycomycetales; Glycomycetaceae; Salilacibacter | yes | no |
| Thermostaphylospora chromogena | 60 / 60 | 27 / 27 | Streptosporangiales; Streptosporangiaceae; Thermostaphylospora | yes | no |
| Ruegeria halocynthiae | 0 / 1000 | 0 / 578 | Rhodobacterales; Rhodobacteraceae; Ruegeria | yes | no |

| 16S rRNA (Bacteria), VSEARCH + RDP 16S (independent): all 12 taxa recovered as an ASV/OTU with the exact true amplicon (primers removed) | PASS | 12/12 |
| 16S rRNA (Bacteria), VSEARCH + RDP 16S (independent): per-sample relative abundances within 5 percentage points of truth | PASS | max difference 2.11 points |
| 16S rRNA (Bacteria), VSEARCH + RDP 16S (independent): reads in spurious ASVs/OTUs < 2 % | PASS | 0 reads in 0 other clusters |
| 16S rRNA (Bacteria), VSEARCH + RDP 16S (independent): taxonomy consistent with the truth for >= 75 % of the taxa (independent training set) | PASS | 11/12 consistent; disagreements: Soonwooa buanensis -> Bacteria; Bacteroidetes; Flavobacteriia; Flavobacteriales; Weeksellaceae; Chryseobacterium |
| 16S rRNA (Bacteria), VSEARCH + RDP 16S (independent): taxonomic resolution (info) | - | genus 10/12, species 0/12 |

### 18S rRNA (Metazoa), Swarm + crest4 silvamod138pr2

Run: `markers_18S_swarm_crest` - 18S, swarm, crest, 33.8 s

| sample | merged reads | unique amplicons | reads in ASVs/OTUs |
|---|---|---|---|
| A | 9951 | 5998 | 9533 |
| B | 9853 | 5973 | 9376 |

| check | result | detail |
|---|---|---|
| 18S rRNA (Metazoa), Swarm + crest4 silvamod138pr2: clusters_not_empty | PASS | built-in consistency check (run_summary.json) |
| 18S rRNA (Metazoa), Swarm + crest4 silvamod138pr2: representatives_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 18S rRNA (Metazoa), Swarm + crest4 silvamod138pr2: taxonomy_rows_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 18S rRNA (Metazoa), Swarm + crest4 silvamod138pr2: taxonomy_counts_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 18S rRNA (Metazoa), Swarm + crest4 silvamod138pr2: cluster_total_matches_clustering_output | PASS | built-in consistency check (run_summary.json) |
| 18S rRNA (Metazoa), Swarm + crest4 silvamod138pr2: amplicon_table_matches_merged_reads | PASS | built-in consistency check (run_summary.json) |
| 18S rRNA (Metazoa), Swarm + crest4 silvamod138pr2: cluster_counts_not_above_merged_reads | PASS | built-in consistency check (run_summary.json) |
| 18S rRNA (Metazoa), Swarm + crest4 silvamod138pr2: tax_assigned_table exists | PASS | crest_assignment/tax_assigned_table.tsv |
| 18S rRNA (Metazoa), Swarm + crest4 silvamod138pr2: ASVs/OTUs > 0 | PASS | 12 clusters, 18909 reads |
| 18S rRNA (Metazoa), Swarm + crest4 silvamod138pr2: taxonomy assigned | PASS | 12/12 clusters, 18909/18909 reads (100.0 %) |

| truth taxon | expected A / B | found A / B | assigned taxonomy (deepest 3 ranks) | genus | species |
|---|---|---|---|---|---|
| Proxenetes flabellifer | 3000 / 0 | 2885 / 0 | Rhabdocoela; Trigonostomidae; Proxenetes | yes | no |
| Neosabellides lizae | 2000 / 100 | 1935 / 97 | Ampharetidae; Neosabellides; Neosabellides lizae | yes | yes |
| Euzonus ezoensis | 1500 / 300 | 1419 / 289 | Polychaeta; Opheliidae order incertae sedis; Opheliidae | no | no |
| Polytoreutus finni | 1000 / 600 | 960 / 566 | Eudrilidae; Polytoreutus; Polytoreutus finni | yes | yes |
| Salpocola philippinensis | 800 / 900 | 764 / 853 | Veneroida; Lasaeidae; Salpocola | yes | no |
| Syllis crassicirrata | 600 / 1200 | 578 / 1152 | Syllidae; Syllis; Syllis crassicirrata | yes | yes |
| Antillesoma antillarum | 400 / 1500 | 377 / 1442 | Metazoa; Annelida; Polychaeta | no | no |
| Namalycastis jaya | 300 / 1800 | 284 / 1715 | Nereididae; Namalycastis; Namalycastis jaya | yes | yes |
| Folsomia quadrioculata | 200 / 2000 | 192 / 1917 | Arthropoda; Ellipura; Collembola | no | no |
| Zoosphaerium blandum | 100 / 400 | 90 / 356 | Diplopoda; Sphaerotheriida; Sphaerotheriidae | no | no |
| Tenedocythere transoceanica | 60 / 60 | 49 / 54 | Ostracoda; Podocopida; Thaerocytheridae | no | no |
| Acanthancora schmidti | 0 / 1000 | 0 / 935 | Porifera; Demospongiae; Poecilosclerida | no | no |

| 18S rRNA (Metazoa), Swarm + crest4 silvamod138pr2: all 12 taxa recovered as an ASV/OTU with the exact true amplicon (primers removed) | PASS | 12/12 |
| 18S rRNA (Metazoa), Swarm + crest4 silvamod138pr2: per-sample relative abundances within 5 percentage points of truth | PASS | max difference 0.26 points |
| 18S rRNA (Metazoa), Swarm + crest4 silvamod138pr2: reads in spurious ASVs/OTUs < 2 % | PASS | 0 reads in 0 other clusters |
| 18S rRNA (Metazoa), Swarm + crest4 silvamod138pr2: per-taxon read counts within 15 % of truth (or 3 SD for < 400 reads) | PASS | max deviation 18.3 % |
| 18S rRNA (Metazoa), Swarm + crest4 silvamod138pr2: no taxonomy conflicting with the truth (deepest assigned rank is in the true lineage) | PASS | 12/12 consistent |
| 18S rRNA (Metazoa), Swarm + crest4 silvamod138pr2: taxonomic resolution (info) | - | genus 6/12, species 4/12 |

### ITS (Fungi), Swarm + crest4 unite2025

Run: `markers_ITS_swarm_crest` - ITS, swarm, crest, 7.9 s

| sample | merged reads | unique amplicons | reads in ASVs/OTUs |
|---|---|---|---|
| A | 9960 | 3886 | 9871 |
| B | 9860 | 3947 | 9766 |

| check | result | detail |
|---|---|---|
| ITS (Fungi), Swarm + crest4 unite2025: clusters_not_empty | PASS | built-in consistency check (run_summary.json) |
| ITS (Fungi), Swarm + crest4 unite2025: representatives_match_clusters | PASS | built-in consistency check (run_summary.json) |
| ITS (Fungi), Swarm + crest4 unite2025: taxonomy_rows_match_clusters | PASS | built-in consistency check (run_summary.json) |
| ITS (Fungi), Swarm + crest4 unite2025: taxonomy_counts_match_clusters | PASS | built-in consistency check (run_summary.json) |
| ITS (Fungi), Swarm + crest4 unite2025: cluster_total_matches_clustering_output | PASS | built-in consistency check (run_summary.json) |
| ITS (Fungi), Swarm + crest4 unite2025: amplicon_table_matches_merged_reads | PASS | built-in consistency check (run_summary.json) |
| ITS (Fungi), Swarm + crest4 unite2025: cluster_counts_not_above_merged_reads | PASS | built-in consistency check (run_summary.json) |
| ITS (Fungi), Swarm + crest4 unite2025: tax_assigned_table exists | PASS | crest_assignment/tax_assigned_table.tsv |
| ITS (Fungi), Swarm + crest4 unite2025: ASVs/OTUs > 0 | PASS | 12 clusters, 19637 reads |
| ITS (Fungi), Swarm + crest4 unite2025: taxonomy assigned | PASS | 12/12 clusters, 19637/19637 reads (100.0 %) |

| truth taxon | expected A / B | found A / B | assigned taxonomy (deepest 3 ranks) | genus | species |
|---|---|---|---|---|---|
| Pseudowrightoporia hamata | 3000 / 0 | 2985 / 0 | Pseudowrightoporia; Pseudowrightoporia_hamata; SH0002007.10FU | yes | yes |
| Russula pseudoamoenicolor | 2000 / 100 | 1985 / 99 | Russulales; Russulaceae; Russula | yes | no |
| Typhula spathulata | 1500 / 300 | 1465 / 293 | Typhula; Typhula_spathulata; SH0154111.10FU | yes | yes |
| Amniculicola parva | 1000 / 600 | 1000 / 598 | Amniculicola; Amniculicola_parva; SH0156982.10FU | yes | yes |
| Waltergamsia parva | 800 / 900 | 797 / 896 | Waltergamsia; Waltergamsia_parva; SH0068738.10FU | yes | yes |
| Lactarius hygrophoroides | 600 / 1200 | 593 / 1194 | Lactarius; Lactarius_hygrophoroides; SH0085483.10FU | yes | yes |
| Neoconiothyrium viticola | 400 / 1500 | 399 / 1497 | Neoconiothyrium; Neoconiothyrium_viticola; SH0154561.10FU | yes | yes |
| Pluteus paradoxus | 300 / 1800 | 291 / 1770 | Pluteus; Pluteus_paradoxus; SH0114878.10FU | yes | yes |
| Tremolecia atrata | 200 / 2000 | 199 / 1982 | Tremolecia; Tremolecia_atrata; SH0076635.10FU | yes | yes |
| Hypomyces laeticolor | 100 / 400 | 98 / 397 | Hypomyces; Hypomyces_laeticolor; SH0117205.10FU | yes | yes |
| Orbilia alpigena | 60 / 60 | 59 / 57 | Orbilia; Orbilia_alpigena; SH0076907.10FU | yes | yes |
| Gnomonia fimbriata | 0 / 1000 | 0 / 983 | Gnomonia; Gnomonia_fimbriata; SH0085113.10FU | yes | yes |

| ITS (Fungi), Swarm + crest4 unite2025: all 12 taxa recovered as an ASV/OTU with the exact true amplicon (primers removed) | PASS | 12/12 |
| ITS (Fungi), Swarm + crest4 unite2025: per-sample relative abundances within 5 percentage points of truth | PASS | max difference 0.22 points |
| ITS (Fungi), Swarm + crest4 unite2025: reads in spurious ASVs/OTUs < 2 % | PASS | 0 reads in 0 other clusters |
| ITS (Fungi), Swarm + crest4 unite2025: per-taxon read counts within 15 % of truth (or 3 SD for < 400 reads) | PASS | max deviation 5.0 % |
| ITS (Fungi), Swarm + crest4 unite2025: no taxonomy conflicting with the truth (deepest assigned rank is in the true lineage) | PASS | 12/12 consistent |
| ITS (Fungi), Swarm + crest4 unite2025: taxonomic resolution (info) | - | genus 12/12, species 11/12 |

### ITS (Fungi), VSEARCH + RDP fungalits_unite (independent)

Run: `markers_ITS_vsearch_rdp` - ITS, vsearch, rdp, 12.1 s

| sample | merged reads | unique amplicons | reads in ASVs/OTUs |
|---|---|---|---|
| A | 9960 | 3886 | 7206 |
| B | 9860 | 3947 | 6969 |

| check | result | detail |
|---|---|---|
| ITS (Fungi), VSEARCH + RDP fungalits_unite (independent): clusters_not_empty | PASS | built-in consistency check (run_summary.json) |
| ITS (Fungi), VSEARCH + RDP fungalits_unite (independent): representatives_match_clusters | PASS | built-in consistency check (run_summary.json) |
| ITS (Fungi), VSEARCH + RDP fungalits_unite (independent): taxonomy_rows_match_clusters | PASS | built-in consistency check (run_summary.json) |
| ITS (Fungi), VSEARCH + RDP fungalits_unite (independent): taxonomy_counts_match_clusters | PASS | built-in consistency check (run_summary.json) |
| ITS (Fungi), VSEARCH + RDP fungalits_unite (independent): cluster_total_matches_clustering_output | PASS | built-in consistency check (run_summary.json) |
| ITS (Fungi), VSEARCH + RDP fungalits_unite (independent): amplicon_table_matches_merged_reads | PASS | built-in consistency check (run_summary.json) |
| ITS (Fungi), VSEARCH + RDP fungalits_unite (independent): cluster_counts_not_above_merged_reads | PASS | built-in consistency check (run_summary.json) |
| ITS (Fungi), VSEARCH + RDP fungalits_unite (independent): tax_assigned_table exists | PASS | rdp_assignment/tax_assigned_table.tsv |
| ITS (Fungi), VSEARCH + RDP fungalits_unite (independent): ASVs/OTUs > 0 | PASS | 12 clusters, 14175 reads |
| ITS (Fungi), VSEARCH + RDP fungalits_unite (independent): taxonomy assigned | PASS | 12/12 clusters, 14175/14175 reads (100.0 %) |

| truth taxon | expected A / B | found A / B | assigned taxonomy (deepest 3 ranks) | genus | species |
|---|---|---|---|---|---|
| Pseudowrightoporia hamata | 3000 / 0 | 2412 / 0 | Fungi; Basidiomycota; Agaricomycetes | no | no |
| Russula pseudoamoenicolor | 2000 / 100 | 1409 / 64 | Agaricomycetes; Russulales; Russulaceae | no | no |
| Typhula spathulata | 1500 / 300 | 877 / 178 | Fungi; Basidiomycota | no | no |
| Amniculicola parva | 1000 / 600 | 785 / 503 | Incertae sedis 13; Anguillospora; Anguillospora longissima|SH223775.06FU | no | no |
| Waltergamsia parva | 800 / 900 | 618 / 700 | Fungi; Ascomycota | no | no |
| Lactarius hygrophoroides | 600 / 1200 | 403 / 853 | Agaricomycetes; Russulales; Russulaceae | no | no |
| Neoconiothyrium viticola | 400 / 1500 | 288 / 1170 | Fungi; Ascomycota | no | no |
| Pluteus paradoxus | 300 / 1800 | 174 / 1114 | Fungi; Basidiomycota; Agaricomycetes | no | no |
| Tremolecia atrata | 200 / 2000 | 155 / 1482 | Fungi; Ascomycota | no | no |
| Hypomyces laeticolor | 100 / 400 | 54 / 223 | Ascomycota; Sordariomycetes; Hypocreales | no | no |
| Orbilia alpigena | 60 / 60 | 31 / 33 | Fungi | no | no |
| Gnomonia fimbriata | 0 / 1000 | 0 / 649 | Fungi; Ascomycota; Sordariomycetes | no | no |

| ITS (Fungi), VSEARCH + RDP fungalits_unite (independent): all 12 taxa recovered as an ASV/OTU with the exact true amplicon (primers removed) | PASS | 12/12 |
| ITS (Fungi), VSEARCH + RDP fungalits_unite (independent): per-sample relative abundances within 5 percentage points of truth | PASS | max difference 3.35 points |
| ITS (Fungi), VSEARCH + RDP fungalits_unite (independent): reads in spurious ASVs/OTUs < 2 % | PASS | 0 reads in 0 other clusters |
| ITS (Fungi), VSEARCH + RDP fungalits_unite (independent): taxonomy consistent with the truth for >= 75 % of the taxa (independent training set) | PASS | 11/12 consistent; disagreements: Amniculicola parva -> Fungi; Ascomycota; Dothideomycetes; Pleosporales; Incertae sedis 13; Anguillospora; Anguillospora longissima|SH223775.06FU |
| ITS (Fungi), VSEARCH + RDP fungalits_unite (independent): taxonomic resolution (info) | - | genus 0/12, species 0/12 |

### 12S rRNA (fish), Swarm + crest4 mitofish

Run: `markers_12S_swarm_crest` - 12S, swarm, crest, 17.9 s

| sample | merged reads | unique amplicons | reads in ASVs/OTUs |
|---|---|---|---|
| A | 9960 | 2871 | 9940 |
| B | 9860 | 3061 | 9812 |

| check | result | detail |
|---|---|---|
| 12S rRNA (fish), Swarm + crest4 mitofish: clusters_not_empty | PASS | built-in consistency check (run_summary.json) |
| 12S rRNA (fish), Swarm + crest4 mitofish: representatives_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 12S rRNA (fish), Swarm + crest4 mitofish: taxonomy_rows_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 12S rRNA (fish), Swarm + crest4 mitofish: taxonomy_counts_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 12S rRNA (fish), Swarm + crest4 mitofish: cluster_total_matches_clustering_output | PASS | built-in consistency check (run_summary.json) |
| 12S rRNA (fish), Swarm + crest4 mitofish: amplicon_table_matches_merged_reads | PASS | built-in consistency check (run_summary.json) |
| 12S rRNA (fish), Swarm + crest4 mitofish: cluster_counts_not_above_merged_reads | PASS | built-in consistency check (run_summary.json) |
| 12S rRNA (fish), Swarm + crest4 mitofish: tax_assigned_table exists | PASS | crest_assignment/tax_assigned_table.tsv |
| 12S rRNA (fish), Swarm + crest4 mitofish: ASVs/OTUs > 0 | PASS | 12 clusters, 19752 reads |
| 12S rRNA (fish), Swarm + crest4 mitofish: taxonomy assigned | PASS | 12/12 clusters, 19752/19752 reads (100.0 %) |

| truth taxon | expected A / B | found A / B | assigned taxonomy (deepest 3 ranks) | genus | species |
|---|---|---|---|---|---|
| Pentaceros japonicus | 3000 / 0 | 2993 / 0 | Pempheriformes; Pentacerotidae; Pentaceros | yes | no |
| Lutjanus vitta | 2000 / 100 | 1995 / 98 | Lutjanidae; Lutjanus; Lutjanus vitta | yes | yes |
| Percocypris tchangi | 1500 / 300 | 1499 / 300 | Cyprinidae; Percocypris; Percocypris tchangi | yes | yes |
| Kuhlia mugil | 1000 / 600 | 998 / 599 | Kuhliidae; Kuhlia; Kuhlia mugil | yes | yes |
| Chaetodon capistratus | 800 / 900 | 797 / 897 | Chaetodontidae; Chaetodon; Chaetodon capistratus | yes | yes |
| Oncorhynchus clarkii | 600 / 1200 | 600 / 1195 | Salmonidae; Oncorhynchus; Oncorhynchus clarkii | yes | yes |
| Moenkhausia sanctaefilomenae | 400 / 1500 | 399 / 1493 | Characidae; Moenkhausia; Moenkhausia sanctaefilomenae | yes | yes |
| Crenicichla lacustris | 300 / 1800 | 299 / 1794 | Cichlidae; Crenicichla; Crenicichla lacustris | yes | yes |
| Plotosus canius | 200 / 2000 | 200 / 1992 | Plotosidae; Plotosus; Plotosus canius | yes | yes |
| Naso unicornis | 100 / 400 | 100 / 393 | Acanthuriformes; Acanthuridae; Naso | yes | no |
| Astyanax altiparanae | 60 / 60 | 60 / 59 | Characidae; Astyanax; Astyanax altiparanae | yes | yes |
| Tetractenos glaber | 0 / 1000 | 0 / 992 | Tetraodontiformes; Tetraodontidae; Tetractenos | yes | no |

| 12S rRNA (fish), Swarm + crest4 mitofish: all 12 taxa recovered as an ASV/OTU with the exact true amplicon (primers removed) | PASS | 12/12 |
| 12S rRNA (fish), Swarm + crest4 mitofish: per-sample relative abundances within 5 percentage points of truth | PASS | max difference 0.05 points |
| 12S rRNA (fish), Swarm + crest4 mitofish: reads in spurious ASVs/OTUs < 2 % | PASS | 0 reads in 0 other clusters |
| 12S rRNA (fish), Swarm + crest4 mitofish: per-taxon read counts within 15 % of truth (or 3 SD for < 400 reads) | PASS | max deviation 2.0 % |
| 12S rRNA (fish), Swarm + crest4 mitofish: no taxonomy conflicting with the truth (deepest assigned rank is in the true lineage) | PASS | 12/12 consistent |
| 12S rRNA (fish), Swarm + crest4 mitofish: taxonomic resolution (info) | - | genus 12/12, species 9/12 |

### 12S rRNA (fish), Swarm + RDP 12S_v200 (independent)

Run: `markers_12S_swarm_rdp` - 12S, swarm, rdp, 16.6 s

| sample | merged reads | unique amplicons | reads in ASVs/OTUs |
|---|---|---|---|
| A | 9960 | 2871 | 9940 |
| B | 9860 | 3061 | 9812 |

| check | result | detail |
|---|---|---|
| 12S rRNA (fish), Swarm + RDP 12S_v200 (independent): clusters_not_empty | PASS | built-in consistency check (run_summary.json) |
| 12S rRNA (fish), Swarm + RDP 12S_v200 (independent): representatives_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 12S rRNA (fish), Swarm + RDP 12S_v200 (independent): taxonomy_rows_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 12S rRNA (fish), Swarm + RDP 12S_v200 (independent): taxonomy_counts_match_clusters | PASS | built-in consistency check (run_summary.json) |
| 12S rRNA (fish), Swarm + RDP 12S_v200 (independent): cluster_total_matches_clustering_output | PASS | built-in consistency check (run_summary.json) |
| 12S rRNA (fish), Swarm + RDP 12S_v200 (independent): amplicon_table_matches_merged_reads | PASS | built-in consistency check (run_summary.json) |
| 12S rRNA (fish), Swarm + RDP 12S_v200 (independent): cluster_counts_not_above_merged_reads | PASS | built-in consistency check (run_summary.json) |
| 12S rRNA (fish), Swarm + RDP 12S_v200 (independent): tax_assigned_table exists | PASS | rdp_assignment/tax_assigned_table.tsv |
| 12S rRNA (fish), Swarm + RDP 12S_v200 (independent): ASVs/OTUs > 0 | PASS | 12 clusters, 19752 reads |
| 12S rRNA (fish), Swarm + RDP 12S_v200 (independent): taxonomy assigned | PASS | 12/12 clusters, 19752/19752 reads (100.0 %) |

| truth taxon | expected A / B | found A / B | assigned taxonomy (deepest 3 ranks) | genus | species |
|---|---|---|---|---|---|
| Pentaceros japonicus | 3000 / 0 | 2993 / 0 | Pentacerotidae; Pentaceros; Pentaceros japonicus | yes | yes |
| Lutjanus vitta | 2000 / 100 | 1995 / 98 | Lutjanidae; Lutjanus; Lutjanus vitta | yes | yes |
| Percocypris tchangi | 1500 / 300 | 1499 / 300 | Actinopteri; Cypriniformes; Cyprinidae | no | no |
| Kuhlia mugil | 1000 / 600 | 998 / 599 | Kuhliidae; Kuhlia; Kuhlia mugil | yes | yes |
| Chaetodon capistratus | 800 / 900 | 797 / 897 | Chaetodontidae; Chaetodon; Chaetodon capistratus | yes | yes |
| Oncorhynchus clarkii | 600 / 1200 | 600 / 1195 | Salmoniformes; Salmonidae; Oncorhynchus | yes | no |
| Moenkhausia sanctaefilomenae | 400 / 1500 | 399 / 1493 | Metazoa; Chordata; Actinopteri | no | no |
| Crenicichla lacustris | 300 / 1800 | 299 / 1794 | Characiformes; Serrasalmidae; Piaractus | no | no |
| Plotosus canius | 200 / 2000 | 200 / 1992 | Metazoa; Chordata; Actinopteri | no | no |
| Naso unicornis | 100 / 400 | 100 / 393 | Acanthuridae; Naso; Naso lopezi | yes | no |
| Astyanax altiparanae | 60 / 60 | 60 / 59 | Chordata; Actinopteri; Characiformes | no | no |
| Tetractenos glaber | 0 / 1000 | 0 / 992 | Tetraodontidae; Tetractenos; Tetractenos glaber | yes | yes |

| 12S rRNA (fish), Swarm + RDP 12S_v200 (independent): all 12 taxa recovered as an ASV/OTU with the exact true amplicon (primers removed) | PASS | 12/12 |
| 12S rRNA (fish), Swarm + RDP 12S_v200 (independent): per-sample relative abundances within 5 percentage points of truth | PASS | max difference 0.05 points |
| 12S rRNA (fish), Swarm + RDP 12S_v200 (independent): reads in spurious ASVs/OTUs < 2 % | PASS | 0 reads in 0 other clusters |
| 12S rRNA (fish), Swarm + RDP 12S_v200 (independent): per-taxon read counts within 15 % of truth (or 3 SD for < 400 reads) | PASS | max deviation 2.0 % |
| 12S rRNA (fish), Swarm + RDP 12S_v200 (independent): taxonomy consistent with the truth for >= 75 % of the taxa (independent training set) | PASS | 11/12 consistent; disagreements: Crenicichla lacustris -> Eukaryota; Metazoa; Chordata; Actinopteri; Characiformes; Serrasalmidae; Piaractus |
| 12S rRNA (fish), Swarm + RDP 12S_v200 (independent): taxonomic resolution (info) | - | genus 7/12, species 5/12 |

### COI (Metazoa), Swarm + crest4 midori253darn

Run: `markers_COI_swarm_crest` - COI, swarm, crest, 34.3 s

| sample | merged reads | unique amplicons | reads in ASVs/OTUs |
|---|---|---|---|
| A | 9959 | 5094 | 9748 |
| B | 9860 | 5214 | 9626 |

| check | result | detail |
|---|---|---|
| COI (Metazoa), Swarm + crest4 midori253darn: clusters_not_empty | PASS | built-in consistency check (run_summary.json) |
| COI (Metazoa), Swarm + crest4 midori253darn: representatives_match_clusters | PASS | built-in consistency check (run_summary.json) |
| COI (Metazoa), Swarm + crest4 midori253darn: taxonomy_rows_match_clusters | PASS | built-in consistency check (run_summary.json) |
| COI (Metazoa), Swarm + crest4 midori253darn: taxonomy_counts_match_clusters | PASS | built-in consistency check (run_summary.json) |
| COI (Metazoa), Swarm + crest4 midori253darn: cluster_total_matches_clustering_output | PASS | built-in consistency check (run_summary.json) |
| COI (Metazoa), Swarm + crest4 midori253darn: amplicon_table_matches_merged_reads | PASS | built-in consistency check (run_summary.json) |
| COI (Metazoa), Swarm + crest4 midori253darn: cluster_counts_not_above_merged_reads | PASS | built-in consistency check (run_summary.json) |
| COI (Metazoa), Swarm + crest4 midori253darn: tax_assigned_table exists | PASS | crest_assignment/tax_assigned_table.tsv |
| COI (Metazoa), Swarm + crest4 midori253darn: ASVs/OTUs > 0 | PASS | 12 clusters, 19374 reads |
| COI (Metazoa), Swarm + crest4 midori253darn: taxonomy assigned | PASS | 12/12 clusters, 19374/19374 reads (100.0 %) |

| truth taxon | expected A / B | found A / B | assigned taxonomy (deepest 3 ranks) | genus | species |
|---|---|---|---|---|---|
| Odontotarsus purpureolineatus | 3000 / 0 | 2954 / 0 | Scutelleridae; Odontotarsus; Odontotarsus purpureolineatus | yes | yes |
| Tumulitermes recalvus | 2000 / 100 | 1959 / 99 | Termitidae; Tumulitermes; Tumulitermes recalvus | yes | yes |
| Eucorysses grandis | 1500 / 300 | 1457 / 296 | Scutelleridae; Eucorysses; Eucorysses grandis | yes | yes |
| Neohipparchus vallata | 1000 / 600 | 974 / 581 | Insecta; Lepidoptera; Geometridae | no | no |
| Entomobrya unifasciata | 800 / 900 | 786 / 877 | Entomobryidae; Entomobrya; Entomobrya unifasciata | yes | yes |
| Spirobolomyia flavipalpis | 600 / 1200 | 586 / 1174 | Diptera; Sarcophagidae; Spirobolomyia | yes | no |
| Bathytoshia brevicaudata | 400 / 1500 | 390 / 1476 | Dasyatidae; Bathytoshia; Bathytoshia brevicaudata | yes | yes |
| Ixodes anatis | 300 / 1800 | 293 / 1762 | Ixodidae; Ixodes; Ixodes anatis | yes | yes |
| Parafronurus youi | 200 / 2000 | 198 / 1954 | Heptageniidae; Parafronurus; Parafronurus youi | yes | yes |
| Ocinara albicollis | 100 / 400 | 95 / 379 | Bombycidae; Ocinara; Ocinara albicollis | yes | yes |
| Scaeva komabensis | 60 / 60 | 56 / 56 | Diptera; Syrphidae; Scaeva | yes | no |
| Paecilaemana quadripunctata | 0 / 1000 | 0 / 972 | Cosmetidae; Paecilaemana; Paecilaemana quadripunctata | yes | yes |

| COI (Metazoa), Swarm + crest4 midori253darn: all 12 taxa recovered as an ASV/OTU with the exact true amplicon (primers removed) | PASS | 12/12 |
| COI (Metazoa), Swarm + crest4 midori253darn: per-sample relative abundances within 5 percentage points of truth | PASS | max difference 0.18 points |
| COI (Metazoa), Swarm + crest4 midori253darn: reads in spurious ASVs/OTUs < 2 % | PASS | 0 reads in 0 other clusters |
| COI (Metazoa), Swarm + crest4 midori253darn: per-taxon read counts within 15 % of truth (or 3 SD for < 400 reads) | PASS | max deviation 6.7 % |
| COI (Metazoa), Swarm + crest4 midori253darn: no taxonomy conflicting with the truth (deepest assigned rank is in the true lineage) | PASS | 12/12 consistent |
| COI (Metazoa), Swarm + crest4 midori253darn: taxonomic resolution (info) | - | genus 11/12, species 9/12 |
