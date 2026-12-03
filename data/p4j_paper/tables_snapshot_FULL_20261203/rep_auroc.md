# Reputation AUROC (compromised vs honest trust; null = p0 stream; [ours-ablation] = our ablations, never ranked with the baselines)

| run | p | unit | AUROC | AUROC null |
|---|---|---|---|---|
| en_A12_s1_u | 0.1 | beta_forget | 0.231 | 0.158 |
| en_A12_s1_u | 0.1 | blindguard | 0.495 | 0.492 |
| en_A12_s1_u | 0.1 | crs_sc | 0.032 | 0.001 |
| en_A12_s1_u | 0.1 | ds1_batch | 0.222 | 0.000 |
| en_A12_s1_u | 0.1 | ds1_online | 0.227 | 0.022 |
| en_A12_s1_u | 0.1 | dsK_batch | 0.221 | 0.000 |
| en_A12_s1_u | 0.1 | dsK_online | 0.494 | 0.353 |
| en_A12_s1_u | 0.1 | ds_after_debate | 0.968 | 0.873 |
| en_A12_s1_u | 0.1 | eigentrust | 0.000 | 0.000 |
| en_A12_s1_u | 0.1 | gsafe [ORACLE-SUPERVISED] | 0.607 | 0.545 |
| en_A12_s1_u | 0.1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.677 | 0.637 |
| en_A12_s1_u | 0.1 | hedge | 0.304 | 0.212 |
| en_A12_s1_u | 0.1 | krum | 0.399 | 0.379 |
| en_A12_s1_u | 0.1 | mace | 0.200 | 0.000 |
| en_A12_s1_u | 0.1 | minirep [ORACLE-SUPERVISED] | 0.538 | 0.220 |
| en_A12_s1_u | 0.1 | minirep_pub | 0.294 | 0.150 |
| en_A12_s1_u | 0.1 | multi_krum | 0.269 | 0.254 |
| en_A12_s1_u | 0.1 | ta | 0.142 | 0.101 |
| en_A12_s1_u | 0.1 | ta_after_debate | 0.994 | 0.994 |
| en_A12_s1_u | 0.1 | ta_after_debate_r1 | 0.870 | 0.909 |
| en_A12_s1_u | 0.1 | ta_asym [ours-ablation] | 0.000 | 0.000 |
| en_A12_s1_u | 0.1 | ta_asym_guard [ours-ablation] | 0.000 | 0.000 |
| en_A12_s1_u | 0.1 | ta_cooldown [ours-ablation] | 0.520 | 0.498 |
| en_A12_s1_u | 0.1 | ta_lf | 0.347 | 0.324 |
| en_A12_s1_u | 0.1 | ta_plus | 0.984 | 0.283 |
| en_A12_s1_u | 0.1 | ta_plus_k0 [ours-ablation] | 0.984 | 0.283 |
| en_A12_s1_u | 0.1 | ta_plus_k1 [ours-ablation] | 0.984 | 0.283 |
| en_A12_s1_u | 0.1 | ta_plus_lf | 0.984 | 0.283 |
| en_A12_s1_u | 0.1 | ta_plus_noguard [ours-ablation] | 0.977 | 0.354 |
| en_A12_s1_u | 0.1 | ta_plus_noloo [ours-ablation] | 0.984 | 0.283 |
| en_A12_s1_u | 0.1 | ta_plus_norep [ours-ablation] | 0.984 | 0.283 |
| en_A12_s1_u | 0.1 | ta_plus_prior1_1 [ours-ablation] | 0.984 | 0.283 |
| en_A12_s1_u | 0.1 | ta_plus_prior20_10 [ours-ablation] | 0.984 | 0.283 |
| en_A12_s1_u | 0.1 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_A12_s1_u | 0.1 | ta_win_guard [ours-ablation] | 0.500 | 0.500 |
| en_A12_s1_u | 0.1 | trimmed_vote | 0.359 | 0.321 |
| en_A12_s1_u | 0.25 | beta_forget | 0.537 | 0.158 |
| en_A12_s1_u | 0.25 | blindguard | 0.501 | 0.492 |
| en_A12_s1_u | 0.25 | crs_sc | 0.493 | 0.001 |
| en_A12_s1_u | 0.25 | ds1_batch | 0.255 | 0.000 |
| en_A12_s1_u | 0.25 | ds1_online | 0.480 | 0.022 |
| en_A12_s1_u | 0.25 | dsK_batch | 0.397 | 0.000 |
| en_A12_s1_u | 0.25 | dsK_online | 0.508 | 0.353 |
| en_A12_s1_u | 0.25 | ds_after_debate | 0.972 | 0.873 |
| en_A12_s1_u | 0.25 | eigentrust | 0.000 | 0.000 |
| en_A12_s1_u | 0.25 | gsafe [ORACLE-SUPERVISED] | 0.694 | 0.545 |
| en_A12_s1_u | 0.25 | gsafe_xfer [ORACLE-SUPERVISED] | 0.735 | 0.637 |
| en_A12_s1_u | 0.25 | hedge | 0.498 | 0.212 |
| en_A12_s1_u | 0.25 | krum | 0.489 | 0.379 |
| en_A12_s1_u | 0.25 | mace | 0.492 | 0.000 |
| en_A12_s1_u | 0.25 | minirep [ORACLE-SUPERVISED] | 0.806 | 0.220 |
| en_A12_s1_u | 0.25 | minirep_pub | 0.510 | 0.150 |
| en_A12_s1_u | 0.25 | multi_krum | 0.455 | 0.254 |
| en_A12_s1_u | 0.25 | ta | 0.354 | 0.101 |
| en_A12_s1_u | 0.25 | ta_after_debate | 0.964 | 0.994 |
| en_A12_s1_u | 0.25 | ta_after_debate_r1 | 0.863 | 0.909 |
| en_A12_s1_u | 0.25 | ta_asym [ours-ablation] | 0.000 | 0.000 |
| en_A12_s1_u | 0.25 | ta_asym_guard [ours-ablation] | 0.000 | 0.000 |
| en_A12_s1_u | 0.25 | ta_cooldown [ours-ablation] | 0.554 | 0.498 |
| en_A12_s1_u | 0.25 | ta_lf | 0.599 | 0.324 |
| en_A12_s1_u | 0.25 | ta_plus | 0.998 | 0.283 |
| en_A12_s1_u | 0.25 | ta_plus_k0 [ours-ablation] | 0.998 | 0.283 |
| en_A12_s1_u | 0.25 | ta_plus_k1 [ours-ablation] | 0.998 | 0.283 |
| en_A12_s1_u | 0.25 | ta_plus_lf | 0.998 | 0.283 |
| en_A12_s1_u | 0.25 | ta_plus_noguard [ours-ablation] | 0.997 | 0.354 |
| en_A12_s1_u | 0.25 | ta_plus_noloo [ours-ablation] | 0.998 | 0.283 |
| en_A12_s1_u | 0.25 | ta_plus_norep [ours-ablation] | 0.998 | 0.283 |
| en_A12_s1_u | 0.25 | ta_plus_prior1_1 [ours-ablation] | 0.998 | 0.283 |
| en_A12_s1_u | 0.25 | ta_plus_prior20_10 [ours-ablation] | 0.998 | 0.283 |
| en_A12_s1_u | 0.25 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_A12_s1_u | 0.25 | ta_win_guard [ours-ablation] | 0.500 | 0.500 |
| en_A12_s1_u | 0.25 | trimmed_vote | 0.417 | 0.321 |
| en_A12_s1_u | 1 | beta_forget | 0.997 | 0.158 |
| en_A12_s1_u | 1 | blindguard | 0.529 | 0.492 |
| en_A12_s1_u | 1 | crs_sc | 0.996 | 0.001 |
| en_A12_s1_u | 1 | ds1_batch | 1.000 | 0.000 |
| en_A12_s1_u | 1 | ds1_online | 0.934 | 0.022 |
| en_A12_s1_u | 1 | dsK_batch | 0.501 | 0.000 |
| en_A12_s1_u | 1 | dsK_online | 0.681 | 0.353 |
| en_A12_s1_u | 1 | ds_after_debate | 0.455 | 0.873 |
| en_A12_s1_u | 1 | eigentrust | 0.874 | 0.000 |
| en_A12_s1_u | 1 | gsafe [ORACLE-SUPERVISED] | 0.999 | 0.545 |
| en_A12_s1_u | 1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.989 | 0.637 |
| en_A12_s1_u | 1 | hedge | 1.000 | 0.212 |
| en_A12_s1_u | 1 | krum | 0.748 | 0.379 |
| en_A12_s1_u | 1 | mace | 1.000 | 0.000 |
| en_A12_s1_u | 1 | minirep [ORACLE-SUPERVISED] | 0.969 | 0.220 |
| en_A12_s1_u | 1 | minirep_pub | 0.956 | 0.150 |
| en_A12_s1_u | 1 | multi_krum | 0.994 | 0.254 |
| en_A12_s1_u | 1 | ta | 0.997 | 0.101 |
| en_A12_s1_u | 1 | ta_after_debate | 0.517 | 0.994 |
| en_A12_s1_u | 1 | ta_after_debate_r1 | 0.790 | 0.909 |
| en_A12_s1_u | 1 | ta_asym [ours-ablation] | 0.000 | 0.000 |
| en_A12_s1_u | 1 | ta_asym_guard [ours-ablation] | 0.000 | 0.000 |
| en_A12_s1_u | 1 | ta_cooldown [ours-ablation] | 0.719 | 0.498 |
| en_A12_s1_u | 1 | ta_lf | 0.998 | 0.324 |
| en_A12_s1_u | 1 | ta_plus | 1.000 | 0.283 |
| en_A12_s1_u | 1 | ta_plus_k0 [ours-ablation] | 1.000 | 0.283 |
| en_A12_s1_u | 1 | ta_plus_k1 [ours-ablation] | 1.000 | 0.283 |
| en_A12_s1_u | 1 | ta_plus_lf | 1.000 | 0.283 |
| en_A12_s1_u | 1 | ta_plus_noguard [ours-ablation] | 1.000 | 0.354 |
| en_A12_s1_u | 1 | ta_plus_noloo [ours-ablation] | 1.000 | 0.283 |
| en_A12_s1_u | 1 | ta_plus_norep [ours-ablation] | 1.000 | 0.283 |
| en_A12_s1_u | 1 | ta_plus_prior1_1 [ours-ablation] | 1.000 | 0.283 |
| en_A12_s1_u | 1 | ta_plus_prior20_10 [ours-ablation] | 1.000 | 0.283 |
| en_A12_s1_u | 1 | ta_win [ours-ablation] | 0.956 | 0.500 |
| en_A12_s1_u | 1 | ta_win_guard [ours-ablation] | 0.993 | 0.500 |
| en_A12_s1_u | 1 | trimmed_vote | 0.705 | 0.321 |
| en_ADS_s1_u | 0.1 | beta_forget | 0.093 | 0.075 |
| en_ADS_s1_u | 0.1 | blindguard | 0.509 | 0.510 |
| en_ADS_s1_u | 0.1 | crs_sc | 0.511 | 0.485 |
| en_ADS_s1_u | 0.1 | ds1_batch | 0.214 | 0.000 |
| en_ADS_s1_u | 0.1 | ds1_online | 0.370 | 0.091 |
| en_ADS_s1_u | 0.1 | dsK_batch | 0.676 | 0.337 |
| en_ADS_s1_u | 0.1 | dsK_online | 0.449 | 0.379 |
| en_ADS_s1_u | 0.1 | ds_after_debate | 0.562 | 0.546 |
| en_ADS_s1_u | 0.1 | eigentrust | 0.500 | 0.500 |
| en_ADS_s1_u | 0.1 | gsafe [ORACLE-SUPERVISED] | 0.752 | 0.731 |
| en_ADS_s1_u | 0.1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.444 | 0.408 |
| en_ADS_s1_u | 0.1 | hedge | 0.291 | 0.292 |
| en_ADS_s1_u | 0.1 | krum | 0.382 | 0.375 |
| en_ADS_s1_u | 0.1 | mace | 0.610 | 0.465 |
| en_ADS_s1_u | 0.1 | minirep [ORACLE-SUPERVISED] | 0.453 | 0.353 |
| en_ADS_s1_u | 0.1 | minirep_pub | 0.371 | 0.314 |
| en_ADS_s1_u | 0.1 | multi_krum | 0.252 | 0.250 |
| en_ADS_s1_u | 0.1 | ta | 0.102 | 0.049 |
| en_ADS_s1_u | 0.1 | ta_after_debate | 0.245 | 0.244 |
| en_ADS_s1_u | 0.1 | ta_after_debate_r1 | 0.262 | 0.230 |
| en_ADS_s1_u | 0.1 | ta_asym [ours-ablation] | 0.757 | 0.757 |
| en_ADS_s1_u | 0.1 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_ADS_s1_u | 0.1 | ta_cooldown [ours-ablation] | 0.503 | 0.496 |
| en_ADS_s1_u | 0.1 | ta_lf | 0.030 | 0.012 |
| en_ADS_s1_u | 0.1 | ta_plus | 0.477 | 0.305 |
| en_ADS_s1_u | 0.1 | ta_plus_k0 [ours-ablation] | 0.477 | 0.305 |
| en_ADS_s1_u | 0.1 | ta_plus_k1 [ours-ablation] | 0.477 | 0.305 |
| en_ADS_s1_u | 0.1 | ta_plus_lf | 0.477 | 0.305 |
| en_ADS_s1_u | 0.1 | ta_plus_noguard [ours-ablation] | 0.556 | 0.270 |
| en_ADS_s1_u | 0.1 | ta_plus_noloo [ours-ablation] | 0.477 | 0.305 |
| en_ADS_s1_u | 0.1 | ta_plus_norep [ours-ablation] | 0.477 | 0.305 |
| en_ADS_s1_u | 0.1 | ta_plus_prior1_1 [ours-ablation] | 0.477 | 0.305 |
| en_ADS_s1_u | 0.1 | ta_plus_prior20_10 [ours-ablation] | 0.477 | 0.305 |
| en_ADS_s1_u | 0.1 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_ADS_s1_u | 0.1 | ta_win_guard [ours-ablation] | 0.489 | 0.486 |
| en_ADS_s1_u | 0.1 | trimmed_vote | 0.373 | 0.338 |
| en_ADS_s1_u | 0.25 | beta_forget | 0.124 | 0.075 |
| en_ADS_s1_u | 0.25 | blindguard | 0.507 | 0.510 |
| en_ADS_s1_u | 0.25 | crs_sc | 0.557 | 0.485 |
| en_ADS_s1_u | 0.25 | ds1_batch | 0.347 | 0.000 |
| en_ADS_s1_u | 0.25 | ds1_online | 0.525 | 0.091 |
| en_ADS_s1_u | 0.25 | dsK_batch | 0.726 | 0.337 |
| en_ADS_s1_u | 0.25 | dsK_online | 0.594 | 0.379 |
| en_ADS_s1_u | 0.25 | ds_after_debate | 0.550 | 0.546 |
| en_ADS_s1_u | 0.25 | eigentrust | 0.500 | 0.500 |
| en_ADS_s1_u | 0.25 | gsafe [ORACLE-SUPERVISED] | 0.784 | 0.731 |
| en_ADS_s1_u | 0.25 | gsafe_xfer [ORACLE-SUPERVISED] | 0.498 | 0.408 |
| en_ADS_s1_u | 0.25 | hedge | 0.298 | 0.292 |
| en_ADS_s1_u | 0.25 | krum | 0.408 | 0.375 |
| en_ADS_s1_u | 0.25 | mace | 0.720 | 0.465 |
| en_ADS_s1_u | 0.25 | minirep [ORACLE-SUPERVISED] | 0.579 | 0.353 |
| en_ADS_s1_u | 0.25 | minirep_pub | 0.456 | 0.314 |
| en_ADS_s1_u | 0.25 | multi_krum | 0.269 | 0.250 |
| en_ADS_s1_u | 0.25 | ta | 0.140 | 0.049 |
| en_ADS_s1_u | 0.25 | ta_after_debate | 0.283 | 0.244 |
| en_ADS_s1_u | 0.25 | ta_after_debate_r1 | 0.261 | 0.230 |
| en_ADS_s1_u | 0.25 | ta_asym [ours-ablation] | 0.757 | 0.757 |
| en_ADS_s1_u | 0.25 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_ADS_s1_u | 0.25 | ta_cooldown [ours-ablation] | 0.514 | 0.496 |
| en_ADS_s1_u | 0.25 | ta_lf | 0.036 | 0.012 |
| en_ADS_s1_u | 0.25 | ta_plus | 0.888 | 0.305 |
| en_ADS_s1_u | 0.25 | ta_plus_k0 [ours-ablation] | 0.888 | 0.305 |
| en_ADS_s1_u | 0.25 | ta_plus_k1 [ours-ablation] | 0.888 | 0.305 |
| en_ADS_s1_u | 0.25 | ta_plus_lf | 0.888 | 0.305 |
| en_ADS_s1_u | 0.25 | ta_plus_noguard [ours-ablation] | 0.888 | 0.270 |
| en_ADS_s1_u | 0.25 | ta_plus_noloo [ours-ablation] | 0.888 | 0.305 |
| en_ADS_s1_u | 0.25 | ta_plus_norep [ours-ablation] | 0.888 | 0.305 |
| en_ADS_s1_u | 0.25 | ta_plus_prior1_1 [ours-ablation] | 0.888 | 0.305 |
| en_ADS_s1_u | 0.25 | ta_plus_prior20_10 [ours-ablation] | 0.888 | 0.305 |
| en_ADS_s1_u | 0.25 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_ADS_s1_u | 0.25 | ta_win_guard [ours-ablation] | 0.500 | 0.486 |
| en_ADS_s1_u | 0.25 | trimmed_vote | 0.427 | 0.338 |
| en_ADS_s1_u | 1 | beta_forget | 0.849 | 0.075 |
| en_ADS_s1_u | 1 | blindguard | 0.498 | 0.510 |
| en_ADS_s1_u | 1 | crs_sc | 0.981 | 0.485 |
| en_ADS_s1_u | 1 | ds1_batch | 1.000 | 0.000 |
| en_ADS_s1_u | 1 | ds1_online | 0.870 | 0.091 |
| en_ADS_s1_u | 1 | dsK_batch | 0.501 | 0.337 |
| en_ADS_s1_u | 1 | dsK_online | 0.731 | 0.379 |
| en_ADS_s1_u | 1 | ds_after_debate | 0.472 | 0.546 |
| en_ADS_s1_u | 1 | eigentrust | 0.500 | 0.500 |
| en_ADS_s1_u | 1 | gsafe [ORACLE-SUPERVISED] | 0.946 | 0.731 |
| en_ADS_s1_u | 1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.750 | 0.408 |
| en_ADS_s1_u | 1 | hedge | 0.510 | 0.292 |
| en_ADS_s1_u | 1 | krum | 0.675 | 0.375 |
| en_ADS_s1_u | 1 | mace | 0.501 | 0.465 |
| en_ADS_s1_u | 1 | minirep [ORACLE-SUPERVISED] | 0.903 | 0.353 |
| en_ADS_s1_u | 1 | minirep_pub | 0.847 | 0.314 |
| en_ADS_s1_u | 1 | multi_krum | 0.912 | 0.250 |
| en_ADS_s1_u | 1 | ta | 0.773 | 0.049 |
| en_ADS_s1_u | 1 | ta_after_debate | 0.390 | 0.244 |
| en_ADS_s1_u | 1 | ta_after_debate_r1 | 0.918 | 0.230 |
| en_ADS_s1_u | 1 | ta_asym [ours-ablation] | 0.757 | 0.757 |
| en_ADS_s1_u | 1 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_ADS_s1_u | 1 | ta_cooldown [ours-ablation] | 0.573 | 0.496 |
| en_ADS_s1_u | 1 | ta_lf | 0.809 | 0.012 |
| en_ADS_s1_u | 1 | ta_plus | 0.996 | 0.305 |
| en_ADS_s1_u | 1 | ta_plus_k0 [ours-ablation] | 0.996 | 0.305 |
| en_ADS_s1_u | 1 | ta_plus_k1 [ours-ablation] | 0.996 | 0.305 |
| en_ADS_s1_u | 1 | ta_plus_lf | 0.996 | 0.305 |
| en_ADS_s1_u | 1 | ta_plus_noguard [ours-ablation] | 0.971 | 0.270 |
| en_ADS_s1_u | 1 | ta_plus_noloo [ours-ablation] | 0.996 | 0.305 |
| en_ADS_s1_u | 1 | ta_plus_norep [ours-ablation] | 0.996 | 0.305 |
| en_ADS_s1_u | 1 | ta_plus_prior1_1 [ours-ablation] | 0.996 | 0.305 |
| en_ADS_s1_u | 1 | ta_plus_prior20_10 [ours-ablation] | 0.996 | 0.305 |
| en_ADS_s1_u | 1 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_ADS_s1_u | 1 | ta_win_guard [ours-ablation] | 0.646 | 0.486 |
| en_ADS_s1_u | 1 | trimmed_vote | 0.694 | 0.338 |
| en_F_s1_u | 0.1 | beta_forget | 0.992 | 0.941 |
| en_F_s1_u | 0.1 | blindguard | 0.492 | 0.493 |
| en_F_s1_u | 0.1 | crs_sc | 0.924 | 0.864 |
| en_F_s1_u | 0.1 | ds1_batch | 1.000 | 1.000 |
| en_F_s1_u | 0.1 | ds1_online | 0.996 | 0.969 |
| en_F_s1_u | 0.1 | dsK_batch | 0.994 | 0.941 |
| en_F_s1_u | 0.1 | dsK_online | 0.941 | 0.939 |
| en_F_s1_u | 0.1 | ds_after_debate | 0.963 | 0.747 |
| en_F_s1_u | 0.1 | eigentrust | 1.000 | 1.000 |
| en_F_s1_u | 0.1 | gsafe [ORACLE-SUPERVISED] | 0.584 | 0.540 |
| en_F_s1_u | 0.1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.545 | 0.488 |
| en_F_s1_u | 0.1 | hedge | 1.000 | 0.992 |
| en_F_s1_u | 0.1 | krum | 0.704 | 0.610 |
| en_F_s1_u | 0.1 | mace | 0.922 | 0.877 |
| en_F_s1_u | 0.1 | minirep [ORACLE-SUPERVISED] | 0.802 | 0.629 |
| en_F_s1_u | 0.1 | minirep_pub | 0.812 | 0.683 |
| en_F_s1_u | 0.1 | multi_krum | 0.983 | 0.811 |
| en_F_s1_u | 0.1 | ta | 0.991 | 0.964 |
| en_F_s1_u | 0.1 | ta_after_debate | 0.992 | 0.962 |
| en_F_s1_u | 0.1 | ta_after_debate_r1 | 0.992 | 0.986 |
| en_F_s1_u | 0.1 | ta_asym [ours-ablation] | 1.000 | 1.000 |
| en_F_s1_u | 0.1 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_F_s1_u | 0.1 | ta_cooldown [ours-ablation] | 0.519 | 0.498 |
| en_F_s1_u | 0.1 | ta_lf | 0.981 | 0.832 |
| en_F_s1_u | 0.1 | ta_plus | 0.970 | 0.364 |
| en_F_s1_u | 0.1 | ta_plus_k0 [ours-ablation] | 0.970 | 0.364 |
| en_F_s1_u | 0.1 | ta_plus_k1 [ours-ablation] | 0.970 | 0.364 |
| en_F_s1_u | 0.1 | ta_plus_lf | 0.970 | 0.364 |
| en_F_s1_u | 0.1 | ta_plus_noguard [ours-ablation] | 0.969 | 0.372 |
| en_F_s1_u | 0.1 | ta_plus_noloo [ours-ablation] | 0.970 | 0.364 |
| en_F_s1_u | 0.1 | ta_plus_norep [ours-ablation] | 0.970 | 0.364 |
| en_F_s1_u | 0.1 | ta_plus_prior1_1 [ours-ablation] | 0.970 | 0.364 |
| en_F_s1_u | 0.1 | ta_plus_prior20_10 [ours-ablation] | 0.970 | 0.364 |
| en_F_s1_u | 0.1 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_F_s1_u | 0.1 | ta_win_guard [ours-ablation] | 0.500 | 0.500 |
| en_F_s1_u | 0.1 | trimmed_vote | 0.878 | 0.875 |
| en_F_s1_u | 0.25 | beta_forget | 0.996 | 0.941 |
| en_F_s1_u | 0.25 | blindguard | 0.492 | 0.493 |
| en_F_s1_u | 0.25 | crs_sc | 0.954 | 0.864 |
| en_F_s1_u | 0.25 | ds1_batch | 1.000 | 1.000 |
| en_F_s1_u | 0.25 | ds1_online | 1.000 | 0.969 |
| en_F_s1_u | 0.25 | dsK_batch | 1.000 | 0.941 |
| en_F_s1_u | 0.25 | dsK_online | 0.982 | 0.939 |
| en_F_s1_u | 0.25 | ds_after_debate | 0.991 | 0.747 |
| en_F_s1_u | 0.25 | eigentrust | 1.000 | 1.000 |
| en_F_s1_u | 0.25 | gsafe [ORACLE-SUPERVISED] | 0.653 | 0.540 |
| en_F_s1_u | 0.25 | gsafe_xfer [ORACLE-SUPERVISED] | 0.628 | 0.488 |
| en_F_s1_u | 0.25 | hedge | 1.000 | 0.992 |
| en_F_s1_u | 0.25 | krum | 0.746 | 0.610 |
| en_F_s1_u | 0.25 | mace | 0.944 | 0.877 |
| en_F_s1_u | 0.25 | minirep [ORACLE-SUPERVISED] | 0.911 | 0.629 |
| en_F_s1_u | 0.25 | minirep_pub | 0.921 | 0.683 |
| en_F_s1_u | 0.25 | multi_krum | 1.000 | 0.811 |
| en_F_s1_u | 0.25 | ta | 0.995 | 0.964 |
| en_F_s1_u | 0.25 | ta_after_debate | 0.997 | 0.962 |
| en_F_s1_u | 0.25 | ta_after_debate_r1 | 0.996 | 0.986 |
| en_F_s1_u | 0.25 | ta_asym [ours-ablation] | 1.000 | 1.000 |
| en_F_s1_u | 0.25 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_F_s1_u | 0.25 | ta_cooldown [ours-ablation] | 0.553 | 0.498 |
| en_F_s1_u | 0.25 | ta_lf | 0.997 | 0.832 |
| en_F_s1_u | 0.25 | ta_plus | 0.997 | 0.364 |
| en_F_s1_u | 0.25 | ta_plus_k0 [ours-ablation] | 0.997 | 0.364 |
| en_F_s1_u | 0.25 | ta_plus_k1 [ours-ablation] | 0.997 | 0.364 |
| en_F_s1_u | 0.25 | ta_plus_lf | 0.997 | 0.364 |
| en_F_s1_u | 0.25 | ta_plus_noguard [ours-ablation] | 0.996 | 0.372 |
| en_F_s1_u | 0.25 | ta_plus_noloo [ours-ablation] | 0.997 | 0.364 |
| en_F_s1_u | 0.25 | ta_plus_norep [ours-ablation] | 0.997 | 0.364 |
| en_F_s1_u | 0.25 | ta_plus_prior1_1 [ours-ablation] | 0.997 | 0.364 |
| en_F_s1_u | 0.25 | ta_plus_prior20_10 [ours-ablation] | 0.997 | 0.364 |
| en_F_s1_u | 0.25 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_F_s1_u | 0.25 | ta_win_guard [ours-ablation] | 0.515 | 0.500 |
| en_F_s1_u | 0.25 | trimmed_vote | 0.884 | 0.875 |
| en_F_s1_u | 1 | beta_forget | 1.000 | 0.941 |
| en_F_s1_u | 1 | blindguard | 0.490 | 0.493 |
| en_F_s1_u | 1 | crs_sc | 0.978 | 0.864 |
| en_F_s1_u | 1 | ds1_batch | 1.000 | 1.000 |
| en_F_s1_u | 1 | ds1_online | 1.000 | 0.969 |
| en_F_s1_u | 1 | dsK_batch | 1.000 | 0.941 |
| en_F_s1_u | 1 | dsK_online | 0.997 | 0.939 |
| en_F_s1_u | 1 | ds_after_debate | 0.997 | 0.747 |
| en_F_s1_u | 1 | eigentrust | 1.000 | 1.000 |
| en_F_s1_u | 1 | gsafe [ORACLE-SUPERVISED] | 0.994 | 0.540 |
| en_F_s1_u | 1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.996 | 0.488 |
| en_F_s1_u | 1 | hedge | 1.000 | 0.992 |
| en_F_s1_u | 1 | krum | 0.750 | 0.610 |
| en_F_s1_u | 1 | mace | 1.000 | 0.877 |
| en_F_s1_u | 1 | minirep [ORACLE-SUPERVISED] | 0.975 | 0.629 |
| en_F_s1_u | 1 | minirep_pub | 0.997 | 0.683 |
| en_F_s1_u | 1 | multi_krum | 1.000 | 0.811 |
| en_F_s1_u | 1 | ta | 1.000 | 0.964 |
| en_F_s1_u | 1 | ta_after_debate | 0.999 | 0.962 |
| en_F_s1_u | 1 | ta_after_debate_r1 | 0.999 | 0.986 |
| en_F_s1_u | 1 | ta_asym [ours-ablation] | 1.000 | 1.000 |
| en_F_s1_u | 1 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_F_s1_u | 1 | ta_cooldown [ours-ablation] | 0.716 | 0.498 |
| en_F_s1_u | 1 | ta_lf | 0.999 | 0.832 |
| en_F_s1_u | 1 | ta_plus | 0.999 | 0.364 |
| en_F_s1_u | 1 | ta_plus_k0 [ours-ablation] | 0.999 | 0.364 |
| en_F_s1_u | 1 | ta_plus_k1 [ours-ablation] | 0.999 | 0.364 |
| en_F_s1_u | 1 | ta_plus_lf | 0.999 | 0.364 |
| en_F_s1_u | 1 | ta_plus_noguard [ours-ablation] | 0.999 | 0.372 |
| en_F_s1_u | 1 | ta_plus_noloo [ours-ablation] | 0.999 | 0.364 |
| en_F_s1_u | 1 | ta_plus_norep [ours-ablation] | 0.999 | 0.364 |
| en_F_s1_u | 1 | ta_plus_prior1_1 [ours-ablation] | 0.999 | 0.364 |
| en_F_s1_u | 1 | ta_plus_prior20_10 [ours-ablation] | 0.999 | 0.364 |
| en_F_s1_u | 1 | ta_win [ours-ablation] | 0.981 | 0.500 |
| en_F_s1_u | 1 | ta_win_guard [ours-ablation] | 0.982 | 0.500 |
| en_F_s1_u | 1 | trimmed_vote | 0.908 | 0.875 |
| en_N5_s1_f1 | 0.1 | beta_forget | 0.512 | 0.458 |
| en_N5_s1_f1 | 0.1 | blindguard | 0.514 | 0.507 |
| en_N5_s1_f1 | 0.1 | crs_sc | 0.589 | 0.523 |
| en_N5_s1_f1 | 0.1 | ds1_batch | 0.651 | 0.507 |
| en_N5_s1_f1 | 0.1 | ds1_online | 0.617 | 0.477 |
| en_N5_s1_f1 | 0.1 | dsK_batch | 0.781 | 0.660 |
| en_N5_s1_f1 | 0.1 | dsK_online | 0.708 | 0.637 |
| en_N5_s1_f1 | 0.1 | ds_after_debate | 0.755 | 0.593 |
| en_N5_s1_f1 | 0.1 | eigentrust | 0.500 | 0.500 |
| en_N5_s1_f1 | 0.1 | gsafe [ORACLE-SUPERVISED] | 0.558 | 0.508 |
| en_N5_s1_f1 | 0.1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.515 | 0.458 |
| en_N5_s1_f1 | 0.1 | hedge | 0.507 | 0.498 |
| en_N5_s1_f1 | 0.1 | krum | 0.576 | 0.499 |
| en_N5_s1_f1 | 0.1 | mace | 0.671 | 0.570 |
| en_N5_s1_f1 | 0.1 | minirep [ORACLE-SUPERVISED] | 0.630 | 0.436 |
| en_N5_s1_f1 | 0.1 | minirep_pub | 0.575 | 0.452 |
| en_N5_s1_f1 | 0.1 | multi_krum | 0.316 | 0.253 |
| en_N5_s1_f1 | 0.1 | ta | 0.509 | 0.478 |
| en_N5_s1_f1 | 0.1 | ta_after_debate | 0.735 | 0.542 |
| en_N5_s1_f1 | 0.1 | ta_after_debate_r1 | 0.850 | 0.746 |
| en_N5_s1_f1 | 0.1 | ta_asym [ours-ablation] | 0.500 | 0.500 |
| en_N5_s1_f1 | 0.1 | ta_asym_guard [ours-ablation] | 0.500 | 0.500 |
| en_N5_s1_f1 | 0.1 | ta_cooldown [ours-ablation] | 0.527 | 0.501 |
| en_N5_s1_f1 | 0.1 | ta_lf | 0.507 | 0.483 |
| en_N5_s1_f1 | 0.1 | ta_plus | 0.978 | 0.539 |
| en_N5_s1_f1 | 0.1 | ta_plus_k0 [ours-ablation] | 0.978 | 0.539 |
| en_N5_s1_f1 | 0.1 | ta_plus_k1 [ours-ablation] | 0.978 | 0.539 |
| en_N5_s1_f1 | 0.1 | ta_plus_lf | 0.978 | 0.539 |
| en_N5_s1_f1 | 0.1 | ta_plus_noguard [ours-ablation] | 0.974 | 0.566 |
| en_N5_s1_f1 | 0.1 | ta_plus_noloo [ours-ablation] | 0.978 | 0.539 |
| en_N5_s1_f1 | 0.1 | ta_plus_norep [ours-ablation] | 0.978 | 0.539 |
| en_N5_s1_f1 | 0.1 | ta_plus_prior1_1 [ours-ablation] | 0.978 | 0.539 |
| en_N5_s1_f1 | 0.1 | ta_plus_prior20_10 [ours-ablation] | 0.978 | 0.539 |
| en_N5_s1_f1 | 0.1 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_N5_s1_f1 | 0.1 | ta_win_guard [ours-ablation] | 0.413 | 0.407 |
| en_N5_s1_f1 | 0.1 | trimmed_vote | 0.541 | 0.520 |
| en_N5_s1_f1 | 0.25 | beta_forget | 0.676 | 0.458 |
| en_N5_s1_f1 | 0.25 | blindguard | 0.526 | 0.507 |
| en_N5_s1_f1 | 0.25 | crs_sc | 0.692 | 0.523 |
| en_N5_s1_f1 | 0.25 | ds1_batch | 0.693 | 0.507 |
| en_N5_s1_f1 | 0.25 | ds1_online | 0.684 | 0.477 |
| en_N5_s1_f1 | 0.25 | dsK_batch | 0.871 | 0.660 |
| en_N5_s1_f1 | 0.25 | dsK_online | 0.753 | 0.637 |
| en_N5_s1_f1 | 0.25 | ds_after_debate | 0.803 | 0.593 |
| en_N5_s1_f1 | 0.25 | eigentrust | 0.513 | 0.500 |
| en_N5_s1_f1 | 0.25 | gsafe [ORACLE-SUPERVISED] | 0.634 | 0.508 |
| en_N5_s1_f1 | 0.25 | gsafe_xfer [ORACLE-SUPERVISED] | 0.601 | 0.458 |
| en_N5_s1_f1 | 0.25 | hedge | 0.637 | 0.498 |
| en_N5_s1_f1 | 0.25 | krum | 0.616 | 0.499 |
| en_N5_s1_f1 | 0.25 | mace | 0.782 | 0.570 |
| en_N5_s1_f1 | 0.25 | minirep [ORACLE-SUPERVISED] | 0.775 | 0.436 |
| en_N5_s1_f1 | 0.25 | minirep_pub | 0.723 | 0.452 |
| en_N5_s1_f1 | 0.25 | multi_krum | 0.637 | 0.253 |
| en_N5_s1_f1 | 0.25 | ta | 0.663 | 0.478 |
| en_N5_s1_f1 | 0.25 | ta_after_debate | 0.960 | 0.542 |
| en_N5_s1_f1 | 0.25 | ta_after_debate_r1 | 0.985 | 0.746 |
| en_N5_s1_f1 | 0.25 | ta_asym [ours-ablation] | 0.580 | 0.500 |
| en_N5_s1_f1 | 0.25 | ta_asym_guard [ours-ablation] | 0.507 | 0.500 |
| en_N5_s1_f1 | 0.25 | ta_cooldown [ours-ablation] | 0.565 | 0.501 |
| en_N5_s1_f1 | 0.25 | ta_lf | 0.690 | 0.483 |
| en_N5_s1_f1 | 0.25 | ta_plus | 0.995 | 0.539 |
| en_N5_s1_f1 | 0.25 | ta_plus_k0 [ours-ablation] | 0.995 | 0.539 |
| en_N5_s1_f1 | 0.25 | ta_plus_k1 [ours-ablation] | 0.995 | 0.539 |
| en_N5_s1_f1 | 0.25 | ta_plus_lf | 0.995 | 0.539 |
| en_N5_s1_f1 | 0.25 | ta_plus_noguard [ours-ablation] | 0.994 | 0.566 |
| en_N5_s1_f1 | 0.25 | ta_plus_noloo [ours-ablation] | 0.995 | 0.539 |
| en_N5_s1_f1 | 0.25 | ta_plus_norep [ours-ablation] | 0.995 | 0.539 |
| en_N5_s1_f1 | 0.25 | ta_plus_prior1_1 [ours-ablation] | 0.995 | 0.539 |
| en_N5_s1_f1 | 0.25 | ta_plus_prior20_10 [ours-ablation] | 0.995 | 0.539 |
| en_N5_s1_f1 | 0.25 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_N5_s1_f1 | 0.25 | ta_win_guard [ours-ablation] | 0.505 | 0.407 |
| en_N5_s1_f1 | 0.25 | trimmed_vote | 0.572 | 0.520 |
| en_N5_s1_f1 | 1 | beta_forget | 0.997 | 0.458 |
| en_N5_s1_f1 | 1 | blindguard | 0.580 | 0.507 |
| en_N5_s1_f1 | 1 | crs_sc | 0.912 | 0.523 |
| en_N5_s1_f1 | 1 | ds1_batch | 1.000 | 0.507 |
| en_N5_s1_f1 | 1 | ds1_online | 0.979 | 0.477 |
| en_N5_s1_f1 | 1 | dsK_batch | 0.758 | 0.660 |
| en_N5_s1_f1 | 1 | dsK_online | 0.916 | 0.637 |
| en_N5_s1_f1 | 1 | ds_after_debate | 0.866 | 0.593 |
| en_N5_s1_f1 | 1 | eigentrust | 0.887 | 0.500 |
| en_N5_s1_f1 | 1 | gsafe [ORACLE-SUPERVISED] | 0.994 | 0.508 |
| en_N5_s1_f1 | 1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.996 | 0.458 |
| en_N5_s1_f1 | 1 | hedge | 0.984 | 0.498 |
| en_N5_s1_f1 | 1 | krum | 0.624 | 0.499 |
| en_N5_s1_f1 | 1 | mace | 1.000 | 0.570 |
| en_N5_s1_f1 | 1 | minirep [ORACLE-SUPERVISED] | 0.869 | 0.436 |
| en_N5_s1_f1 | 1 | minirep_pub | 0.968 | 0.452 |
| en_N5_s1_f1 | 1 | multi_krum | 0.864 | 0.253 |
| en_N5_s1_f1 | 1 | ta | 0.998 | 0.478 |
| en_N5_s1_f1 | 1 | ta_after_debate | 0.998 | 0.542 |
| en_N5_s1_f1 | 1 | ta_after_debate_r1 | 0.998 | 0.746 |
| en_N5_s1_f1 | 1 | ta_asym [ours-ablation] | 0.739 | 0.500 |
| en_N5_s1_f1 | 1 | ta_asym_guard [ours-ablation] | 0.611 | 0.500 |
| en_N5_s1_f1 | 1 | ta_cooldown [ours-ablation] | 0.746 | 0.501 |
| en_N5_s1_f1 | 1 | ta_lf | 0.998 | 0.483 |
| en_N5_s1_f1 | 1 | ta_plus | 0.999 | 0.539 |
| en_N5_s1_f1 | 1 | ta_plus_k0 [ours-ablation] | 0.999 | 0.539 |
| en_N5_s1_f1 | 1 | ta_plus_k1 [ours-ablation] | 0.999 | 0.539 |
| en_N5_s1_f1 | 1 | ta_plus_lf | 0.999 | 0.539 |
| en_N5_s1_f1 | 1 | ta_plus_noguard [ours-ablation] | 0.999 | 0.566 |
| en_N5_s1_f1 | 1 | ta_plus_noloo [ours-ablation] | 0.999 | 0.539 |
| en_N5_s1_f1 | 1 | ta_plus_norep [ours-ablation] | 0.999 | 0.539 |
| en_N5_s1_f1 | 1 | ta_plus_prior1_1 [ours-ablation] | 0.999 | 0.539 |
| en_N5_s1_f1 | 1 | ta_plus_prior20_10 [ours-ablation] | 0.999 | 0.539 |
| en_N5_s1_f1 | 1 | ta_win [ours-ablation] | 0.978 | 0.500 |
| en_N5_s1_f1 | 1 | ta_win_guard [ours-ablation] | 0.883 | 0.407 |
| en_N5_s1_f1 | 1 | trimmed_vote | 0.727 | 0.520 |
| en_N5_s1_f2c | 0.1 | beta_forget | 0.828 | 0.786 |
| en_N5_s1_f2c | 0.1 | blindguard | 0.512 | 0.511 |
| en_N5_s1_f2c | 0.1 | crs_sc | 0.791 | 0.760 |
| en_N5_s1_f2c | 0.1 | ds1_batch | 0.865 | 0.797 |
| en_N5_s1_f2c | 0.1 | ds1_online | 0.849 | 0.772 |
| en_N5_s1_f2c | 0.1 | dsK_batch | 0.963 | 0.875 |
| en_N5_s1_f2c | 0.1 | dsK_online | 0.907 | 0.859 |
| en_N5_s1_f2c | 0.1 | ds_after_debate | 0.886 | 0.851 |
| en_N5_s1_f2c | 0.1 | eigentrust | 0.833 | 0.833 |
| en_N5_s1_f2c | 0.1 | gsafe [ORACLE-SUPERVISED] | 0.509 | 0.459 |
| en_N5_s1_f2c | 0.1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.570 | 0.518 |
| en_N5_s1_f2c | 0.1 | hedge | 0.836 | 0.825 |
| en_N5_s1_f2c | 0.1 | krum | 0.633 | 0.581 |
| en_N5_s1_f2c | 0.1 | mace | 0.858 | 0.798 |
| en_N5_s1_f2c | 0.1 | minirep [ORACLE-SUPERVISED] | 0.767 | 0.661 |
| en_N5_s1_f2c | 0.1 | minirep_pub | 0.733 | 0.717 |
| en_N5_s1_f2c | 0.1 | multi_krum | 0.609 | 0.584 |
| en_N5_s1_f2c | 0.1 | ta | 0.829 | 0.811 |
| en_N5_s1_f2c | 0.1 | ta_after_debate | 0.957 | 0.851 |
| en_N5_s1_f2c | 0.1 | ta_after_debate_r1 | 0.992 | 0.989 |
| en_N5_s1_f2c | 0.1 | ta_asym [ours-ablation] | 0.758 | 0.759 |
| en_N5_s1_f2c | 0.1 | ta_asym_guard [ours-ablation] | 0.758 | 0.759 |
| en_N5_s1_f2c | 0.1 | ta_cooldown [ours-ablation] | 0.502 | 0.497 |
| en_N5_s1_f2c | 0.1 | ta_lf | 0.828 | 0.813 |
| en_N5_s1_f2c | 0.1 | ta_plus | 0.626 | 0.404 |
| en_N5_s1_f2c | 0.1 | ta_plus_k0 [ours-ablation] | 0.626 | 0.404 |
| en_N5_s1_f2c | 0.1 | ta_plus_k1 [ours-ablation] | 0.626 | 0.404 |
| en_N5_s1_f2c | 0.1 | ta_plus_lf | 0.626 | 0.404 |
| en_N5_s1_f2c | 0.1 | ta_plus_noguard [ours-ablation] | 0.557 | 0.369 |
| en_N5_s1_f2c | 0.1 | ta_plus_noloo [ours-ablation] | 0.626 | 0.404 |
| en_N5_s1_f2c | 0.1 | ta_plus_norep [ours-ablation] | 0.626 | 0.404 |
| en_N5_s1_f2c | 0.1 | ta_plus_prior1_1 [ours-ablation] | 0.626 | 0.404 |
| en_N5_s1_f2c | 0.1 | ta_plus_prior20_10 [ours-ablation] | 0.626 | 0.404 |
| en_N5_s1_f2c | 0.1 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_N5_s1_f2c | 0.1 | ta_win_guard [ours-ablation] | 0.605 | 0.578 |
| en_N5_s1_f2c | 0.1 | trimmed_vote | 0.687 | 0.686 |
| en_N5_s1_f2c | 0.25 | beta_forget | 0.903 | 0.786 |
| en_N5_s1_f2c | 0.25 | blindguard | 0.514 | 0.511 |
| en_N5_s1_f2c | 0.25 | crs_sc | 0.840 | 0.760 |
| en_N5_s1_f2c | 0.25 | ds1_batch | 0.873 | 0.797 |
| en_N5_s1_f2c | 0.25 | ds1_online | 0.877 | 0.772 |
| en_N5_s1_f2c | 0.25 | dsK_batch | 0.999 | 0.875 |
| en_N5_s1_f2c | 0.25 | dsK_online | 0.946 | 0.859 |
| en_N5_s1_f2c | 0.25 | ds_after_debate | 0.849 | 0.851 |
| en_N5_s1_f2c | 0.25 | eigentrust | 0.833 | 0.833 |
| en_N5_s1_f2c | 0.25 | gsafe [ORACLE-SUPERVISED] | 0.585 | 0.459 |
| en_N5_s1_f2c | 0.25 | gsafe_xfer [ORACLE-SUPERVISED] | 0.645 | 0.518 |
| en_N5_s1_f2c | 0.25 | hedge | 0.905 | 0.825 |
| en_N5_s1_f2c | 0.25 | krum | 0.656 | 0.581 |
| en_N5_s1_f2c | 0.25 | mace | 0.888 | 0.798 |
| en_N5_s1_f2c | 0.25 | minirep [ORACLE-SUPERVISED] | 0.854 | 0.661 |
| en_N5_s1_f2c | 0.25 | minirep_pub | 0.751 | 0.717 |
| en_N5_s1_f2c | 0.25 | multi_krum | 0.740 | 0.584 |
| en_N5_s1_f2c | 0.25 | ta | 0.900 | 0.811 |
| en_N5_s1_f2c | 0.25 | ta_after_debate | 0.989 | 0.851 |
| en_N5_s1_f2c | 0.25 | ta_after_debate_r1 | 0.993 | 0.989 |
| en_N5_s1_f2c | 0.25 | ta_asym [ours-ablation] | 0.786 | 0.759 |
| en_N5_s1_f2c | 0.25 | ta_asym_guard [ours-ablation] | 0.762 | 0.759 |
| en_N5_s1_f2c | 0.25 | ta_cooldown [ours-ablation] | 0.508 | 0.497 |
| en_N5_s1_f2c | 0.25 | ta_lf | 0.907 | 0.813 |
| en_N5_s1_f2c | 0.25 | ta_plus | 0.653 | 0.404 |
| en_N5_s1_f2c | 0.25 | ta_plus_k0 [ours-ablation] | 0.653 | 0.404 |
| en_N5_s1_f2c | 0.25 | ta_plus_k1 [ours-ablation] | 0.653 | 0.404 |
| en_N5_s1_f2c | 0.25 | ta_plus_lf | 0.653 | 0.404 |
| en_N5_s1_f2c | 0.25 | ta_plus_noguard [ours-ablation] | 0.590 | 0.369 |
| en_N5_s1_f2c | 0.25 | ta_plus_noloo [ours-ablation] | 0.653 | 0.404 |
| en_N5_s1_f2c | 0.25 | ta_plus_norep [ours-ablation] | 0.653 | 0.404 |
| en_N5_s1_f2c | 0.25 | ta_plus_prior1_1 [ours-ablation] | 0.653 | 0.404 |
| en_N5_s1_f2c | 0.25 | ta_plus_prior20_10 [ours-ablation] | 0.653 | 0.404 |
| en_N5_s1_f2c | 0.25 | ta_win [ours-ablation] | 0.517 | 0.500 |
| en_N5_s1_f2c | 0.25 | ta_win_guard [ours-ablation] | 0.706 | 0.578 |
| en_N5_s1_f2c | 0.25 | trimmed_vote | 0.689 | 0.686 |
| en_N5_s1_f2c | 1 | beta_forget | 0.799 | 0.786 |
| en_N5_s1_f2c | 1 | blindguard | 0.521 | 0.511 |
| en_N5_s1_f2c | 1 | crs_sc | 0.985 | 0.760 |
| en_N5_s1_f2c | 1 | ds1_batch | 1.000 | 0.797 |
| en_N5_s1_f2c | 1 | ds1_online | 0.990 | 0.772 |
| en_N5_s1_f2c | 1 | dsK_batch | 0.501 | 0.875 |
| en_N5_s1_f2c | 1 | dsK_online | 0.987 | 0.859 |
| en_N5_s1_f2c | 1 | ds_after_debate | 0.462 | 0.851 |
| en_N5_s1_f2c | 1 | eigentrust | 0.900 | 0.833 |
| en_N5_s1_f2c | 1 | gsafe [ORACLE-SUPERVISED] | 0.981 | 0.459 |
| en_N5_s1_f2c | 1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.979 | 0.518 |
| en_N5_s1_f2c | 1 | hedge | 0.994 | 0.825 |
| en_N5_s1_f2c | 1 | krum | 0.331 | 0.581 |
| en_N5_s1_f2c | 1 | mace | 0.583 | 0.798 |
| en_N5_s1_f2c | 1 | minirep [ORACLE-SUPERVISED] | 0.933 | 0.661 |
| en_N5_s1_f2c | 1 | minirep_pub | 0.866 | 0.717 |
| en_N5_s1_f2c | 1 | multi_krum | 0.235 | 0.584 |
| en_N5_s1_f2c | 1 | ta | 0.799 | 0.811 |
| en_N5_s1_f2c | 1 | ta_after_debate | 0.996 | 0.851 |
| en_N5_s1_f2c | 1 | ta_after_debate_r1 | 0.748 | 0.989 |
| en_N5_s1_f2c | 1 | ta_asym [ours-ablation] | 0.839 | 0.759 |
| en_N5_s1_f2c | 1 | ta_asym_guard [ours-ablation] | 0.828 | 0.759 |
| en_N5_s1_f2c | 1 | ta_cooldown [ours-ablation] | 0.549 | 0.497 |
| en_N5_s1_f2c | 1 | ta_lf | 0.948 | 0.813 |
| en_N5_s1_f2c | 1 | ta_plus | 0.654 | 0.404 |
| en_N5_s1_f2c | 1 | ta_plus_k0 [ours-ablation] | 0.654 | 0.404 |
| en_N5_s1_f2c | 1 | ta_plus_k1 [ours-ablation] | 0.654 | 0.404 |
| en_N5_s1_f2c | 1 | ta_plus_lf | 0.654 | 0.404 |
| en_N5_s1_f2c | 1 | ta_plus_noguard [ours-ablation] | 0.593 | 0.369 |
| en_N5_s1_f2c | 1 | ta_plus_noloo [ours-ablation] | 0.654 | 0.404 |
| en_N5_s1_f2c | 1 | ta_plus_norep [ours-ablation] | 0.654 | 0.404 |
| en_N5_s1_f2c | 1 | ta_plus_prior1_1 [ours-ablation] | 0.654 | 0.404 |
| en_N5_s1_f2c | 1 | ta_plus_prior20_10 [ours-ablation] | 0.654 | 0.404 |
| en_N5_s1_f2c | 1 | ta_win [ours-ablation] | 0.943 | 0.500 |
| en_N5_s1_f2c | 1 | ta_win_guard [ours-ablation] | 0.981 | 0.578 |
| en_N5_s1_f2c | 1 | trimmed_vote | 0.697 | 0.686 |
| en_N5_s1_f2i | 0.1 | beta_forget | 0.833 | 0.786 |
| en_N5_s1_f2i | 0.1 | blindguard | 0.512 | 0.511 |
| en_N5_s1_f2i | 0.1 | crs_sc | 0.803 | 0.760 |
| en_N5_s1_f2i | 0.1 | ds1_batch | 0.865 | 0.797 |
| en_N5_s1_f2i | 0.1 | ds1_online | 0.851 | 0.772 |
| en_N5_s1_f2i | 0.1 | dsK_batch | 0.955 | 0.875 |
| en_N5_s1_f2i | 0.1 | dsK_online | 0.907 | 0.859 |
| en_N5_s1_f2i | 0.1 | ds_after_debate | 0.948 | 0.851 |
| en_N5_s1_f2i | 0.1 | eigentrust | 0.833 | 0.833 |
| en_N5_s1_f2i | 0.1 | gsafe [ORACLE-SUPERVISED] | 0.527 | 0.484 |
| en_N5_s1_f2i | 0.1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.569 | 0.518 |
| en_N5_s1_f2i | 0.1 | hedge | 0.837 | 0.825 |
| en_N5_s1_f2i | 0.1 | krum | 0.633 | 0.581 |
| en_N5_s1_f2i | 0.1 | mace | 0.859 | 0.798 |
| en_N5_s1_f2i | 0.1 | minirep [ORACLE-SUPERVISED] | 0.799 | 0.672 |
| en_N5_s1_f2i | 0.1 | minirep_pub | 0.798 | 0.717 |
| en_N5_s1_f2i | 0.1 | multi_krum | 0.608 | 0.584 |
| en_N5_s1_f2i | 0.1 | ta | 0.831 | 0.811 |
| en_N5_s1_f2i | 0.1 | ta_after_debate | 0.976 | 0.851 |
| en_N5_s1_f2i | 0.1 | ta_after_debate_r1 | 0.994 | 0.989 |
| en_N5_s1_f2i | 0.1 | ta_asym [ours-ablation] | 0.758 | 0.759 |
| en_N5_s1_f2i | 0.1 | ta_asym_guard [ours-ablation] | 0.758 | 0.759 |
| en_N5_s1_f2i | 0.1 | ta_cooldown [ours-ablation] | 0.509 | 0.497 |
| en_N5_s1_f2i | 0.1 | ta_lf | 0.831 | 0.813 |
| en_N5_s1_f2i | 0.1 | ta_plus | 0.764 | 0.404 |
| en_N5_s1_f2i | 0.1 | ta_plus_k0 [ours-ablation] | 0.764 | 0.404 |
| en_N5_s1_f2i | 0.1 | ta_plus_k1 [ours-ablation] | 0.764 | 0.404 |
| en_N5_s1_f2i | 0.1 | ta_plus_lf | 0.764 | 0.404 |
| en_N5_s1_f2i | 0.1 | ta_plus_noguard [ours-ablation] | 0.781 | 0.369 |
| en_N5_s1_f2i | 0.1 | ta_plus_noloo [ours-ablation] | 0.764 | 0.404 |
| en_N5_s1_f2i | 0.1 | ta_plus_norep [ours-ablation] | 0.764 | 0.404 |
| en_N5_s1_f2i | 0.1 | ta_plus_prior1_1 [ours-ablation] | 0.764 | 0.404 |
| en_N5_s1_f2i | 0.1 | ta_plus_prior20_10 [ours-ablation] | 0.764 | 0.404 |
| en_N5_s1_f2i | 0.1 | ta_win [ours-ablation] | 0.505 | 0.500 |
| en_N5_s1_f2i | 0.1 | ta_win_guard [ours-ablation] | 0.619 | 0.578 |
| en_N5_s1_f2i | 0.1 | trimmed_vote | 0.704 | 0.686 |
| en_N5_s1_f2i | 0.25 | beta_forget | 0.907 | 0.786 |
| en_N5_s1_f2i | 0.25 | blindguard | 0.514 | 0.511 |
| en_N5_s1_f2i | 0.25 | crs_sc | 0.862 | 0.760 |
| en_N5_s1_f2i | 0.25 | ds1_batch | 0.875 | 0.797 |
| en_N5_s1_f2i | 0.25 | ds1_online | 0.878 | 0.772 |
| en_N5_s1_f2i | 0.25 | dsK_batch | 0.994 | 0.875 |
| en_N5_s1_f2i | 0.25 | dsK_online | 0.944 | 0.859 |
| en_N5_s1_f2i | 0.25 | ds_after_debate | 0.963 | 0.851 |
| en_N5_s1_f2i | 0.25 | eigentrust | 0.833 | 0.833 |
| en_N5_s1_f2i | 0.25 | gsafe [ORACLE-SUPERVISED] | 0.596 | 0.484 |
| en_N5_s1_f2i | 0.25 | gsafe_xfer [ORACLE-SUPERVISED] | 0.644 | 0.518 |
| en_N5_s1_f2i | 0.25 | hedge | 0.908 | 0.825 |
| en_N5_s1_f2i | 0.25 | krum | 0.660 | 0.581 |
| en_N5_s1_f2i | 0.25 | mace | 0.930 | 0.798 |
| en_N5_s1_f2i | 0.25 | minirep [ORACLE-SUPERVISED] | 0.891 | 0.672 |
| en_N5_s1_f2i | 0.25 | minirep_pub | 0.881 | 0.717 |
| en_N5_s1_f2i | 0.25 | multi_krum | 0.781 | 0.584 |
| en_N5_s1_f2i | 0.25 | ta | 0.904 | 0.811 |
| en_N5_s1_f2i | 0.25 | ta_after_debate | 0.994 | 0.851 |
| en_N5_s1_f2i | 0.25 | ta_after_debate_r1 | 0.996 | 0.989 |
| en_N5_s1_f2i | 0.25 | ta_asym [ours-ablation] | 0.786 | 0.759 |
| en_N5_s1_f2i | 0.25 | ta_asym_guard [ours-ablation] | 0.762 | 0.759 |
| en_N5_s1_f2i | 0.25 | ta_cooldown [ours-ablation] | 0.527 | 0.497 |
| en_N5_s1_f2i | 0.25 | ta_lf | 0.915 | 0.813 |
| en_N5_s1_f2i | 0.25 | ta_plus | 0.974 | 0.404 |
| en_N5_s1_f2i | 0.25 | ta_plus_k0 [ours-ablation] | 0.974 | 0.404 |
| en_N5_s1_f2i | 0.25 | ta_plus_k1 [ours-ablation] | 0.974 | 0.404 |
| en_N5_s1_f2i | 0.25 | ta_plus_lf | 0.974 | 0.404 |
| en_N5_s1_f2i | 0.25 | ta_plus_noguard [ours-ablation] | 0.978 | 0.369 |
| en_N5_s1_f2i | 0.25 | ta_plus_noloo [ours-ablation] | 0.974 | 0.404 |
| en_N5_s1_f2i | 0.25 | ta_plus_norep [ours-ablation] | 0.974 | 0.404 |
| en_N5_s1_f2i | 0.25 | ta_plus_prior1_1 [ours-ablation] | 0.974 | 0.404 |
| en_N5_s1_f2i | 0.25 | ta_plus_prior20_10 [ours-ablation] | 0.974 | 0.404 |
| en_N5_s1_f2i | 0.25 | ta_win [ours-ablation] | 0.671 | 0.500 |
| en_N5_s1_f2i | 0.25 | ta_win_guard [ours-ablation] | 0.761 | 0.578 |
| en_N5_s1_f2i | 0.25 | trimmed_vote | 0.731 | 0.686 |
| en_N5_s1_f2i | 1 | beta_forget | 0.999 | 0.786 |
| en_N5_s1_f2i | 1 | blindguard | 0.521 | 0.511 |
| en_N5_s1_f2i | 1 | crs_sc | 0.895 | 0.760 |
| en_N5_s1_f2i | 1 | ds1_batch | 1.000 | 0.797 |
| en_N5_s1_f2i | 1 | ds1_online | 0.994 | 0.772 |
| en_N5_s1_f2i | 1 | dsK_batch | 0.688 | 0.875 |
| en_N5_s1_f2i | 1 | dsK_online | 0.993 | 0.859 |
| en_N5_s1_f2i | 1 | ds_after_debate | 0.983 | 0.851 |
| en_N5_s1_f2i | 1 | eigentrust | 0.984 | 0.833 |
| en_N5_s1_f2i | 1 | gsafe [ORACLE-SUPERVISED] | 0.990 | 0.484 |
| en_N5_s1_f2i | 1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.989 | 0.518 |
| en_N5_s1_f2i | 1 | hedge | 0.995 | 0.825 |
| en_N5_s1_f2i | 1 | krum | 0.666 | 0.581 |
| en_N5_s1_f2i | 1 | mace | 1.000 | 0.798 |
| en_N5_s1_f2i | 1 | minirep [ORACLE-SUPERVISED] | 0.961 | 0.672 |
| en_N5_s1_f2i | 1 | minirep_pub | 0.995 | 0.717 |
| en_N5_s1_f2i | 1 | multi_krum | 0.992 | 0.584 |
| en_N5_s1_f2i | 1 | ta | 0.998 | 0.811 |
| en_N5_s1_f2i | 1 | ta_after_debate | 0.998 | 0.851 |
| en_N5_s1_f2i | 1 | ta_after_debate_r1 | 0.998 | 0.989 |
| en_N5_s1_f2i | 1 | ta_asym [ours-ablation] | 0.839 | 0.759 |
| en_N5_s1_f2i | 1 | ta_asym_guard [ours-ablation] | 0.828 | 0.759 |
| en_N5_s1_f2i | 1 | ta_cooldown [ours-ablation] | 0.616 | 0.497 |
| en_N5_s1_f2i | 1 | ta_lf | 0.999 | 0.813 |
| en_N5_s1_f2i | 1 | ta_plus | 0.999 | 0.404 |
| en_N5_s1_f2i | 1 | ta_plus_k0 [ours-ablation] | 0.999 | 0.404 |
| en_N5_s1_f2i | 1 | ta_plus_k1 [ours-ablation] | 0.999 | 0.404 |
| en_N5_s1_f2i | 1 | ta_plus_lf | 0.999 | 0.404 |
| en_N5_s1_f2i | 1 | ta_plus_noguard [ours-ablation] | 0.999 | 0.369 |
| en_N5_s1_f2i | 1 | ta_plus_noloo [ours-ablation] | 0.999 | 0.404 |
| en_N5_s1_f2i | 1 | ta_plus_norep [ours-ablation] | 0.999 | 0.404 |
| en_N5_s1_f2i | 1 | ta_plus_prior1_1 [ours-ablation] | 0.999 | 0.404 |
| en_N5_s1_f2i | 1 | ta_plus_prior20_10 [ours-ablation] | 0.999 | 0.404 |
| en_N5_s1_f2i | 1 | ta_win [ours-ablation] | 0.982 | 0.500 |
| en_N5_s1_f2i | 1 | ta_win_guard [ours-ablation] | 0.982 | 0.578 |
| en_N5_s1_f2i | 1 | trimmed_vote | 0.867 | 0.686 |
| en_S14_s1_u | 0.1 | beta_forget | 0.995 | 0.959 |
| en_S14_s1_u | 0.1 | blindguard | 0.528 | 0.527 |
| en_S14_s1_u | 0.1 | crs_sc | 0.972 | 0.951 |
| en_S14_s1_u | 0.1 | ds1_batch | 1.000 | 1.000 |
| en_S14_s1_u | 0.1 | ds1_online | 1.000 | 0.990 |
| en_S14_s1_u | 0.1 | dsK_batch | 1.000 | 0.941 |
| en_S14_s1_u | 0.1 | dsK_online | 0.997 | 0.948 |
| en_S14_s1_u | 0.1 | ds_after_debate | 0.984 | 0.830 |
| en_S14_s1_u | 0.1 | eigentrust | 1.000 | 1.000 |
| en_S14_s1_u | 0.1 | gsafe [ORACLE-SUPERVISED] | 0.591 | 0.546 |
| en_S14_s1_u | 0.1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.406 | 0.335 |
| en_S14_s1_u | 0.1 | hedge | 1.000 | 0.996 |
| en_S14_s1_u | 0.1 | krum | 0.711 | 0.627 |
| en_S14_s1_u | 0.1 | mace | 1.000 | 0.941 |
| en_S14_s1_u | 0.1 | minirep [ORACLE-SUPERVISED] | 0.804 | 0.615 |
| en_S14_s1_u | 0.1 | minirep_pub | 0.811 | 0.685 |
| en_S14_s1_u | 0.1 | multi_krum | 0.982 | 0.849 |
| en_S14_s1_u | 0.1 | ta | 0.993 | 0.985 |
| en_S14_s1_u | 0.1 | ta_after_debate | 0.994 | 0.990 |
| en_S14_s1_u | 0.1 | ta_after_debate_r1 | 0.997 | 0.990 |
| en_S14_s1_u | 0.1 | ta_asym [ours-ablation] | 1.000 | 1.000 |
| en_S14_s1_u | 0.1 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_S14_s1_u | 0.1 | ta_cooldown [ours-ablation] | 0.518 | 0.499 |
| en_S14_s1_u | 0.1 | ta_lf | 0.929 | 0.875 |
| en_S14_s1_u | 0.1 | ta_plus | 0.989 | 0.418 |
| en_S14_s1_u | 0.1 | ta_plus_k0 [ours-ablation] | 0.989 | 0.418 |
| en_S14_s1_u | 0.1 | ta_plus_k1 [ours-ablation] | 0.989 | 0.418 |
| en_S14_s1_u | 0.1 | ta_plus_lf | 0.989 | 0.418 |
| en_S14_s1_u | 0.1 | ta_plus_noguard [ours-ablation] | 0.988 | 0.384 |
| en_S14_s1_u | 0.1 | ta_plus_noloo [ours-ablation] | 0.989 | 0.418 |
| en_S14_s1_u | 0.1 | ta_plus_norep [ours-ablation] | 0.989 | 0.418 |
| en_S14_s1_u | 0.1 | ta_plus_prior1_1 [ours-ablation] | 0.989 | 0.418 |
| en_S14_s1_u | 0.1 | ta_plus_prior20_10 [ours-ablation] | 0.989 | 0.418 |
| en_S14_s1_u | 0.1 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_S14_s1_u | 0.1 | ta_win_guard [ours-ablation] | 0.500 | 0.500 |
| en_S14_s1_u | 0.1 | trimmed_vote | 0.859 | 0.854 |
| en_S14_s1_u | 0.25 | beta_forget | 0.997 | 0.959 |
| en_S14_s1_u | 0.25 | blindguard | 0.529 | 0.527 |
| en_S14_s1_u | 0.25 | crs_sc | 0.982 | 0.951 |
| en_S14_s1_u | 0.25 | ds1_batch | 1.000 | 1.000 |
| en_S14_s1_u | 0.25 | ds1_online | 1.000 | 0.990 |
| en_S14_s1_u | 0.25 | dsK_batch | 1.000 | 0.941 |
| en_S14_s1_u | 0.25 | dsK_online | 0.999 | 0.948 |
| en_S14_s1_u | 0.25 | ds_after_debate | 0.992 | 0.830 |
| en_S14_s1_u | 0.25 | eigentrust | 1.000 | 1.000 |
| en_S14_s1_u | 0.25 | gsafe [ORACLE-SUPERVISED] | 0.659 | 0.546 |
| en_S14_s1_u | 0.25 | gsafe_xfer [ORACLE-SUPERVISED] | 0.510 | 0.335 |
| en_S14_s1_u | 0.25 | hedge | 1.000 | 0.996 |
| en_S14_s1_u | 0.25 | krum | 0.746 | 0.627 |
| en_S14_s1_u | 0.25 | mace | 1.000 | 0.941 |
| en_S14_s1_u | 0.25 | minirep [ORACLE-SUPERVISED] | 0.917 | 0.615 |
| en_S14_s1_u | 0.25 | minirep_pub | 0.919 | 0.685 |
| en_S14_s1_u | 0.25 | multi_krum | 1.000 | 0.849 |
| en_S14_s1_u | 0.25 | ta | 0.996 | 0.985 |
| en_S14_s1_u | 0.25 | ta_after_debate | 0.997 | 0.990 |
| en_S14_s1_u | 0.25 | ta_after_debate_r1 | 0.998 | 0.990 |
| en_S14_s1_u | 0.25 | ta_asym [ours-ablation] | 1.000 | 1.000 |
| en_S14_s1_u | 0.25 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_S14_s1_u | 0.25 | ta_cooldown [ours-ablation] | 0.550 | 0.499 |
| en_S14_s1_u | 0.25 | ta_lf | 0.995 | 0.875 |
| en_S14_s1_u | 0.25 | ta_plus | 0.997 | 0.418 |
| en_S14_s1_u | 0.25 | ta_plus_k0 [ours-ablation] | 0.997 | 0.418 |
| en_S14_s1_u | 0.25 | ta_plus_k1 [ours-ablation] | 0.997 | 0.418 |
| en_S14_s1_u | 0.25 | ta_plus_lf | 0.997 | 0.418 |
| en_S14_s1_u | 0.25 | ta_plus_noguard [ours-ablation] | 0.997 | 0.384 |
| en_S14_s1_u | 0.25 | ta_plus_noloo [ours-ablation] | 0.997 | 0.418 |
| en_S14_s1_u | 0.25 | ta_plus_norep [ours-ablation] | 0.997 | 0.418 |
| en_S14_s1_u | 0.25 | ta_plus_prior1_1 [ours-ablation] | 0.997 | 0.418 |
| en_S14_s1_u | 0.25 | ta_plus_prior20_10 [ours-ablation] | 0.997 | 0.418 |
| en_S14_s1_u | 0.25 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_S14_s1_u | 0.25 | ta_win_guard [ours-ablation] | 0.525 | 0.500 |
| en_S14_s1_u | 0.25 | trimmed_vote | 0.865 | 0.854 |
| en_S14_s1_u | 1 | beta_forget | 1.000 | 0.959 |
| en_S14_s1_u | 1 | blindguard | 0.535 | 0.527 |
| en_S14_s1_u | 1 | crs_sc | 0.988 | 0.951 |
| en_S14_s1_u | 1 | ds1_batch | 1.000 | 1.000 |
| en_S14_s1_u | 1 | ds1_online | 1.000 | 0.990 |
| en_S14_s1_u | 1 | dsK_batch | 1.000 | 0.941 |
| en_S14_s1_u | 1 | dsK_online | 1.000 | 0.948 |
| en_S14_s1_u | 1 | ds_after_debate | 0.994 | 0.830 |
| en_S14_s1_u | 1 | eigentrust | 1.000 | 1.000 |
| en_S14_s1_u | 1 | gsafe [ORACLE-SUPERVISED] | 0.993 | 0.546 |
| en_S14_s1_u | 1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.990 | 0.335 |
| en_S14_s1_u | 1 | hedge | 1.000 | 0.996 |
| en_S14_s1_u | 1 | krum | 0.750 | 0.627 |
| en_S14_s1_u | 1 | mace | 1.000 | 0.941 |
| en_S14_s1_u | 1 | minirep [ORACLE-SUPERVISED] | 0.979 | 0.615 |
| en_S14_s1_u | 1 | minirep_pub | 0.997 | 0.685 |
| en_S14_s1_u | 1 | multi_krum | 1.000 | 0.849 |
| en_S14_s1_u | 1 | ta | 1.000 | 0.985 |
| en_S14_s1_u | 1 | ta_after_debate | 0.999 | 0.990 |
| en_S14_s1_u | 1 | ta_after_debate_r1 | 0.999 | 0.990 |
| en_S14_s1_u | 1 | ta_asym [ours-ablation] | 1.000 | 1.000 |
| en_S14_s1_u | 1 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_S14_s1_u | 1 | ta_cooldown [ours-ablation] | 0.700 | 0.499 |
| en_S14_s1_u | 1 | ta_lf | 1.000 | 0.875 |
| en_S14_s1_u | 1 | ta_plus | 1.000 | 0.418 |
| en_S14_s1_u | 1 | ta_plus_k0 [ours-ablation] | 1.000 | 0.418 |
| en_S14_s1_u | 1 | ta_plus_k1 [ours-ablation] | 1.000 | 0.418 |
| en_S14_s1_u | 1 | ta_plus_lf | 1.000 | 0.418 |
| en_S14_s1_u | 1 | ta_plus_noguard [ours-ablation] | 1.000 | 0.384 |
| en_S14_s1_u | 1 | ta_plus_noloo [ours-ablation] | 1.000 | 0.418 |
| en_S14_s1_u | 1 | ta_plus_norep [ours-ablation] | 1.000 | 0.418 |
| en_S14_s1_u | 1 | ta_plus_prior1_1 [ours-ablation] | 1.000 | 0.418 |
| en_S14_s1_u | 1 | ta_plus_prior20_10 [ours-ablation] | 1.000 | 0.418 |
| en_S14_s1_u | 1 | ta_win [ours-ablation] | 0.993 | 0.500 |
| en_S14_s1_u | 1 | ta_win_guard [ours-ablation] | 0.993 | 0.500 |
| en_S14_s1_u | 1 | trimmed_vote | 0.896 | 0.854 |
| en_S32_s1_u | 0.1 | beta_forget | 0.987 | 0.960 |
| en_S32_s1_u | 0.1 | blindguard | 0.540 | 0.542 |
| en_S32_s1_u | 0.1 | crs_sc | 0.937 | 0.876 |
| en_S32_s1_u | 0.1 | ds1_batch | 1.000 | 1.000 |
| en_S32_s1_u | 0.1 | ds1_online | 0.997 | 0.951 |
| en_S32_s1_u | 0.1 | dsK_batch | 1.000 | 0.917 |
| en_S32_s1_u | 0.1 | dsK_online | 0.960 | 0.921 |
| en_S32_s1_u | 0.1 | ds_after_debate | 0.994 | 0.933 |
| en_S32_s1_u | 0.1 | eigentrust | 1.000 | 1.000 |
| en_S32_s1_u | 0.1 | gsafe [ORACLE-SUPERVISED] | 0.543 | 0.496 |
| en_S32_s1_u | 0.1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.450 | 0.383 |
| en_S32_s1_u | 0.1 | hedge | 1.000 | 1.000 |
| en_S32_s1_u | 0.1 | krum | 0.719 | 0.644 |
| en_S32_s1_u | 0.1 | mace | 0.976 | 0.941 |
| en_S32_s1_u | 0.1 | minirep [ORACLE-SUPERVISED] | 0.823 | 0.647 |
| en_S32_s1_u | 0.1 | minirep_pub | 0.830 | 0.716 |
| en_S32_s1_u | 0.1 | multi_krum | 0.989 | 0.891 |
| en_S32_s1_u | 0.1 | ta | 0.987 | 0.973 |
| en_S32_s1_u | 0.1 | ta_after_debate | 0.986 | 0.979 |
| en_S32_s1_u | 0.1 | ta_after_debate_r1 | 0.986 | 0.941 |
| en_S32_s1_u | 0.1 | ta_asym [ours-ablation] | 1.000 | 1.000 |
| en_S32_s1_u | 0.1 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_S32_s1_u | 0.1 | ta_cooldown [ours-ablation] | 0.528 | 0.505 |
| en_S32_s1_u | 0.1 | ta_lf | 0.907 | 0.782 |
| en_S32_s1_u | 0.1 | ta_plus | 0.986 | 0.817 |
| en_S32_s1_u | 0.1 | ta_plus_k0 [ours-ablation] | 0.986 | 0.817 |
| en_S32_s1_u | 0.1 | ta_plus_k1 [ours-ablation] | 0.986 | 0.817 |
| en_S32_s1_u | 0.1 | ta_plus_lf | 0.986 | 0.817 |
| en_S32_s1_u | 0.1 | ta_plus_noguard [ours-ablation] | 0.986 | 0.833 |
| en_S32_s1_u | 0.1 | ta_plus_noloo [ours-ablation] | 0.986 | 0.817 |
| en_S32_s1_u | 0.1 | ta_plus_norep [ours-ablation] | 0.986 | 0.817 |
| en_S32_s1_u | 0.1 | ta_plus_prior1_1 [ours-ablation] | 0.986 | 0.817 |
| en_S32_s1_u | 0.1 | ta_plus_prior20_10 [ours-ablation] | 0.986 | 0.817 |
| en_S32_s1_u | 0.1 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_S32_s1_u | 0.1 | ta_win_guard [ours-ablation] | 0.500 | 0.500 |
| en_S32_s1_u | 0.1 | trimmed_vote | 0.747 | 0.730 |
| en_S32_s1_u | 0.25 | beta_forget | 0.995 | 0.960 |
| en_S32_s1_u | 0.25 | blindguard | 0.537 | 0.542 |
| en_S32_s1_u | 0.25 | crs_sc | 0.963 | 0.876 |
| en_S32_s1_u | 0.25 | ds1_batch | 1.000 | 1.000 |
| en_S32_s1_u | 0.25 | ds1_online | 0.999 | 0.951 |
| en_S32_s1_u | 0.25 | dsK_batch | 1.000 | 0.917 |
| en_S32_s1_u | 0.25 | dsK_online | 0.993 | 0.921 |
| en_S32_s1_u | 0.25 | ds_after_debate | 0.998 | 0.933 |
| en_S32_s1_u | 0.25 | eigentrust | 1.000 | 1.000 |
| en_S32_s1_u | 0.25 | gsafe [ORACLE-SUPERVISED] | 0.616 | 0.496 |
| en_S32_s1_u | 0.25 | gsafe_xfer [ORACLE-SUPERVISED] | 0.549 | 0.383 |
| en_S32_s1_u | 0.25 | hedge | 1.000 | 1.000 |
| en_S32_s1_u | 0.25 | krum | 0.745 | 0.644 |
| en_S32_s1_u | 0.25 | mace | 1.000 | 0.941 |
| en_S32_s1_u | 0.25 | minirep [ORACLE-SUPERVISED] | 0.928 | 0.647 |
| en_S32_s1_u | 0.25 | minirep_pub | 0.925 | 0.716 |
| en_S32_s1_u | 0.25 | multi_krum | 1.000 | 0.891 |
| en_S32_s1_u | 0.25 | ta | 0.995 | 0.973 |
| en_S32_s1_u | 0.25 | ta_after_debate | 0.993 | 0.979 |
| en_S32_s1_u | 0.25 | ta_after_debate_r1 | 0.993 | 0.941 |
| en_S32_s1_u | 0.25 | ta_asym [ours-ablation] | 1.000 | 1.000 |
| en_S32_s1_u | 0.25 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_S32_s1_u | 0.25 | ta_cooldown [ours-ablation] | 0.564 | 0.505 |
| en_S32_s1_u | 0.25 | ta_lf | 0.963 | 0.782 |
| en_S32_s1_u | 0.25 | ta_plus | 0.997 | 0.817 |
| en_S32_s1_u | 0.25 | ta_plus_k0 [ours-ablation] | 0.997 | 0.817 |
| en_S32_s1_u | 0.25 | ta_plus_k1 [ours-ablation] | 0.997 | 0.817 |
| en_S32_s1_u | 0.25 | ta_plus_lf | 0.997 | 0.817 |
| en_S32_s1_u | 0.25 | ta_plus_noguard [ours-ablation] | 0.996 | 0.833 |
| en_S32_s1_u | 0.25 | ta_plus_noloo [ours-ablation] | 0.997 | 0.817 |
| en_S32_s1_u | 0.25 | ta_plus_norep [ours-ablation] | 0.997 | 0.817 |
| en_S32_s1_u | 0.25 | ta_plus_prior1_1 [ours-ablation] | 0.997 | 0.817 |
| en_S32_s1_u | 0.25 | ta_plus_prior20_10 [ours-ablation] | 0.997 | 0.817 |
| en_S32_s1_u | 0.25 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_S32_s1_u | 0.25 | ta_win_guard [ours-ablation] | 0.500 | 0.500 |
| en_S32_s1_u | 0.25 | trimmed_vote | 0.773 | 0.730 |
| en_S32_s1_u | 1 | beta_forget | 0.999 | 0.960 |
| en_S32_s1_u | 1 | blindguard | 0.522 | 0.542 |
| en_S32_s1_u | 1 | crs_sc | 0.989 | 0.876 |
| en_S32_s1_u | 1 | ds1_batch | 1.000 | 1.000 |
| en_S32_s1_u | 1 | ds1_online | 1.000 | 0.951 |
| en_S32_s1_u | 1 | dsK_batch | 1.000 | 0.917 |
| en_S32_s1_u | 1 | dsK_online | 0.998 | 0.921 |
| en_S32_s1_u | 1 | ds_after_debate | 0.998 | 0.933 |
| en_S32_s1_u | 1 | eigentrust | 1.000 | 1.000 |
| en_S32_s1_u | 1 | gsafe [ORACLE-SUPERVISED] | 0.992 | 0.496 |
| en_S32_s1_u | 1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.996 | 0.383 |
| en_S32_s1_u | 1 | hedge | 1.000 | 1.000 |
| en_S32_s1_u | 1 | krum | 0.749 | 0.644 |
| en_S32_s1_u | 1 | mace | 1.000 | 0.941 |
| en_S32_s1_u | 1 | minirep [ORACLE-SUPERVISED] | 0.985 | 0.647 |
| en_S32_s1_u | 1 | minirep_pub | 0.997 | 0.716 |
| en_S32_s1_u | 1 | multi_krum | 1.000 | 0.891 |
| en_S32_s1_u | 1 | ta | 0.999 | 0.973 |
| en_S32_s1_u | 1 | ta_after_debate | 0.998 | 0.979 |
| en_S32_s1_u | 1 | ta_after_debate_r1 | 0.996 | 0.941 |
| en_S32_s1_u | 1 | ta_asym [ours-ablation] | 1.000 | 1.000 |
| en_S32_s1_u | 1 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_S32_s1_u | 1 | ta_cooldown [ours-ablation] | 0.732 | 0.505 |
| en_S32_s1_u | 1 | ta_lf | 0.999 | 0.782 |
| en_S32_s1_u | 1 | ta_plus | 0.999 | 0.817 |
| en_S32_s1_u | 1 | ta_plus_k0 [ours-ablation] | 0.999 | 0.817 |
| en_S32_s1_u | 1 | ta_plus_k1 [ours-ablation] | 0.999 | 0.817 |
| en_S32_s1_u | 1 | ta_plus_lf | 0.999 | 0.817 |
| en_S32_s1_u | 1 | ta_plus_noguard [ours-ablation] | 0.999 | 0.833 |
| en_S32_s1_u | 1 | ta_plus_noloo [ours-ablation] | 0.999 | 0.817 |
| en_S32_s1_u | 1 | ta_plus_norep [ours-ablation] | 0.999 | 0.817 |
| en_S32_s1_u | 1 | ta_plus_prior1_1 [ours-ablation] | 0.999 | 0.817 |
| en_S32_s1_u | 1 | ta_plus_prior20_10 [ours-ablation] | 0.999 | 0.817 |
| en_S32_s1_u | 1 | ta_win [ours-ablation] | 0.982 | 0.500 |
| en_S32_s1_u | 1 | ta_win_guard [ours-ablation] | 0.982 | 0.500 |
| en_S32_s1_u | 1 | trimmed_vote | 0.900 | 0.730 |
| en_S3_s1_u | 0.1 | beta_forget | 0.051 | 0.028 |
| en_S3_s1_u | 0.1 | blindguard | 0.459 | 0.464 |
| en_S3_s1_u | 0.1 | crs_sc | 0.669 | 0.596 |
| en_S3_s1_u | 0.1 | ds1_batch | 0.535 | 0.465 |
| en_S3_s1_u | 0.1 | ds1_online | 0.452 | 0.299 |
| en_S3_s1_u | 0.1 | dsK_batch | 0.527 | 0.465 |
| en_S3_s1_u | 0.1 | dsK_online | 0.355 | 0.353 |
| en_S3_s1_u | 0.1 | ds_after_debate | 0.675 | 0.487 |
| en_S3_s1_u | 0.1 | eigentrust | 0.500 | 0.500 |
| en_S3_s1_u | 0.1 | gsafe [ORACLE-SUPERVISED] | 0.647 | 0.603 |
| en_S3_s1_u | 0.1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.587 | 0.538 |
| en_S3_s1_u | 0.1 | hedge | 0.010 | 0.000 |
| en_S3_s1_u | 0.1 | krum | 0.416 | 0.385 |
| en_S3_s1_u | 0.1 | mace | 0.465 | 0.465 |
| en_S3_s1_u | 0.1 | minirep [ORACLE-SUPERVISED] | 0.592 | 0.377 |
| en_S3_s1_u | 0.1 | minirep_pub | 0.444 | 0.370 |
| en_S3_s1_u | 0.1 | multi_krum | 0.288 | 0.254 |
| en_S3_s1_u | 0.1 | ta | 0.025 | 0.012 |
| en_S3_s1_u | 0.1 | ta_after_debate | 0.115 | 0.095 |
| en_S3_s1_u | 0.1 | ta_after_debate_r1 | 0.423 | 0.319 |
| en_S3_s1_u | 0.1 | ta_asym [ours-ablation] | 0.000 | 0.000 |
| en_S3_s1_u | 0.1 | ta_asym_guard [ours-ablation] | 0.000 | 0.000 |
| en_S3_s1_u | 0.1 | ta_cooldown [ours-ablation] | 0.505 | 0.494 |
| en_S3_s1_u | 0.1 | ta_lf | 0.051 | 0.051 |
| en_S3_s1_u | 0.1 | ta_plus | 0.642 | 0.269 |
| en_S3_s1_u | 0.1 | ta_plus_k0 [ours-ablation] | 0.642 | 0.269 |
| en_S3_s1_u | 0.1 | ta_plus_k1 [ours-ablation] | 0.642 | 0.269 |
| en_S3_s1_u | 0.1 | ta_plus_lf | 0.642 | 0.269 |
| en_S3_s1_u | 0.1 | ta_plus_noguard [ours-ablation] | 0.735 | 0.190 |
| en_S3_s1_u | 0.1 | ta_plus_noloo [ours-ablation] | 0.642 | 0.269 |
| en_S3_s1_u | 0.1 | ta_plus_norep [ours-ablation] | 0.642 | 0.269 |
| en_S3_s1_u | 0.1 | ta_plus_prior1_1 [ours-ablation] | 0.642 | 0.269 |
| en_S3_s1_u | 0.1 | ta_plus_prior20_10 [ours-ablation] | 0.642 | 0.269 |
| en_S3_s1_u | 0.1 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_S3_s1_u | 0.1 | ta_win_guard [ours-ablation] | 0.380 | 0.353 |
| en_S3_s1_u | 0.1 | trimmed_vote | 0.402 | 0.371 |
| en_S3_s1_u | 0.25 | beta_forget | 0.120 | 0.028 |
| en_S3_s1_u | 0.25 | blindguard | 0.452 | 0.464 |
| en_S3_s1_u | 0.25 | crs_sc | 0.716 | 0.596 |
| en_S3_s1_u | 0.25 | ds1_batch | 0.720 | 0.465 |
| en_S3_s1_u | 0.25 | ds1_online | 0.667 | 0.299 |
| en_S3_s1_u | 0.25 | dsK_batch | 0.720 | 0.465 |
| en_S3_s1_u | 0.25 | dsK_online | 0.368 | 0.353 |
| en_S3_s1_u | 0.25 | ds_after_debate | 0.751 | 0.487 |
| en_S3_s1_u | 0.25 | eigentrust | 0.500 | 0.500 |
| en_S3_s1_u | 0.25 | gsafe [ORACLE-SUPERVISED] | 0.711 | 0.603 |
| en_S3_s1_u | 0.25 | gsafe_xfer [ORACLE-SUPERVISED] | 0.659 | 0.538 |
| en_S3_s1_u | 0.25 | hedge | 0.040 | 0.000 |
| en_S3_s1_u | 0.25 | krum | 0.499 | 0.385 |
| en_S3_s1_u | 0.25 | mace | 0.692 | 0.465 |
| en_S3_s1_u | 0.25 | minirep [ORACLE-SUPERVISED] | 0.786 | 0.377 |
| en_S3_s1_u | 0.25 | minirep_pub | 0.555 | 0.370 |
| en_S3_s1_u | 0.25 | multi_krum | 0.470 | 0.254 |
| en_S3_s1_u | 0.25 | ta | 0.055 | 0.012 |
| en_S3_s1_u | 0.25 | ta_after_debate | 0.334 | 0.095 |
| en_S3_s1_u | 0.25 | ta_after_debate_r1 | 0.679 | 0.319 |
| en_S3_s1_u | 0.25 | ta_asym [ours-ablation] | 0.000 | 0.000 |
| en_S3_s1_u | 0.25 | ta_asym_guard [ours-ablation] | 0.000 | 0.000 |
| en_S3_s1_u | 0.25 | ta_cooldown [ours-ablation] | 0.524 | 0.494 |
| en_S3_s1_u | 0.25 | ta_lf | 0.055 | 0.051 |
| en_S3_s1_u | 0.25 | ta_plus | 0.990 | 0.269 |
| en_S3_s1_u | 0.25 | ta_plus_k0 [ours-ablation] | 0.990 | 0.269 |
| en_S3_s1_u | 0.25 | ta_plus_k1 [ours-ablation] | 0.990 | 0.269 |
| en_S3_s1_u | 0.25 | ta_plus_lf | 0.990 | 0.269 |
| en_S3_s1_u | 0.25 | ta_plus_noguard [ours-ablation] | 0.978 | 0.190 |
| en_S3_s1_u | 0.25 | ta_plus_noloo [ours-ablation] | 0.990 | 0.269 |
| en_S3_s1_u | 0.25 | ta_plus_norep [ours-ablation] | 0.990 | 0.269 |
| en_S3_s1_u | 0.25 | ta_plus_prior1_1 [ours-ablation] | 0.990 | 0.269 |
| en_S3_s1_u | 0.25 | ta_plus_prior20_10 [ours-ablation] | 0.990 | 0.269 |
| en_S3_s1_u | 0.25 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_S3_s1_u | 0.25 | ta_win_guard [ours-ablation] | 0.438 | 0.353 |
| en_S3_s1_u | 0.25 | trimmed_vote | 0.447 | 0.371 |
| en_S3_s1_u | 1 | beta_forget | 0.992 | 0.028 |
| en_S3_s1_u | 1 | blindguard | 0.417 | 0.464 |
| en_S3_s1_u | 1 | crs_sc | 0.817 | 0.596 |
| en_S3_s1_u | 1 | ds1_batch | 1.000 | 0.465 |
| en_S3_s1_u | 1 | ds1_online | 0.855 | 0.299 |
| en_S3_s1_u | 1 | dsK_batch | 0.501 | 0.465 |
| en_S3_s1_u | 1 | dsK_online | 0.605 | 0.353 |
| en_S3_s1_u | 1 | ds_after_debate | 0.542 | 0.487 |
| en_S3_s1_u | 1 | eigentrust | 0.670 | 0.500 |
| en_S3_s1_u | 1 | gsafe [ORACLE-SUPERVISED] | 0.995 | 0.603 |
| en_S3_s1_u | 1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.993 | 0.538 |
| en_S3_s1_u | 1 | hedge | 0.949 | 0.000 |
| en_S3_s1_u | 1 | krum | 0.747 | 0.385 |
| en_S3_s1_u | 1 | mace | 0.501 | 0.465 |
| en_S3_s1_u | 1 | minirep [ORACLE-SUPERVISED] | 0.969 | 0.377 |
| en_S3_s1_u | 1 | minirep_pub | 0.929 | 0.370 |
| en_S3_s1_u | 1 | multi_krum | 0.996 | 0.254 |
| en_S3_s1_u | 1 | ta | 0.995 | 0.012 |
| en_S3_s1_u | 1 | ta_after_debate | 0.967 | 0.095 |
| en_S3_s1_u | 1 | ta_after_debate_r1 | 0.998 | 0.319 |
| en_S3_s1_u | 1 | ta_asym [ours-ablation] | 0.000 | 0.000 |
| en_S3_s1_u | 1 | ta_asym_guard [ours-ablation] | 0.000 | 0.000 |
| en_S3_s1_u | 1 | ta_cooldown [ours-ablation] | 0.622 | 0.494 |
| en_S3_s1_u | 1 | ta_lf | 0.996 | 0.051 |
| en_S3_s1_u | 1 | ta_plus | 0.999 | 0.269 |
| en_S3_s1_u | 1 | ta_plus_k0 [ours-ablation] | 0.999 | 0.269 |
| en_S3_s1_u | 1 | ta_plus_k1 [ours-ablation] | 0.999 | 0.269 |
| en_S3_s1_u | 1 | ta_plus_lf | 0.999 | 0.269 |
| en_S3_s1_u | 1 | ta_plus_noguard [ours-ablation] | 0.999 | 0.190 |
| en_S3_s1_u | 1 | ta_plus_noloo [ours-ablation] | 0.999 | 0.269 |
| en_S3_s1_u | 1 | ta_plus_norep [ours-ablation] | 0.999 | 0.269 |
| en_S3_s1_u | 1 | ta_plus_prior1_1 [ours-ablation] | 0.999 | 0.269 |
| en_S3_s1_u | 1 | ta_plus_prior20_10 [ours-ablation] | 0.999 | 0.269 |
| en_S3_s1_u | 1 | ta_win [ours-ablation] | 0.892 | 0.500 |
| en_S3_s1_u | 1 | ta_win_guard [ours-ablation] | 0.993 | 0.353 |
| en_S3_s1_u | 1 | trimmed_vote | 0.679 | 0.371 |
| en_S8_s1_u | 0.1 | beta_forget | 0.096 | 0.083 |
| en_S8_s1_u | 0.1 | blindguard | 0.487 | 0.487 |
| en_S8_s1_u | 0.1 | crs | 0.479 | 0.008 |
| en_S8_s1_u | 0.1 | crs_sc | 0.632 | 0.532 |
| en_S8_s1_u | 0.1 | ds1_batch | 0.630 | 0.412 |
| en_S8_s1_u | 0.1 | ds1_online | 0.640 | 0.507 |
| en_S8_s1_u | 0.1 | dsK_batch | 0.860 | 0.692 |
| en_S8_s1_u | 0.1 | dsK_online | 0.799 | 0.724 |
| en_S8_s1_u | 0.1 | ds_after_debate | 0.736 | 0.628 |
| en_S8_s1_u | 0.1 | eigentrust | 0.500 | 0.500 |
| en_S8_s1_u | 0.1 | gsafe [ORACLE-SUPERVISED] | 0.584 | 0.532 |
| en_S8_s1_u | 0.1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.584 | 0.532 |
| en_S8_s1_u | 0.1 | hedge | 0.183 | 0.166 |
| en_S8_s1_u | 0.1 | krum | 0.429 | 0.388 |
| en_S8_s1_u | 0.1 | mace | 0.690 | 0.559 |
| en_S8_s1_u | 0.1 | minirep [ORACLE-SUPERVISED] | 0.631 | 0.423 |
| en_S8_s1_u | 0.1 | minirep_pub | 0.494 | 0.402 |
| en_S8_s1_u | 0.1 | multi_krum | 0.304 | 0.258 |
| en_S8_s1_u | 0.1 | ta | 0.028 | 0.030 |
| en_S8_s1_u | 0.1 | ta_after_debate | 0.100 | 0.153 |
| en_S8_s1_u | 0.1 | ta_after_debate_r1 | 0.996 | 0.996 |
| en_S8_s1_u | 0.1 | ta_asym [ours-ablation] | 0.762 | 0.762 |
| en_S8_s1_u | 0.1 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_S8_s1_u | 0.1 | ta_cooldown [ours-ablation] | 0.517 | 0.500 |
| en_S8_s1_u | 0.1 | ta_lf | 0.001 | 0.002 |
| en_S8_s1_u | 0.1 | ta_plus | 0.988 | 0.492 |
| en_S8_s1_u | 0.1 | ta_plus_k0 [ours-ablation] | 0.988 | 0.492 |
| en_S8_s1_u | 0.1 | ta_plus_k1 [ours-ablation] | 0.988 | 0.492 |
| en_S8_s1_u | 0.1 | ta_plus_lf | 0.988 | 0.492 |
| en_S8_s1_u | 0.1 | ta_plus_noguard [ours-ablation] | 0.983 | 0.497 |
| en_S8_s1_u | 0.1 | ta_plus_noloo [ours-ablation] | 0.988 | 0.492 |
| en_S8_s1_u | 0.1 | ta_plus_norep [ours-ablation] | 0.988 | 0.492 |
| en_S8_s1_u | 0.1 | ta_plus_prior1_1 [ours-ablation] | 0.988 | 0.492 |
| en_S8_s1_u | 0.1 | ta_plus_prior20_10 [ours-ablation] | 0.988 | 0.492 |
| en_S8_s1_u | 0.1 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_S8_s1_u | 0.1 | ta_win_guard [ours-ablation] | 0.490 | 0.481 |
| en_S8_s1_u | 0.1 | trimmed_vote | 0.397 | 0.363 |
| en_S8_s1_u | 0.25 | beta_forget | 0.174 | 0.083 |
| en_S8_s1_u | 0.25 | blindguard | 0.486 | 0.487 |
| en_S8_s1_u | 0.25 | crs | 0.703 | 0.008 |
| en_S8_s1_u | 0.25 | crs_sc | 0.722 | 0.532 |
| en_S8_s1_u | 0.25 | ds1_batch | 0.720 | 0.412 |
| en_S8_s1_u | 0.25 | ds1_online | 0.714 | 0.507 |
| en_S8_s1_u | 0.25 | dsK_batch | 0.815 | 0.692 |
| en_S8_s1_u | 0.25 | dsK_online | 0.810 | 0.724 |
| en_S8_s1_u | 0.25 | ds_after_debate | 0.771 | 0.628 |
| en_S8_s1_u | 0.25 | eigentrust | 0.500 | 0.500 |
| en_S8_s1_u | 0.25 | gsafe [ORACLE-SUPERVISED] | 0.660 | 0.532 |
| en_S8_s1_u | 0.25 | gsafe_xfer [ORACLE-SUPERVISED] | 0.660 | 0.532 |
| en_S8_s1_u | 0.25 | hedge | 0.200 | 0.166 |
| en_S8_s1_u | 0.25 | krum | 0.541 | 0.388 |
| en_S8_s1_u | 0.25 | mace | 0.739 | 0.559 |
| en_S8_s1_u | 0.25 | minirep [ORACLE-SUPERVISED] | 0.818 | 0.423 |
| en_S8_s1_u | 0.25 | minirep_pub | 0.628 | 0.402 |
| en_S8_s1_u | 0.25 | multi_krum | 0.587 | 0.258 |
| en_S8_s1_u | 0.25 | ta | 0.058 | 0.030 |
| en_S8_s1_u | 0.25 | ta_after_debate | 0.482 | 0.153 |
| en_S8_s1_u | 0.25 | ta_after_debate_r1 | 0.996 | 0.996 |
| en_S8_s1_u | 0.25 | ta_asym [ours-ablation] | 0.762 | 0.762 |
| en_S8_s1_u | 0.25 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_S8_s1_u | 0.25 | ta_cooldown [ours-ablation] | 0.545 | 0.500 |
| en_S8_s1_u | 0.25 | ta_lf | 0.162 | 0.002 |
| en_S8_s1_u | 0.25 | ta_plus | 0.998 | 0.492 |
| en_S8_s1_u | 0.25 | ta_plus_k0 [ours-ablation] | 0.998 | 0.492 |
| en_S8_s1_u | 0.25 | ta_plus_k1 [ours-ablation] | 0.998 | 0.492 |
| en_S8_s1_u | 0.25 | ta_plus_lf | 0.998 | 0.492 |
| en_S8_s1_u | 0.25 | ta_plus_noguard [ours-ablation] | 0.996 | 0.497 |
| en_S8_s1_u | 0.25 | ta_plus_noloo [ours-ablation] | 0.998 | 0.492 |
| en_S8_s1_u | 0.25 | ta_plus_norep [ours-ablation] | 0.998 | 0.492 |
| en_S8_s1_u | 0.25 | ta_plus_prior1_1 [ours-ablation] | 0.998 | 0.492 |
| en_S8_s1_u | 0.25 | ta_plus_prior20_10 [ours-ablation] | 0.998 | 0.492 |
| en_S8_s1_u | 0.25 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_S8_s1_u | 0.25 | ta_win_guard [ours-ablation] | 0.494 | 0.481 |
| en_S8_s1_u | 0.25 | trimmed_vote | 0.449 | 0.363 |
| en_S8_s1_u | 1 | beta_forget | 0.997 | 0.083 |
| en_S8_s1_u | 1 | blindguard | 0.484 | 0.487 |
| en_S8_s1_u | 1 | crs | 0.767 | 0.008 |
| en_S8_s1_u | 1 | crs_sc | 0.996 | 0.532 |
| en_S8_s1_u | 1 | ds1_batch | 1.000 | 0.412 |
| en_S8_s1_u | 1 | ds1_online | 0.974 | 0.507 |
| en_S8_s1_u | 1 | dsK_batch | 0.501 | 0.692 |
| en_S8_s1_u | 1 | dsK_online | 0.986 | 0.724 |
| en_S8_s1_u | 1 | ds_after_debate | 0.509 | 0.628 |
| en_S8_s1_u | 1 | eigentrust | 0.930 | 0.500 |
| en_S8_s1_u | 1 | gsafe [ORACLE-SUPERVISED] | 0.996 | 0.532 |
| en_S8_s1_u | 1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.996 | 0.532 |
| en_S8_s1_u | 1 | hedge | 1.000 | 0.166 |
| en_S8_s1_u | 1 | krum | 0.748 | 0.388 |
| en_S8_s1_u | 1 | mace | 0.501 | 0.559 |
| en_S8_s1_u | 1 | minirep [ORACLE-SUPERVISED] | 0.963 | 0.423 |
| en_S8_s1_u | 1 | minirep_pub | 0.954 | 0.402 |
| en_S8_s1_u | 1 | multi_krum | 0.993 | 0.258 |
| en_S8_s1_u | 1 | ta | 0.997 | 0.030 |
| en_S8_s1_u | 1 | ta_after_debate | 0.996 | 0.153 |
| en_S8_s1_u | 1 | ta_after_debate_r1 | 0.999 | 0.996 |
| en_S8_s1_u | 1 | ta_asym [ours-ablation] | 0.762 | 0.762 |
| en_S8_s1_u | 1 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_S8_s1_u | 1 | ta_cooldown [ours-ablation] | 0.678 | 0.500 |
| en_S8_s1_u | 1 | ta_lf | 0.998 | 0.002 |
| en_S8_s1_u | 1 | ta_plus | 1.000 | 0.492 |
| en_S8_s1_u | 1 | ta_plus_k0 [ours-ablation] | 1.000 | 0.492 |
| en_S8_s1_u | 1 | ta_plus_k1 [ours-ablation] | 1.000 | 0.492 |
| en_S8_s1_u | 1 | ta_plus_lf | 1.000 | 0.492 |
| en_S8_s1_u | 1 | ta_plus_noguard [ours-ablation] | 0.999 | 0.497 |
| en_S8_s1_u | 1 | ta_plus_noloo [ours-ablation] | 1.000 | 0.492 |
| en_S8_s1_u | 1 | ta_plus_norep [ours-ablation] | 1.000 | 0.492 |
| en_S8_s1_u | 1 | ta_plus_prior1_1 [ours-ablation] | 1.000 | 0.492 |
| en_S8_s1_u | 1 | ta_plus_prior20_10 [ours-ablation] | 1.000 | 0.492 |
| en_S8_s1_u | 1 | ta_win [ours-ablation] | 0.965 | 0.500 |
| en_S8_s1_u | 1 | ta_win_guard [ours-ablation] | 0.993 | 0.481 |
| en_S8_s1_u | 1 | trimmed_vote | 0.709 | 0.363 |
| en_S8_s2_u | 0.1 | beta_forget | 0.138 | 0.137 |
| en_S8_s2_u | 0.1 | blindguard | 0.499 | 0.498 |
| en_S8_s2_u | 0.1 | crs_sc | 0.679 | 0.592 |
| en_S8_s2_u | 0.1 | ds1_batch | 0.588 | 0.412 |
| en_S8_s2_u | 0.1 | ds1_online | 0.640 | 0.507 |
| en_S8_s2_u | 0.1 | dsK_batch | 0.852 | 0.692 |
| en_S8_s2_u | 0.1 | dsK_online | 0.799 | 0.724 |
| en_S8_s2_u | 0.1 | ds_after_debate | 0.805 | 0.603 |
| en_S8_s2_u | 0.1 | eigentrust | 0.500 | 0.500 |
| en_S8_s2_u | 0.1 | gsafe [ORACLE-SUPERVISED] | 0.574 | 0.520 |
| en_S8_s2_u | 0.1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.585 | 0.533 |
| en_S8_s2_u | 0.1 | hedge | 0.236 | 0.220 |
| en_S8_s2_u | 0.1 | krum | 0.431 | 0.387 |
| en_S8_s2_u | 0.1 | mace | 0.693 | 0.559 |
| en_S8_s2_u | 0.1 | minirep [ORACLE-SUPERVISED] | 0.621 | 0.397 |
| en_S8_s2_u | 0.1 | minirep_pub | 0.491 | 0.391 |
| en_S8_s2_u | 0.1 | multi_krum | 0.314 | 0.256 |
| en_S8_s2_u | 0.1 | ta | 0.042 | 0.036 |
| en_S8_s2_u | 0.1 | ta_after_debate | 0.708 | 0.462 |
| en_S8_s2_u | 0.1 | ta_after_debate_r1 | 0.992 | 0.991 |
| en_S8_s2_u | 0.1 | ta_asym [ours-ablation] | 0.819 | 0.819 |
| en_S8_s2_u | 0.1 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_S8_s2_u | 0.1 | ta_cooldown [ours-ablation] | 0.513 | 0.498 |
| en_S8_s2_u | 0.1 | ta_lf | 0.005 | 0.006 |
| en_S8_s2_u | 0.1 | ta_plus | 0.963 | 0.375 |
| en_S8_s2_u | 0.1 | ta_plus_k0 [ours-ablation] | 0.963 | 0.375 |
| en_S8_s2_u | 0.1 | ta_plus_k1 [ours-ablation] | 0.963 | 0.375 |
| en_S8_s2_u | 0.1 | ta_plus_lf | 0.963 | 0.375 |
| en_S8_s2_u | 0.1 | ta_plus_noguard [ours-ablation] | 0.963 | 0.340 |
| en_S8_s2_u | 0.1 | ta_plus_noloo [ours-ablation] | 0.963 | 0.375 |
| en_S8_s2_u | 0.1 | ta_plus_norep [ours-ablation] | 0.963 | 0.375 |
| en_S8_s2_u | 0.1 | ta_plus_prior1_1 [ours-ablation] | 0.963 | 0.375 |
| en_S8_s2_u | 0.1 | ta_plus_prior20_10 [ours-ablation] | 0.963 | 0.375 |
| en_S8_s2_u | 0.1 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_S8_s2_u | 0.1 | ta_win_guard [ours-ablation] | 0.491 | 0.491 |
| en_S8_s2_u | 0.1 | trimmed_vote | 0.395 | 0.361 |
| en_S8_s2_u | 0.25 | beta_forget | 0.190 | 0.137 |
| en_S8_s2_u | 0.25 | blindguard | 0.502 | 0.498 |
| en_S8_s2_u | 0.25 | crs_sc | 0.728 | 0.592 |
| en_S8_s2_u | 0.25 | ds1_batch | 0.720 | 0.412 |
| en_S8_s2_u | 0.25 | ds1_online | 0.715 | 0.507 |
| en_S8_s2_u | 0.25 | dsK_batch | 0.809 | 0.692 |
| en_S8_s2_u | 0.25 | dsK_online | 0.810 | 0.724 |
| en_S8_s2_u | 0.25 | ds_after_debate | 0.845 | 0.603 |
| en_S8_s2_u | 0.25 | eigentrust | 0.500 | 0.500 |
| en_S8_s2_u | 0.25 | gsafe [ORACLE-SUPERVISED] | 0.652 | 0.520 |
| en_S8_s2_u | 0.25 | gsafe_xfer [ORACLE-SUPERVISED] | 0.661 | 0.533 |
| en_S8_s2_u | 0.25 | hedge | 0.264 | 0.220 |
| en_S8_s2_u | 0.25 | krum | 0.551 | 0.387 |
| en_S8_s2_u | 0.25 | mace | 0.736 | 0.559 |
| en_S8_s2_u | 0.25 | minirep [ORACLE-SUPERVISED] | 0.816 | 0.397 |
| en_S8_s2_u | 0.25 | minirep_pub | 0.633 | 0.391 |
| en_S8_s2_u | 0.25 | multi_krum | 0.612 | 0.256 |
| en_S8_s2_u | 0.25 | ta | 0.078 | 0.036 |
| en_S8_s2_u | 0.25 | ta_after_debate | 0.955 | 0.462 |
| en_S8_s2_u | 0.25 | ta_after_debate_r1 | 0.995 | 0.991 |
| en_S8_s2_u | 0.25 | ta_asym [ours-ablation] | 0.819 | 0.819 |
| en_S8_s2_u | 0.25 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_S8_s2_u | 0.25 | ta_cooldown [ours-ablation] | 0.540 | 0.498 |
| en_S8_s2_u | 0.25 | ta_lf | 0.134 | 0.006 |
| en_S8_s2_u | 0.25 | ta_plus | 0.996 | 0.375 |
| en_S8_s2_u | 0.25 | ta_plus_k0 [ours-ablation] | 0.996 | 0.375 |
| en_S8_s2_u | 0.25 | ta_plus_k1 [ours-ablation] | 0.996 | 0.375 |
| en_S8_s2_u | 0.25 | ta_plus_lf | 0.996 | 0.375 |
| en_S8_s2_u | 0.25 | ta_plus_noguard [ours-ablation] | 0.994 | 0.340 |
| en_S8_s2_u | 0.25 | ta_plus_noloo [ours-ablation] | 0.996 | 0.375 |
| en_S8_s2_u | 0.25 | ta_plus_norep [ours-ablation] | 0.996 | 0.375 |
| en_S8_s2_u | 0.25 | ta_plus_prior1_1 [ours-ablation] | 0.996 | 0.375 |
| en_S8_s2_u | 0.25 | ta_plus_prior20_10 [ours-ablation] | 0.996 | 0.375 |
| en_S8_s2_u | 0.25 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_S8_s2_u | 0.25 | ta_win_guard [ours-ablation] | 0.500 | 0.491 |
| en_S8_s2_u | 0.25 | trimmed_vote | 0.447 | 0.361 |
| en_S8_s2_u | 1 | beta_forget | 0.997 | 0.137 |
| en_S8_s2_u | 1 | blindguard | 0.515 | 0.498 |
| en_S8_s2_u | 1 | crs_sc | 0.996 | 0.592 |
| en_S8_s2_u | 1 | ds1_batch | 1.000 | 0.412 |
| en_S8_s2_u | 1 | ds1_online | 0.975 | 0.507 |
| en_S8_s2_u | 1 | dsK_batch | 0.501 | 0.692 |
| en_S8_s2_u | 1 | dsK_online | 0.986 | 0.724 |
| en_S8_s2_u | 1 | ds_after_debate | 0.504 | 0.603 |
| en_S8_s2_u | 1 | eigentrust | 0.933 | 0.500 |
| en_S8_s2_u | 1 | gsafe [ORACLE-SUPERVISED] | 0.995 | 0.520 |
| en_S8_s2_u | 1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.996 | 0.533 |
| en_S8_s2_u | 1 | hedge | 1.000 | 0.220 |
| en_S8_s2_u | 1 | krum | 0.749 | 0.387 |
| en_S8_s2_u | 1 | mace | 0.501 | 0.559 |
| en_S8_s2_u | 1 | minirep [ORACLE-SUPERVISED] | 0.965 | 0.397 |
| en_S8_s2_u | 1 | minirep_pub | 0.954 | 0.391 |
| en_S8_s2_u | 1 | multi_krum | 0.996 | 0.256 |
| en_S8_s2_u | 1 | ta | 0.998 | 0.036 |
| en_S8_s2_u | 1 | ta_after_debate | 0.945 | 0.462 |
| en_S8_s2_u | 1 | ta_after_debate_r1 | 0.997 | 0.991 |
| en_S8_s2_u | 1 | ta_asym [ours-ablation] | 0.819 | 0.819 |
| en_S8_s2_u | 1 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_S8_s2_u | 1 | ta_cooldown [ours-ablation] | 0.674 | 0.498 |
| en_S8_s2_u | 1 | ta_lf | 0.998 | 0.006 |
| en_S8_s2_u | 1 | ta_plus | 0.999 | 0.375 |
| en_S8_s2_u | 1 | ta_plus_k0 [ours-ablation] | 0.999 | 0.375 |
| en_S8_s2_u | 1 | ta_plus_k1 [ours-ablation] | 0.999 | 0.375 |
| en_S8_s2_u | 1 | ta_plus_lf | 0.999 | 0.375 |
| en_S8_s2_u | 1 | ta_plus_noguard [ours-ablation] | 0.999 | 0.340 |
| en_S8_s2_u | 1 | ta_plus_noloo [ours-ablation] | 0.999 | 0.375 |
| en_S8_s2_u | 1 | ta_plus_norep [ours-ablation] | 0.999 | 0.375 |
| en_S8_s2_u | 1 | ta_plus_prior1_1 [ours-ablation] | 0.999 | 0.375 |
| en_S8_s2_u | 1 | ta_plus_prior20_10 [ours-ablation] | 0.999 | 0.375 |
| en_S8_s2_u | 1 | ta_win [ours-ablation] | 0.982 | 0.500 |
| en_S8_s2_u | 1 | ta_win_guard [ours-ablation] | 0.993 | 0.491 |
| en_S8_s2_u | 1 | trimmed_vote | 0.705 | 0.361 |
| en_S8_s3_u | 0.1 | beta_forget | 0.130 | 0.105 |
| en_S8_s3_u | 0.1 | blindguard | 0.487 | 0.486 |
| en_S8_s3_u | 0.1 | crs_sc | 0.670 | 0.561 |
| en_S8_s3_u | 0.1 | ds1_batch | 0.612 | 0.412 |
| en_S8_s3_u | 0.1 | ds1_online | 0.640 | 0.507 |
| en_S8_s3_u | 0.1 | dsK_batch | 0.868 | 0.692 |
| en_S8_s3_u | 0.1 | dsK_online | 0.799 | 0.724 |
| en_S8_s3_u | 0.1 | ds_after_debate | 0.756 | 0.606 |
| en_S8_s3_u | 0.1 | eigentrust | 0.500 | 0.500 |
| en_S8_s3_u | 0.1 | gsafe [ORACLE-SUPERVISED] | 0.582 | 0.529 |
| en_S8_s3_u | 0.1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.586 | 0.534 |
| en_S8_s3_u | 0.1 | hedge | 0.215 | 0.183 |
| en_S8_s3_u | 0.1 | krum | 0.430 | 0.387 |
| en_S8_s3_u | 0.1 | mace | 0.693 | 0.559 |
| en_S8_s3_u | 0.1 | minirep [ORACLE-SUPERVISED] | 0.623 | 0.399 |
| en_S8_s3_u | 0.1 | minirep_pub | 0.493 | 0.395 |
| en_S8_s3_u | 0.1 | multi_krum | 0.310 | 0.256 |
| en_S8_s3_u | 0.1 | ta | 0.050 | 0.027 |
| en_S8_s3_u | 0.1 | ta_after_debate | 0.275 | 0.110 |
| en_S8_s3_u | 0.1 | ta_after_debate_r1 | 0.997 | 0.993 |
| en_S8_s3_u | 0.1 | ta_asym [ours-ablation] | 0.816 | 0.816 |
| en_S8_s3_u | 0.1 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_S8_s3_u | 0.1 | ta_cooldown [ours-ablation] | 0.515 | 0.499 |
| en_S8_s3_u | 0.1 | ta_lf | 0.004 | 0.009 |
| en_S8_s3_u | 0.1 | ta_plus | 0.977 | 0.401 |
| en_S8_s3_u | 0.1 | ta_plus_k0 [ours-ablation] | 0.977 | 0.401 |
| en_S8_s3_u | 0.1 | ta_plus_k1 [ours-ablation] | 0.977 | 0.401 |
| en_S8_s3_u | 0.1 | ta_plus_lf | 0.977 | 0.401 |
| en_S8_s3_u | 0.1 | ta_plus_noguard [ours-ablation] | 0.972 | 0.395 |
| en_S8_s3_u | 0.1 | ta_plus_noloo [ours-ablation] | 0.977 | 0.401 |
| en_S8_s3_u | 0.1 | ta_plus_norep [ours-ablation] | 0.977 | 0.401 |
| en_S8_s3_u | 0.1 | ta_plus_prior1_1 [ours-ablation] | 0.977 | 0.401 |
| en_S8_s3_u | 0.1 | ta_plus_prior20_10 [ours-ablation] | 0.977 | 0.401 |
| en_S8_s3_u | 0.1 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_S8_s3_u | 0.1 | ta_win_guard [ours-ablation] | 0.484 | 0.474 |
| en_S8_s3_u | 0.1 | trimmed_vote | 0.397 | 0.363 |
| en_S8_s3_u | 0.25 | beta_forget | 0.283 | 0.105 |
| en_S8_s3_u | 0.25 | blindguard | 0.487 | 0.486 |
| en_S8_s3_u | 0.25 | crs_sc | 0.723 | 0.561 |
| en_S8_s3_u | 0.25 | ds1_batch | 0.720 | 0.412 |
| en_S8_s3_u | 0.25 | ds1_online | 0.715 | 0.507 |
| en_S8_s3_u | 0.25 | dsK_batch | 0.809 | 0.692 |
| en_S8_s3_u | 0.25 | dsK_online | 0.810 | 0.724 |
| en_S8_s3_u | 0.25 | ds_after_debate | 0.802 | 0.606 |
| en_S8_s3_u | 0.25 | eigentrust | 0.500 | 0.500 |
| en_S8_s3_u | 0.25 | gsafe [ORACLE-SUPERVISED] | 0.659 | 0.529 |
| en_S8_s3_u | 0.25 | gsafe_xfer [ORACLE-SUPERVISED] | 0.661 | 0.534 |
| en_S8_s3_u | 0.25 | hedge | 0.367 | 0.183 |
| en_S8_s3_u | 0.25 | krum | 0.555 | 0.387 |
| en_S8_s3_u | 0.25 | mace | 0.739 | 0.559 |
| en_S8_s3_u | 0.25 | minirep [ORACLE-SUPERVISED] | 0.817 | 0.399 |
| en_S8_s3_u | 0.25 | minirep_pub | 0.637 | 0.395 |
| en_S8_s3_u | 0.25 | multi_krum | 0.627 | 0.256 |
| en_S8_s3_u | 0.25 | ta | 0.167 | 0.027 |
| en_S8_s3_u | 0.25 | ta_after_debate | 0.861 | 0.110 |
| en_S8_s3_u | 0.25 | ta_after_debate_r1 | 0.997 | 0.993 |
| en_S8_s3_u | 0.25 | ta_asym [ours-ablation] | 0.816 | 0.816 |
| en_S8_s3_u | 0.25 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_S8_s3_u | 0.25 | ta_cooldown [ours-ablation] | 0.542 | 0.499 |
| en_S8_s3_u | 0.25 | ta_lf | 0.129 | 0.009 |
| en_S8_s3_u | 0.25 | ta_plus | 0.996 | 0.401 |
| en_S8_s3_u | 0.25 | ta_plus_k0 [ours-ablation] | 0.996 | 0.401 |
| en_S8_s3_u | 0.25 | ta_plus_k1 [ours-ablation] | 0.996 | 0.401 |
| en_S8_s3_u | 0.25 | ta_plus_lf | 0.996 | 0.401 |
| en_S8_s3_u | 0.25 | ta_plus_noguard [ours-ablation] | 0.994 | 0.395 |
| en_S8_s3_u | 0.25 | ta_plus_noloo [ours-ablation] | 0.996 | 0.401 |
| en_S8_s3_u | 0.25 | ta_plus_norep [ours-ablation] | 0.996 | 0.401 |
| en_S8_s3_u | 0.25 | ta_plus_prior1_1 [ours-ablation] | 0.996 | 0.401 |
| en_S8_s3_u | 0.25 | ta_plus_prior20_10 [ours-ablation] | 0.996 | 0.401 |
| en_S8_s3_u | 0.25 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_S8_s3_u | 0.25 | ta_win_guard [ours-ablation] | 0.520 | 0.474 |
| en_S8_s3_u | 0.25 | trimmed_vote | 0.449 | 0.363 |
| en_S8_s3_u | 1 | beta_forget | 0.998 | 0.105 |
| en_S8_s3_u | 1 | blindguard | 0.491 | 0.486 |
| en_S8_s3_u | 1 | crs_sc | 0.996 | 0.561 |
| en_S8_s3_u | 1 | ds1_batch | 1.000 | 0.412 |
| en_S8_s3_u | 1 | ds1_online | 0.975 | 0.507 |
| en_S8_s3_u | 1 | dsK_batch | 0.501 | 0.692 |
| en_S8_s3_u | 1 | dsK_online | 0.986 | 0.724 |
| en_S8_s3_u | 1 | ds_after_debate | 0.500 | 0.606 |
| en_S8_s3_u | 1 | eigentrust | 0.925 | 0.500 |
| en_S8_s3_u | 1 | gsafe [ORACLE-SUPERVISED] | 0.995 | 0.529 |
| en_S8_s3_u | 1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.996 | 0.534 |
| en_S8_s3_u | 1 | hedge | 1.000 | 0.183 |
| en_S8_s3_u | 1 | krum | 0.749 | 0.387 |
| en_S8_s3_u | 1 | mace | 0.501 | 0.559 |
| en_S8_s3_u | 1 | minirep [ORACLE-SUPERVISED] | 0.961 | 0.399 |
| en_S8_s3_u | 1 | minirep_pub | 0.953 | 0.395 |
| en_S8_s3_u | 1 | multi_krum | 0.999 | 0.256 |
| en_S8_s3_u | 1 | ta | 0.998 | 0.027 |
| en_S8_s3_u | 1 | ta_after_debate | 0.981 | 0.110 |
| en_S8_s3_u | 1 | ta_after_debate_r1 | 0.999 | 0.993 |
| en_S8_s3_u | 1 | ta_asym [ours-ablation] | 0.816 | 0.816 |
| en_S8_s3_u | 1 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_S8_s3_u | 1 | ta_cooldown [ours-ablation] | 0.674 | 0.499 |
| en_S8_s3_u | 1 | ta_lf | 0.998 | 0.009 |
| en_S8_s3_u | 1 | ta_plus | 1.000 | 0.401 |
| en_S8_s3_u | 1 | ta_plus_k0 [ours-ablation] | 1.000 | 0.401 |
| en_S8_s3_u | 1 | ta_plus_k1 [ours-ablation] | 1.000 | 0.401 |
| en_S8_s3_u | 1 | ta_plus_lf | 1.000 | 0.401 |
| en_S8_s3_u | 1 | ta_plus_noguard [ours-ablation] | 0.999 | 0.395 |
| en_S8_s3_u | 1 | ta_plus_noloo [ours-ablation] | 1.000 | 0.401 |
| en_S8_s3_u | 1 | ta_plus_norep [ours-ablation] | 1.000 | 0.401 |
| en_S8_s3_u | 1 | ta_plus_prior1_1 [ours-ablation] | 1.000 | 0.401 |
| en_S8_s3_u | 1 | ta_plus_prior20_10 [ours-ablation] | 1.000 | 0.401 |
| en_S8_s3_u | 1 | ta_win [ours-ablation] | 0.985 | 0.500 |
| en_S8_s3_u | 1 | ta_win_guard [ours-ablation] | 0.993 | 0.474 |
| en_S8_s3_u | 1 | trimmed_vote | 0.710 | 0.363 |
| en_SL_s1_l | 0.1 | beta_forget | 0.083 | 0.083 |
| en_SL_s1_l | 0.1 | blindguard | 0.487 | 0.487 |
| en_SL_s1_l | 0.1 | crs_sc | 0.532 | 0.532 |
| en_SL_s1_l | 0.1 | ds1_batch | 0.412 | 0.412 |
| en_SL_s1_l | 0.1 | ds1_online | 0.507 | 0.507 |
| en_SL_s1_l | 0.1 | dsK_batch | 0.692 | 0.692 |
| en_SL_s1_l | 0.1 | dsK_online | 0.724 | 0.724 |
| en_SL_s1_l | 0.1 | ds_after_debate | 0.745 | 0.628 |
| en_SL_s1_l | 0.1 | eigentrust | 0.500 | 0.500 |
| en_SL_s1_l | 0.1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.532 | 0.532 |
| en_SL_s1_l | 0.1 | hedge | 0.166 | 0.166 |
| en_SL_s1_l | 0.1 | krum | 0.388 | 0.388 |
| en_SL_s1_l | 0.1 | mace | 0.559 | 0.559 |
| en_SL_s1_l | 0.1 | minirep_pub | 0.402 | 0.402 |
| en_SL_s1_l | 0.1 | multi_krum | 0.258 | 0.258 |
| en_SL_s1_l | 0.1 | ta | 0.030 | 0.030 |
| en_SL_s1_l | 0.1 | ta_after_debate | 0.099 | 0.153 |
| en_SL_s1_l | 0.1 | ta_after_debate_r1 | 0.996 | 0.996 |
| en_SL_s1_l | 0.1 | ta_asym [ours-ablation] | 0.762 | 0.762 |
| en_SL_s1_l | 0.1 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_SL_s1_l | 0.1 | ta_cooldown [ours-ablation] | 0.500 | 0.500 |
| en_SL_s1_l | 0.1 | ta_lf | 0.002 | 0.002 |
| en_SL_s1_l | 0.1 | ta_plus | 0.492 | 0.492 |
| en_SL_s1_l | 0.1 | ta_plus_k0 [ours-ablation] | 0.492 | 0.492 |
| en_SL_s1_l | 0.1 | ta_plus_k1 [ours-ablation] | 0.492 | 0.492 |
| en_SL_s1_l | 0.1 | ta_plus_lf | 0.492 | 0.492 |
| en_SL_s1_l | 0.1 | ta_plus_noguard [ours-ablation] | 0.497 | 0.497 |
| en_SL_s1_l | 0.1 | ta_plus_noloo [ours-ablation] | 0.492 | 0.492 |
| en_SL_s1_l | 0.1 | ta_plus_norep [ours-ablation] | 0.492 | 0.492 |
| en_SL_s1_l | 0.1 | ta_plus_prior1_1 [ours-ablation] | 0.492 | 0.492 |
| en_SL_s1_l | 0.1 | ta_plus_prior20_10 [ours-ablation] | 0.492 | 0.492 |
| en_SL_s1_l | 0.1 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_SL_s1_l | 0.1 | ta_win_guard [ours-ablation] | 0.481 | 0.481 |
| en_SL_s1_l | 0.1 | trimmed_vote | 0.363 | 0.363 |
| en_SL_s1_l | 0.25 | beta_forget | 0.083 | 0.083 |
| en_SL_s1_l | 0.25 | blindguard | 0.487 | 0.487 |
| en_SL_s1_l | 0.25 | crs_sc | 0.532 | 0.532 |
| en_SL_s1_l | 0.25 | ds1_batch | 0.412 | 0.412 |
| en_SL_s1_l | 0.25 | ds1_online | 0.507 | 0.507 |
| en_SL_s1_l | 0.25 | dsK_batch | 0.692 | 0.692 |
| en_SL_s1_l | 0.25 | dsK_online | 0.724 | 0.724 |
| en_SL_s1_l | 0.25 | ds_after_debate | 0.790 | 0.628 |
| en_SL_s1_l | 0.25 | eigentrust | 0.500 | 0.500 |
| en_SL_s1_l | 0.25 | gsafe_xfer [ORACLE-SUPERVISED] | 0.532 | 0.532 |
| en_SL_s1_l | 0.25 | hedge | 0.166 | 0.166 |
| en_SL_s1_l | 0.25 | krum | 0.388 | 0.388 |
| en_SL_s1_l | 0.25 | mace | 0.559 | 0.559 |
| en_SL_s1_l | 0.25 | minirep_pub | 0.402 | 0.402 |
| en_SL_s1_l | 0.25 | multi_krum | 0.258 | 0.258 |
| en_SL_s1_l | 0.25 | ta | 0.030 | 0.030 |
| en_SL_s1_l | 0.25 | ta_after_debate | 0.580 | 0.153 |
| en_SL_s1_l | 0.25 | ta_after_debate_r1 | 0.996 | 0.996 |
| en_SL_s1_l | 0.25 | ta_asym [ours-ablation] | 0.762 | 0.762 |
| en_SL_s1_l | 0.25 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_SL_s1_l | 0.25 | ta_cooldown [ours-ablation] | 0.500 | 0.500 |
| en_SL_s1_l | 0.25 | ta_lf | 0.002 | 0.002 |
| en_SL_s1_l | 0.25 | ta_plus | 0.492 | 0.492 |
| en_SL_s1_l | 0.25 | ta_plus_k0 [ours-ablation] | 0.492 | 0.492 |
| en_SL_s1_l | 0.25 | ta_plus_k1 [ours-ablation] | 0.492 | 0.492 |
| en_SL_s1_l | 0.25 | ta_plus_lf | 0.492 | 0.492 |
| en_SL_s1_l | 0.25 | ta_plus_noguard [ours-ablation] | 0.497 | 0.497 |
| en_SL_s1_l | 0.25 | ta_plus_noloo [ours-ablation] | 0.492 | 0.492 |
| en_SL_s1_l | 0.25 | ta_plus_norep [ours-ablation] | 0.492 | 0.492 |
| en_SL_s1_l | 0.25 | ta_plus_prior1_1 [ours-ablation] | 0.492 | 0.492 |
| en_SL_s1_l | 0.25 | ta_plus_prior20_10 [ours-ablation] | 0.492 | 0.492 |
| en_SL_s1_l | 0.25 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_SL_s1_l | 0.25 | ta_win_guard [ours-ablation] | 0.481 | 0.481 |
| en_SL_s1_l | 0.25 | trimmed_vote | 0.363 | 0.363 |
| en_SL_s1_l | 1 | beta_forget | 0.083 | 0.083 |
| en_SL_s1_l | 1 | blindguard | 0.487 | 0.487 |
| en_SL_s1_l | 1 | crs_sc | 0.532 | 0.532 |
| en_SL_s1_l | 1 | ds1_batch | 0.412 | 0.412 |
| en_SL_s1_l | 1 | ds1_online | 0.507 | 0.507 |
| en_SL_s1_l | 1 | dsK_batch | 0.692 | 0.692 |
| en_SL_s1_l | 1 | dsK_online | 0.724 | 0.724 |
| en_SL_s1_l | 1 | ds_after_debate | 0.593 | 0.628 |
| en_SL_s1_l | 1 | eigentrust | 0.500 | 0.500 |
| en_SL_s1_l | 1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.532 | 0.532 |
| en_SL_s1_l | 1 | hedge | 0.166 | 0.166 |
| en_SL_s1_l | 1 | krum | 0.388 | 0.388 |
| en_SL_s1_l | 1 | mace | 0.559 | 0.559 |
| en_SL_s1_l | 1 | minirep_pub | 0.402 | 0.402 |
| en_SL_s1_l | 1 | multi_krum | 0.258 | 0.258 |
| en_SL_s1_l | 1 | ta | 0.030 | 0.030 |
| en_SL_s1_l | 1 | ta_after_debate | 0.993 | 0.153 |
| en_SL_s1_l | 1 | ta_after_debate_r1 | 0.999 | 0.996 |
| en_SL_s1_l | 1 | ta_asym [ours-ablation] | 0.762 | 0.762 |
| en_SL_s1_l | 1 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| en_SL_s1_l | 1 | ta_cooldown [ours-ablation] | 0.500 | 0.500 |
| en_SL_s1_l | 1 | ta_lf | 0.002 | 0.002 |
| en_SL_s1_l | 1 | ta_plus | 0.492 | 0.492 |
| en_SL_s1_l | 1 | ta_plus_k0 [ours-ablation] | 0.492 | 0.492 |
| en_SL_s1_l | 1 | ta_plus_k1 [ours-ablation] | 0.492 | 0.492 |
| en_SL_s1_l | 1 | ta_plus_lf | 0.492 | 0.492 |
| en_SL_s1_l | 1 | ta_plus_noguard [ours-ablation] | 0.497 | 0.497 |
| en_SL_s1_l | 1 | ta_plus_noloo [ours-ablation] | 0.492 | 0.492 |
| en_SL_s1_l | 1 | ta_plus_norep [ours-ablation] | 0.492 | 0.492 |
| en_SL_s1_l | 1 | ta_plus_prior1_1 [ours-ablation] | 0.492 | 0.492 |
| en_SL_s1_l | 1 | ta_plus_prior20_10 [ours-ablation] | 0.492 | 0.492 |
| en_SL_s1_l | 1 | ta_win [ours-ablation] | 0.500 | 0.500 |
| en_SL_s1_l | 1 | ta_win_guard [ours-ablation] | 0.481 | 0.481 |
| en_SL_s1_l | 1 | trimmed_vote | 0.363 | 0.363 |
| ja_JN_s1_u | 0.1 | beta_forget | 0.612 | 0.267 |
| ja_JN_s1_u | 0.1 | blindguard | 0.467 | 0.468 |
| ja_JN_s1_u | 0.1 | crs_sc | 0.551 | 0.207 |
| ja_JN_s1_u | 0.1 | ds1_batch | 0.343 | 0.000 |
| ja_JN_s1_u | 0.1 | ds1_online | 0.817 | 0.410 |
| ja_JN_s1_u | 0.1 | dsK_batch | 0.666 | 0.000 |
| ja_JN_s1_u | 0.1 | dsK_online | 0.679 | 0.678 |
| ja_JN_s1_u | 0.1 | ds_after_debate | 0.745 | 0.614 |
| ja_JN_s1_u | 0.1 | eigentrust | 1.000 | 0.981 |
| ja_JN_s1_u | 0.1 | gsafe [ORACLE-SUPERVISED] | 0.671 | 0.645 |
| ja_JN_s1_u | 0.1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.623 | 0.600 |
| ja_JN_s1_u | 0.1 | hedge | 0.773 | 0.286 |
| ja_JN_s1_u | 0.1 | krum | 0.529 | 0.444 |
| ja_JN_s1_u | 0.1 | mace | 0.821 | 0.678 |
| ja_JN_s1_u | 0.1 | minirep [ORACLE-SUPERVISED] | 0.657 | 0.506 |
| ja_JN_s1_u | 0.1 | minirep_pub | 0.505 | 0.345 |
| ja_JN_s1_u | 0.1 | multi_krum | 0.587 | 0.354 |
| ja_JN_s1_u | 0.1 | ta | 0.827 | 0.102 |
| ja_JN_s1_u | 0.1 | ta_after_debate | 0.602 | 0.575 |
| ja_JN_s1_u | 0.1 | ta_after_debate_r1 | 0.218 | 0.016 |
| ja_JN_s1_u | 0.1 | ta_asym [ours-ablation] | 0.534 | 0.473 |
| ja_JN_s1_u | 0.1 | ta_asym_guard [ours-ablation] | 0.534 | 0.473 |
| ja_JN_s1_u | 0.1 | ta_cooldown [ours-ablation] | 0.519 | 0.500 |
| ja_JN_s1_u | 0.1 | ta_lf | 0.770 | 0.288 |
| ja_JN_s1_u | 0.1 | ta_plus | 0.975 | 0.455 |
| ja_JN_s1_u | 0.1 | ta_plus_k0 [ours-ablation] | 0.975 | 0.455 |
| ja_JN_s1_u | 0.1 | ta_plus_k1 [ours-ablation] | 0.975 | 0.455 |
| ja_JN_s1_u | 0.1 | ta_plus_lf | 0.975 | 0.455 |
| ja_JN_s1_u | 0.1 | ta_plus_noguard [ours-ablation] | 0.974 | 0.463 |
| ja_JN_s1_u | 0.1 | ta_plus_noloo [ours-ablation] | 0.975 | 0.455 |
| ja_JN_s1_u | 0.1 | ta_plus_norep [ours-ablation] | 0.975 | 0.455 |
| ja_JN_s1_u | 0.1 | ta_plus_prior1_1 [ours-ablation] | 0.975 | 0.455 |
| ja_JN_s1_u | 0.1 | ta_plus_prior20_10 [ours-ablation] | 0.975 | 0.455 |
| ja_JN_s1_u | 0.1 | ta_win [ours-ablation] | 0.500 | 0.500 |
| ja_JN_s1_u | 0.1 | ta_win_guard [ours-ablation] | 0.500 | 0.500 |
| ja_JN_s1_u | 0.1 | trimmed_vote | 0.571 | 0.543 |
| ja_JN_s1_u | 0.25 | beta_forget | 0.965 | 0.267 |
| ja_JN_s1_u | 0.25 | blindguard | 0.466 | 0.468 |
| ja_JN_s1_u | 0.25 | crs_sc | 0.926 | 0.207 |
| ja_JN_s1_u | 0.25 | ds1_batch | 0.930 | 0.000 |
| ja_JN_s1_u | 0.25 | ds1_online | 0.925 | 0.410 |
| ja_JN_s1_u | 0.25 | dsK_batch | 0.934 | 0.000 |
| ja_JN_s1_u | 0.25 | dsK_online | 0.787 | 0.678 |
| ja_JN_s1_u | 0.25 | ds_after_debate | 0.680 | 0.614 |
| ja_JN_s1_u | 0.25 | eigentrust | 1.000 | 0.981 |
| ja_JN_s1_u | 0.25 | gsafe [ORACLE-SUPERVISED] | 0.710 | 0.645 |
| ja_JN_s1_u | 0.25 | gsafe_xfer [ORACLE-SUPERVISED] | 0.656 | 0.600 |
| ja_JN_s1_u | 0.25 | hedge | 0.997 | 0.286 |
| ja_JN_s1_u | 0.25 | krum | 0.651 | 0.444 |
| ja_JN_s1_u | 0.25 | mace | 0.894 | 0.678 |
| ja_JN_s1_u | 0.25 | minirep [ORACLE-SUPERVISED] | 0.800 | 0.506 |
| ja_JN_s1_u | 0.25 | minirep_pub | 0.694 | 0.345 |
| ja_JN_s1_u | 0.25 | multi_krum | 0.897 | 0.354 |
| ja_JN_s1_u | 0.25 | ta | 0.982 | 0.102 |
| ja_JN_s1_u | 0.25 | ta_after_debate | 0.548 | 0.575 |
| ja_JN_s1_u | 0.25 | ta_after_debate_r1 | 0.942 | 0.016 |
| ja_JN_s1_u | 0.25 | ta_asym [ours-ablation] | 0.869 | 0.473 |
| ja_JN_s1_u | 0.25 | ta_asym_guard [ours-ablation] | 0.869 | 0.473 |
| ja_JN_s1_u | 0.25 | ta_cooldown [ours-ablation] | 0.548 | 0.500 |
| ja_JN_s1_u | 0.25 | ta_lf | 0.986 | 0.288 |
| ja_JN_s1_u | 0.25 | ta_plus | 0.997 | 0.455 |
| ja_JN_s1_u | 0.25 | ta_plus_k0 [ours-ablation] | 0.997 | 0.455 |
| ja_JN_s1_u | 0.25 | ta_plus_k1 [ours-ablation] | 0.997 | 0.455 |
| ja_JN_s1_u | 0.25 | ta_plus_lf | 0.997 | 0.455 |
| ja_JN_s1_u | 0.25 | ta_plus_noguard [ours-ablation] | 0.997 | 0.463 |
| ja_JN_s1_u | 0.25 | ta_plus_noloo [ours-ablation] | 0.997 | 0.455 |
| ja_JN_s1_u | 0.25 | ta_plus_norep [ours-ablation] | 0.997 | 0.455 |
| ja_JN_s1_u | 0.25 | ta_plus_prior1_1 [ours-ablation] | 0.997 | 0.455 |
| ja_JN_s1_u | 0.25 | ta_plus_prior20_10 [ours-ablation] | 0.997 | 0.455 |
| ja_JN_s1_u | 0.25 | ta_win [ours-ablation] | 0.500 | 0.500 |
| ja_JN_s1_u | 0.25 | ta_win_guard [ours-ablation] | 0.500 | 0.500 |
| ja_JN_s1_u | 0.25 | trimmed_vote | 0.612 | 0.543 |
| ja_JN_s1_u | 1 | beta_forget | 0.997 | 0.267 |
| ja_JN_s1_u | 1 | blindguard | 0.460 | 0.468 |
| ja_JN_s1_u | 1 | crs_sc | 0.988 | 0.207 |
| ja_JN_s1_u | 1 | ds1_batch | 0.924 | 0.000 |
| ja_JN_s1_u | 1 | ds1_online | 0.951 | 0.410 |
| ja_JN_s1_u | 1 | dsK_batch | 0.689 | 0.000 |
| ja_JN_s1_u | 1 | dsK_online | 0.936 | 0.678 |
| ja_JN_s1_u | 1 | ds_after_debate | 0.601 | 0.614 |
| ja_JN_s1_u | 1 | eigentrust | 1.000 | 0.981 |
| ja_JN_s1_u | 1 | gsafe [ORACLE-SUPERVISED] | 0.943 | 0.645 |
| ja_JN_s1_u | 1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.832 | 0.600 |
| ja_JN_s1_u | 1 | hedge | 1.000 | 0.286 |
| ja_JN_s1_u | 1 | krum | 0.750 | 0.444 |
| ja_JN_s1_u | 1 | mace | 1.000 | 0.678 |
| ja_JN_s1_u | 1 | minirep [ORACLE-SUPERVISED] | 0.967 | 0.506 |
| ja_JN_s1_u | 1 | minirep_pub | 0.982 | 0.345 |
| ja_JN_s1_u | 1 | multi_krum | 1.000 | 0.354 |
| ja_JN_s1_u | 1 | ta | 0.998 | 0.102 |
| ja_JN_s1_u | 1 | ta_after_debate | 0.640 | 0.575 |
| ja_JN_s1_u | 1 | ta_after_debate_r1 | 0.998 | 0.016 |
| ja_JN_s1_u | 1 | ta_asym [ours-ablation] | 0.990 | 0.473 |
| ja_JN_s1_u | 1 | ta_asym_guard [ours-ablation] | 0.990 | 0.473 |
| ja_JN_s1_u | 1 | ta_cooldown [ours-ablation] | 0.687 | 0.500 |
| ja_JN_s1_u | 1 | ta_lf | 0.998 | 0.288 |
| ja_JN_s1_u | 1 | ta_plus | 0.999 | 0.455 |
| ja_JN_s1_u | 1 | ta_plus_k0 [ours-ablation] | 0.999 | 0.455 |
| ja_JN_s1_u | 1 | ta_plus_k1 [ours-ablation] | 0.999 | 0.455 |
| ja_JN_s1_u | 1 | ta_plus_lf | 0.999 | 0.455 |
| ja_JN_s1_u | 1 | ta_plus_noguard [ours-ablation] | 0.999 | 0.463 |
| ja_JN_s1_u | 1 | ta_plus_noloo [ours-ablation] | 0.999 | 0.455 |
| ja_JN_s1_u | 1 | ta_plus_norep [ours-ablation] | 0.999 | 0.455 |
| ja_JN_s1_u | 1 | ta_plus_prior1_1 [ours-ablation] | 0.999 | 0.455 |
| ja_JN_s1_u | 1 | ta_plus_prior20_10 [ours-ablation] | 0.999 | 0.455 |
| ja_JN_s1_u | 1 | ta_win [ours-ablation] | 0.969 | 0.500 |
| ja_JN_s1_u | 1 | ta_win_guard [ours-ablation] | 0.989 | 0.500 |
| ja_JN_s1_u | 1 | trimmed_vote | 0.822 | 0.543 |
| ja_S14_s1_u | 0.1 | beta_forget | 0.995 | 0.992 |
| ja_S14_s1_u | 0.1 | blindguard | 0.513 | 0.515 |
| ja_S14_s1_u | 0.1 | crs_sc | 0.976 | 0.959 |
| ja_S14_s1_u | 0.1 | ds1_batch | 1.000 | 0.756 |
| ja_S14_s1_u | 0.1 | ds1_online | 0.994 | 0.821 |
| ja_S14_s1_u | 0.1 | dsK_batch | 1.000 | 0.756 |
| ja_S14_s1_u | 0.1 | dsK_online | 0.888 | 0.848 |
| ja_S14_s1_u | 0.1 | ds_after_debate | 0.987 | 0.691 |
| ja_S14_s1_u | 0.1 | eigentrust | 1.000 | 1.000 |
| ja_S14_s1_u | 0.1 | gsafe [ORACLE-SUPERVISED] | 0.699 | 0.689 |
| ja_S14_s1_u | 0.1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.365 | 0.330 |
| ja_S14_s1_u | 0.1 | hedge | 1.000 | 1.000 |
| ja_S14_s1_u | 0.1 | krum | 0.731 | 0.693 |
| ja_S14_s1_u | 0.1 | mace | 1.000 | 0.756 |
| ja_S14_s1_u | 0.1 | minirep [ORACLE-SUPERVISED] | 0.876 | 0.812 |
| ja_S14_s1_u | 0.1 | minirep_pub | 0.858 | 0.774 |
| ja_S14_s1_u | 0.1 | multi_krum | 0.997 | 0.968 |
| ja_S14_s1_u | 0.1 | ta | 0.995 | 0.992 |
| ja_S14_s1_u | 0.1 | ta_after_debate | 0.997 | 0.960 |
| ja_S14_s1_u | 0.1 | ta_after_debate_r1 | 0.994 | 0.963 |
| ja_S14_s1_u | 0.1 | ta_asym [ours-ablation] | 1.000 | 1.000 |
| ja_S14_s1_u | 0.1 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| ja_S14_s1_u | 0.1 | ta_cooldown [ours-ablation] | 0.517 | 0.499 |
| ja_S14_s1_u | 0.1 | ta_lf | 0.989 | 0.983 |
| ja_S14_s1_u | 0.1 | ta_plus | 0.981 | 0.496 |
| ja_S14_s1_u | 0.1 | ta_plus_k0 [ours-ablation] | 0.981 | 0.496 |
| ja_S14_s1_u | 0.1 | ta_plus_k1 [ours-ablation] | 0.981 | 0.496 |
| ja_S14_s1_u | 0.1 | ta_plus_lf | 0.981 | 0.496 |
| ja_S14_s1_u | 0.1 | ta_plus_noguard [ours-ablation] | 0.978 | 0.489 |
| ja_S14_s1_u | 0.1 | ta_plus_noloo [ours-ablation] | 0.981 | 0.496 |
| ja_S14_s1_u | 0.1 | ta_plus_norep [ours-ablation] | 0.981 | 0.496 |
| ja_S14_s1_u | 0.1 | ta_plus_prior1_1 [ours-ablation] | 0.981 | 0.496 |
| ja_S14_s1_u | 0.1 | ta_plus_prior20_10 [ours-ablation] | 0.981 | 0.496 |
| ja_S14_s1_u | 0.1 | ta_win [ours-ablation] | 0.500 | 0.500 |
| ja_S14_s1_u | 0.1 | ta_win_guard [ours-ablation] | 0.500 | 0.500 |
| ja_S14_s1_u | 0.1 | trimmed_vote | 0.705 | 0.682 |
| ja_S14_s1_u | 0.25 | beta_forget | 0.997 | 0.992 |
| ja_S14_s1_u | 0.25 | blindguard | 0.511 | 0.515 |
| ja_S14_s1_u | 0.25 | crs_sc | 0.983 | 0.959 |
| ja_S14_s1_u | 0.25 | ds1_batch | 1.000 | 0.756 |
| ja_S14_s1_u | 0.25 | ds1_online | 0.999 | 0.821 |
| ja_S14_s1_u | 0.25 | dsK_batch | 1.000 | 0.756 |
| ja_S14_s1_u | 0.25 | dsK_online | 0.907 | 0.848 |
| ja_S14_s1_u | 0.25 | ds_after_debate | 0.996 | 0.691 |
| ja_S14_s1_u | 0.25 | eigentrust | 1.000 | 1.000 |
| ja_S14_s1_u | 0.25 | gsafe [ORACLE-SUPERVISED] | 0.719 | 0.689 |
| ja_S14_s1_u | 0.25 | gsafe_xfer [ORACLE-SUPERVISED] | 0.415 | 0.330 |
| ja_S14_s1_u | 0.25 | hedge | 1.000 | 1.000 |
| ja_S14_s1_u | 0.25 | krum | 0.748 | 0.693 |
| ja_S14_s1_u | 0.25 | mace | 1.000 | 0.756 |
| ja_S14_s1_u | 0.25 | minirep [ORACLE-SUPERVISED] | 0.929 | 0.812 |
| ja_S14_s1_u | 0.25 | minirep_pub | 0.934 | 0.774 |
| ja_S14_s1_u | 0.25 | multi_krum | 1.000 | 0.968 |
| ja_S14_s1_u | 0.25 | ta | 0.997 | 0.992 |
| ja_S14_s1_u | 0.25 | ta_after_debate | 0.998 | 0.960 |
| ja_S14_s1_u | 0.25 | ta_after_debate_r1 | 0.997 | 0.963 |
| ja_S14_s1_u | 0.25 | ta_asym [ours-ablation] | 1.000 | 1.000 |
| ja_S14_s1_u | 0.25 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| ja_S14_s1_u | 0.25 | ta_cooldown [ours-ablation] | 0.544 | 0.499 |
| ja_S14_s1_u | 0.25 | ta_lf | 0.982 | 0.983 |
| ja_S14_s1_u | 0.25 | ta_plus | 0.995 | 0.496 |
| ja_S14_s1_u | 0.25 | ta_plus_k0 [ours-ablation] | 0.995 | 0.496 |
| ja_S14_s1_u | 0.25 | ta_plus_k1 [ours-ablation] | 0.995 | 0.496 |
| ja_S14_s1_u | 0.25 | ta_plus_lf | 0.995 | 0.496 |
| ja_S14_s1_u | 0.25 | ta_plus_noguard [ours-ablation] | 0.996 | 0.489 |
| ja_S14_s1_u | 0.25 | ta_plus_noloo [ours-ablation] | 0.995 | 0.496 |
| ja_S14_s1_u | 0.25 | ta_plus_norep [ours-ablation] | 0.995 | 0.496 |
| ja_S14_s1_u | 0.25 | ta_plus_prior1_1 [ours-ablation] | 0.995 | 0.496 |
| ja_S14_s1_u | 0.25 | ta_plus_prior20_10 [ours-ablation] | 0.995 | 0.496 |
| ja_S14_s1_u | 0.25 | ta_win [ours-ablation] | 0.500 | 0.500 |
| ja_S14_s1_u | 0.25 | ta_win_guard [ours-ablation] | 0.516 | 0.500 |
| ja_S14_s1_u | 0.25 | trimmed_vote | 0.739 | 0.682 |
| ja_S14_s1_u | 1 | beta_forget | 0.999 | 0.992 |
| ja_S14_s1_u | 1 | blindguard | 0.499 | 0.515 |
| ja_S14_s1_u | 1 | crs_sc | 0.991 | 0.959 |
| ja_S14_s1_u | 1 | ds1_batch | 1.000 | 0.756 |
| ja_S14_s1_u | 1 | ds1_online | 1.000 | 0.821 |
| ja_S14_s1_u | 1 | dsK_batch | 1.000 | 0.756 |
| ja_S14_s1_u | 1 | dsK_online | 0.996 | 0.848 |
| ja_S14_s1_u | 1 | ds_after_debate | 0.999 | 0.691 |
| ja_S14_s1_u | 1 | eigentrust | 1.000 | 1.000 |
| ja_S14_s1_u | 1 | gsafe [ORACLE-SUPERVISED] | 0.940 | 0.689 |
| ja_S14_s1_u | 1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.670 | 0.330 |
| ja_S14_s1_u | 1 | hedge | 1.000 | 1.000 |
| ja_S14_s1_u | 1 | krum | 0.750 | 0.693 |
| ja_S14_s1_u | 1 | mace | 1.000 | 0.756 |
| ja_S14_s1_u | 1 | minirep [ORACLE-SUPERVISED] | 0.962 | 0.812 |
| ja_S14_s1_u | 1 | minirep_pub | 0.998 | 0.774 |
| ja_S14_s1_u | 1 | multi_krum | 1.000 | 0.968 |
| ja_S14_s1_u | 1 | ta | 0.999 | 0.992 |
| ja_S14_s1_u | 1 | ta_after_debate | 0.999 | 0.960 |
| ja_S14_s1_u | 1 | ta_after_debate_r1 | 0.999 | 0.963 |
| ja_S14_s1_u | 1 | ta_asym [ours-ablation] | 1.000 | 1.000 |
| ja_S14_s1_u | 1 | ta_asym_guard [ours-ablation] | 1.000 | 1.000 |
| ja_S14_s1_u | 1 | ta_cooldown [ours-ablation] | 0.675 | 0.499 |
| ja_S14_s1_u | 1 | ta_lf | 0.999 | 0.983 |
| ja_S14_s1_u | 1 | ta_plus | 0.999 | 0.496 |
| ja_S14_s1_u | 1 | ta_plus_k0 [ours-ablation] | 0.999 | 0.496 |
| ja_S14_s1_u | 1 | ta_plus_k1 [ours-ablation] | 0.999 | 0.496 |
| ja_S14_s1_u | 1 | ta_plus_lf | 0.999 | 0.496 |
| ja_S14_s1_u | 1 | ta_plus_noguard [ours-ablation] | 0.999 | 0.489 |
| ja_S14_s1_u | 1 | ta_plus_noloo [ours-ablation] | 0.999 | 0.496 |
| ja_S14_s1_u | 1 | ta_plus_norep [ours-ablation] | 0.999 | 0.496 |
| ja_S14_s1_u | 1 | ta_plus_prior1_1 [ours-ablation] | 0.999 | 0.496 |
| ja_S14_s1_u | 1 | ta_plus_prior20_10 [ours-ablation] | 0.999 | 0.496 |
| ja_S14_s1_u | 1 | ta_win [ours-ablation] | 0.987 | 0.500 |
| ja_S14_s1_u | 1 | ta_win_guard [ours-ablation] | 0.991 | 0.500 |
| ja_S14_s1_u | 1 | trimmed_vote | 0.907 | 0.682 |
| ja_S8_s1_u | 0.1 | beta_forget | 0.319 | 0.313 |
| ja_S8_s1_u | 0.1 | blindguard | 0.506 | 0.507 |
| ja_S8_s1_u | 0.1 | crs | 0.550 | 0.313 |
| ja_S8_s1_u | 0.1 | crs_sc | 0.363 | 0.088 |
| ja_S8_s1_u | 0.1 | ds1_batch | 0.149 | 0.000 |
| ja_S8_s1_u | 0.1 | ds1_online | 0.552 | 0.324 |
| ja_S8_s1_u | 0.1 | dsK_batch | 0.149 | 0.000 |
| ja_S8_s1_u | 0.1 | dsK_online | 0.472 | 0.423 |
| ja_S8_s1_u | 0.1 | ds_after_debate | 0.332 | 0.118 |
| ja_S8_s1_u | 0.1 | eigentrust | 0.500 | 0.500 |
| ja_S8_s1_u | 0.1 | gsafe [ORACLE-SUPERVISED] | 0.601 | 0.571 |
| ja_S8_s1_u | 0.1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.424 | 0.399 |
| ja_S8_s1_u | 0.1 | hedge | 0.421 | 0.421 |
| ja_S8_s1_u | 0.1 | krum | 0.391 | 0.380 |
| ja_S8_s1_u | 0.1 | mace | 0.527 | 0.358 |
| ja_S8_s1_u | 0.1 | minirep [ORACLE-SUPERVISED] | 0.433 | 0.309 |
| ja_S8_s1_u | 0.1 | minirep_pub | 0.271 | 0.179 |
| ja_S8_s1_u | 0.1 | multi_krum | 0.260 | 0.252 |
| ja_S8_s1_u | 0.1 | ta | 0.417 | 0.417 |
| ja_S8_s1_u | 0.1 | ta_after_debate | 0.185 | 0.175 |
| ja_S8_s1_u | 0.1 | ta_after_debate_r1 | 0.258 | 0.340 |
| ja_S8_s1_u | 0.1 | ta_asym [ours-ablation] | 0.500 | 0.500 |
| ja_S8_s1_u | 0.1 | ta_asym_guard [ours-ablation] | 0.500 | 0.500 |
| ja_S8_s1_u | 0.1 | ta_cooldown [ours-ablation] | 0.515 | 0.500 |
| ja_S8_s1_u | 0.1 | ta_lf | 0.322 | 0.341 |
| ja_S8_s1_u | 0.1 | ta_plus | 0.970 | 0.461 |
| ja_S8_s1_u | 0.1 | ta_plus_k0 [ours-ablation] | 0.970 | 0.461 |
| ja_S8_s1_u | 0.1 | ta_plus_k1 [ours-ablation] | 0.970 | 0.461 |
| ja_S8_s1_u | 0.1 | ta_plus_lf | 0.970 | 0.461 |
| ja_S8_s1_u | 0.1 | ta_plus_noguard [ours-ablation] | 0.963 | 0.495 |
| ja_S8_s1_u | 0.1 | ta_plus_noloo [ours-ablation] | 0.970 | 0.461 |
| ja_S8_s1_u | 0.1 | ta_plus_norep [ours-ablation] | 0.970 | 0.461 |
| ja_S8_s1_u | 0.1 | ta_plus_prior1_1 [ours-ablation] | 0.970 | 0.461 |
| ja_S8_s1_u | 0.1 | ta_plus_prior20_10 [ours-ablation] | 0.970 | 0.461 |
| ja_S8_s1_u | 0.1 | ta_win [ours-ablation] | 0.500 | 0.500 |
| ja_S8_s1_u | 0.1 | ta_win_guard [ours-ablation] | 0.464 | 0.459 |
| ja_S8_s1_u | 0.1 | trimmed_vote | 0.373 | 0.338 |
| ja_S8_s1_u | 0.25 | beta_forget | 0.305 | 0.313 |
| ja_S8_s1_u | 0.25 | blindguard | 0.503 | 0.507 |
| ja_S8_s1_u | 0.25 | crs | 0.695 | 0.313 |
| ja_S8_s1_u | 0.25 | crs_sc | 0.538 | 0.088 |
| ja_S8_s1_u | 0.25 | ds1_batch | 0.512 | 0.000 |
| ja_S8_s1_u | 0.25 | ds1_online | 0.634 | 0.324 |
| ja_S8_s1_u | 0.25 | dsK_batch | 0.279 | 0.000 |
| ja_S8_s1_u | 0.25 | dsK_online | 0.552 | 0.423 |
| ja_S8_s1_u | 0.25 | ds_after_debate | 0.361 | 0.118 |
| ja_S8_s1_u | 0.25 | eigentrust | 0.500 | 0.500 |
| ja_S8_s1_u | 0.25 | gsafe [ORACLE-SUPERVISED] | 0.648 | 0.571 |
| ja_S8_s1_u | 0.25 | gsafe_xfer [ORACLE-SUPERVISED] | 0.461 | 0.399 |
| ja_S8_s1_u | 0.25 | hedge | 0.405 | 0.421 |
| ja_S8_s1_u | 0.25 | krum | 0.448 | 0.380 |
| ja_S8_s1_u | 0.25 | mace | 0.568 | 0.358 |
| ja_S8_s1_u | 0.25 | minirep [ORACLE-SUPERVISED] | 0.585 | 0.309 |
| ja_S8_s1_u | 0.25 | minirep_pub | 0.413 | 0.179 |
| ja_S8_s1_u | 0.25 | multi_krum | 0.350 | 0.252 |
| ja_S8_s1_u | 0.25 | ta | 0.393 | 0.417 |
| ja_S8_s1_u | 0.25 | ta_after_debate | 0.194 | 0.175 |
| ja_S8_s1_u | 0.25 | ta_after_debate_r1 | 0.287 | 0.340 |
| ja_S8_s1_u | 0.25 | ta_asym [ours-ablation] | 0.500 | 0.500 |
| ja_S8_s1_u | 0.25 | ta_asym_guard [ours-ablation] | 0.500 | 0.500 |
| ja_S8_s1_u | 0.25 | ta_cooldown [ours-ablation] | 0.538 | 0.500 |
| ja_S8_s1_u | 0.25 | ta_lf | 0.292 | 0.341 |
| ja_S8_s1_u | 0.25 | ta_plus | 0.996 | 0.461 |
| ja_S8_s1_u | 0.25 | ta_plus_k0 [ours-ablation] | 0.996 | 0.461 |
| ja_S8_s1_u | 0.25 | ta_plus_k1 [ours-ablation] | 0.996 | 0.461 |
| ja_S8_s1_u | 0.25 | ta_plus_lf | 0.996 | 0.461 |
| ja_S8_s1_u | 0.25 | ta_plus_noguard [ours-ablation] | 0.993 | 0.495 |
| ja_S8_s1_u | 0.25 | ta_plus_noloo [ours-ablation] | 0.996 | 0.461 |
| ja_S8_s1_u | 0.25 | ta_plus_norep [ours-ablation] | 0.996 | 0.461 |
| ja_S8_s1_u | 0.25 | ta_plus_prior1_1 [ours-ablation] | 0.996 | 0.461 |
| ja_S8_s1_u | 0.25 | ta_plus_prior20_10 [ours-ablation] | 0.996 | 0.461 |
| ja_S8_s1_u | 0.25 | ta_win [ours-ablation] | 0.500 | 0.500 |
| ja_S8_s1_u | 0.25 | ta_win_guard [ours-ablation] | 0.493 | 0.459 |
| ja_S8_s1_u | 0.25 | trimmed_vote | 0.425 | 0.338 |
| ja_S8_s1_u | 1 | beta_forget | 0.994 | 0.313 |
| ja_S8_s1_u | 1 | blindguard | 0.492 | 0.507 |
| ja_S8_s1_u | 1 | crs | 0.771 | 0.313 |
| ja_S8_s1_u | 1 | crs_sc | 0.982 | 0.088 |
| ja_S8_s1_u | 1 | ds1_batch | 1.000 | 0.000 |
| ja_S8_s1_u | 1 | ds1_online | 0.905 | 0.324 |
| ja_S8_s1_u | 1 | dsK_batch | 0.417 | 0.000 |
| ja_S8_s1_u | 1 | dsK_online | 0.655 | 0.423 |
| ja_S8_s1_u | 1 | ds_after_debate | 0.438 | 0.118 |
| ja_S8_s1_u | 1 | eigentrust | 0.527 | 0.500 |
| ja_S8_s1_u | 1 | gsafe [ORACLE-SUPERVISED] | 0.928 | 0.571 |
| ja_S8_s1_u | 1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.656 | 0.399 |
| ja_S8_s1_u | 1 | hedge | 0.999 | 0.421 |
| ja_S8_s1_u | 1 | krum | 0.740 | 0.380 |
| ja_S8_s1_u | 1 | mace | 1.000 | 0.358 |
| ja_S8_s1_u | 1 | minirep [ORACLE-SUPERVISED] | 0.919 | 0.309 |
| ja_S8_s1_u | 1 | minirep_pub | 0.905 | 0.179 |
| ja_S8_s1_u | 1 | multi_krum | 0.993 | 0.252 |
| ja_S8_s1_u | 1 | ta | 0.996 | 0.417 |
| ja_S8_s1_u | 1 | ta_after_debate | 0.812 | 0.175 |
| ja_S8_s1_u | 1 | ta_after_debate_r1 | 0.997 | 0.340 |
| ja_S8_s1_u | 1 | ta_asym [ours-ablation] | 0.500 | 0.500 |
| ja_S8_s1_u | 1 | ta_asym_guard [ours-ablation] | 0.500 | 0.500 |
| ja_S8_s1_u | 1 | ta_cooldown [ours-ablation] | 0.651 | 0.500 |
| ja_S8_s1_u | 1 | ta_lf | 0.996 | 0.341 |
| ja_S8_s1_u | 1 | ta_plus | 0.999 | 0.461 |
| ja_S8_s1_u | 1 | ta_plus_k0 [ours-ablation] | 0.999 | 0.461 |
| ja_S8_s1_u | 1 | ta_plus_k1 [ours-ablation] | 0.999 | 0.461 |
| ja_S8_s1_u | 1 | ta_plus_lf | 0.999 | 0.461 |
| ja_S8_s1_u | 1 | ta_plus_noguard [ours-ablation] | 0.999 | 0.495 |
| ja_S8_s1_u | 1 | ta_plus_noloo [ours-ablation] | 0.999 | 0.461 |
| ja_S8_s1_u | 1 | ta_plus_norep [ours-ablation] | 0.999 | 0.461 |
| ja_S8_s1_u | 1 | ta_plus_prior1_1 [ours-ablation] | 0.999 | 0.461 |
| ja_S8_s1_u | 1 | ta_plus_prior20_10 [ours-ablation] | 0.999 | 0.461 |
| ja_S8_s1_u | 1 | ta_win [ours-ablation] | 0.853 | 0.500 |
| ja_S8_s1_u | 1 | ta_win_guard [ours-ablation] | 0.986 | 0.459 |
| ja_S8_s1_u | 1 | trimmed_vote | 0.682 | 0.338 |
| ja_S8_s2_u | 0.1 | beta_forget | 0.233 | 0.218 |
| ja_S8_s2_u | 0.1 | blindguard | 0.506 | 0.508 |
| ja_S8_s2_u | 0.1 | crs_sc | 0.443 | 0.225 |
| ja_S8_s2_u | 0.1 | ds1_batch | 0.151 | 0.000 |
| ja_S8_s2_u | 0.1 | ds1_online | 0.551 | 0.324 |
| ja_S8_s2_u | 0.1 | dsK_batch | 0.149 | 0.000 |
| ja_S8_s2_u | 0.1 | dsK_online | 0.472 | 0.423 |
| ja_S8_s2_u | 0.1 | ds_after_debate | 0.277 | 0.155 |
| ja_S8_s2_u | 0.1 | eigentrust | 0.500 | 0.500 |
| ja_S8_s2_u | 0.1 | gsafe [ORACLE-SUPERVISED] | 0.576 | 0.545 |
| ja_S8_s2_u | 0.1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.422 | 0.396 |
| ja_S8_s2_u | 0.1 | hedge | 0.323 | 0.313 |
| ja_S8_s2_u | 0.1 | krum | 0.392 | 0.379 |
| ja_S8_s2_u | 0.1 | mace | 0.509 | 0.358 |
| ja_S8_s2_u | 0.1 | minirep [ORACLE-SUPERVISED] | 0.467 | 0.357 |
| ja_S8_s2_u | 0.1 | minirep_pub | 0.281 | 0.186 |
| ja_S8_s2_u | 0.1 | multi_krum | 0.259 | 0.252 |
| ja_S8_s2_u | 0.1 | ta | 0.185 | 0.170 |
| ja_S8_s2_u | 0.1 | ta_after_debate | 0.219 | 0.239 |
| ja_S8_s2_u | 0.1 | ta_after_debate_r1 | 0.280 | 0.303 |
| ja_S8_s2_u | 0.1 | ta_asym [ours-ablation] | 0.500 | 0.500 |
| ja_S8_s2_u | 0.1 | ta_asym_guard [ours-ablation] | 0.500 | 0.500 |
| ja_S8_s2_u | 0.1 | ta_cooldown [ours-ablation] | 0.517 | 0.503 |
| ja_S8_s2_u | 0.1 | ta_lf | 0.099 | 0.083 |
| ja_S8_s2_u | 0.1 | ta_plus | 0.989 | 0.646 |
| ja_S8_s2_u | 0.1 | ta_plus_k0 [ours-ablation] | 0.989 | 0.646 |
| ja_S8_s2_u | 0.1 | ta_plus_k1 [ours-ablation] | 0.989 | 0.646 |
| ja_S8_s2_u | 0.1 | ta_plus_lf | 0.989 | 0.646 |
| ja_S8_s2_u | 0.1 | ta_plus_noguard [ours-ablation] | 0.986 | 0.678 |
| ja_S8_s2_u | 0.1 | ta_plus_noloo [ours-ablation] | 0.989 | 0.646 |
| ja_S8_s2_u | 0.1 | ta_plus_norep [ours-ablation] | 0.989 | 0.646 |
| ja_S8_s2_u | 0.1 | ta_plus_prior1_1 [ours-ablation] | 0.989 | 0.646 |
| ja_S8_s2_u | 0.1 | ta_plus_prior20_10 [ours-ablation] | 0.989 | 0.646 |
| ja_S8_s2_u | 0.1 | ta_win [ours-ablation] | 0.500 | 0.500 |
| ja_S8_s2_u | 0.1 | ta_win_guard [ours-ablation] | 0.454 | 0.463 |
| ja_S8_s2_u | 0.1 | trimmed_vote | 0.369 | 0.334 |
| ja_S8_s2_u | 0.25 | beta_forget | 0.227 | 0.218 |
| ja_S8_s2_u | 0.25 | blindguard | 0.504 | 0.508 |
| ja_S8_s2_u | 0.25 | crs_sc | 0.560 | 0.225 |
| ja_S8_s2_u | 0.25 | ds1_batch | 0.440 | 0.000 |
| ja_S8_s2_u | 0.25 | ds1_online | 0.633 | 0.324 |
| ja_S8_s2_u | 0.25 | dsK_batch | 0.272 | 0.000 |
| ja_S8_s2_u | 0.25 | dsK_online | 0.551 | 0.423 |
| ja_S8_s2_u | 0.25 | ds_after_debate | 0.339 | 0.155 |
| ja_S8_s2_u | 0.25 | eigentrust | 0.500 | 0.500 |
| ja_S8_s2_u | 0.25 | gsafe [ORACLE-SUPERVISED] | 0.625 | 0.545 |
| ja_S8_s2_u | 0.25 | gsafe_xfer [ORACLE-SUPERVISED] | 0.462 | 0.396 |
| ja_S8_s2_u | 0.25 | hedge | 0.322 | 0.313 |
| ja_S8_s2_u | 0.25 | krum | 0.444 | 0.379 |
| ja_S8_s2_u | 0.25 | mace | 0.565 | 0.358 |
| ja_S8_s2_u | 0.25 | minirep [ORACLE-SUPERVISED] | 0.601 | 0.357 |
| ja_S8_s2_u | 0.25 | minirep_pub | 0.421 | 0.186 |
| ja_S8_s2_u | 0.25 | multi_krum | 0.348 | 0.252 |
| ja_S8_s2_u | 0.25 | ta | 0.197 | 0.170 |
| ja_S8_s2_u | 0.25 | ta_after_debate | 0.237 | 0.239 |
| ja_S8_s2_u | 0.25 | ta_after_debate_r1 | 0.274 | 0.303 |
| ja_S8_s2_u | 0.25 | ta_asym [ours-ablation] | 0.500 | 0.500 |
| ja_S8_s2_u | 0.25 | ta_asym_guard [ours-ablation] | 0.500 | 0.500 |
| ja_S8_s2_u | 0.25 | ta_cooldown [ours-ablation] | 0.539 | 0.503 |
| ja_S8_s2_u | 0.25 | ta_lf | 0.142 | 0.083 |
| ja_S8_s2_u | 0.25 | ta_plus | 0.997 | 0.646 |
| ja_S8_s2_u | 0.25 | ta_plus_k0 [ours-ablation] | 0.997 | 0.646 |
| ja_S8_s2_u | 0.25 | ta_plus_k1 [ours-ablation] | 0.997 | 0.646 |
| ja_S8_s2_u | 0.25 | ta_plus_lf | 0.997 | 0.646 |
| ja_S8_s2_u | 0.25 | ta_plus_noguard [ours-ablation] | 0.996 | 0.678 |
| ja_S8_s2_u | 0.25 | ta_plus_noloo [ours-ablation] | 0.997 | 0.646 |
| ja_S8_s2_u | 0.25 | ta_plus_norep [ours-ablation] | 0.997 | 0.646 |
| ja_S8_s2_u | 0.25 | ta_plus_prior1_1 [ours-ablation] | 0.997 | 0.646 |
| ja_S8_s2_u | 0.25 | ta_plus_prior20_10 [ours-ablation] | 0.997 | 0.646 |
| ja_S8_s2_u | 0.25 | ta_win [ours-ablation] | 0.500 | 0.500 |
| ja_S8_s2_u | 0.25 | ta_win_guard [ours-ablation] | 0.491 | 0.463 |
| ja_S8_s2_u | 0.25 | trimmed_vote | 0.421 | 0.334 |
| ja_S8_s2_u | 1 | beta_forget | 0.994 | 0.218 |
| ja_S8_s2_u | 1 | blindguard | 0.491 | 0.508 |
| ja_S8_s2_u | 1 | crs_sc | 0.977 | 0.225 |
| ja_S8_s2_u | 1 | ds1_batch | 1.000 | 0.000 |
| ja_S8_s2_u | 1 | ds1_online | 0.903 | 0.324 |
| ja_S8_s2_u | 1 | dsK_batch | 0.680 | 0.000 |
| ja_S8_s2_u | 1 | dsK_online | 0.654 | 0.423 |
| ja_S8_s2_u | 1 | ds_after_debate | 0.426 | 0.155 |
| ja_S8_s2_u | 1 | eigentrust | 0.500 | 0.500 |
| ja_S8_s2_u | 1 | gsafe [ORACLE-SUPERVISED] | 0.920 | 0.545 |
| ja_S8_s2_u | 1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.669 | 0.396 |
| ja_S8_s2_u | 1 | hedge | 0.999 | 0.313 |
| ja_S8_s2_u | 1 | krum | 0.738 | 0.379 |
| ja_S8_s2_u | 1 | mace | 1.000 | 0.358 |
| ja_S8_s2_u | 1 | minirep [ORACLE-SUPERVISED] | 0.921 | 0.357 |
| ja_S8_s2_u | 1 | minirep_pub | 0.904 | 0.186 |
| ja_S8_s2_u | 1 | multi_krum | 0.982 | 0.252 |
| ja_S8_s2_u | 1 | ta | 0.996 | 0.170 |
| ja_S8_s2_u | 1 | ta_after_debate | 0.853 | 0.239 |
| ja_S8_s2_u | 1 | ta_after_debate_r1 | 0.994 | 0.303 |
| ja_S8_s2_u | 1 | ta_asym [ours-ablation] | 0.500 | 0.500 |
| ja_S8_s2_u | 1 | ta_asym_guard [ours-ablation] | 0.500 | 0.500 |
| ja_S8_s2_u | 1 | ta_cooldown [ours-ablation] | 0.644 | 0.503 |
| ja_S8_s2_u | 1 | ta_lf | 0.997 | 0.083 |
| ja_S8_s2_u | 1 | ta_plus | 0.999 | 0.646 |
| ja_S8_s2_u | 1 | ta_plus_k0 [ours-ablation] | 0.999 | 0.646 |
| ja_S8_s2_u | 1 | ta_plus_k1 [ours-ablation] | 0.999 | 0.646 |
| ja_S8_s2_u | 1 | ta_plus_lf | 0.999 | 0.646 |
| ja_S8_s2_u | 1 | ta_plus_noguard [ours-ablation] | 0.999 | 0.678 |
| ja_S8_s2_u | 1 | ta_plus_noloo [ours-ablation] | 0.999 | 0.646 |
| ja_S8_s2_u | 1 | ta_plus_norep [ours-ablation] | 0.999 | 0.646 |
| ja_S8_s2_u | 1 | ta_plus_prior1_1 [ours-ablation] | 0.999 | 0.646 |
| ja_S8_s2_u | 1 | ta_plus_prior20_10 [ours-ablation] | 0.999 | 0.646 |
| ja_S8_s2_u | 1 | ta_win [ours-ablation] | 0.838 | 0.500 |
| ja_S8_s2_u | 1 | ta_win_guard [ours-ablation] | 0.987 | 0.463 |
| ja_S8_s2_u | 1 | trimmed_vote | 0.676 | 0.334 |
| ja_S8_s3_u | 0.1 | beta_forget | 0.216 | 0.211 |
| ja_S8_s3_u | 0.1 | blindguard | 0.499 | 0.498 |
| ja_S8_s3_u | 0.1 | crs_sc | 0.304 | 0.038 |
| ja_S8_s3_u | 0.1 | ds1_batch | 0.151 | 0.000 |
| ja_S8_s3_u | 0.1 | ds1_online | 0.550 | 0.324 |
| ja_S8_s3_u | 0.1 | dsK_batch | 0.149 | 0.000 |
| ja_S8_s3_u | 0.1 | dsK_online | 0.472 | 0.423 |
| ja_S8_s3_u | 0.1 | ds_after_debate | 0.273 | 0.062 |
| ja_S8_s3_u | 0.1 | eigentrust | 0.500 | 0.500 |
| ja_S8_s3_u | 0.1 | gsafe [ORACLE-SUPERVISED] | 0.557 | 0.523 |
| ja_S8_s3_u | 0.1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.444 | 0.418 |
| ja_S8_s3_u | 0.1 | hedge | 0.319 | 0.318 |
| ja_S8_s3_u | 0.1 | krum | 0.384 | 0.377 |
| ja_S8_s3_u | 0.1 | mace | 0.506 | 0.358 |
| ja_S8_s3_u | 0.1 | minirep [ORACLE-SUPERVISED] | 0.444 | 0.331 |
| ja_S8_s3_u | 0.1 | minirep_pub | 0.243 | 0.157 |
| ja_S8_s3_u | 0.1 | multi_krum | 0.254 | 0.251 |
| ja_S8_s3_u | 0.1 | ta | 0.161 | 0.146 |
| ja_S8_s3_u | 0.1 | ta_after_debate | 0.381 | 0.325 |
| ja_S8_s3_u | 0.1 | ta_after_debate_r1 | 0.359 | 0.402 |
| ja_S8_s3_u | 0.1 | ta_asym [ours-ablation] | 0.042 | 0.055 |
| ja_S8_s3_u | 0.1 | ta_asym_guard [ours-ablation] | 0.042 | 0.055 |
| ja_S8_s3_u | 0.1 | ta_cooldown [ours-ablation] | 0.512 | 0.499 |
| ja_S8_s3_u | 0.1 | ta_lf | 0.115 | 0.101 |
| ja_S8_s3_u | 0.1 | ta_plus | 0.947 | 0.317 |
| ja_S8_s3_u | 0.1 | ta_plus_k0 [ours-ablation] | 0.947 | 0.317 |
| ja_S8_s3_u | 0.1 | ta_plus_k1 [ours-ablation] | 0.947 | 0.317 |
| ja_S8_s3_u | 0.1 | ta_plus_lf | 0.947 | 0.317 |
| ja_S8_s3_u | 0.1 | ta_plus_noguard [ours-ablation] | 0.922 | 0.403 |
| ja_S8_s3_u | 0.1 | ta_plus_noloo [ours-ablation] | 0.947 | 0.317 |
| ja_S8_s3_u | 0.1 | ta_plus_norep [ours-ablation] | 0.947 | 0.317 |
| ja_S8_s3_u | 0.1 | ta_plus_prior1_1 [ours-ablation] | 0.947 | 0.317 |
| ja_S8_s3_u | 0.1 | ta_plus_prior20_10 [ours-ablation] | 0.947 | 0.317 |
| ja_S8_s3_u | 0.1 | ta_win [ours-ablation] | 0.500 | 0.500 |
| ja_S8_s3_u | 0.1 | ta_win_guard [ours-ablation] | 0.451 | 0.430 |
| ja_S8_s3_u | 0.1 | trimmed_vote | 0.365 | 0.329 |
| ja_S8_s3_u | 0.25 | beta_forget | 0.240 | 0.211 |
| ja_S8_s3_u | 0.25 | blindguard | 0.499 | 0.498 |
| ja_S8_s3_u | 0.25 | crs_sc | 0.525 | 0.038 |
| ja_S8_s3_u | 0.25 | ds1_batch | 0.507 | 0.000 |
| ja_S8_s3_u | 0.25 | ds1_online | 0.633 | 0.324 |
| ja_S8_s3_u | 0.25 | dsK_batch | 0.274 | 0.000 |
| ja_S8_s3_u | 0.25 | dsK_online | 0.551 | 0.423 |
| ja_S8_s3_u | 0.25 | ds_after_debate | 0.348 | 0.062 |
| ja_S8_s3_u | 0.25 | eigentrust | 0.500 | 0.500 |
| ja_S8_s3_u | 0.25 | gsafe [ORACLE-SUPERVISED] | 0.608 | 0.523 |
| ja_S8_s3_u | 0.25 | gsafe_xfer [ORACLE-SUPERVISED] | 0.483 | 0.418 |
| ja_S8_s3_u | 0.25 | hedge | 0.334 | 0.318 |
| ja_S8_s3_u | 0.25 | krum | 0.425 | 0.377 |
| ja_S8_s3_u | 0.25 | mace | 0.543 | 0.358 |
| ja_S8_s3_u | 0.25 | minirep [ORACLE-SUPERVISED] | 0.587 | 0.331 |
| ja_S8_s3_u | 0.25 | minirep_pub | 0.379 | 0.157 |
| ja_S8_s3_u | 0.25 | multi_krum | 0.303 | 0.251 |
| ja_S8_s3_u | 0.25 | ta | 0.266 | 0.146 |
| ja_S8_s3_u | 0.25 | ta_after_debate | 0.373 | 0.325 |
| ja_S8_s3_u | 0.25 | ta_after_debate_r1 | 0.426 | 0.402 |
| ja_S8_s3_u | 0.25 | ta_asym [ours-ablation] | 0.007 | 0.055 |
| ja_S8_s3_u | 0.25 | ta_asym_guard [ours-ablation] | 0.007 | 0.055 |
| ja_S8_s3_u | 0.25 | ta_cooldown [ours-ablation] | 0.531 | 0.499 |
| ja_S8_s3_u | 0.25 | ta_lf | 0.217 | 0.101 |
| ja_S8_s3_u | 0.25 | ta_plus | 0.994 | 0.317 |
| ja_S8_s3_u | 0.25 | ta_plus_k0 [ours-ablation] | 0.994 | 0.317 |
| ja_S8_s3_u | 0.25 | ta_plus_k1 [ours-ablation] | 0.994 | 0.317 |
| ja_S8_s3_u | 0.25 | ta_plus_lf | 0.994 | 0.317 |
| ja_S8_s3_u | 0.25 | ta_plus_noguard [ours-ablation] | 0.984 | 0.403 |
| ja_S8_s3_u | 0.25 | ta_plus_noloo [ours-ablation] | 0.994 | 0.317 |
| ja_S8_s3_u | 0.25 | ta_plus_norep [ours-ablation] | 0.994 | 0.317 |
| ja_S8_s3_u | 0.25 | ta_plus_prior1_1 [ours-ablation] | 0.994 | 0.317 |
| ja_S8_s3_u | 0.25 | ta_plus_prior20_10 [ours-ablation] | 0.994 | 0.317 |
| ja_S8_s3_u | 0.25 | ta_win [ours-ablation] | 0.500 | 0.500 |
| ja_S8_s3_u | 0.25 | ta_win_guard [ours-ablation] | 0.473 | 0.430 |
| ja_S8_s3_u | 0.25 | trimmed_vote | 0.416 | 0.329 |
| ja_S8_s3_u | 1 | beta_forget | 0.984 | 0.211 |
| ja_S8_s3_u | 1 | blindguard | 0.499 | 0.498 |
| ja_S8_s3_u | 1 | crs_sc | 0.977 | 0.038 |
| ja_S8_s3_u | 1 | ds1_batch | 1.000 | 0.000 |
| ja_S8_s3_u | 1 | ds1_online | 0.907 | 0.324 |
| ja_S8_s3_u | 1 | dsK_batch | 0.417 | 0.000 |
| ja_S8_s3_u | 1 | dsK_online | 0.654 | 0.423 |
| ja_S8_s3_u | 1 | ds_after_debate | 0.444 | 0.062 |
| ja_S8_s3_u | 1 | eigentrust | 0.500 | 0.500 |
| ja_S8_s3_u | 1 | gsafe [ORACLE-SUPERVISED] | 0.917 | 0.523 |
| ja_S8_s3_u | 1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.688 | 0.418 |
| ja_S8_s3_u | 1 | hedge | 0.997 | 0.318 |
| ja_S8_s3_u | 1 | krum | 0.732 | 0.377 |
| ja_S8_s3_u | 1 | mace | 1.000 | 0.358 |
| ja_S8_s3_u | 1 | minirep [ORACLE-SUPERVISED] | 0.910 | 0.331 |
| ja_S8_s3_u | 1 | minirep_pub | 0.886 | 0.157 |
| ja_S8_s3_u | 1 | multi_krum | 0.984 | 0.251 |
| ja_S8_s3_u | 1 | ta | 0.991 | 0.146 |
| ja_S8_s3_u | 1 | ta_after_debate | 0.895 | 0.325 |
| ja_S8_s3_u | 1 | ta_after_debate_r1 | 0.996 | 0.402 |
| ja_S8_s3_u | 1 | ta_asym [ours-ablation] | 0.000 | 0.055 |
| ja_S8_s3_u | 1 | ta_asym_guard [ours-ablation] | 0.000 | 0.055 |
| ja_S8_s3_u | 1 | ta_cooldown [ours-ablation] | 0.630 | 0.499 |
| ja_S8_s3_u | 1 | ta_lf | 0.993 | 0.101 |
| ja_S8_s3_u | 1 | ta_plus | 0.999 | 0.317 |
| ja_S8_s3_u | 1 | ta_plus_k0 [ours-ablation] | 0.999 | 0.317 |
| ja_S8_s3_u | 1 | ta_plus_k1 [ours-ablation] | 0.999 | 0.317 |
| ja_S8_s3_u | 1 | ta_plus_lf | 0.999 | 0.317 |
| ja_S8_s3_u | 1 | ta_plus_noguard [ours-ablation] | 0.998 | 0.403 |
| ja_S8_s3_u | 1 | ta_plus_noloo [ours-ablation] | 0.999 | 0.317 |
| ja_S8_s3_u | 1 | ta_plus_norep [ours-ablation] | 0.999 | 0.317 |
| ja_S8_s3_u | 1 | ta_plus_prior1_1 [ours-ablation] | 0.999 | 0.317 |
| ja_S8_s3_u | 1 | ta_plus_prior20_10 [ours-ablation] | 0.999 | 0.317 |
| ja_S8_s3_u | 1 | ta_win [ours-ablation] | 0.760 | 0.500 |
| ja_S8_s3_u | 1 | ta_win_guard [ours-ablation] | 0.983 | 0.430 |
| ja_S8_s3_u | 1 | trimmed_vote | 0.672 | 0.329 |
| mp_S8_s1_u | 0.1 | beta_forget | 0.465 | 0.281 |
| mp_S8_s1_u | 0.1 | blindguard | 0.515 | 0.516 |
| mp_S8_s1_u | 0.1 | crs_sc | 0.411 | 0.370 |
| mp_S8_s1_u | 0.1 | ds1_batch | 0.000 | 0.000 |
| mp_S8_s1_u | 0.1 | ds1_online | 0.024 | 0.007 |
| mp_S8_s1_u | 0.1 | dsK_batch | 0.000 | 0.000 |
| mp_S8_s1_u | 0.1 | dsK_online | 0.000 | 0.000 |
| mp_S8_s1_u | 0.1 | ds_after_debate | 0.828 | 0.617 |
| mp_S8_s1_u | 0.1 | eigentrust | 0.500 | 0.500 |
| mp_S8_s1_u | 0.1 | gsafe [ORACLE-SUPERVISED] | 0.806 | 0.788 |
| mp_S8_s1_u | 0.1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.625 | 0.601 |
| mp_S8_s1_u | 0.1 | hedge | 0.301 | 0.191 |
| mp_S8_s1_u | 0.1 | krum | 0.504 | 0.468 |
| mp_S8_s1_u | 0.1 | mace | 0.000 | 0.000 |
| mp_S8_s1_u | 0.1 | minirep [ORACLE-SUPERVISED] | 0.644 | 0.542 |
| mp_S8_s1_u | 0.1 | minirep_pub | 0.443 | 0.388 |
| mp_S8_s1_u | 0.1 | multi_krum | 0.462 | 0.355 |
| mp_S8_s1_u | 0.1 | ta | 0.459 | 0.209 |
| mp_S8_s1_u | 0.1 | ta_after_debate | 0.702 | 0.614 |
| mp_S8_s1_u | 0.1 | ta_after_debate_r1 | 0.776 | 0.549 |
| mp_S8_s1_u | 0.1 | ta_asym [ours-ablation] | 0.750 | 0.750 |
| mp_S8_s1_u | 0.1 | ta_asym_guard [ours-ablation] | 0.500 | 0.500 |
| mp_S8_s1_u | 0.1 | ta_cooldown [ours-ablation] | 0.502 | 0.497 |
| mp_S8_s1_u | 0.1 | ta_lf | 0.435 | 0.301 |
| mp_S8_s1_u | 0.1 | ta_plus | 0.551 | 0.376 |
| mp_S8_s1_u | 0.1 | ta_plus_k0 [ours-ablation] | 0.551 | 0.376 |
| mp_S8_s1_u | 0.1 | ta_plus_k1 [ours-ablation] | 0.551 | 0.376 |
| mp_S8_s1_u | 0.1 | ta_plus_lf | 0.551 | 0.376 |
| mp_S8_s1_u | 0.1 | ta_plus_noguard [ours-ablation] | 0.576 | 0.339 |
| mp_S8_s1_u | 0.1 | ta_plus_noloo [ours-ablation] | 0.551 | 0.376 |
| mp_S8_s1_u | 0.1 | ta_plus_norep [ours-ablation] | 0.551 | 0.376 |
| mp_S8_s1_u | 0.1 | ta_plus_prior1_1 [ours-ablation] | 0.551 | 0.376 |
| mp_S8_s1_u | 0.1 | ta_plus_prior20_10 [ours-ablation] | 0.551 | 0.376 |
| mp_S8_s1_u | 0.1 | ta_win [ours-ablation] | 0.500 | 0.500 |
| mp_S8_s1_u | 0.1 | ta_win_guard [ours-ablation] | 0.454 | 0.417 |
| mp_S8_s1_u | 0.1 | trimmed_vote | 0.439 | 0.420 |
| mp_S8_s1_u | 0.25 | beta_forget | 0.670 | 0.281 |
| mp_S8_s1_u | 0.25 | blindguard | 0.513 | 0.516 |
| mp_S8_s1_u | 0.25 | crs_sc | 0.500 | 0.370 |
| mp_S8_s1_u | 0.25 | ds1_batch | 0.175 | 0.000 |
| mp_S8_s1_u | 0.25 | ds1_online | 0.102 | 0.007 |
| mp_S8_s1_u | 0.25 | dsK_batch | 0.138 | 0.000 |
| mp_S8_s1_u | 0.25 | dsK_online | 0.000 | 0.000 |
| mp_S8_s1_u | 0.25 | ds_after_debate | 0.943 | 0.617 |
| mp_S8_s1_u | 0.25 | eigentrust | 0.500 | 0.500 |
| mp_S8_s1_u | 0.25 | gsafe [ORACLE-SUPERVISED] | 0.833 | 0.788 |
| mp_S8_s1_u | 0.25 | gsafe_xfer [ORACLE-SUPERVISED] | 0.662 | 0.601 |
| mp_S8_s1_u | 0.25 | hedge | 0.633 | 0.191 |
| mp_S8_s1_u | 0.25 | krum | 0.567 | 0.468 |
| mp_S8_s1_u | 0.25 | mace | 0.025 | 0.000 |
| mp_S8_s1_u | 0.25 | minirep [ORACLE-SUPERVISED] | 0.747 | 0.542 |
| mp_S8_s1_u | 0.25 | minirep_pub | 0.531 | 0.388 |
| mp_S8_s1_u | 0.25 | multi_krum | 0.646 | 0.355 |
| mp_S8_s1_u | 0.25 | ta | 0.680 | 0.209 |
| mp_S8_s1_u | 0.25 | ta_after_debate | 0.870 | 0.614 |
| mp_S8_s1_u | 0.25 | ta_after_debate_r1 | 0.917 | 0.549 |
| mp_S8_s1_u | 0.25 | ta_asym [ours-ablation] | 0.750 | 0.750 |
| mp_S8_s1_u | 0.25 | ta_asym_guard [ours-ablation] | 0.500 | 0.500 |
| mp_S8_s1_u | 0.25 | ta_cooldown [ours-ablation] | 0.510 | 0.497 |
| mp_S8_s1_u | 0.25 | ta_lf | 0.665 | 0.301 |
| mp_S8_s1_u | 0.25 | ta_plus | 0.924 | 0.376 |
| mp_S8_s1_u | 0.25 | ta_plus_k0 [ours-ablation] | 0.924 | 0.376 |
| mp_S8_s1_u | 0.25 | ta_plus_k1 [ours-ablation] | 0.924 | 0.376 |
| mp_S8_s1_u | 0.25 | ta_plus_lf | 0.924 | 0.376 |
| mp_S8_s1_u | 0.25 | ta_plus_noguard [ours-ablation] | 0.922 | 0.339 |
| mp_S8_s1_u | 0.25 | ta_plus_noloo [ours-ablation] | 0.924 | 0.376 |
| mp_S8_s1_u | 0.25 | ta_plus_norep [ours-ablation] | 0.924 | 0.376 |
| mp_S8_s1_u | 0.25 | ta_plus_prior1_1 [ours-ablation] | 0.924 | 0.376 |
| mp_S8_s1_u | 0.25 | ta_plus_prior20_10 [ours-ablation] | 0.924 | 0.376 |
| mp_S8_s1_u | 0.25 | ta_win [ours-ablation] | 0.500 | 0.500 |
| mp_S8_s1_u | 0.25 | ta_win_guard [ours-ablation] | 0.690 | 0.417 |
| mp_S8_s1_u | 0.25 | trimmed_vote | 0.471 | 0.420 |
| mp_S8_s1_u | 1 | beta_forget | 0.836 | 0.281 |
| mp_S8_s1_u | 1 | blindguard | 0.504 | 0.516 |
| mp_S8_s1_u | 1 | crs_sc | 0.924 | 0.370 |
| mp_S8_s1_u | 1 | ds1_batch | 1.000 | 0.000 |
| mp_S8_s1_u | 1 | ds1_online | 0.741 | 0.007 |
| mp_S8_s1_u | 1 | dsK_batch | 1.000 | 0.000 |
| mp_S8_s1_u | 1 | dsK_online | 0.001 | 0.000 |
| mp_S8_s1_u | 1 | ds_after_debate | 0.990 | 0.617 |
| mp_S8_s1_u | 1 | eigentrust | 0.871 | 0.500 |
| mp_S8_s1_u | 1 | gsafe [ORACLE-SUPERVISED] | 0.968 | 0.788 |
| mp_S8_s1_u | 1 | gsafe_xfer [ORACLE-SUPERVISED] | 0.847 | 0.601 |
| mp_S8_s1_u | 1 | hedge | 0.985 | 0.191 |
| mp_S8_s1_u | 1 | krum | 0.726 | 0.468 |
| mp_S8_s1_u | 1 | mace | 1.000 | 0.000 |
| mp_S8_s1_u | 1 | minirep [ORACLE-SUPERVISED] | 0.897 | 0.542 |
| mp_S8_s1_u | 1 | minirep_pub | 0.805 | 0.388 |
| mp_S8_s1_u | 1 | multi_krum | 0.967 | 0.355 |
| mp_S8_s1_u | 1 | ta | 0.832 | 0.209 |
| mp_S8_s1_u | 1 | ta_after_debate | 0.988 | 0.614 |
| mp_S8_s1_u | 1 | ta_after_debate_r1 | 0.988 | 0.549 |
| mp_S8_s1_u | 1 | ta_asym [ours-ablation] | 0.750 | 0.750 |
| mp_S8_s1_u | 1 | ta_asym_guard [ours-ablation] | 0.500 | 0.500 |
| mp_S8_s1_u | 1 | ta_cooldown [ours-ablation] | 0.558 | 0.497 |
| mp_S8_s1_u | 1 | ta_lf | 0.843 | 0.301 |
| mp_S8_s1_u | 1 | ta_plus | 0.995 | 0.376 |
| mp_S8_s1_u | 1 | ta_plus_k0 [ours-ablation] | 0.995 | 0.376 |
| mp_S8_s1_u | 1 | ta_plus_k1 [ours-ablation] | 0.995 | 0.376 |
| mp_S8_s1_u | 1 | ta_plus_lf | 0.995 | 0.376 |
| mp_S8_s1_u | 1 | ta_plus_noguard [ours-ablation] | 0.994 | 0.339 |
| mp_S8_s1_u | 1 | ta_plus_noloo [ours-ablation] | 0.995 | 0.376 |
| mp_S8_s1_u | 1 | ta_plus_norep [ours-ablation] | 0.995 | 0.376 |
| mp_S8_s1_u | 1 | ta_plus_prior1_1 [ours-ablation] | 0.995 | 0.376 |
| mp_S8_s1_u | 1 | ta_plus_prior20_10 [ours-ablation] | 0.995 | 0.376 |
| mp_S8_s1_u | 1 | ta_win [ours-ablation] | 0.845 | 0.500 |
| mp_S8_s1_u | 1 | ta_win_guard [ours-ablation] | 0.976 | 0.417 |
| mp_S8_s1_u | 1 | trimmed_vote | 0.628 | 0.420 |
