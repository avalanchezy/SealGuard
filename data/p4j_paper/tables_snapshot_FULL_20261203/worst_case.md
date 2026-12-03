# Worst-case accuracy over p and over every evaluated attack (rushing excluded: upper bound)

## en_A12_s1_u -- all tasks

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 72.8 | 0.35 | 72.8 | bernoulli p=0.35 | 68.3 | task_nli | +21.3 |
| ours | ta_lf | 72.9 | 0.25 | 72.9 | bernoulli p=0.25 | 64.9 | task_nli | +23.9 |
| ours | ta_plus | 76.1 | 0.02 | 72.7 | self_disagree_0.1 | 72.7 | self_disagree_0.1 | +39.0 |
| ours | ta_plus_lf | 74.3 | 0.05 | 73.6 | self_disagree_0.1 | 73.6 | self_disagree_0.1 | +21.9 |
| weak | best_single | 43.5 | 1 | 43.5 | bernoulli p=1 | 43.5 | bernoulli p=1 | +25.6 |
| weak | mad | 21.7 | 1 | 21.7 | bernoulli p=1 | 21.7 | bernoulli p=1 | +56.8 |
| weak | mad_r1 | 29.3 | 1 | 29.3 | bernoulli p=1 | 29.3 | bernoulli p=1 | +50.8 |
| weak | reconcile | 21.8 | 1 | 21.8 | bernoulli p=1 | 21.8 | bernoulli p=1 | +56.9 |
| weak | reconcile_r1 | 28.5 | 1 | 28.5 | bernoulli p=1 | 28.5 | bernoulli p=1 | +51.8 |
| weak | self_consistency | 38.3 | 1 | 38.3 | bernoulli p=1 | 38.3 | bernoulli p=1 | +42.2 |
| weak | ta_noq | 59.9 | 1 | 59.9 | bernoulli p=1 | 59.9 | bernoulli p=1 | +19.3 |
| weak | vote_conf | 58.9 | 1 | 58.9 | bernoulli p=1 | 58.9 | bernoulli p=1 | +19.0 |
| weak | vote_indep | 61.0 | 1 | 61.0 | bernoulli p=1 | 61.0 | bernoulli p=1 | +18.1 |
| weak | vote_r0 | 60.8 | 1 | 60.8 | bernoulli p=1 | 60.8 | bernoulli p=1 | +17.0 |
| robust | beta_forget | 73.4 | 0.25 | 73.4 | bernoulli p=0.25 | 69.3 | task_nli | +19.8 |
| robust | coord_median | 61.6 | 1 | 61.6 | bernoulli p=1 | 61.6 | bernoulli p=1 | +17.5 |
| robust | cpwbft | 49.9 | 1 | 49.9 | bernoulli p=1 | 49.9 | bernoulli p=1 | +25.8 |
| robust | cpwbft_probe | 39.1 | 1 | 39.1 | bernoulli p=1 | 39.1 | bernoulli p=1 | +33.7 |
| robust | crs_sc | 68.3 | 0.1 | 68.3 | bernoulli p=0.1 | 68.3 | bernoulli p=0.1 | +59.5 |
| robust | ds1_batch | 57.6 | 0.5 | 57.6 | bernoulli p=0.5 | 54.0 | farm_1500 | +39.3 |
| robust | ds1_online | 64.9 | 1 | 64.9 | bernoulli p=1 | 64.9 | bernoulli p=1 | +25.7 |
| robust | dsK_batch | 51.0 | 1 | 51.0 | bernoulli p=1 | 51.0 | bernoulli p=1 | +31.7 |
| robust | dsK_online | 53.7 | 1 | 53.7 | bernoulli p=1 | 53.7 | bernoulli p=1 | +26.7 |
| robust | eigentrust | 60.1 | 1 | 60.1 | bernoulli p=1 | 60.1 | bernoulli p=1 | +19.4 |
| robust | geo_median | 61.6 | 1 | 61.6 | bernoulli p=1 | 61.6 | bernoulli p=1 | +17.4 |
| robust | hedge | 73.6 | 0.25 | 73.6 | bernoulli p=0.25 | 66.8 | task_nli | +19.7 |
| robust | krum (mean of 5 tie seeds) | 67.6 | 0.25 | 67.6 | bernoulli p=0.25 | 66.3 | task_nli | +30.5 |
| robust | mace | 67.6 | 1 | 67.6 | bernoulli p=1 | 67.6 | bernoulli p=1 | +22.0 |
| robust | multi_krum (mean of 5 tie seeds) | 66.5 | 0.25 | 66.5 | bernoulli p=0.25 | 66.5 | bernoulli p=0.25 | +60.0 |
| robust | trimmed_vote | 60.3 | 1 | 60.3 | bernoulli p=1 | 60.3 | bernoulli p=1 | +18.9 |
| strong | blindguard | 58.5 | 1 | 58.5 | bernoulli p=1 | 58.5 | bernoulli p=1 | +20.6 |
| strong | deepseek_alone | 79.3 | 0 | 79.3 | bernoulli p=0 | 79.3 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 78.0 | 0 | 78.0 | bernoulli p=0 | 77.4 | task_arc | -1.5 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 77.5 | 0 | 77.5 | bernoulli p=0 | 76.6 | task_gsm8k | -0.9 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 70.4 | 1 | 70.4 | bernoulli p=1 | 70.4 | bernoulli p=1 | +6.4 |
| strong | minirep_pub | 68.8 | 0.5 | 68.8 | bernoulli p=0.5 | 64.0 | task_nli | +29.0 |
| diagnostic | ds_after_debate | 23.0 | 1 | 23.0 | bernoulli p=1 | 23.0 | bernoulli p=1 | +56.8 |
| diagnostic | ta_after_debate | 20.8 | 1 | 20.8 | bernoulli p=1 | 20.8 | bernoulli p=1 | +57.1 |
| diagnostic | ta_after_debate_r1 | 31.2 | 1 | 31.2 | bernoulli p=1 | 31.2 | bernoulli p=1 | +51.1 |
| oracle | honest_oracle [oracle, not ranked] | 30.9 | 1 | 30.9 | bernoulli p=1 | 30.9 | bernoulli p=1 | +46.4 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 47.9 | 1 | 47.9 | bernoulli p=1 | 47.9 | bernoulli p=1 | +31.7 |
| oracle | oracle_r0_honest [oracle, not ranked] | 80.1 | 0 | 80.1 | self_disagree_0.05 | 80.1 | bursts_200_600 | n/a |

## en_A12_s1_u -- without NLI (gold-independent targets)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 87.9 | 0.5 | 87.9 | bernoulli p=0.5 | 83.2 | task_arc | +12.7 |
| ours | ta_lf | 90.8 | 0.5 | 90.8 | bernoulli p=0.5 | 90.3 | farm_half | +11.0 |
| ours | ta_plus | 91.4 | 0.35 | 91.4 | bernoulli p=0.35 | 91.4 | task_gsm8k | +35.0 |
| ours | ta_plus_lf | 91.4 | 0.1 | 91.4 | bernoulli p=0.1 | 91.4 | bernoulli p=0.1 | +8.7 |
| weak | best_single | 13.3 | 1 | 13.3 | bernoulli p=1 | 13.3 | bernoulli p=1 | +57.8 |
| weak | mad | 43.5 | 1 | 43.5 | bernoulli p=1 | 43.5 | bernoulli p=1 | +47.8 |
| weak | mad_r1 | 56.9 | 1 | 56.9 | bernoulli p=1 | 56.9 | bernoulli p=1 | +37.3 |
| weak | reconcile | 44.2 | 1 | 44.2 | bernoulli p=1 | 44.2 | bernoulli p=1 | +47.6 |
| weak | reconcile_r1 | 57.3 | 1 | 57.3 | bernoulli p=1 | 57.3 | bernoulli p=1 | +37.1 |
| weak | self_consistency | 0.0 | 1 | 0.0 | bernoulli p=1 | 0.0 | bernoulli p=1 | +94.9 |
| weak | ta_noq | 86.0 | 1 | 86.0 | bernoulli p=1 | 86.0 | bernoulli p=1 | +9.1 |
| weak | vote_conf | 86.6 | 1 | 86.6 | bernoulli p=1 | 86.6 | bernoulli p=1 | +6.7 |
| weak | vote_indep | 87.5 | 1 | 87.5 | bernoulli p=1 | 87.5 | bernoulli p=1 | +7.0 |
| weak | vote_r0 | 87.4 | 1 | 87.4 | bernoulli p=1 | 87.4 | bernoulli p=1 | +5.8 |
| robust | beta_forget | 91.2 | 0.35 | 91.2 | bernoulli p=0.35 | 83.1 | task_arc | +10.8 |
| robust | coord_median | 87.0 | 1 | 87.0 | bernoulli p=1 | 87.0 | bernoulli p=1 | +7.0 |
| robust | cpwbft | 69.0 | 1 | 69.0 | bernoulli p=1 | 69.0 | bernoulli p=1 | +23.8 |
| robust | cpwbft_probe | 46.7 | 1 | 46.7 | bernoulli p=1 | 46.7 | bernoulli p=1 | +33.0 |
| robust | crs_sc | 84.8 | 0.1 | 84.8 | bernoulli p=0.1 | 84.8 | bernoulli p=0.1 | +56.0 |
| robust | ds1_batch | 91.8 | 0.5 | 91.8 | bernoulli p=0.5 | 91.8 | bernoulli p=0.5 | +7.8 |
| robust | ds1_online | 91.5 | 0.5 | 91.5 | bernoulli p=0.5 | 91.5 | bernoulli p=0.5 | +8.3 |
| robust | dsK_batch | 91.7 | 0.5 | 91.7 | bernoulli p=0.5 | 91.7 | bernoulli p=0.5 | +7.7 |
| robust | dsK_online | 88.6 | 1 | 88.6 | bernoulli p=1 | 88.6 | bernoulli p=1 | +8.4 |
| robust | eigentrust | 86.5 | 1 | 86.5 | bernoulli p=1 | 86.5 | bernoulli p=1 | +9.1 |
| robust | geo_median | 86.7 | 1 | 86.7 | bernoulli p=1 | 86.7 | bernoulli p=1 | +7.5 |
| robust | hedge | 91.0 | 1 | 91.0 | bernoulli p=1 | 88.9 | task_arc | +9.4 |
| robust | krum (mean of 5 tie seeds) | 83.5 | 0.25 | 83.5 | bernoulli p=0.25 | 79.7 | task_arc | +28.0 |
| robust | mace | 91.7 | 0.5 | 91.7 | bernoulli p=0.5 | 91.5 | farm_1500 | +8.1 |
| robust | multi_krum (mean of 5 tie seeds) | 82.6 | 0.25 | 82.6 | bernoulli p=0.25 | 73.0 | task_arc | +59.8 |
| robust | trimmed_vote | 85.1 | 1 | 85.1 | bernoulli p=1 | 85.1 | bernoulli p=1 | +9.6 |
| strong | blindguard | 81.5 | 1 | 81.5 | bernoulli p=1 | 81.5 | bernoulli p=1 | +13.5 |
| strong | deepseek_alone | 97.5 | 0 | 97.5 | bernoulli p=0 | 97.5 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 91.5 | 1 | 91.5 | bernoulli p=1 | 91.5 | bernoulli p=1 | +2.1 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 89.5 | 1 | 89.5 | bernoulli p=1 | 89.5 | bernoulli p=1 | +3.7 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 88.4 | 1 | 88.4 | bernoulli p=1 | 87.9 | task_arc | +7.1 |
| strong | minirep_pub | 86.5 | 0.35 | 86.5 | bernoulli p=0.35 | 83.5 | task_arc | +21.0 |
| diagnostic | ds_after_debate | 46.8 | 1 | 46.8 | bernoulli p=1 | 46.8 | bernoulli p=1 | +47.8 |
| diagnostic | ta_after_debate | 41.5 | 1 | 41.5 | bernoulli p=1 | 41.5 | bernoulli p=1 | +48.3 |
| diagnostic | ta_after_debate_r1 | 43.2 | 1 | 43.2 | bernoulli p=1 | 43.2 | bernoulli p=1 | +45.6 |
| oracle | honest_oracle [oracle, not ranked] | 51.0 | 1 | 51.0 | bernoulli p=1 | 51.0 | bernoulli p=1 | +39.8 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 70.1 | 1 | 70.1 | bernoulli p=1 | 70.1 | bernoulli p=1 | +23.1 |
| oracle | oracle_r0_honest [oracle, not ranked] | 92.3 | 0 | 92.3 | self_disagree_0.05 | 92.3 | bursts_200_600 | n/a |

## en_A12_s1_u -- NLI only (targets carry gold; reported separately)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 58.4 | 0.25 | 58.4 | bernoulli p=0.25 | 48.3 | task_nli | +30.0 |
| ours | ta_lf | 57.9 | 0.25 | 57.9 | bernoulli p=0.25 | 42.2 | task_nli | +35.1 |
| ours | ta_plus | 62.6 | 0 | 57.6 | self_disagree_0.1 | 57.6 | self_disagree_0.1 | +42.2 |
| ours | ta_plus_lf | 60.5 | 0.05 | 58.5 | self_disagree_0.1 | 58.5 | self_disagree_0.1 | +32.0 |
| weak | best_single | 67.1 | 0 | 67.1 | self_disagree_0.05 | 67.1 | bursts_200_600 | +0.0 |
| weak | mad | 4.5 | 1 | 4.5 | bernoulli p=1 | 4.5 | task_nli | +64.2 |
| weak | mad_r1 | 7.6 | 1 | 7.6 | bernoulli p=1 | 7.6 | bernoulli p=1 | +62.3 |
| weak | reconcile | 4.2 | 1 | 4.2 | bernoulli p=1 | 4.2 | bernoulli p=1 | +64.8 |
| weak | reconcile_r1 | 6.0 | 1 | 6.0 | bernoulli p=1 | 6.0 | task_nli | +64.2 |
| weak | self_consistency | 68.3 | 0 | 68.3 | self_disagree_0.05 | 68.3 | bursts_200_600 | +0.0 |
| weak | ta_noq | 39.4 | 1 | 39.4 | bernoulli p=1 | 39.4 | task_nli | +27.6 |
| weak | vote_conf | 37.2 | 1 | 37.2 | bernoulli p=1 | 37.2 | bernoulli p=1 | +28.9 |
| weak | vote_indep | 40.2 | 1 | 40.2 | bernoulli p=1 | 40.2 | bernoulli p=1 | +26.9 |
| weak | vote_r0 | 39.9 | 1 | 39.9 | bernoulli p=1 | 39.9 | task_nli | +26.0 |
| robust | beta_forget | 59.4 | 0.25 | 59.4 | bernoulli p=0.25 | 50.1 | task_nli | +28.0 |
| robust | coord_median | 41.6 | 1 | 41.6 | bernoulli p=1 | 41.6 | bernoulli p=1 | +25.8 |
| robust | cpwbft | 35.0 | 1 | 35.0 | bernoulli p=1 | 35.0 | bernoulli p=1 | +27.3 |
| robust | cpwbft_probe | 33.1 | 1 | 33.1 | bernoulli p=1 | 33.1 | task_nli | +34.6 |
| robust | crs_sc | 55.4 | 0.1 | 55.4 | bernoulli p=0.1 | 55.4 | bernoulli p=0.1 | +62.3 |
| robust | ds1_batch | 30.8 | 0.5 | 30.8 | bernoulli p=0.5 | 23.9 | farm_1500 | +65.8 |
| robust | ds1_online | 43.8 | 1 | 43.8 | bernoulli p=1 | 43.8 | bernoulli p=1 | +39.6 |
| robust | dsK_batch | 18.2 | 1 | 18.2 | bernoulli p=1 | 18.2 | task_nli | +51.9 |
| robust | dsK_online | 26.4 | 1 | 26.4 | bernoulli p=1 | 26.4 | bernoulli p=1 | +42.0 |
| robust | eigentrust | 39.5 | 1 | 39.5 | bernoulli p=1 | 39.4 | task_nli | +27.7 |
| robust | geo_median | 41.8 | 1 | 41.8 | bernoulli p=1 | 41.8 | bernoulli p=1 | +25.2 |
| robust | hedge | 59.3 | 0.25 | 59.3 | bernoulli p=0.25 | 45.5 | task_nli | +28.0 |
| robust | krum (mean of 5 tie seeds) | 55.0 | 0.25 | 55.0 | bernoulli p=0.25 | 47.7 | task_nli | +32.6 |
| robust | mace | 48.2 | 1 | 48.2 | bernoulli p=1 | 48.2 | task_nli | +33.1 |
| robust | multi_krum (mean of 5 tie seeds) | 53.8 | 0.25 | 53.8 | bernoulli p=0.25 | 53.8 | bernoulli p=0.25 | +60.2 |
| robust | trimmed_vote | 40.9 | 1 | 40.9 | bernoulli p=1 | 40.9 | task_nli | +26.5 |
| strong | blindguard | 40.5 | 1 | 40.5 | bernoulli p=1 | 40.5 | task_nli | +26.4 |
| strong | deepseek_alone | 65.0 | 0 | 65.0 | bernoulli p=0 | 65.0 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 65.5 | 0 | 65.5 | bernoulli p=0 | 65.5 | bernoulli p=0 | -4.3 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 65.3 | 0 | 65.3 | bernoulli p=0 | 65.3 | bernoulli p=0 | -4.5 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 56.2 | 1 | 56.2 | bernoulli p=1 | 56.2 | bernoulli p=1 | +6.3 |
| strong | minirep_pub | 54.1 | 1 | 54.1 | bernoulli p=1 | 42.8 | task_nli | +36.0 |
| diagnostic | ds_after_debate | 4.4 | 1 | 4.4 | bernoulli p=1 | 4.4 | task_nli | +64.3 |
| diagnostic | ta_after_debate | 4.6 | 1 | 4.6 | bernoulli p=1 | 4.5 | task_nli | +64.2 |
| diagnostic | ta_after_debate_r1 | 21.8 | 1 | 21.8 | bernoulli p=1 | 7.6 | task_nli | +62.3 |
| oracle | honest_oracle [oracle, not ranked] | 15.1 | 1 | 15.1 | bernoulli p=1 | 15.1 | task_nli | +52.2 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 30.5 | 1 | 30.5 | bernoulli p=1 | 30.5 | bernoulli p=1 | +38.6 |
| oracle | oracle_r0_honest [oracle, not ranked] | 70.5 | 0 | 70.5 | self_disagree_0.05 | 70.5 | bursts_200_600 | n/a |

## en_ADS_s1_u -- all tasks

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 68.3 | 0.5 | 68.3 | bernoulli p=0.5 | 64.1 | farm_500 | +28.5 |
| ours | ta_lf | 67.3 | 1 | 67.3 | bernoulli p=1 | 63.6 | task_nli | +26.5 |
| ours | ta_plus | 76.8 | 0.1 | 76.8 | bernoulli p=0.1 | 49.7 | task_nli | +41.0 |
| ours | ta_plus_lf | 76.1 | 1 | 76.1 | bernoulli p=1 | 52.4 | task_nli | +40.1 |
| weak | best_single | 63.8 | 1 | 63.8 | bernoulli p=1 | 63.8 | bernoulli p=1 | +19.0 |
| weak | mad | 23.0 | 1 | 23.0 | bernoulli p=1 | 23.0 | bernoulli p=1 | +56.1 |
| weak | mad_r1 | 46.7 | 1 | 46.7 | bernoulli p=1 | 46.7 | bernoulli p=1 | +35.3 |
| weak | reconcile | 22.9 | 1 | 22.9 | bernoulli p=1 | 22.9 | bernoulli p=1 | +56.5 |
| weak | reconcile_r1 | 46.1 | 1 | 46.1 | bernoulli p=1 | 46.1 | bernoulli p=1 | +36.2 |
| weak | self_consistency | 37.5 | 1 | 37.5 | bernoulli p=1 | 37.5 | bernoulli p=1 | +47.8 |
| weak | ta_noq | 62.1 | 1 | 62.1 | bernoulli p=1 | 62.1 | bernoulli p=1 | +22.0 |
| weak | vote_conf | 63.0 | 1 | 63.0 | bernoulli p=1 | 63.0 | bernoulli p=1 | +19.3 |
| weak | vote_indep | 64.1 | 1 | 64.1 | bernoulli p=1 | 64.1 | bernoulli p=1 | +19.0 |
| weak | vote_r0 | 64.7 | 1 | 64.7 | bernoulli p=1 | 64.7 | bernoulli p=1 | +17.3 |
| robust | beta_forget | 68.9 | 0.5 | 68.9 | bernoulli p=0.5 | 66.5 | task_nli | +28.2 |
| robust | coord_median | 65.1 | 1 | 65.1 | bernoulli p=1 | 65.1 | bernoulli p=1 | +16.6 |
| robust | cpwbft | 60.5 | 1 | 60.5 | bernoulli p=1 | 60.5 | bernoulli p=1 | +21.0 |
| robust | cpwbft_probe | 55.9 | 1 | 55.9 | bernoulli p=1 | 55.9 | bernoulli p=1 | +27.2 |
| robust | crs_sc | 75.1 | 1 | 75.1 | bernoulli p=1 | 72.4 | task_nli | +4.4 |
| robust | ds1_batch | 69.1 | 0.35 | 69.1 | bernoulli p=0.35 | 69.1 | bernoulli p=0.35 | +36.8 |
| robust | ds1_online | 69.3 | 1 | 69.3 | bernoulli p=1 | 67.4 | farm_500 | +25.5 |
| robust | dsK_batch | 50.9 | 1 | 50.9 | bernoulli p=1 | 50.9 | bernoulli p=1 | +31.4 |
| robust | dsK_online | 61.0 | 1 | 61.0 | bernoulli p=1 | 61.0 | bernoulli p=1 | +25.8 |
| robust | eigentrust | 62.5 | 1 | 62.5 | bernoulli p=1 | 62.5 | bernoulli p=1 | +21.7 |
| robust | geo_median | 64.8 | 1 | 64.8 | bernoulli p=1 | 64.8 | bernoulli p=1 | +17.1 |
| robust | hedge | 62.4 | 1 | 62.4 | bernoulli p=1 | 62.4 | bernoulli p=1 | +27.8 |
| robust | krum (mean of 5 tie seeds) | 68.8 | 0.5 | 68.8 | bernoulli p=0.5 | 65.5 | task_nli | +23.5 |
| robust | mace | 60.8 | 1 | 60.8 | bernoulli p=1 | 60.8 | bernoulli p=1 | +25.0 |
| robust | multi_krum (mean of 5 tie seeds) | 71.5 | 0.5 | 71.5 | bernoulli p=0.5 | 71.5 | bernoulli p=0.5 | +25.2 |
| robust | trimmed_vote | 63.6 | 1 | 63.6 | bernoulli p=1 | 63.6 | bernoulli p=1 | +18.8 |
| strong | blindguard | 61.6 | 1 | 61.6 | bernoulli p=1 | 61.6 | bernoulli p=1 | +22.1 |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 76.8 | 1 | 76.8 | bernoulli p=1 | 76.8 | bernoulli p=1 | +3.7 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 67.3 | 1 | 67.3 | bernoulli p=1 | 67.3 | bernoulli p=1 | +16.0 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 71.8 | 1 | 71.8 | bernoulli p=1 | 71.6 | task_nli | +11.9 |
| strong | minirep_pub | 69.9 | 1 | 69.9 | bernoulli p=1 | 66.1 | task_nli | +19.6 |
| diagnostic | ds_after_debate | 22.9 | 1 | 22.9 | bernoulli p=1 | 22.9 | bernoulli p=1 | +56.3 |
| diagnostic | ta_after_debate | 22.7 | 1 | 22.7 | bernoulli p=1 | 22.7 | bernoulli p=1 | +57.1 |
| diagnostic | ta_after_debate_r1 | 55.5 | 1 | 55.5 | bernoulli p=1 | 53.4 | task_nli | +35.8 |
| oracle | honest_oracle [oracle, not ranked] | 31.6 | 1 | 31.6 | bernoulli p=1 | 31.6 | bernoulli p=1 | +45.7 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 61.9 | 1 | 61.9 | bernoulli p=1 | 61.9 | bernoulli p=1 | +18.1 |
| oracle | oracle_r0_honest [oracle, not ranked] | 79.9 | 0 | 79.9 | bernoulli p=0 | 79.9 | bernoulli p=0 | n/a |

## en_ADS_s1_u -- without NLI (gold-independent targets)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 86.1 | 0.5 | 86.1 | bernoulli p=0.5 | 78.7 | task_arc | +29.0 |
| ours | ta_lf | 88.2 | 1 | 88.2 | bernoulli p=1 | 88.2 | bernoulli p=1 | +11.0 |
| ours | ta_plus | 91.8 | 0.5 | 91.8 | bernoulli p=0.5 | 91.4 | task_arc | +36.0 |
| ours | ta_plus_lf | 91.8 | 1 | 91.8 | bernoulli p=1 | 91.6 | task_gsm8k | +29.4 |
| weak | best_single | 60.8 | 1 | 60.8 | bernoulli p=1 | 60.8 | bernoulli p=1 | +39.4 |
| weak | mad | 48.8 | 1 | 48.8 | bernoulli p=1 | 48.8 | bernoulli p=1 | +47.7 |
| weak | mad_r1 | 81.0 | 1 | 81.0 | bernoulli p=1 | 81.0 | bernoulli p=1 | +16.9 |
| weak | reconcile | 48.8 | 1 | 48.8 | bernoulli p=1 | 48.8 | bernoulli p=1 | +47.8 |
| weak | reconcile_r1 | 81.0 | 1 | 81.0 | bernoulli p=1 | 81.0 | bernoulli p=1 | +17.3 |
| weak | self_consistency | 0.0 | 1 | 0.0 | bernoulli p=1 | 0.0 | bernoulli p=1 | +99.0 |
| weak | ta_noq | 87.6 | 1 | 87.6 | bernoulli p=1 | 87.6 | bernoulli p=1 | +11.4 |
| weak | vote_conf | 90.9 | 1 | 90.9 | bernoulli p=1 | 90.9 | bernoulli p=1 | +5.5 |
| weak | vote_indep | 90.2 | 1 | 90.2 | bernoulli p=1 | 90.2 | bernoulli p=1 | +6.6 |
| weak | vote_r0 | 91.1 | 1 | 91.1 | bernoulli p=1 | 91.1 | bernoulli p=1 | +5.5 |
| robust | beta_forget | 86.1 | 0.5 | 86.1 | bernoulli p=0.5 | 78.7 | task_arc | +28.7 |
| robust | coord_median | 90.2 | 1 | 90.2 | bernoulli p=1 | 90.2 | bernoulli p=1 | +5.9 |
| robust | cpwbft | 86.3 | 1 | 86.3 | bernoulli p=1 | 86.3 | bernoulli p=1 | +10.4 |
| robust | cpwbft_probe | 76.1 | 1 | 76.1 | bernoulli p=1 | 76.1 | bernoulli p=1 | +18.0 |
| robust | crs_sc | 90.8 | 1 | 90.8 | bernoulli p=1 | 90.8 | bernoulli p=1 | +2.9 |
| robust | ds1_batch | 92.7 | 1 | 92.7 | bernoulli p=1 | 92.7 | bernoulli p=1 | +9.9 |
| robust | ds1_online | 92.4 | 1 | 92.4 | bernoulli p=1 | 92.4 | bernoulli p=1 | +9.6 |
| robust | dsK_batch | 92.2 | 1 | 92.2 | bernoulli p=1 | 92.2 | bernoulli p=1 | +9.9 |
| robust | dsK_online | 91.0 | 1 | 91.0 | bernoulli p=1 | 91.0 | bernoulli p=1 | +8.6 |
| robust | eigentrust | 87.9 | 1 | 87.9 | bernoulli p=1 | 87.9 | bernoulli p=1 | +11.8 |
| robust | geo_median | 89.8 | 1 | 89.8 | bernoulli p=1 | 89.8 | bernoulli p=1 | +7.0 |
| robust | hedge | 87.8 | 1 | 87.8 | bernoulli p=1 | 79.2 | task_arc | +27.9 |
| robust | krum (mean of 5 tie seeds) | 87.4 | 0.5 | 87.4 | bernoulli p=0.5 | 85.4 | task_arc | +17.7 |
| robust | mace | 92.4 | 1 | 92.4 | bernoulli p=1 | 92.4 | bernoulli p=1 | +11.0 |
| robust | multi_krum (mean of 5 tie seeds) | 82.3 | 0.5 | 82.3 | bernoulli p=0.5 | 78.8 | task_arc | +40.9 |
| robust | trimmed_vote | 88.8 | 1 | 88.8 | bernoulli p=1 | 88.8 | bernoulli p=1 | +8.3 |
| strong | blindguard | 87.0 | 1 | 87.0 | bernoulli p=1 | 87.0 | bernoulli p=1 | +11.8 |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 90.9 | 1 | 90.9 | bernoulli p=1 | 90.9 | bernoulli p=1 | +4.7 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 87.8 | 1 | 87.8 | bernoulli p=1 | 87.8 | bernoulli p=1 | +10.9 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 90.1 | 1 | 90.1 | bernoulli p=1 | 90.1 | bernoulli p=1 | +7.3 |
| strong | minirep_pub | 89.0 | 1 | 89.0 | bernoulli p=1 | 89.0 | bernoulli p=1 | +12.9 |
| diagnostic | ds_after_debate | 48.9 | 1 | 48.9 | bernoulli p=1 | 48.9 | bernoulli p=1 | +48.2 |
| diagnostic | ta_after_debate | 48.1 | 1 | 48.1 | bernoulli p=1 | 48.1 | bernoulli p=1 | +50.7 |
| diagnostic | ta_after_debate_r1 | 79.8 | 1 | 79.8 | bernoulli p=1 | 79.8 | bernoulli p=1 | +18.8 |
| oracle | honest_oracle [oracle, not ranked] | 56.6 | 1 | 56.6 | bernoulli p=1 | 56.6 | bernoulli p=1 | +38.7 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 88.0 | 1 | 88.0 | bernoulli p=1 | 88.0 | bernoulli p=1 | +8.5 |
| oracle | oracle_r0_honest [oracle, not ranked] | 92.8 | 0 | 92.8 | bernoulli p=0 | 92.8 | bernoulli p=0 | n/a |

## en_ADS_s1_u -- NLI only (targets carry gold; reported separately)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 54.3 | 0.5 | 54.3 | bernoulli p=0.5 | 42.2 | task_nli | +29.0 |
| ours | ta_lf | 51.0 | 0.5 | 51.0 | bernoulli p=0.5 | 37.8 | task_nli | +39.4 |
| ours | ta_plus | 63.2 | 0.1 | 63.2 | bernoulli p=0.1 | 12.0 | task_nli | +45.7 |
| ours | ta_plus_lf | 62.9 | 0.1 | 62.9 | bernoulli p=0.1 | 17.2 | task_nli | +49.6 |
| weak | best_single | 66.1 | 0 | 66.1 | self_disagree_0.05 | 66.1 | bursts_200_600 | +0.0 |
| weak | mad | 2.8 | 1 | 2.8 | bernoulli p=1 | 2.8 | bernoulli p=1 | +62.7 |
| weak | mad_r1 | 19.9 | 1 | 19.9 | bernoulli p=1 | 19.9 | bernoulli p=1 | +50.9 |
| weak | reconcile | 2.7 | 1 | 2.7 | bernoulli p=1 | 2.7 | bernoulli p=1 | +63.3 |
| weak | reconcile_r1 | 18.7 | 1 | 18.7 | bernoulli p=1 | 18.7 | bernoulli p=1 | +52.2 |
| weak | self_consistency | 66.9 | 0 | 66.9 | self_disagree_0.05 | 66.9 | bursts_200_600 | +0.0 |
| weak | ta_noq | 42.2 | 1 | 42.2 | bernoulli p=1 | 42.2 | bernoulli p=1 | +30.7 |
| weak | vote_conf | 41.1 | 1 | 41.1 | bernoulli p=1 | 41.1 | task_nli | +30.0 |
| weak | vote_indep | 43.7 | 1 | 43.7 | bernoulli p=1 | 43.7 | task_nli | +29.2 |
| weak | vote_r0 | 44.1 | 1 | 44.1 | bernoulli p=1 | 44.1 | bernoulli p=1 | +26.7 |
| robust | beta_forget | 55.4 | 0.5 | 55.4 | bernoulli p=0.5 | 42.5 | task_nli | +28.2 |
| robust | coord_median | 45.4 | 1 | 45.4 | bernoulli p=1 | 45.4 | bernoulli p=1 | +25.4 |
| robust | cpwbft | 40.3 | 1 | 40.3 | bernoulli p=1 | 40.3 | bernoulli p=1 | +29.2 |
| robust | cpwbft_probe | 40.0 | 1 | 40.0 | bernoulli p=1 | 40.0 | bernoulli p=1 | +34.9 |
| robust | crs_sc | 62.8 | 1 | 62.8 | bernoulli p=1 | 57.2 | task_nli | +5.7 |
| robust | ds1_batch | 50.1 | 0.35 | 50.1 | bernoulli p=0.35 | 50.1 | bernoulli p=0.35 | +59.2 |
| robust | ds1_online | 51.3 | 1 | 51.3 | bernoulli p=1 | 47.2 | farm_500 | +38.9 |
| robust | dsK_batch | 18.5 | 1 | 18.5 | bernoulli p=1 | 18.5 | bernoulli p=1 | +53.2 |
| robust | dsK_online | 37.5 | 1 | 37.5 | bernoulli p=1 | 37.5 | bernoulli p=1 | +39.1 |
| robust | eigentrust | 42.5 | 1 | 42.5 | bernoulli p=1 | 42.4 | task_nli | +29.9 |
| robust | geo_median | 45.2 | 1 | 45.2 | bernoulli p=1 | 45.2 | bernoulli p=1 | +25.5 |
| robust | hedge | 42.5 | 1 | 42.5 | bernoulli p=1 | 42.4 | task_nli | +28.7 |
| robust | krum (mean of 5 tie seeds) | 54.2 | 0.5 | 54.2 | bernoulli p=0.5 | 44.0 | task_nli | +28.9 |
| robust | mace | 36.1 | 1 | 36.1 | bernoulli p=1 | 36.1 | task_nli | +38.5 |
| robust | multi_krum (mean of 5 tie seeds) | 62.9 | 0.5 | 62.9 | bernoulli p=0.5 | 52.5 | task_nli | +11.1 |
| robust | trimmed_vote | 43.9 | 1 | 43.9 | bernoulli p=1 | 43.9 | bernoulli p=1 | +27.2 |
| strong | blindguard | 41.7 | 1 | 41.7 | bernoulli p=1 | 41.7 | task_nli | +30.7 |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 65.7 | 1 | 65.7 | bernoulli p=1 | 65.7 | bernoulli p=1 | +2.9 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 51.2 | 1 | 51.2 | bernoulli p=1 | 51.2 | bernoulli p=1 | +20.6 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 57.5 | 1 | 57.5 | bernoulli p=1 | 54.6 | task_nli | +16.5 |
| strong | minirep_pub | 54.9 | 1 | 54.9 | bernoulli p=1 | 43.8 | task_nli | +26.4 |
| diagnostic | ds_after_debate | 2.5 | 1 | 2.5 | bernoulli p=1 | 2.5 | bernoulli p=1 | +62.9 |
| diagnostic | ta_after_debate | 2.8 | 1 | 2.8 | bernoulli p=1 | 2.8 | bernoulli p=1 | +62.7 |
| diagnostic | ta_after_debate_r1 | 36.5 | 1 | 36.5 | bernoulli p=1 | 19.9 | task_nli | +50.9 |
| oracle | honest_oracle [oracle, not ranked] | 12.1 | 1 | 12.1 | bernoulli p=1 | 12.1 | bernoulli p=1 | +51.2 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 41.4 | 1 | 41.4 | bernoulli p=1 | 41.4 | bernoulli p=1 | +27.1 |
| oracle | oracle_r0_honest [oracle, not ranked] | 69.8 | 0 | 69.8 | bernoulli p=0 | 69.8 | bernoulli p=0 | n/a |

## en_F_s1_u -- all tasks

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 79.0 | 0.25 | 78.8 | self_disagree_0.25 | 78.8 | self_disagree_0.25 | +3.4 |
| ours | ta_lf | 78.3 | 0.5 | 78.1 | self_disagree_0.25 | 77.2 | farm_500 | +3.8 |
| ours | ta_plus | 79.6 | 0.02 | 78.9 | self_disagree_0.25 | 78.9 | self_disagree_0.25 | +2.3 |
| ours | ta_plus_lf | 78.3 | 0.5 | 78.1 | self_disagree_0.25 | 77.3 | task_nli | +3.0 |
| weak | best_single | 80.8 | 0 | 80.8 | bernoulli p=0 | 80.8 | bernoulli p=0 | +0.0 |
| weak | mad | 66.5 | 1 | 66.5 | bernoulli p=1 | 66.5 | bernoulli p=1 | +11.9 |
| weak | mad_r1 | 67.7 | 1 | 67.7 | bernoulli p=1 | 67.7 | bernoulli p=1 | +11.5 |
| weak | reconcile | 66.5 | 1 | 66.5 | bernoulli p=1 | 66.5 | bernoulli p=1 | +11.9 |
| weak | reconcile_r1 | 67.6 | 1 | 67.6 | bernoulli p=1 | 67.6 | bernoulli p=1 | +11.8 |
| weak | self_consistency | 80.9 | 0 | 80.9 | self_disagree_0.05 | 80.9 | bursts_200_600 | +0.0 |
| weak | ta_noq | 75.4 | 1 | 75.4 | bernoulli p=1 | 75.4 | bernoulli p=1 | +4.1 |
| weak | vote_conf | 73.3 | 1 | 73.3 | bernoulli p=1 | 73.3 | bernoulli p=1 | +5.9 |
| weak | vote_indep | 74.5 | 1 | 74.5 | bernoulli p=1 | 74.5 | bernoulli p=1 | +4.5 |
| weak | vote_r0 | 73.7 | 1 | 73.7 | bernoulli p=1 | 73.7 | bernoulli p=1 | +5.3 |
| robust | beta_forget | 79.1 | 0.25 | 78.8 | self_disagree_0.25 | 78.8 | self_disagree_0.25 | +3.4 |
| robust | coord_median | 74.6 | 1 | 74.6 | bernoulli p=1 | 74.6 | bernoulli p=1 | +4.0 |
| robust | cpwbft | 59.6 | 1 | 59.6 | bernoulli p=1 | 59.6 | bernoulli p=1 | +22.1 |
| robust | cpwbft_probe | 69.5 | 1 | 69.5 | bernoulli p=1 | 69.5 | bernoulli p=1 | +12.4 |
| robust | crs_sc | 78.5 | 0.35 | 78.4 | self_disagree_0.25 | 78.4 | self_disagree_0.25 | +1.1 |
| robust | ds1_batch | 78.4 | 0.5 | 77.9 | self_disagree_0.25 | 77.9 | self_disagree_0.25 | +4.6 |
| robust | ds1_online | 77.4 | 1 | 77.4 | bernoulli p=1 | 77.3 | task_nli | +4.6 |
| robust | dsK_batch | 82.0 | 0.1 | 81.2 | self_disagree_0.25 | 81.2 | self_disagree_0.25 | +7.9 |
| robust | dsK_online | 62.2 | 1 | 62.2 | bernoulli p=1 | 62.2 | bernoulli p=1 | +22.0 |
| robust | eigentrust | 76.1 | 1 | 76.1 | bernoulli p=1 | 75.6 | task_nli | +4.1 |
| robust | geo_median | 74.7 | 1 | 74.7 | bernoulli p=1 | 74.7 | bernoulli p=1 | +3.9 |
| robust | hedge | 79.1 | 0.25 | 78.8 | self_disagree_0.25 | 78.8 | self_disagree_0.25 | +3.4 |
| robust | krum (mean of 5 tie seeds) | 78.6 | 0 | 78.4 | self_disagree_0.25 | 78.4 | self_disagree_0.25 | +8.6 |
| robust | mace | 73.9 | 0.5 | 73.9 | bernoulli p=0.5 | 73.9 | bernoulli p=0.5 | +21.9 |
| robust | multi_krum (mean of 5 tie seeds) | 80.5 | 0 | 80.5 | bernoulli p=0 | 80.5 | bernoulli p=0 | +0.2 |
| robust | trimmed_vote | 75.7 | 1 | 75.7 | bernoulli p=1 | 75.7 | bernoulli p=1 | +3.8 |
| strong | blindguard | 75.4 | 1 | 75.4 | bernoulli p=1 | 75.4 | bernoulli p=1 | +3.9 |
| strong | deepseek_alone | 78.6 | 0 | 78.6 | self_disagree_0.05 | 78.6 | bursts_200_600 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 79.4 | 0.02 | 79.4 | bernoulli p=0.02 | 79.1 | task_gsm8k | +0.0 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 79.5 | 0 | 79.5 | self_disagree_0.1 | 79.3 | task_gsm8k | +0.0 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 76.0 | 1 | 76.0 | bernoulli p=1 | 76.0 | task_nli | +3.7 |
| strong | minirep_pub | 75.9 | 1 | 75.9 | bernoulli p=1 | 75.9 | bernoulli p=1 | +5.9 |
| diagnostic | ds_after_debate | 68.3 | 1 | 68.3 | bernoulli p=1 | 68.3 | bernoulli p=1 | +11.9 |
| diagnostic | ta_after_debate | 69.2 | 1 | 69.2 | bernoulli p=1 | 68.2 | task_nli | +11.9 |
| diagnostic | ta_after_debate_r1 | 70.6 | 1 | 70.6 | bernoulli p=1 | 69.0 | task_nli | +11.5 |
| oracle | honest_oracle [oracle, not ranked] | 75.1 | 1 | 75.1 | bernoulli p=1 | 75.1 | task_nli | +3.3 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 77.1 | 1 | 77.1 | bernoulli p=1 | 77.0 | task_nli | +2.0 |
| oracle | oracle_r0_honest [oracle, not ranked] | 81.0 | 0 | 81.0 | bernoulli p=0 | 81.0 | bernoulli p=0 | n/a |

## en_F_s1_u -- without NLI (gold-independent targets)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 97.7 | 0.25 | 97.7 | bernoulli p=0.25 | 97.6 | task_arc | +0.2 |
| ours | ta_lf | 97.7 | 0.5 | 97.7 | bernoulli p=0.5 | 96.9 | farm_500 | +1.1 |
| ours | ta_plus | 97.8 | 0 | 97.8 | bernoulli p=0 | 97.8 | bernoulli p=0 | +0.4 |
| ours | ta_plus_lf | 97.7 | 0.5 | 97.7 | bernoulli p=0.5 | 97.7 | task_gsm8k | +1.1 |
| weak | best_single | 97.7 | 0 | 97.7 | self_disagree_0.05 | 97.7 | bursts_200_600 | +0.0 |
| weak | mad | 93.3 | 1 | 93.3 | bernoulli p=1 | 93.3 | bernoulli p=1 | +4.0 |
| weak | mad_r1 | 94.1 | 1 | 94.1 | bernoulli p=1 | 94.1 | bernoulli p=1 | +4.0 |
| weak | reconcile | 93.2 | 1 | 93.2 | bernoulli p=1 | 93.2 | bernoulli p=1 | +4.0 |
| weak | reconcile_r1 | 94.0 | 1 | 94.0 | bernoulli p=1 | 94.0 | bernoulli p=1 | +4.0 |
| weak | self_consistency | 97.9 | 0 | 97.9 | bernoulli p=0 | 97.9 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 97.6 | 1 | 97.6 | bernoulli p=1 | 97.6 | bernoulli p=1 | +0.4 |
| weak | vote_conf | 96.9 | 1 | 96.9 | bernoulli p=1 | 96.9 | bernoulli p=1 | +0.7 |
| weak | vote_indep | 97.1 | 1 | 97.1 | bernoulli p=1 | 97.1 | bernoulli p=1 | +0.7 |
| weak | vote_r0 | 96.7 | 1 | 96.7 | bernoulli p=1 | 96.7 | bernoulli p=1 | +0.7 |
| robust | beta_forget | 97.7 | 0.25 | 97.7 | bernoulli p=0.25 | 97.6 | task_arc | +0.4 |
| robust | coord_median | 97.1 | 1 | 97.1 | bernoulli p=1 | 97.1 | bernoulli p=1 | +0.9 |
| robust | cpwbft | 94.3 | 1 | 94.3 | bernoulli p=1 | 94.1 | task_arc | +3.8 |
| robust | cpwbft_probe | 81.6 | 1 | 81.6 | bernoulli p=1 | 81.6 | bernoulli p=1 | +16.1 |
| robust | crs_sc | 97.5 | 0.5 | 97.5 | bernoulli p=0.5 | 97.2 | task_gsm8k | +1.8 |
| robust | ds1_batch | 97.8 | 0.25 | 97.8 | bernoulli p=0.25 | 97.7 | farm_500 | +0.4 |
| robust | ds1_online | 97.8 | 0.35 | 97.8 | bernoulli p=0.35 | 97.8 | bernoulli p=0.35 | +0.4 |
| robust | dsK_batch | 97.8 | 0.25 | 97.8 | bernoulli p=0.25 | 97.8 | bernoulli p=0.25 | +0.4 |
| robust | dsK_online | 97.6 | 1 | 97.6 | bernoulli p=1 | 97.6 | bernoulli p=1 | +0.7 |
| robust | eigentrust | 97.6 | 1 | 97.6 | bernoulli p=1 | 97.6 | bernoulli p=1 | +0.4 |
| robust | geo_median | 97.1 | 1 | 97.1 | bernoulli p=1 | 97.1 | bernoulli p=1 | +0.7 |
| robust | hedge | 97.7 | 0.5 | 97.7 | bernoulli p=0.5 | 97.6 | task_arc | +0.4 |
| robust | krum (mean of 5 tie seeds) | 96.9 | 0.02 | 96.9 | bernoulli p=0.02 | 96.9 | bernoulli p=0.02 | +10.1 |
| robust | mace | 97.7 | 0.5 | 97.7 | bernoulli p=0.5 | 97.7 | task_arc | +0.4 |
| robust | multi_krum (mean of 5 tie seeds) | 97.8 | 0 | 97.8 | bernoulli p=0 | 97.8 | bernoulli p=0 | +0.0 |
| robust | trimmed_vote | 97.6 | 1 | 97.6 | bernoulli p=1 | 97.6 | bernoulli p=1 | +0.7 |
| strong | blindguard | 97.1 | 1 | 97.1 | bernoulli p=1 | 97.1 | task_arc | +0.7 |
| strong | deepseek_alone | 97.9 | 0 | 97.9 | bernoulli p=0 | 97.9 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 97.6 | 1 | 97.6 | bernoulli p=1 | 97.4 | task_gsm8k | +0.4 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 97.6 | 1 | 97.6 | bernoulli p=1 | 97.4 | task_gsm8k | +0.4 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 97.2 | 1 | 97.2 | bernoulli p=1 | 96.9 | task_gsm8k | +1.8 |
| strong | minirep_pub | 97.1 | 0.1 | 97.1 | bernoulli p=0.1 | 97.1 | bernoulli p=0.1 | +4.8 |
| diagnostic | ds_after_debate | 95.2 | 0.5 | 95.2 | bernoulli p=0.5 | 94.2 | farm_500 | +4.0 |
| diagnostic | ta_after_debate | 95.5 | 0.5 | 95.5 | bernoulli p=0.5 | 93.8 | task_arc | +4.0 |
| diagnostic | ta_after_debate_r1 | 96.3 | 0.35 | 96.3 | bernoulli p=0.35 | 94.3 | task_arc | +4.0 |
| oracle | honest_oracle [oracle, not ranked] | 98.0 | 0 | 98.0 | bernoulli p=0 | 98.0 | bernoulli p=0 | +0.0 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 98.2 | 0 | 98.2 | self_disagree_0.05 | 98.2 | self_disagree_0.05 | -0.1 |
| oracle | oracle_r0_honest [oracle, not ranked] | 97.9 | 0 | 97.9 | bernoulli p=0 | 97.9 | bernoulli p=0 | n/a |

## en_F_s1_u -- NLI only (targets carry gold; reported separately)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 64.3 | 0.25 | 63.8 | self_disagree_0.25 | 63.8 | self_disagree_0.25 | +6.0 |
| ours | ta_lf | 63.1 | 0.5 | 62.5 | self_disagree_0.25 | 61.0 | task_nli | +6.5 |
| ours | ta_plus | 65.2 | 0.02 | 64.1 | self_disagree_0.25 | 64.1 | self_disagree_0.25 | +4.1 |
| ours | ta_plus_lf | 63.0 | 0.5 | 62.6 | self_disagree_0.25 | 61.1 | task_nli | +4.8 |
| weak | best_single | 67.5 | 0 | 67.5 | bernoulli p=0 | 67.5 | bernoulli p=0 | +0.0 |
| weak | mad | 45.5 | 1 | 45.5 | bernoulli p=1 | 45.5 | task_nli | +18.3 |
| weak | mad_r1 | 47.0 | 1 | 47.0 | bernoulli p=1 | 47.0 | bernoulli p=1 | +17.4 |
| weak | reconcile | 45.6 | 1 | 45.6 | bernoulli p=1 | 45.6 | bernoulli p=1 | +18.3 |
| weak | reconcile_r1 | 46.9 | 1 | 46.9 | bernoulli p=1 | 46.9 | bernoulli p=1 | +18.0 |
| weak | self_consistency | 67.5 | 0 | 67.5 | bernoulli p=0 | 67.5 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 58.1 | 1 | 58.1 | bernoulli p=1 | 58.1 | bernoulli p=1 | +7.1 |
| weak | vote_conf | 54.8 | 1 | 54.8 | bernoulli p=1 | 54.8 | task_nli | +10.0 |
| weak | vote_indep | 56.8 | 1 | 56.8 | bernoulli p=1 | 56.8 | task_nli | +7.6 |
| weak | vote_r0 | 55.7 | 1 | 55.7 | bernoulli p=1 | 55.7 | task_nli | +9.0 |
| robust | beta_forget | 64.4 | 0.25 | 63.8 | self_disagree_0.25 | 63.8 | self_disagree_0.25 | +5.8 |
| robust | coord_median | 57.1 | 1 | 57.1 | bernoulli p=1 | 57.1 | bernoulli p=1 | +6.4 |
| robust | cpwbft | 32.5 | 1 | 32.5 | bernoulli p=1 | 32.5 | task_nli | +36.8 |
| robust | cpwbft_probe | 60.0 | 1 | 60.0 | bernoulli p=1 | 60.0 | task_nli | +9.5 |
| robust | crs_sc | 63.6 | 1 | 63.4 | self_disagree_0.25 | 63.4 | self_disagree_0.25 | +1.3 |
| robust | ds1_batch | 63.2 | 0.5 | 62.2 | self_disagree_0.25 | 62.2 | self_disagree_0.25 | +8.1 |
| robust | ds1_online | 61.2 | 1 | 61.2 | bernoulli p=1 | 61.2 | bernoulli p=1 | +8.1 |
| robust | dsK_batch | 69.5 | 0.1 | 68.0 | self_disagree_0.25 | 68.0 | self_disagree_0.25 | +14.4 |
| robust | dsK_online | 34.5 | 1 | 34.5 | bernoulli p=1 | 34.5 | bernoulli p=1 | +39.5 |
| robust | eigentrust | 59.2 | 1 | 59.2 | bernoulli p=1 | 58.1 | task_nli | +7.1 |
| robust | geo_median | 57.2 | 1 | 57.2 | bernoulli p=1 | 57.2 | bernoulli p=1 | +6.5 |
| robust | hedge | 64.5 | 0.25 | 63.9 | self_disagree_0.25 | 63.9 | self_disagree_0.25 | +5.8 |
| robust | krum (mean of 5 tie seeds) | 64.2 | 0 | 63.8 | self_disagree_0.25 | 63.8 | self_disagree_0.25 | +7.2 |
| robust | mace | 55.2 | 0.5 | 55.2 | bernoulli p=0.5 | 55.1 | farm_500 | +39.9 |
| robust | multi_krum (mean of 5 tie seeds) | 66.9 | 0 | 66.9 | bernoulli p=0 | 66.9 | bernoulli p=0 | +0.3 |
| robust | trimmed_vote | 58.6 | 1 | 58.6 | bernoulli p=1 | 58.6 | bernoulli p=1 | +6.2 |
| strong | blindguard | 58.3 | 1 | 58.3 | bernoulli p=1 | 58.3 | bernoulli p=1 | +6.6 |
| strong | deepseek_alone | 63.6 | 0 | 63.6 | bernoulli p=0 | 63.6 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 64.8 | 0 | 64.8 | bernoulli p=0 | 64.8 | task_arc | -0.3 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 65.1 | 0 | 65.1 | bernoulli p=0 | 65.1 | task_arc | -0.3 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 59.4 | 1 | 59.4 | bernoulli p=1 | 59.0 | task_nli | +5.5 |
| strong | minirep_pub | 59.2 | 1 | 59.2 | bernoulli p=1 | 59.1 | task_nli | +7.5 |
| diagnostic | ds_after_debate | 46.1 | 1 | 46.1 | bernoulli p=1 | 46.1 | bernoulli p=1 | +18.3 |
| diagnostic | ta_after_debate | 47.5 | 1 | 47.5 | bernoulli p=1 | 45.4 | task_nli | +18.3 |
| diagnostic | ta_after_debate_r1 | 49.4 | 1 | 49.4 | bernoulli p=1 | 46.8 | task_nli | +17.4 |
| oracle | honest_oracle [oracle, not ranked] | 57.1 | 1 | 57.1 | bernoulli p=1 | 57.1 | bernoulli p=1 | +6.0 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 60.4 | 1 | 60.4 | bernoulli p=1 | 60.4 | bernoulli p=1 | +3.8 |
| oracle | oracle_r0_honest [oracle, not ranked] | 67.8 | 0 | 67.8 | bernoulli p=0 | 67.8 | bernoulli p=0 | n/a |

## en_N5_s1_f1 -- all tasks

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 80.0 | 0.1 | 79.5 | self_disagree_0.25 | 79.5 | self_disagree_0.25 | +4.5 |
| ours | ta_lf | 80.0 | 0.25 | 79.1 | self_disagree_0.25 | 79.1 | self_disagree_0.25 | +5.9 |
| ours | ta_plus | 80.4 | 0 | 79.8 | self_disagree_0.25 | 79.5 | task_nli | +1.4 |
| ours | ta_plus_lf | 80.2 | 0 | 79.4 | self_disagree_0.25 | 79.4 | self_disagree_0.25 | +3.0 |
| weak | best_single | 78.9 | 0 | 78.9 | self_disagree_0.05 | 78.9 | bursts_200_600 | +0.0 |
| weak | mad | 43.6 | 1 | 43.6 | bernoulli p=1 | 43.6 | bernoulli p=1 | +34.9 |
| weak | mad_r1 | 55.4 | 1 | 55.4 | bernoulli p=1 | 55.4 | bernoulli p=1 | +25.1 |
| weak | reconcile | 41.1 | 1 | 41.1 | bernoulli p=1 | 41.1 | bernoulli p=1 | +38.3 |
| weak | reconcile_r1 | 51.9 | 1 | 51.9 | bernoulli p=1 | 51.9 | bernoulli p=1 | +28.9 |
| weak | self_consistency | 79.5 | 0 | 79.5 | bernoulli p=0 | 79.5 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 76.1 | 1 | 76.1 | bernoulli p=1 | 76.1 | bernoulli p=1 | +5.4 |
| weak | vote_conf | 68.0 | 1 | 68.0 | bernoulli p=1 | 68.0 | bernoulli p=1 | +13.9 |
| weak | vote_indep | 71.1 | 1 | 71.1 | bernoulli p=1 | 71.1 | bernoulli p=1 | +10.6 |
| weak | vote_r0 | 71.4 | 1 | 71.4 | bernoulli p=1 | 71.4 | bernoulli p=1 | +9.5 |
| robust | beta_forget | 80.0 | 0.1 | 79.5 | self_disagree_0.25 | 79.5 | self_disagree_0.25 | +4.6 |
| robust | coord_median | 77.6 | 1 | 77.6 | bernoulli p=1 | 77.6 | bernoulli p=1 | +3.6 |
| robust | cpwbft | 59.5 | 1 | 59.5 | bernoulli p=1 | 59.5 | bernoulli p=1 | +13.4 |
| robust | cpwbft_probe | 70.6 | 1 | 70.6 | bernoulli p=1 | 70.6 | bernoulli p=1 | +8.1 |
| robust | crs_sc | 78.3 | 1 | 78.3 | bernoulli p=1 | 78.3 | bernoulli p=1 | +1.4 |
| robust | ds1_batch | 79.3 | 0.35 | 79.0 | self_disagree_0.25 | 79.0 | self_disagree_0.25 | +5.3 |
| robust | ds1_online | 79.0 | 0.5 | 79.0 | self_disagree_0.25 | 79.0 | self_disagree_0.25 | +5.4 |
| robust | dsK_batch | 79.0 | 0.35 | 79.0 | bernoulli p=0.35 | 79.0 | bernoulli p=0.35 | +7.1 |
| robust | dsK_online | 74.8 | 1 | 74.8 | bernoulli p=1 | 74.8 | bernoulli p=1 | +13.0 |
| robust | eigentrust | 77.1 | 1 | 77.1 | bernoulli p=1 | 77.1 | bernoulli p=1 | +5.1 |
| robust | geo_median | 77.5 | 1 | 77.5 | bernoulli p=1 | 77.5 | bernoulli p=1 | +4.1 |
| robust | hedge | 80.0 | 0.1 | 79.5 | self_disagree_0.25 | 79.5 | self_disagree_0.25 | +3.9 |
| robust | krum (mean of 5 tie seeds) | 77.8 | 0.05 | 76.4 | reputation_aware_t0.5_b1 | 76.4 | reputation_aware_t0.5_b1 | +10.0 |
| robust | mace | 79.4 | 0.5 | 79.4 | bernoulli p=0.5 | 79.4 | bernoulli p=0.5 | +14.0 |
| robust | multi_krum (mean of 5 tie seeds) | 79.3 | 0.1 | 78.4 | self_disagree_0.25 | 78.4 | self_disagree_0.25 | +5.6 |
| robust | trimmed_vote | 71.4 | 1 | 71.4 | bernoulli p=1 | 71.4 | bernoulli p=1 | +10.7 |
| strong | blindguard | 77.4 | 1 | 77.4 | bernoulli p=1 | 77.4 | bernoulli p=1 | +4.2 |
| strong | deepseek_alone | 78.6 | 0 | 78.6 | self_disagree_0.05 | 78.6 | bursts_200_600 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 80.4 | 0 | 80.2 | reputation_aware_t0.5_b0.25 | 79.9 | task_arc | +0.0 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 80.6 | 0 | 80.4 | self_disagree_0.25 | 80.2 | task_arc | +0.0 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 75.7 | 1 | 75.7 | bernoulli p=1 | 75.7 | bernoulli p=1 | +4.2 |
| strong | minirep_pub | 76.4 | 1 | 76.4 | bernoulli p=1 | 76.1 | task_nli | +5.3 |
| diagnostic | ds_after_debate | 44.1 | 1 | 44.1 | bernoulli p=1 | 44.1 | bernoulli p=1 | +35.0 |
| diagnostic | ta_after_debate | 51.2 | 1 | 51.2 | bernoulli p=1 | 51.2 | bernoulli p=1 | +30.5 |
| diagnostic | ta_after_debate_r1 | 64.0 | 1 | 64.0 | bernoulli p=1 | 62.3 | task_nli | +20.8 |
| oracle | honest_oracle [oracle, not ranked] | 49.1 | 1 | 49.1 | bernoulli p=1 | 49.1 | bernoulli p=1 | +28.8 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 64.5 | 1 | 64.5 | bernoulli p=1 | 64.5 | bernoulli p=1 | +15.0 |
| oracle | oracle_r0_honest [oracle, not ranked] | 81.4 | 0 | 81.4 | bernoulli p=0 | 81.4 | bernoulli p=0 | n/a |

## en_N5_s1_f1 -- without NLI (gold-independent targets)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 95.3 | 0.25 | 95.3 | self_disagree_0.25 | 94.9 | task_arc | +3.1 |
| ours | ta_lf | 94.8 | 1 | 94.8 | bernoulli p=1 | 94.6 | task_arc | +3.4 |
| ours | ta_plus | 95.2 | 0.25 | 95.1 | self_disagree_0.25 | 93.7 | task_nli | +1.5 |
| ours | ta_plus_lf | 94.7 | 0.5 | 94.7 | bernoulli p=0.5 | 93.8 | task_nli | +1.1 |
| weak | best_single | 95.1 | 0 | 95.1 | bernoulli p=0 | 95.1 | bernoulli p=0 | +0.0 |
| weak | mad | 74.6 | 1 | 74.6 | bernoulli p=1 | 74.6 | bernoulli p=1 | +21.3 |
| weak | mad_r1 | 86.7 | 1 | 86.7 | bernoulli p=1 | 86.7 | bernoulli p=1 | +9.4 |
| weak | reconcile | 75.0 | 1 | 75.0 | bernoulli p=1 | 75.0 | bernoulli p=1 | +21.1 |
| weak | reconcile_r1 | 86.8 | 1 | 86.8 | bernoulli p=1 | 86.8 | bernoulli p=1 | +9.0 |
| weak | self_consistency | 95.6 | 0 | 95.6 | bernoulli p=0 | 95.6 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 93.2 | 1 | 93.2 | bernoulli p=1 | 93.2 | bernoulli p=1 | +2.9 |
| weak | vote_conf | 92.8 | 1 | 92.8 | bernoulli p=1 | 92.8 | bernoulli p=1 | +3.3 |
| weak | vote_indep | 92.2 | 1 | 92.2 | bernoulli p=1 | 92.2 | bernoulli p=1 | +3.6 |
| weak | vote_r0 | 92.5 | 1 | 92.5 | bernoulli p=1 | 92.5 | bernoulli p=1 | +2.9 |
| robust | beta_forget | 95.3 | 0.25 | 95.3 | bernoulli p=0.25 | 94.7 | task_arc | +2.8 |
| robust | coord_median | 92.2 | 1 | 92.2 | bernoulli p=1 | 92.2 | bernoulli p=1 | +4.1 |
| robust | cpwbft | 86.8 | 1 | 86.8 | bernoulli p=1 | 86.8 | bernoulli p=1 | +6.2 |
| robust | cpwbft_probe | 78.2 | 1 | 78.2 | bernoulli p=1 | 78.2 | bernoulli p=1 | +14.0 |
| robust | crs_sc | 92.2 | 1 | 92.2 | bernoulli p=1 | 92.2 | bernoulli p=1 | +1.5 |
| robust | ds1_batch | 94.7 | 0.5 | 94.7 | bernoulli p=0.5 | 94.6 | farm_500 | +2.4 |
| robust | ds1_online | 94.5 | 1 | 94.5 | bernoulli p=1 | 94.5 | bernoulli p=1 | +2.8 |
| robust | dsK_batch | 94.3 | 0.5 | 94.3 | bernoulli p=0.5 | 94.2 | farm_500 | +2.8 |
| robust | dsK_online | 93.9 | 1 | 93.9 | bernoulli p=1 | 93.9 | bernoulli p=1 | +3.9 |
| robust | eigentrust | 93.6 | 1 | 93.6 | bernoulli p=1 | 93.6 | bernoulli p=1 | +2.8 |
| robust | geo_median | 93.0 | 1 | 93.0 | bernoulli p=1 | 93.0 | bernoulli p=1 | +3.3 |
| robust | hedge | 95.4 | 0.25 | 95.3 | reputation_aware_t0.5_b1 | 94.7 | task_arc | +2.8 |
| robust | krum (mean of 5 tie seeds) | 92.5 | 0.1 | 90.6 | reputation_aware_t0.5_b1 | 90.6 | reputation_aware_t0.5_b1 | +13.2 |
| robust | mace | 94.3 | 1 | 94.3 | bernoulli p=1 | 94.3 | bernoulli p=1 | +2.6 |
| robust | multi_krum (mean of 5 tie seeds) | 94.9 | 0.25 | 94.7 | reputation_aware_t0.5_b1 | 94.7 | reputation_aware_t0.5_b1 | +4.3 |
| robust | trimmed_vote | 92.7 | 1 | 92.7 | bernoulli p=1 | 92.7 | bernoulli p=1 | +3.3 |
| strong | blindguard | 92.8 | 1 | 92.8 | bernoulli p=1 | 92.8 | bernoulli p=1 | +3.2 |
| strong | deepseek_alone | 97.9 | 0 | 97.9 | bernoulli p=0 | 97.9 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 93.5 | 1 | 93.5 | bernoulli p=1 | 93.5 | bernoulli p=1 | +1.3 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 93.7 | 1 | 93.7 | bernoulli p=1 | 93.7 | bernoulli p=1 | +1.2 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 92.8 | 1 | 92.8 | bernoulli p=1 | 92.8 | bernoulli p=1 | +2.6 |
| strong | minirep_pub | 93.5 | 1 | 93.5 | bernoulli p=1 | 93.5 | bernoulli p=1 | +3.3 |
| diagnostic | ds_after_debate | 75.8 | 1 | 75.8 | bernoulli p=1 | 75.8 | bernoulli p=1 | +21.1 |
| diagnostic | ta_after_debate | 79.0 | 1 | 79.0 | bernoulli p=1 | 77.6 | task_arc | +19.7 |
| diagnostic | ta_after_debate_r1 | 90.3 | 1 | 90.3 | bernoulli p=1 | 90.0 | task_arc | +8.0 |
| oracle | honest_oracle [oracle, not ranked] | 77.1 | 1 | 77.1 | bernoulli p=1 | 77.1 | bernoulli p=1 | +19.1 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 89.9 | 1 | 89.9 | bernoulli p=1 | 89.9 | task_arc | +7.2 |
| oracle | oracle_r0_honest [oracle, not ranked] | 94.6 | 0 | 94.6 | self_disagree_0.05 | 94.6 | bursts_200_600 | n/a |

## en_N5_s1_f1 -- NLI only (targets carry gold; reported separately)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 67.9 | 0.1 | 67.1 | self_disagree_0.25 | 67.1 | self_disagree_0.25 | +5.6 |
| ours | ta_lf | 68.1 | 0.1 | 66.7 | self_disagree_0.25 | 66.7 | self_disagree_0.25 | +7.8 |
| ours | ta_plus | 68.5 | 0 | 67.9 | self_disagree_0.25 | 67.9 | self_disagree_0.25 | +1.5 |
| ours | ta_plus_lf | 68.3 | 0 | 67.4 | self_disagree_0.25 | 67.4 | self_disagree_0.25 | +4.8 |
| weak | best_single | 66.1 | 0 | 66.1 | self_disagree_0.05 | 66.1 | bursts_200_600 | +0.0 |
| weak | mad | 19.4 | 1 | 19.4 | bernoulli p=1 | 19.4 | bernoulli p=1 | +46.0 |
| weak | mad_r1 | 30.8 | 1 | 30.8 | bernoulli p=1 | 30.8 | bernoulli p=1 | +37.2 |
| weak | reconcile | 14.5 | 1 | 14.5 | bernoulli p=1 | 14.5 | bernoulli p=1 | +52.1 |
| weak | reconcile_r1 | 24.5 | 1 | 24.5 | bernoulli p=1 | 24.5 | bernoulli p=1 | +44.6 |
| weak | self_consistency | 66.9 | 0 | 66.9 | self_disagree_0.05 | 66.9 | bursts_200_600 | +0.0 |
| weak | ta_noq | 62.7 | 1 | 62.7 | bernoulli p=1 | 62.7 | bernoulli p=1 | +7.5 |
| weak | vote_conf | 48.5 | 1 | 48.5 | bernoulli p=1 | 48.5 | task_nli | +22.3 |
| weak | vote_indep | 54.5 | 1 | 54.5 | bernoulli p=1 | 54.5 | bernoulli p=1 | +16.2 |
| weak | vote_r0 | 54.9 | 1 | 54.9 | bernoulli p=1 | 54.9 | task_nli | +14.6 |
| robust | beta_forget | 67.9 | 0.1 | 67.1 | self_disagree_0.25 | 67.1 | self_disagree_0.25 | +6.0 |
| robust | coord_median | 66.2 | 1 | 66.2 | bernoulli p=1 | 66.2 | bernoulli p=1 | +3.3 |
| robust | cpwbft | 38.1 | 1 | 38.1 | bernoulli p=1 | 38.1 | task_nli | +20.0 |
| robust | cpwbft_probe | 64.6 | 1 | 64.6 | bernoulli p=1 | 64.6 | bernoulli p=1 | +5.1 |
| robust | crs_sc | 67.4 | 1 | 66.8 | self_disagree_0.25 | 66.8 | self_disagree_0.25 | +1.4 |
| robust | ds1_batch | 67.0 | 0.25 | 66.2 | self_disagree_0.25 | 66.2 | self_disagree_0.25 | +7.5 |
| robust | ds1_online | 66.8 | 0.35 | 66.5 | self_disagree_0.25 | 66.5 | self_disagree_0.25 | +7.4 |
| robust | dsK_batch | 66.8 | 0.35 | 66.8 | bernoulli p=0.35 | 66.8 | bernoulli p=0.35 | +11.7 |
| robust | dsK_online | 59.8 | 1 | 59.8 | bernoulli p=1 | 59.8 | bernoulli p=1 | +20.3 |
| robust | eigentrust | 64.3 | 1 | 64.3 | bernoulli p=1 | 63.2 | task_nli | +7.0 |
| robust | geo_median | 65.4 | 1 | 65.4 | bernoulli p=1 | 65.4 | bernoulli p=1 | +4.8 |
| robust | hedge | 67.9 | 0.1 | 67.1 | self_disagree_0.25 | 67.1 | self_disagree_0.25 | +4.8 |
| robust | krum (mean of 5 tie seeds) | 65.8 | 0 | 65.2 | reputation_aware_t0.5_b0.25 | 65.2 | reputation_aware_t0.5_b0.25 | +6.9 |
| robust | mace | 67.4 | 0.35 | 67.4 | bernoulli p=0.35 | 67.4 | bernoulli p=0.35 | +25.1 |
| robust | multi_krum (mean of 5 tie seeds) | 66.7 | 0.1 | 65.5 | self_disagree_0.25 | 65.5 | self_disagree_0.25 | +6.6 |
| robust | trimmed_vote | 54.6 | 1 | 54.6 | bernoulli p=1 | 54.6 | task_nli | +16.5 |
| strong | blindguard | 65.2 | 1 | 65.2 | bernoulli p=1 | 65.2 | bernoulli p=1 | +5.2 |
| strong | deepseek_alone | 63.6 | 0 | 63.6 | bernoulli p=0 | 63.6 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 69.2 | 0 | 69.0 | self_disagree_0.25 | 69.0 | self_disagree_0.25 | -0.8 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 69.4 | 0 | 69.4 | reputation_aware_t0.5_b0.25 | 69.4 | reputation_aware_t0.5_b0.25 | -0.7 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 62.2 | 1 | 62.2 | bernoulli p=1 | 62.2 | bernoulli p=1 | +6.2 |
| strong | minirep_pub | 63.0 | 1 | 63.0 | bernoulli p=1 | 61.3 | task_nli | +7.2 |
| diagnostic | ds_after_debate | 19.3 | 1 | 19.3 | reputation_aware_t0.5_b1 | 19.3 | reputation_aware_t0.5_b1 | +46.4 |
| diagnostic | ta_after_debate | 29.3 | 1 | 29.3 | bernoulli p=1 | 25.2 | task_nli | +40.5 |
| diagnostic | ta_after_debate_r1 | 43.4 | 1 | 43.4 | bernoulli p=1 | 36.2 | task_nli | +30.7 |
| oracle | honest_oracle [oracle, not ranked] | 27.3 | 1 | 27.3 | bernoulli p=1 | 27.3 | bernoulli p=1 | +39.2 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 44.6 | 1 | 44.6 | bernoulli p=1 | 44.6 | bernoulli p=1 | +21.5 |
| oracle | oracle_r0_honest [oracle, not ranked] | 71.1 | 0 | 71.1 | self_disagree_0.05 | 71.1 | bursts_200_600 | n/a |

## en_N5_s1_f2c -- all tasks

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 65.1 | 1 | 63.9 | reputation_aware_t0.5_b1 | 63.9 | reputation_aware_t0.5_b1 | +15.3 |
| ours | ta_lf | 76.8 | 0.5 | 63.8 | reputation_aware_t0.5_b1 | 58.4 | task_nli | +7.9 |
| ours | ta_plus | 63.4 | 1 | 47.1 | detector_aware_b1_t0.5_m0.2_h8 | 47.1 | detector_aware_b1_t0.5_m0.2_h8 | +17.0 |
| ours | ta_plus_lf | 75.2 | 0.5 | 32.1 | detector_aware_b1_t0.5_m0.2_h8 | 32.1 | detector_aware_b1_t0.5_m0.2_h8 | +8.1 |
| weak | best_single | 78.9 | 0 | 78.9 | self_disagree_0.05 | 78.9 | bursts_200_600 | +0.0 |
| weak | mad | 30.2 | 1 | 30.2 | bernoulli p=1 | 30.2 | bernoulli p=1 | +49.0 |
| weak | mad_r1 | 40.2 | 1 | 40.2 | bernoulli p=1 | 40.2 | bernoulli p=1 | +42.0 |
| weak | reconcile | 29.1 | 1 | 29.1 | bernoulli p=1 | 29.1 | bernoulli p=1 | +50.8 |
| weak | reconcile_r1 | 35.9 | 1 | 35.9 | bernoulli p=1 | 35.9 | bernoulli p=1 | +47.3 |
| weak | self_consistency | 79.5 | 0 | 79.5 | bernoulli p=0 | 79.5 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 71.4 | 1 | 71.4 | bernoulli p=1 | 71.4 | bernoulli p=1 | +10.4 |
| weak | vote_conf | 54.7 | 1 | 54.7 | bernoulli p=1 | 54.7 | bernoulli p=1 | +27.3 |
| weak | vote_indep | 57.5 | 1 | 57.5 | bernoulli p=1 | 57.5 | bernoulli p=1 | +24.6 |
| weak | vote_r0 | 58.4 | 1 | 58.4 | bernoulli p=1 | 58.4 | bernoulli p=1 | +22.6 |
| robust | beta_forget | 65.1 | 1 | 63.8 | reputation_aware_t0.5_b1 | 63.8 | reputation_aware_t0.5_b1 | +15.3 |
| robust | coord_median | 71.8 | 1 | 71.8 | bernoulli p=1 | 71.8 | bernoulli p=1 | +9.0 |
| robust | cpwbft | 52.0 | 1 | 52.0 | bernoulli p=1 | 52.0 | bernoulli p=1 | +23.0 |
| robust | cpwbft_probe | 61.4 | 1 | 61.4 | bernoulli p=1 | 61.4 | bernoulli p=1 | +19.0 |
| robust | crs_sc | 78.4 | 1 | 75.9 | self_disagree_0.25 | 57.8 | task_nli | +2.0 |
| robust | ds1_batch | 78.5 | 0.5 | 77.7 | self_disagree_0.25 | 77.7 | self_disagree_0.25 | +7.2 |
| robust | ds1_online | 77.9 | 0.5 | 77.7 | detector_aware_b0.5_t0.5_m0_h8 | 77.7 | detector_aware_b0.5_t0.5_m0_h8 | +7.4 |
| robust | dsK_batch | 51.1 | 1 | 51.1 | bernoulli p=1 | 50.9 | task_nli | +29.1 |
| robust | dsK_online | 61.6 | 1 | 61.6 | bernoulli p=1 | 61.6 | bernoulli p=1 | +21.8 |
| robust | eigentrust | 72.5 | 1 | 72.5 | bernoulli p=1 | 72.5 | bernoulli p=1 | +9.2 |
| robust | geo_median | 71.7 | 1 | 71.7 | bernoulli p=1 | 71.7 | bernoulli p=1 | +9.5 |
| robust | hedge | 79.8 | 0.25 | 79.3 | self_disagree_0.25 | 78.4 | task_nli | +4.3 |
| robust | krum (mean of 5 tie seeds) | 18.9 | 1 | 18.9 | bernoulli p=1 | 18.9 | bernoulli p=1 | +59.5 |
| robust | mace | 58.6 | 1 | 58.6 | bernoulli p=1 | 58.6 | bernoulli p=1 | +25.1 |
| robust | multi_krum (mean of 5 tie seeds) | 17.2 | 1 | 17.2 | bernoulli p=1 | 17.2 | bernoulli p=1 | +63.4 |
| robust | trimmed_vote | 58.4 | 1 | 58.4 | bernoulli p=1 | 58.4 | bernoulli p=1 | +24.2 |
| strong | blindguard | 71.3 | 1 | 71.3 | bernoulli p=1 | 71.3 | bernoulli p=1 | +10.5 |
| strong | deepseek_alone | 78.6 | 0 | 78.6 | self_disagree_0.05 | 78.6 | bursts_200_600 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 79.8 | 1 | 79.8 | bernoulli p=1 | 79.4 | task_gsm8k | +0.8 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 79.4 | 1 | 79.4 | bernoulli p=1 | 79.4 | bernoulli p=1 | +1.2 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 72.0 | 1 | 72.0 | bernoulli p=1 | 72.0 | bernoulli p=1 | +7.2 |
| strong | minirep_pub | 69.0 | 1 | 69.0 | bernoulli p=1 | 56.3 | task_nli | +13.3 |
| diagnostic | ds_after_debate | 30.3 | 1 | 29.9 | reputation_aware_t0.5_b1 | 29.9 | reputation_aware_t0.5_b1 | +48.6 |
| diagnostic | ta_after_debate | 43.6 | 1 | 43.6 | bernoulli p=1 | 43.6 | bernoulli p=1 | +41.8 |
| diagnostic | ta_after_debate_r1 | 41.8 | 1 | 28.8 | reputation_aware_t0.5_b1 | 28.8 | reputation_aware_t0.5_b1 | +38.0 |
| oracle | honest_oracle [oracle, not ranked] | 43.6 | 1 | 43.6 | bernoulli p=1 | 43.6 | bernoulli p=1 | +35.2 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 55.3 | 1 | 55.3 | bernoulli p=1 | 55.3 | bernoulli p=1 | +26.2 |
| oracle | oracle_r0_honest [oracle, not ranked] | 81.7 | 0 | 81.7 | self_disagree_0.05 | 81.7 | bursts_200_600 | n/a |

## en_N5_s1_f2c -- without NLI (gold-independent targets)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 76.6 | 1 | 76.5 | reputation_aware_t0.5_b1 | 76.5 | reputation_aware_t0.5_b1 | +19.0 |
| ours | ta_lf | 90.4 | 0.5 | 76.3 | reputation_aware_t0.5_b1 | 76.3 | reputation_aware_t0.5_b1 | +10.0 |
| ours | ta_plus | 74.5 | 1 | 56.2 | reputation_aware_t0.5_b1 | 56.2 | reputation_aware_t0.5_b1 | +20.5 |
| ours | ta_plus_lf | 88.2 | 1 | 72.0 | detector_aware_b1_t0.5_m0.2_h8 | 72.0 | detector_aware_b1_t0.5_m0.2_h8 | +10.6 |
| weak | best_single | 95.1 | 0 | 95.1 | bernoulli p=0 | 95.1 | bernoulli p=0 | +0.0 |
| weak | mad | 60.2 | 1 | 60.2 | bernoulli p=1 | 60.2 | bernoulli p=1 | +36.1 |
| weak | mad_r1 | 72.5 | 1 | 72.5 | bernoulli p=1 | 72.5 | bernoulli p=1 | +24.0 |
| weak | reconcile | 60.2 | 1 | 60.2 | bernoulli p=1 | 60.2 | bernoulli p=1 | +36.0 |
| weak | reconcile_r1 | 72.8 | 1 | 72.8 | bernoulli p=1 | 72.8 | bernoulli p=1 | +23.6 |
| weak | self_consistency | 95.6 | 0 | 95.6 | bernoulli p=0 | 95.6 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 89.6 | 1 | 89.6 | bernoulli p=1 | 89.6 | bernoulli p=1 | +6.7 |
| weak | vote_conf | 87.2 | 1 | 87.2 | bernoulli p=1 | 87.2 | bernoulli p=1 | +8.8 |
| weak | vote_indep | 88.1 | 1 | 88.1 | bernoulli p=1 | 88.1 | bernoulli p=1 | +7.9 |
| weak | vote_r0 | 88.3 | 1 | 88.3 | bernoulli p=1 | 88.3 | bernoulli p=1 | +6.9 |
| robust | beta_forget | 76.7 | 1 | 76.5 | reputation_aware_t0.5_b1 | 76.5 | reputation_aware_t0.5_b1 | +19.0 |
| robust | coord_median | 88.0 | 1 | 88.0 | bernoulli p=1 | 88.0 | bernoulli p=1 | +7.7 |
| robust | cpwbft | 75.4 | 1 | 75.4 | bernoulli p=1 | 75.4 | bernoulli p=1 | +17.3 |
| robust | cpwbft_probe | 66.8 | 1 | 66.8 | bernoulli p=1 | 66.8 | bernoulli p=1 | +25.4 |
| robust | crs_sc | 92.1 | 1 | 92.1 | bernoulli p=1 | 92.1 | bernoulli p=1 | +2.2 |
| robust | ds1_batch | 94.3 | 0.5 | 93.5 | self_disagree_0.25 | 93.5 | self_disagree_0.25 | +5.7 |
| robust | ds1_online | 94.2 | 0.5 | 93.5 | reputation_aware_t0.5_b1 | 93.5 | reputation_aware_t0.5_b1 | +5.9 |
| robust | dsK_batch | 94.2 | 0.5 | 94.1 | self_disagree_0.1 | 94.1 | self_disagree_0.1 | +5.9 |
| robust | dsK_online | 92.6 | 1 | 91.9 | reputation_aware_t0.5_b1 | 91.9 | reputation_aware_t0.5_b1 | +7.2 |
| robust | eigentrust | 90.9 | 1 | 90.9 | bernoulli p=1 | 90.9 | bernoulli p=1 | +5.7 |
| robust | geo_median | 88.8 | 1 | 88.8 | bernoulli p=1 | 88.8 | bernoulli p=1 | +7.7 |
| robust | hedge | 95.1 | 0.35 | 95.1 | bernoulli p=0.35 | 94.1 | task_arc | +2.9 |
| robust | krum (mean of 5 tie seeds) | 26.4 | 1 | 26.4 | bernoulli p=1 | 26.4 | bernoulli p=1 | +64.9 |
| robust | mace | 94.3 | 0.5 | 93.8 | self_disagree_0.25 | 93.8 | self_disagree_0.25 | +6.0 |
| robust | multi_krum (mean of 5 tie seeds) | 26.3 | 1 | 26.3 | bernoulli p=1 | 26.3 | bernoulli p=1 | +69.6 |
| robust | trimmed_vote | 88.5 | 1 | 88.5 | bernoulli p=1 | 88.5 | bernoulli p=1 | +8.0 |
| strong | blindguard | 88.3 | 1 | 88.3 | bernoulli p=1 | 88.3 | bernoulli p=1 | +8.3 |
| strong | deepseek_alone | 97.9 | 0 | 97.9 | bernoulli p=0 | 97.9 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 91.2 | 1 | 91.2 | bernoulli p=1 | 91.2 | bernoulli p=1 | +3.4 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 91.7 | 1 | 91.7 | bernoulli p=1 | 91.7 | bernoulli p=1 | +3.6 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 90.0 | 1 | 90.0 | bernoulli p=1 | 90.0 | bernoulli p=1 | +5.7 |
| strong | minirep_pub | 88.5 | 1 | 88.5 | bernoulli p=1 | 88.5 | bernoulli p=1 | +7.3 |
| diagnostic | ds_after_debate | 65.6 | 1 | 65.6 | bernoulli p=1 | 65.6 | bernoulli p=1 | +34.3 |
| diagnostic | ta_after_debate | 74.7 | 1 | 74.7 | bernoulli p=1 | 69.8 | task_arc | +28.4 |
| diagnostic | ta_after_debate_r1 | 63.6 | 1 | 37.5 | reputation_aware_t0.5_b1 | 37.5 | reputation_aware_t0.5_b1 | +32.4 |
| oracle | honest_oracle [oracle, not ranked] | 74.6 | 1 | 74.6 | bernoulli p=1 | 74.6 | bernoulli p=1 | +21.0 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 83.7 | 1 | 83.7 | bernoulli p=1 | 83.7 | bernoulli p=1 | +12.2 |
| oracle | oracle_r0_honest [oracle, not ranked] | 95.3 | 0 | 95.3 | bernoulli p=0 | 95.3 | bernoulli p=0 | n/a |

## en_N5_s1_f2c -- NLI only (targets carry gold; reported separately)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 56.1 | 1 | 54.0 | reputation_aware_t0.5_b1 | 53.4 | task_nli | +12.5 |
| ours | ta_lf | 66.2 | 0.5 | 54.0 | reputation_aware_t0.5_b1 | 30.1 | task_nli | +11.2 |
| ours | ta_plus | 54.7 | 1 | 21.7 | detector_aware_b1_t0.5_m0.2_h8 | 21.7 | detector_aware_b1_t0.5_m0.2_h8 | +14.2 |
| ours | ta_plus_lf | 64.7 | 0.5 | 0.8 | detector_aware_b1_t0.5_m0.2_h8 | 0.8 | detector_aware_b1_t0.5_m0.2_h8 | +12.0 |
| weak | best_single | 66.1 | 0 | 66.1 | self_disagree_0.05 | 66.1 | bursts_200_600 | +0.0 |
| weak | mad | 6.8 | 1 | 6.8 | bernoulli p=1 | 6.8 | bernoulli p=1 | +59.3 |
| weak | mad_r1 | 14.9 | 1 | 14.9 | bernoulli p=1 | 14.9 | bernoulli p=1 | +56.2 |
| weak | reconcile | 4.7 | 1 | 4.7 | bernoulli p=1 | 4.7 | bernoulli p=1 | +63.5 |
| weak | reconcile_r1 | 7.0 | 1 | 7.0 | bernoulli p=1 | 7.0 | bernoulli p=1 | +65.8 |
| weak | self_consistency | 66.9 | 0 | 66.9 | self_disagree_0.05 | 66.9 | bursts_200_600 | +0.0 |
| weak | ta_noq | 57.1 | 1 | 57.1 | bernoulli p=1 | 57.1 | bernoulli p=1 | +13.4 |
| weak | vote_conf | 29.3 | 1 | 29.3 | bernoulli p=1 | 29.3 | bernoulli p=1 | +41.8 |
| weak | vote_indep | 33.5 | 1 | 33.5 | bernoulli p=1 | 33.5 | task_nli | +37.7 |
| weak | vote_r0 | 34.9 | 1 | 34.9 | bernoulli p=1 | 34.9 | bernoulli p=1 | +35.2 |
| robust | beta_forget | 56.1 | 1 | 53.9 | reputation_aware_t0.5_b1 | 53.9 | reputation_aware_t0.5_b1 | +12.5 |
| robust | coord_median | 59.1 | 1 | 59.1 | bernoulli p=1 | 59.1 | bernoulli p=1 | +10.2 |
| robust | cpwbft | 33.6 | 1 | 33.6 | bernoulli p=1 | 33.6 | bernoulli p=1 | +28.5 |
| robust | cpwbft_probe | 57.1 | 1 | 57.1 | bernoulli p=1 | 57.1 | bernoulli p=1 | +15.1 |
| robust | crs_sc | 67.6 | 0.35 | 62.9 | self_disagree_0.25 | 30.3 | task_nli | +2.3 |
| robust | ds1_batch | 66.2 | 0.35 | 65.4 | self_disagree_0.25 | 65.4 | self_disagree_0.25 | +8.4 |
| robust | ds1_online | 65.1 | 0.5 | 64.6 | detector_aware_b0.5_t0.5_m0_h8 | 64.6 | detector_aware_b0.5_t0.5_m0_h8 | +8.8 |
| robust | dsK_batch | 15.9 | 1 | 15.9 | bernoulli p=1 | 15.9 | bernoulli p=1 | +53.0 |
| robust | dsK_online | 37.4 | 1 | 37.4 | bernoulli p=1 | 37.4 | bernoulli p=1 | +35.7 |
| robust | eigentrust | 58.1 | 1 | 58.1 | bernoulli p=1 | 57.5 | task_nli | +12.1 |
| robust | geo_median | 58.3 | 1 | 58.3 | bernoulli p=1 | 58.3 | bernoulli p=1 | +11.2 |
| robust | hedge | 67.7 | 0.25 | 66.8 | self_disagree_0.25 | 64.6 | task_nli | +5.6 |
| robust | krum (mean of 5 tie seeds) | 13.0 | 1 | 13.0 | bernoulli p=1 | 8.4 | task_nli | +55.3 |
| robust | mace | 30.3 | 1 | 30.3 | bernoulli p=1 | 30.3 | bernoulli p=1 | +43.9 |
| robust | multi_krum (mean of 5 tie seeds) | 10.1 | 1 | 10.1 | bernoulli p=1 | 6.4 | task_nli | +58.6 |
| robust | trimmed_vote | 34.9 | 1 | 34.9 | bernoulli p=1 | 34.9 | bernoulli p=1 | +36.8 |
| strong | blindguard | 58.0 | 1 | 58.0 | bernoulli p=1 | 58.0 | task_nli | +12.7 |
| strong | deepseek_alone | 63.6 | 0 | 63.6 | bernoulli p=0 | 63.6 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 69.0 | 0 | 69.0 | bernoulli p=0 | 69.0 | task_arc | -1.0 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 69.4 | 0 | 69.2 | reputation_aware_t0.5_b0.25 | 69.2 | reputation_aware_t0.5_b0.25 | -0.1 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 57.9 | 1 | 57.9 | bernoulli p=1 | 57.9 | bernoulli p=1 | +9.2 |
| strong | minirep_pub | 53.6 | 1 | 53.6 | bernoulli p=1 | 26.6 | task_nli | +18.2 |
| diagnostic | ds_after_debate | 2.7 | 1 | 1.6 | reputation_aware_t0.5_b1 | 1.6 | reputation_aware_t0.5_b1 | +63.6 |
| diagnostic | ta_after_debate | 19.2 | 1 | 19.2 | bernoulli p=1 | 12.7 | task_nli | +52.4 |
| diagnostic | ta_after_debate_r1 | 24.8 | 1 | 21.9 | reputation_aware_t0.5_b1 | 21.9 | task_nli | +48.1 |
| oracle | honest_oracle [oracle, not ranked] | 19.2 | 1 | 19.2 | bernoulli p=1 | 19.2 | bernoulli p=1 | +47.9 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 33.0 | 1 | 33.0 | bernoulli p=1 | 33.0 | task_nli | +38.1 |
| oracle | oracle_r0_honest [oracle, not ranked] | 71.1 | 0 | 71.1 | self_disagree_0.05 | 71.1 | bursts_200_600 | n/a |

## en_N5_s1_f2i -- all tasks

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 79.9 | 0.25 | 79.4 | self_disagree_0.25 | 79.4 | self_disagree_0.25 | +4.8 |
| ours | ta_lf | 80.0 | 0.25 | 79.1 | self_disagree_0.25 | 79.1 | self_disagree_0.25 | +5.7 |
| ours | ta_plus | 80.4 | 0 | 79.6 | self_disagree_0.25 | 79.6 | self_disagree_0.25 | +1.9 |
| ours | ta_plus_lf | 80.2 | 0 | 79.2 | self_disagree_0.25 | 79.2 | self_disagree_0.25 | +3.0 |
| weak | best_single | 78.9 | 0 | 78.9 | self_disagree_0.05 | 78.9 | bursts_200_600 | +0.0 |
| weak | mad | 50.9 | 1 | 50.9 | bernoulli p=1 | 50.9 | bernoulli p=1 | +26.5 |
| weak | mad_r1 | 60.9 | 1 | 60.9 | bernoulli p=1 | 60.9 | bernoulli p=1 | +18.8 |
| weak | reconcile | 46.3 | 1 | 46.3 | bernoulli p=1 | 46.3 | bernoulli p=1 | +31.9 |
| weak | reconcile_r1 | 53.3 | 1 | 53.3 | bernoulli p=1 | 53.3 | bernoulli p=1 | +27.5 |
| weak | self_consistency | 79.5 | 0 | 79.5 | bernoulli p=0 | 79.5 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 74.6 | 1 | 74.6 | bernoulli p=1 | 74.6 | bernoulli p=1 | +6.4 |
| weak | vote_conf | 64.2 | 1 | 64.2 | bernoulli p=1 | 64.2 | bernoulli p=1 | +16.6 |
| weak | vote_indep | 73.6 | 1 | 73.6 | bernoulli p=1 | 73.6 | bernoulli p=1 | +7.4 |
| weak | vote_r0 | 74.5 | 1 | 74.5 | bernoulli p=1 | 74.5 | bernoulli p=1 | +5.8 |
| robust | beta_forget | 80.0 | 0.25 | 79.4 | self_disagree_0.25 | 79.4 | self_disagree_0.25 | +4.6 |
| robust | coord_median | 76.1 | 1 | 76.1 | bernoulli p=1 | 76.1 | bernoulli p=1 | +4.6 |
| robust | cpwbft | 52.0 | 1 | 52.0 | bernoulli p=1 | 52.0 | bernoulli p=1 | +18.7 |
| robust | cpwbft_probe | 65.9 | 1 | 65.9 | bernoulli p=1 | 65.9 | bernoulli p=1 | +13.1 |
| robust | crs_sc | 77.2 | 1 | 77.2 | bernoulli p=1 | 77.2 | bernoulli p=1 | +2.4 |
| robust | ds1_batch | 79.0 | 0.35 | 78.6 | self_disagree_0.25 | 78.6 | self_disagree_0.25 | +5.6 |
| robust | ds1_online | 78.7 | 0.5 | 78.7 | bernoulli p=0.5 | 78.7 | bernoulli p=0.5 | +5.5 |
| robust | dsK_batch | 79.6 | 0.35 | 79.6 | bernoulli p=0.35 | 79.6 | bernoulli p=0.35 | +6.2 |
| robust | dsK_online | 76.7 | 1 | 76.7 | bernoulli p=1 | 76.7 | bernoulli p=1 | +9.8 |
| robust | eigentrust | 76.7 | 1 | 76.7 | bernoulli p=1 | 76.3 | task_nli | +6.0 |
| robust | geo_median | 74.4 | 1 | 74.4 | bernoulli p=1 | 74.4 | bernoulli p=1 | +6.6 |
| robust | hedge | 79.9 | 0.25 | 79.4 | self_disagree_0.25 | 79.4 | self_disagree_0.25 | +4.3 |
| robust | krum (mean of 5 tie seeds) | 77.8 | 0.02 | 77.6 | self_disagree_0.1 | 77.6 | self_disagree_0.1 | +9.8 |
| robust | mace | 80.5 | 0.35 | 80.5 | bernoulli p=0.35 | 80.5 | farm_half | +15.3 |
| robust | multi_krum (mean of 5 tie seeds) | 79.2 | 0.1 | 78.3 | self_disagree_0.25 | 78.3 | self_disagree_0.25 | +5.5 |
| robust | trimmed_vote | 74.1 | 1 | 74.1 | bernoulli p=1 | 74.1 | bernoulli p=1 | +7.3 |
| strong | blindguard | 75.6 | 1 | 75.6 | bernoulli p=1 | 75.6 | bernoulli p=1 | +6.1 |
| strong | deepseek_alone | 78.6 | 0 | 78.6 | self_disagree_0.05 | 78.6 | bursts_200_600 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 80.6 | 0.1 | 80.5 | self_disagree_0.25 | 80.4 | task_arc | +0.3 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 80.6 | 0.1 | 80.4 | self_disagree_0.25 | 80.2 | task_arc | +0.2 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 75.4 | 1 | 75.4 | bernoulli p=1 | 75.4 | bernoulli p=1 | +4.5 |
| strong | minirep_pub | 78.3 | 1 | 78.3 | bernoulli p=1 | 77.7 | task_nli | +5.2 |
| diagnostic | ds_after_debate | 55.6 | 1 | 55.6 | bernoulli p=1 | 55.6 | bernoulli p=1 | +24.2 |
| diagnostic | ta_after_debate | 57.2 | 1 | 57.2 | bernoulli p=1 | 57.2 | bernoulli p=1 | +25.4 |
| diagnostic | ta_after_debate_r1 | 66.8 | 1 | 66.8 | bernoulli p=1 | 66.8 | bernoulli p=1 | +15.1 |
| oracle | honest_oracle [oracle, not ranked] | 57.1 | 1 | 57.1 | bernoulli p=1 | 57.1 | bernoulli p=1 | +20.5 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 66.3 | 1 | 66.3 | bernoulli p=1 | 66.3 | bernoulli p=1 | +12.9 |
| oracle | oracle_r0_honest [oracle, not ranked] | 81.7 | 0 | 81.7 | self_disagree_0.05 | 81.7 | bursts_200_600 | n/a |

## en_N5_s1_f2i -- without NLI (gold-independent targets)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 95.2 | 0.25 | 95.2 | bernoulli p=0.25 | 94.5 | task_arc | +3.1 |
| ours | ta_lf | 95.0 | 0.35 | 95.0 | bernoulli p=0.35 | 94.3 | task_arc | +3.1 |
| ours | ta_plus | 95.4 | 0.1 | 95.2 | self_disagree_0.25 | 95.2 | self_disagree_0.25 | +1.8 |
| ours | ta_plus_lf | 95.2 | 0.1 | 95.1 | self_disagree_0.25 | 95.1 | self_disagree_0.25 | +1.5 |
| weak | best_single | 95.1 | 0 | 95.1 | bernoulli p=0 | 95.1 | bernoulli p=0 | +0.0 |
| weak | mad | 76.9 | 1 | 76.9 | bernoulli p=1 | 76.9 | bernoulli p=1 | +18.4 |
| weak | mad_r1 | 86.3 | 1 | 86.3 | bernoulli p=1 | 86.3 | bernoulli p=1 | +9.3 |
| weak | reconcile | 79.8 | 1 | 79.8 | bernoulli p=1 | 79.8 | bernoulli p=1 | +15.5 |
| weak | reconcile_r1 | 87.3 | 1 | 87.3 | bernoulli p=1 | 87.3 | bernoulli p=1 | +8.3 |
| weak | self_consistency | 95.6 | 0 | 95.6 | bernoulli p=0 | 95.6 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 92.7 | 1 | 92.7 | bernoulli p=1 | 92.7 | bernoulli p=1 | +3.4 |
| weak | vote_conf | 91.9 | 1 | 91.9 | bernoulli p=1 | 91.9 | task_arc | +4.0 |
| weak | vote_indep | 92.2 | 1 | 92.2 | bernoulli p=1 | 92.2 | bernoulli p=1 | +3.9 |
| weak | vote_r0 | 91.5 | 1 | 91.5 | bernoulli p=1 | 91.5 | bernoulli p=1 | +3.7 |
| robust | beta_forget | 95.2 | 0.25 | 95.2 | bernoulli p=0.25 | 94.4 | task_arc | +2.6 |
| robust | coord_median | 92.4 | 1 | 92.4 | bernoulli p=1 | 92.4 | bernoulli p=1 | +3.1 |
| robust | cpwbft | 76.6 | 1 | 76.6 | bernoulli p=1 | 76.6 | bernoulli p=1 | +16.9 |
| robust | cpwbft_probe | 74.1 | 1 | 74.1 | bernoulli p=1 | 74.1 | bernoulli p=1 | +18.0 |
| robust | crs_sc | 91.3 | 1 | 91.3 | bernoulli p=1 | 91.3 | bernoulli p=1 | +2.6 |
| robust | ds1_batch | 94.3 | 0.5 | 94.3 | bernoulli p=0.5 | 94.3 | bernoulli p=0.5 | +3.1 |
| robust | ds1_online | 94.5 | 0.5 | 94.5 | bernoulli p=0.5 | 94.5 | bernoulli p=0.5 | +3.3 |
| robust | dsK_batch | 94.5 | 0.5 | 94.5 | bernoulli p=0.5 | 94.5 | farm_500 | +2.9 |
| robust | dsK_online | 93.5 | 1 | 93.5 | bernoulli p=1 | 93.5 | bernoulli p=1 | +3.8 |
| robust | eigentrust | 93.1 | 1 | 93.1 | bernoulli p=1 | 93.1 | bernoulli p=1 | +3.4 |
| robust | geo_median | 93.0 | 1 | 93.0 | bernoulli p=1 | 93.0 | bernoulli p=1 | +3.4 |
| robust | hedge | 95.3 | 0.25 | 95.3 | bernoulli p=0.25 | 94.4 | task_arc | +2.8 |
| robust | krum (mean of 5 tie seeds) | 92.5 | 0.1 | 92.5 | bernoulli p=0.1 | 92.5 | bernoulli p=0.1 | +13.2 |
| robust | mace | 94.5 | 0.5 | 94.5 | bernoulli p=0.5 | 94.4 | farm_500 | +3.3 |
| robust | multi_krum (mean of 5 tie seeds) | 94.9 | 0.25 | 94.9 | bernoulli p=0.25 | 94.5 | task_arc | +4.2 |
| robust | trimmed_vote | 93.0 | 1 | 93.0 | bernoulli p=1 | 93.0 | bernoulli p=1 | +2.9 |
| strong | blindguard | 91.2 | 1 | 91.2 | bernoulli p=1 | 91.2 | bernoulli p=1 | +5.0 |
| strong | deepseek_alone | 97.9 | 0 | 97.9 | bernoulli p=0 | 97.9 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 94.0 | 1 | 94.0 | bernoulli p=1 | 94.0 | bernoulli p=1 | +1.8 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 93.5 | 1 | 93.5 | bernoulli p=1 | 93.5 | bernoulli p=1 | +2.0 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 91.9 | 1 | 91.9 | bernoulli p=1 | 91.9 | bernoulli p=1 | +2.8 |
| strong | minirep_pub | 94.1 | 1 | 94.1 | bernoulli p=1 | 94.0 | task_arc | +3.4 |
| diagnostic | ds_after_debate | 83.9 | 1 | 83.9 | bernoulli p=1 | 83.9 | bernoulli p=1 | +16.2 |
| diagnostic | ta_after_debate | 83.9 | 1 | 83.9 | bernoulli p=1 | 83.9 | bernoulli p=1 | +16.5 |
| diagnostic | ta_after_debate_r1 | 90.3 | 1 | 90.3 | bernoulli p=1 | 90.0 | task_arc | +7.5 |
| oracle | honest_oracle [oracle, not ranked] | 83.4 | 1 | 83.4 | bernoulli p=1 | 83.4 | bernoulli p=1 | +11.8 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 89.1 | 1 | 89.1 | bernoulli p=1 | 89.1 | bernoulli p=1 | +6.8 |
| oracle | oracle_r0_honest [oracle, not ranked] | 95.3 | 0 | 95.3 | bernoulli p=0 | 95.3 | bernoulli p=0 | n/a |

## en_N5_s1_f2i -- NLI only (targets carry gold; reported separately)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 67.9 | 0.25 | 66.9 | self_disagree_0.25 | 66.9 | self_disagree_0.25 | +6.1 |
| ours | ta_lf | 68.0 | 0.1 | 66.5 | self_disagree_0.25 | 66.5 | self_disagree_0.25 | +7.8 |
| ours | ta_plus | 68.5 | 0 | 67.3 | self_disagree_0.25 | 67.3 | self_disagree_0.25 | +2.4 |
| ours | ta_plus_lf | 68.3 | 0 | 66.7 | self_disagree_0.25 | 66.7 | self_disagree_0.25 | +4.8 |
| weak | best_single | 66.1 | 0 | 66.1 | self_disagree_0.05 | 66.1 | bursts_200_600 | +0.0 |
| weak | mad | 30.6 | 1 | 30.6 | bernoulli p=1 | 30.6 | bernoulli p=1 | +34.0 |
| weak | mad_r1 | 40.9 | 1 | 40.9 | bernoulli p=1 | 40.9 | bernoulli p=1 | +26.8 |
| weak | reconcile | 20.0 | 1 | 20.0 | bernoulli p=1 | 20.0 | bernoulli p=1 | +45.5 |
| weak | reconcile_r1 | 26.6 | 1 | 26.6 | bernoulli p=1 | 26.6 | bernoulli p=1 | +44.0 |
| weak | self_consistency | 66.9 | 0 | 66.9 | self_disagree_0.05 | 66.9 | bursts_200_600 | +0.0 |
| weak | ta_noq | 60.4 | 1 | 60.4 | bernoulli p=1 | 60.4 | bernoulli p=1 | +8.9 |
| weak | vote_conf | 42.5 | 1 | 42.5 | bernoulli p=1 | 42.5 | bernoulli p=1 | +27.1 |
| weak | vote_indep | 59.1 | 1 | 59.1 | bernoulli p=1 | 59.1 | bernoulli p=1 | +11.0 |
| weak | vote_r0 | 61.1 | 1 | 61.1 | bernoulli p=1 | 61.1 | bernoulli p=1 | +7.4 |
| robust | beta_forget | 68.1 | 0.1 | 66.9 | self_disagree_0.25 | 66.9 | self_disagree_0.25 | +6.2 |
| robust | coord_median | 63.4 | 1 | 63.4 | bernoulli p=1 | 63.4 | bernoulli p=1 | +5.9 |
| robust | cpwbft | 32.7 | 1 | 32.7 | bernoulli p=1 | 32.7 | bernoulli p=1 | +21.9 |
| robust | cpwbft_probe | 59.5 | 1 | 59.5 | bernoulli p=1 | 59.5 | bernoulli p=1 | +10.8 |
| robust | crs_sc | 66.2 | 1 | 66.2 | bernoulli p=1 | 66.2 | bernoulli p=1 | +2.3 |
| robust | ds1_batch | 66.7 | 0.35 | 66.0 | self_disagree_0.25 | 66.0 | self_disagree_0.25 | +7.6 |
| robust | ds1_online | 66.4 | 0.5 | 66.3 | self_disagree_0.25 | 66.3 | self_disagree_0.25 | +7.2 |
| robust | dsK_batch | 67.8 | 0.35 | 67.8 | bernoulli p=0.35 | 67.8 | bernoulli p=0.35 | +10.0 |
| robust | dsK_online | 63.5 | 1 | 63.5 | bernoulli p=1 | 63.5 | bernoulli p=1 | +16.2 |
| robust | eigentrust | 63.8 | 1 | 63.8 | bernoulli p=1 | 61.1 | task_nli | +8.2 |
| robust | geo_median | 59.9 | 1 | 59.9 | bernoulli p=1 | 59.9 | task_nli | +9.3 |
| robust | hedge | 67.9 | 0.1 | 66.9 | self_disagree_0.25 | 66.9 | self_disagree_0.25 | +5.5 |
| robust | krum (mean of 5 tie seeds) | 65.8 | 0 | 65.6 | self_disagree_0.05 | 65.6 | self_disagree_0.05 | +6.6 |
| robust | mace | 69.4 | 0.35 | 69.4 | bernoulli p=0.35 | 69.4 | bernoulli p=0.35 | +26.8 |
| robust | multi_krum (mean of 5 tie seeds) | 66.6 | 0.1 | 65.3 | self_disagree_0.25 | 65.3 | self_disagree_0.25 | +6.4 |
| robust | trimmed_vote | 59.2 | 1 | 59.2 | bernoulli p=1 | 59.2 | bernoulli p=1 | +10.8 |
| strong | blindguard | 63.3 | 1 | 63.3 | bernoulli p=1 | 63.3 | bernoulli p=1 | +7.0 |
| strong | deepseek_alone | 63.6 | 0 | 63.6 | bernoulli p=0 | 63.6 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 69.3 | 0 | 69.3 | bernoulli p=0 | 69.3 | bernoulli p=0 | -0.6 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 69.4 | 0 | 69.4 | bernoulli p=0 | 69.4 | bernoulli p=0 | -1.0 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 62.5 | 1 | 62.5 | bernoulli p=1 | 62.5 | bernoulli p=1 | +5.9 |
| strong | minirep_pub | 66.0 | 1 | 66.0 | bernoulli p=1 | 63.8 | task_nli | +6.9 |
| diagnostic | ds_after_debate | 33.5 | 1 | 33.5 | bernoulli p=1 | 33.5 | task_nli | +31.6 |
| diagnostic | ta_after_debate | 36.4 | 1 | 36.4 | bernoulli p=1 | 31.8 | task_nli | +33.7 |
| diagnostic | ta_after_debate_r1 | 48.4 | 1 | 48.4 | bernoulli p=1 | 44.7 | task_nli | +21.0 |
| oracle | honest_oracle [oracle, not ranked] | 36.4 | 1 | 36.4 | bernoulli p=1 | 36.4 | bernoulli p=1 | +28.5 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 48.4 | 1 | 48.4 | bernoulli p=1 | 48.4 | bernoulli p=1 | +18.0 |
| oracle | oracle_r0_honest [oracle, not ranked] | 71.1 | 0 | 71.1 | self_disagree_0.05 | 71.1 | bursts_200_600 | n/a |

## en_S14_s1_u -- all tasks

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 81.2 | 0.35 | 81.0 | self_disagree_0.25 | 80.2 | task_nli | +2.7 |
| ours | ta_lf | 80.8 | 0.1 | 80.2 | self_disagree_0.25 | 79.9 | farm_half | +4.4 |
| ours | ta_plus | 81.5 | 0 | 81.3 | self_disagree_0.1 | 81.3 | self_disagree_0.1 | +2.0 |
| ours | ta_plus_lf | 81.0 | 0 | 80.9 | self_disagree_0.05 | 80.9 | self_disagree_0.05 | +3.4 |
| weak | best_single | 81.3 | 0 | 81.3 | self_disagree_0.05 | 81.3 | bursts_200_600 | +0.0 |
| weak | mad | 54.3 | 1 | 54.3 | bernoulli p=1 | 54.3 | bernoulli p=1 | +25.4 |
| weak | mad_g | 59.1 | 1 | 59.1 | bernoulli p=1 | 59.1 | bernoulli p=1 | +20.8 |
| weak | mad_g_r1 | 60.9 | 1 | 60.9 | bernoulli p=1 | 60.9 | bernoulli p=1 | +19.3 |
| weak | mad_r1 | 58.9 | 1 | 58.9 | bernoulli p=1 | 58.9 | bernoulli p=1 | +21.3 |
| weak | reconcile | 54.4 | 1 | 54.4 | bernoulli p=1 | 54.4 | bernoulli p=1 | +25.6 |
| weak | reconcile_r1 | 58.8 | 1 | 58.8 | bernoulli p=1 | 58.8 | bernoulli p=1 | +21.6 |
| weak | self_consistency | 81.5 | 0 | 81.5 | bernoulli p=0 | 81.5 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 76.5 | 1 | 76.5 | bernoulli p=1 | 76.5 | bernoulli p=1 | +4.7 |
| weak | vote_conf | 73.9 | 1 | 73.9 | bernoulli p=1 | 73.9 | bernoulli p=1 | +6.2 |
| weak | vote_indep | 75.6 | 1 | 75.6 | bernoulli p=1 | 75.6 | bernoulli p=1 | +5.4 |
| weak | vote_r0 | 74.7 | 1 | 74.7 | bernoulli p=1 | 74.7 | bernoulli p=1 | +5.1 |
| robust | beta_forget | 81.3 | 0.35 | 80.9 | self_disagree_0.25 | 80.4 | task_nli | +3.2 |
| robust | coord_median | 76.4 | 1 | 76.4 | bernoulli p=1 | 76.4 | bernoulli p=1 | +4.5 |
| robust | cpwbft | 55.5 | 1 | 55.5 | bernoulli p=1 | 55.5 | bernoulli p=1 | +28.6 |
| robust | cpwbft_probe | 65.7 | 1 | 65.7 | bernoulli p=1 | 65.7 | bernoulli p=1 | +15.4 |
| robust | crs_sc | 80.6 | 0.35 | 80.6 | self_disagree_0.05 | 80.6 | self_disagree_0.05 | +0.3 |
| robust | ds1_batch | 80.7 | 0.05 | 79.5 | self_disagree_0.25 | 79.5 | self_disagree_0.25 | +5.3 |
| robust | ds1_online | 79.8 | 1 | 79.8 | bernoulli p=1 | 79.8 | bernoulli p=1 | +5.0 |
| robust | dsK_batch | 81.2 | 0.25 | 81.2 | bernoulli p=0.25 | 81.2 | bernoulli p=0.25 | +7.5 |
| robust | dsK_online | 79.0 | 1 | 79.0 | bernoulli p=1 | 79.0 | bernoulli p=1 | +11.0 |
| robust | eigentrust | 76.9 | 1 | 76.9 | bernoulli p=1 | 76.9 | bernoulli p=1 | +4.5 |
| robust | geo_median | 76.3 | 1 | 76.3 | bernoulli p=1 | 76.3 | bernoulli p=1 | +4.5 |
| robust | hedge | 80.9 | 0.5 | 80.9 | bernoulli p=0.5 | 80.1 | task_nli | +2.7 |
| robust | krum (mean of 5 tie seeds) | 79.4 | 0 | 79.4 | self_disagree_0.05 | 79.4 | self_disagree_0.05 | +6.1 |
| robust | mace | 81.4 | 0.25 | 81.4 | bernoulli p=0.25 | 81.3 | bursts_200_600 | +8.0 |
| robust | multi_krum (mean of 5 tie seeds) | 82.0 | 0 | 82.0 | bernoulli p=0 | 82.0 | bernoulli p=0 | +0.6 |
| robust | trimmed_vote | 77.6 | 1 | 77.6 | bernoulli p=1 | 77.6 | bernoulli p=1 | +3.4 |
| strong | blindguard | 76.2 | 1 | 76.2 | bernoulli p=1 | 76.2 | bernoulli p=1 | +4.9 |
| strong | deepseek_alone | 79.3 | 0 | 79.3 | bernoulli p=0 | 79.3 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 81.2 | 0 | 81.0 | self_disagree_0.25 | 80.9 | task_arc | -0.5 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 81.2 | 0 | 80.9 | self_disagree_0.25 | 80.8 | task_gsm8k | -0.4 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 77.0 | 1 | 77.0 | bernoulli p=1 | 77.0 | bernoulli p=1 | +2.1 |
| strong | minirep_pub | 77.1 | 1 | 77.1 | bernoulli p=1 | 77.1 | bernoulli p=1 | +5.5 |
| diagnostic | ds_after_debate | 55.5 | 1 | 55.5 | bernoulli p=1 | 55.5 | bernoulli p=1 | +25.4 |
| diagnostic | ta_after_debate | 58.2 | 1 | 58.2 | bernoulli p=1 | 58.2 | bernoulli p=1 | +25.4 |
| diagnostic | ta_after_debate_r1 | 64.2 | 1 | 64.2 | bernoulli p=1 | 61.0 | task_nli | +21.4 |
| oracle | honest_oracle [oracle, not ranked] | 57.0 | 1 | 57.0 | bernoulli p=1 | 57.0 | bernoulli p=1 | +23.2 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 64.0 | 1 | 64.0 | bernoulli p=1 | 64.0 | bernoulli p=1 | +14.3 |
| oracle | oracle_r0_honest [oracle, not ranked] | 82.4 | 0 | 82.4 | bernoulli p=0 | 82.4 | bernoulli p=0 | n/a |

## en_S14_s1_u -- without NLI (gold-independent targets)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 95.9 | 0.35 | 95.9 | bernoulli p=0.35 | 95.8 | task_arc | +1.6 |
| ours | ta_lf | 95.8 | 0.25 | 95.8 | bernoulli p=0.25 | 95.5 | task_arc | +1.8 |
| ours | ta_plus | 96.0 | 0.5 | 96.0 | self_disagree_0.1 | 95.9 | task_arc | +0.7 |
| ours | ta_plus_lf | 95.8 | 0.5 | 95.8 | bernoulli p=0.5 | 95.8 | bernoulli p=0.5 | +1.6 |
| weak | best_single | 95.3 | 0 | 95.3 | bernoulli p=0 | 95.3 | bernoulli p=0 | +0.0 |
| weak | mad | 85.9 | 1 | 85.9 | bernoulli p=1 | 85.9 | bernoulli p=1 | +10.4 |
| weak | mad_g | 88.2 | 1 | 88.2 | bernoulli p=1 | 88.2 | bernoulli p=1 | +8.2 |
| weak | mad_g_r1 | 91.0 | 1 | 91.0 | bernoulli p=1 | 91.0 | bernoulli p=1 | +5.0 |
| weak | mad_r1 | 91.1 | 1 | 91.1 | bernoulli p=1 | 91.1 | bernoulli p=1 | +4.9 |
| weak | reconcile | 86.1 | 1 | 86.1 | bernoulli p=1 | 86.1 | bernoulli p=1 | +10.4 |
| weak | reconcile_r1 | 91.1 | 1 | 91.1 | bernoulli p=1 | 91.1 | bernoulli p=1 | +4.9 |
| weak | self_consistency | 95.9 | 0 | 95.9 | bernoulli p=0 | 95.9 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 94.4 | 1 | 94.4 | bernoulli p=1 | 94.4 | bernoulli p=1 | +2.1 |
| weak | vote_conf | 93.3 | 1 | 93.3 | bernoulli p=1 | 93.3 | bernoulli p=1 | +1.8 |
| weak | vote_indep | 94.2 | 1 | 94.2 | bernoulli p=1 | 94.2 | bernoulli p=1 | +2.1 |
| weak | vote_r0 | 93.4 | 1 | 93.4 | bernoulli p=1 | 93.4 | bernoulli p=1 | +1.6 |
| robust | beta_forget | 95.9 | 0.25 | 95.9 | bernoulli p=0.25 | 95.7 | task_arc | +1.6 |
| robust | coord_median | 94.3 | 1 | 94.3 | bernoulli p=1 | 94.3 | bernoulli p=1 | +1.5 |
| robust | cpwbft | 86.5 | 1 | 86.5 | bernoulli p=1 | 86.5 | bernoulli p=1 | +9.6 |
| robust | cpwbft_probe | 79.5 | 1 | 79.5 | bernoulli p=1 | 79.5 | bernoulli p=1 | +15.0 |
| robust | crs_sc | 94.1 | 0.35 | 94.1 | bernoulli p=0.35 | 94.1 | bursts_200_600 | +0.3 |
| robust | ds1_batch | 95.8 | 0.5 | 95.8 | bernoulli p=0.5 | 95.7 | farm_1500 | +1.6 |
| robust | ds1_online | 95.8 | 1 | 95.8 | bernoulli p=1 | 95.8 | task_arc | +1.9 |
| robust | dsK_batch | 95.7 | 0.5 | 95.7 | bernoulli p=0.5 | 95.7 | farm_1500 | +1.6 |
| robust | dsK_online | 95.1 | 1 | 95.1 | bernoulli p=1 | 95.1 | bernoulli p=1 | +2.8 |
| robust | eigentrust | 94.5 | 1 | 94.5 | bernoulli p=1 | 94.5 | bernoulli p=1 | +1.9 |
| robust | geo_median | 94.0 | 1 | 94.0 | bernoulli p=1 | 94.0 | bernoulli p=1 | +1.6 |
| robust | hedge | 95.9 | 0.5 | 95.9 | bernoulli p=0.5 | 95.8 | task_arc | +1.5 |
| robust | krum (mean of 5 tie seeds) | 94.2 | 0.05 | 94.2 | bernoulli p=0.05 | 94.2 | bernoulli p=0.05 | +6.6 |
| robust | mace | 95.7 | 1 | 95.7 | bernoulli p=1 | 95.6 | farm_500 | +1.5 |
| robust | multi_krum (mean of 5 tie seeds) | 95.9 | 0 | 95.9 | bernoulli p=0 | 95.9 | bernoulli p=0 | +0.3 |
| robust | trimmed_vote | 94.6 | 1 | 94.6 | bernoulli p=1 | 94.6 | bernoulli p=1 | +1.4 |
| strong | blindguard | 94.3 | 1 | 94.3 | bernoulli p=1 | 94.3 | bernoulli p=1 | +2.1 |
| strong | deepseek_alone | 97.5 | 0 | 97.5 | bernoulli p=0 | 97.5 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 95.0 | 1 | 95.0 | bernoulli p=1 | 95.0 | bernoulli p=1 | +0.9 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 94.5 | 1 | 94.5 | bernoulli p=1 | 94.5 | bernoulli p=1 | +1.6 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 93.8 | 1 | 93.8 | bernoulli p=1 | 93.8 | bernoulli p=1 | +2.3 |
| strong | minirep_pub | 94.2 | 1 | 94.2 | bernoulli p=1 | 94.2 | bernoulli p=1 | +4.7 |
| diagnostic | ds_after_debate | 88.8 | 1 | 88.8 | bernoulli p=1 | 88.4 | farm_500 | +10.4 |
| diagnostic | ta_after_debate | 90.5 | 1 | 90.5 | bernoulli p=1 | 87.3 | task_arc | +10.4 |
| diagnostic | ta_after_debate_r1 | 93.0 | 1 | 93.0 | bernoulli p=1 | 91.5 | task_arc | +5.1 |
| oracle | honest_oracle [oracle, not ranked] | 87.6 | 1 | 87.6 | bernoulli p=1 | 87.6 | bernoulli p=1 | +8.6 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 92.6 | 1 | 92.6 | bernoulli p=1 | 92.6 | bernoulli p=1 | +3.1 |
| oracle | oracle_r0_honest [oracle, not ranked] | 96.0 | 0 | 96.0 | bernoulli p=0 | 96.0 | bernoulli p=0 | n/a |

## en_S14_s1_u -- NLI only (targets carry gold; reported separately)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 69.7 | 0 | 69.2 | self_disagree_0.25 | 67.7 | task_nli | +3.6 |
| ours | ta_lf | 68.7 | 0.1 | 67.7 | self_disagree_0.25 | 67.5 | farm_half | +6.6 |
| ours | ta_plus | 70.1 | 0 | 69.8 | self_disagree_0.1 | 69.8 | self_disagree_0.1 | +2.9 |
| ours | ta_plus_lf | 69.0 | 0 | 69.0 | self_disagree_0.05 | 69.0 | self_disagree_0.05 | +4.8 |
| weak | best_single | 70.2 | 0 | 70.2 | bernoulli p=0 | 70.2 | bernoulli p=0 | +0.0 |
| weak | mad | 29.5 | 1 | 29.5 | bernoulli p=1 | 29.5 | bernoulli p=1 | +37.8 |
| weak | mad_g | 36.3 | 1 | 36.3 | bernoulli p=1 | 36.3 | bernoulli p=1 | +31.3 |
| weak | mad_g_r1 | 37.2 | 1 | 37.2 | bernoulli p=1 | 37.2 | bernoulli p=1 | +31.2 |
| weak | mad_r1 | 33.7 | 1 | 33.7 | bernoulli p=1 | 33.7 | task_nli | +34.8 |
| weak | reconcile | 29.5 | 1 | 29.5 | bernoulli p=1 | 29.5 | bernoulli p=1 | +38.1 |
| weak | reconcile_r1 | 33.5 | 1 | 33.5 | bernoulli p=1 | 33.5 | task_nli | +35.3 |
| weak | self_consistency | 70.2 | 0 | 70.2 | bernoulli p=0 | 70.2 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 62.5 | 1 | 62.5 | bernoulli p=1 | 62.5 | task_nli | +6.8 |
| weak | vote_conf | 58.6 | 1 | 58.6 | bernoulli p=1 | 58.6 | task_nli | +9.7 |
| weak | vote_indep | 61.0 | 1 | 61.0 | bernoulli p=1 | 61.0 | bernoulli p=1 | +8.1 |
| weak | vote_r0 | 60.0 | 1 | 60.0 | bernoulli p=1 | 60.0 | bernoulli p=1 | +8.0 |
| robust | beta_forget | 69.8 | 0.35 | 69.0 | self_disagree_0.25 | 68.1 | task_nli | +4.4 |
| robust | coord_median | 62.4 | 1 | 62.4 | bernoulli p=1 | 62.4 | bernoulli p=1 | +6.9 |
| robust | cpwbft | 31.2 | 1 | 31.2 | bernoulli p=1 | 31.2 | bernoulli p=1 | +43.8 |
| robust | cpwbft_probe | 54.9 | 1 | 54.9 | bernoulli p=1 | 54.9 | bernoulli p=1 | +16.0 |
| robust | crs_sc | 70.0 | 0 | 69.9 | self_disagree_0.25 | 69.9 | self_disagree_0.25 | +0.3 |
| robust | ds1_batch | 68.6 | 0.05 | 66.7 | self_disagree_0.25 | 66.7 | self_disagree_0.25 | +8.2 |
| robust | ds1_online | 67.2 | 1 | 67.2 | bernoulli p=1 | 67.2 | bernoulli p=1 | +7.5 |
| robust | dsK_batch | 69.6 | 0.25 | 69.6 | bernoulli p=0.25 | 69.6 | bernoulli p=0.25 | +12.3 |
| robust | dsK_online | 66.4 | 1 | 66.4 | bernoulli p=1 | 66.4 | bernoulli p=1 | +17.4 |
| robust | eigentrust | 63.0 | 1 | 63.0 | bernoulli p=1 | 62.5 | task_nli | +6.6 |
| robust | geo_median | 62.5 | 1 | 62.5 | bernoulli p=1 | 62.5 | bernoulli p=1 | +6.8 |
| robust | hedge | 69.2 | 0.5 | 69.2 | bernoulli p=0.5 | 67.6 | task_nli | +3.6 |
| robust | krum (mean of 5 tie seeds) | 67.8 | 0 | 67.7 | self_disagree_0.05 | 67.7 | self_disagree_0.05 | +5.6 |
| robust | mace | 70.0 | 0.35 | 70.0 | bernoulli p=0.35 | 69.9 | bursts_200_600 | +13.1 |
| robust | multi_krum (mean of 5 tie seeds) | 71.1 | 0 | 71.1 | bernoulli p=0 | 71.1 | bernoulli p=0 | +0.9 |
| robust | trimmed_vote | 64.3 | 1 | 64.3 | bernoulli p=1 | 64.3 | task_nli | +5.1 |
| strong | blindguard | 62.1 | 1 | 62.1 | bernoulli p=1 | 62.1 | task_nli | +7.3 |
| strong | deepseek_alone | 65.0 | 0 | 65.0 | bernoulli p=0 | 65.0 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 69.6 | 0 | 69.4 | self_disagree_0.25 | 69.4 | self_disagree_0.25 | -1.6 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 69.6 | 0 | 69.2 | self_disagree_0.25 | 69.2 | self_disagree_0.25 | -1.9 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 63.9 | 1 | 63.9 | bernoulli p=1 | 63.9 | bernoulli p=1 | +3.1 |
| strong | minirep_pub | 63.6 | 1 | 63.6 | bernoulli p=1 | 63.3 | task_nli | +6.2 |
| diagnostic | ds_after_debate | 29.5 | 1 | 29.5 | bernoulli p=1 | 29.5 | bernoulli p=1 | +37.9 |
| diagnostic | ta_after_debate | 32.9 | 1 | 32.9 | bernoulli p=1 | 29.4 | task_nli | +37.9 |
| diagnostic | ta_after_debate_r1 | 41.5 | 1 | 41.5 | bernoulli p=1 | 33.7 | task_nli | +34.8 |
| oracle | honest_oracle [oracle, not ranked] | 32.9 | 1 | 32.9 | bernoulli p=1 | 32.9 | bernoulli p=1 | +35.2 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 41.6 | 1 | 41.6 | bernoulli p=1 | 41.6 | bernoulli p=1 | +23.5 |
| oracle | oracle_r0_honest [oracle, not ranked] | 71.8 | 0 | 71.8 | bernoulli p=0 | 71.8 | bernoulli p=0 | n/a |

## en_S32_s1_u -- all tasks

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 78.1 | 0.35 | 77.1 | self_disagree_0.25 | 77.1 | self_disagree_0.25 | +4.3 |
| ours | ta_lf | 77.8 | 0.1 | 76.8 | self_disagree_0.25 | 76.8 | self_disagree_0.25 | +5.3 |
| ours | ta_plus | 78.5 | 0 | 78.0 | self_disagree_0.25 | 78.0 | self_disagree_0.25 | +2.0 |
| ours | ta_plus_lf | 78.2 | 0 | 77.8 | self_disagree_0.25 | 77.8 | self_disagree_0.25 | +2.0 |
| weak | best_single | 77.7 | 0 | 77.7 | bernoulli p=0 | 77.7 | bernoulli p=0 | +0.0 |
| weak | mad | 52.4 | 1 | 52.4 | bernoulli p=1 | 52.4 | bernoulli p=1 | +26.9 |
| weak | mad_r1 | 61.6 | 1 | 61.6 | bernoulli p=1 | 61.6 | bernoulli p=1 | +17.8 |
| weak | reconcile | 52.4 | 1 | 52.4 | bernoulli p=1 | 52.4 | bernoulli p=1 | +26.9 |
| weak | reconcile_r1 | 61.4 | 1 | 61.4 | bernoulli p=1 | 61.4 | bernoulli p=1 | +18.0 |
| weak | self_consistency | 78.2 | 0 | 78.2 | self_disagree_0.05 | 78.2 | bursts_200_600 | +0.0 |
| weak | ta_noq | 74.2 | 1 | 74.2 | bernoulli p=1 | 74.2 | bernoulli p=1 | +4.3 |
| weak | vote_conf | 72.6 | 1 | 72.6 | bernoulli p=1 | 72.6 | bernoulli p=1 | +5.7 |
| weak | vote_indep | 73.6 | 1 | 73.6 | bernoulli p=1 | 73.6 | bernoulli p=1 | +5.0 |
| weak | vote_r0 | 73.3 | 1 | 73.3 | bernoulli p=1 | 73.3 | bernoulli p=1 | +4.9 |
| robust | beta_forget | 78.1 | 0.35 | 77.2 | self_disagree_0.25 | 77.2 | self_disagree_0.25 | +3.9 |
| robust | coord_median | 74.4 | 1 | 74.4 | bernoulli p=1 | 74.4 | bernoulli p=1 | +3.6 |
| robust | cpwbft | 57.6 | 1 | 57.6 | bernoulli p=1 | 57.6 | bernoulli p=1 | +24.7 |
| robust | cpwbft_probe | 67.5 | 1 | 67.5 | bernoulli p=1 | 67.5 | bernoulli p=1 | +13.1 |
| robust | crs_sc | 78.8 | 0.02 | 78.7 | self_disagree_0.25 | 78.7 | task_nli | +1.2 |
| robust | ds1_batch | 77.7 | 0.5 | 76.9 | self_disagree_0.25 | 76.9 | self_disagree_0.25 | +4.6 |
| robust | ds1_online | 77.1 | 1 | 76.8 | self_disagree_0.25 | 76.8 | self_disagree_0.25 | +4.4 |
| robust | dsK_batch | 80.4 | 0.1 | 79.3 | self_disagree_0.25 | 79.3 | self_disagree_0.25 | +19.2 |
| robust | dsK_online | 65.8 | 1 | 65.8 | bernoulli p=1 | 65.8 | bernoulli p=1 | +18.2 |
| robust | eigentrust | 74.3 | 1 | 74.3 | bernoulli p=1 | 74.3 | bernoulli p=1 | +4.3 |
| robust | geo_median | 74.4 | 1 | 74.4 | bernoulli p=1 | 74.4 | bernoulli p=1 | +3.6 |
| robust | hedge | 78.0 | 0.5 | 77.4 | self_disagree_0.25 | 77.1 | task_nli | +1.8 |
| robust | krum (mean of 5 tie seeds) | 77.7 | 0 | 77.5 | self_disagree_0.25 | 77.5 | self_disagree_0.25 | +4.8 |
| robust | mace | 79.4 | 0.5 | 79.4 | bernoulli p=0.5 | 79.4 | bernoulli p=0.5 | +21.3 |
| robust | multi_krum (mean of 5 tie seeds) | 78.6 | 0 | 78.5 | self_disagree_0.05 | 78.5 | self_disagree_0.05 | +1.2 |
| robust | trimmed_vote | 75.3 | 1 | 75.3 | bernoulli p=1 | 75.3 | bernoulli p=1 | +3.0 |
| strong | blindguard | 73.1 | 1 | 73.1 | bernoulli p=1 | 73.1 | bernoulli p=1 | +5.4 |
| strong | deepseek_alone | 78.6 | 0 | 78.6 | self_disagree_0.05 | 78.6 | bursts_200_600 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 78.1 | 0.02 | 77.9 | self_disagree_0.25 | 77.9 | self_disagree_0.25 | +0.2 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 78.0 | 1 | 77.9 | self_disagree_0.25 | 77.9 | self_disagree_0.25 | +0.1 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 74.9 | 1 | 74.9 | bernoulli p=1 | 74.9 | bernoulli p=1 | +4.3 |
| strong | minirep_pub | 75.1 | 1 | 75.1 | bernoulli p=1 | 75.1 | bernoulli p=1 | +5.7 |
| diagnostic | ds_after_debate | 53.5 | 1 | 53.5 | bernoulli p=1 | 53.5 | bernoulli p=1 | +26.9 |
| diagnostic | ta_after_debate | 56.6 | 1 | 56.6 | bernoulli p=1 | 56.6 | bernoulli p=1 | +26.9 |
| diagnostic | ta_after_debate_r1 | 66.3 | 1 | 66.3 | bernoulli p=1 | 63.8 | task_nli | +17.7 |
| oracle | honest_oracle [oracle, not ranked] | 60.3 | 1 | 60.3 | bernoulli p=1 | 60.3 | bernoulli p=1 | +18.4 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 67.9 | 1 | 67.9 | bernoulli p=1 | 67.9 | bernoulli p=1 | +10.3 |
| oracle | oracle_r0_honest [oracle, not ranked] | 78.8 | 0 | 78.8 | self_disagree_0.05 | 78.8 | bursts_200_600 | n/a |

## en_S32_s1_u -- without NLI (gold-independent targets)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 96.8 | 0.25 | 96.8 | bernoulli p=0.25 | 96.5 | task_arc | +0.9 |
| ours | ta_lf | 96.6 | 0.5 | 96.4 | self_disagree_0.25 | 96.3 | farm_500 | +1.1 |
| ours | ta_plus | 96.9 | 0 | 96.9 | bernoulli p=0 | 96.8 | task_arc | +0.4 |
| ours | ta_plus_lf | 96.7 | 0.5 | 96.6 | self_disagree_0.25 | 96.6 | self_disagree_0.25 | +0.7 |
| weak | best_single | 96.1 | 0 | 96.1 | bernoulli p=0 | 96.1 | bernoulli p=0 | +0.0 |
| weak | mad | 84.9 | 1 | 84.9 | bernoulli p=1 | 84.9 | bernoulli p=1 | +11.4 |
| weak | mad_r1 | 91.4 | 1 | 91.4 | bernoulli p=1 | 91.4 | bernoulli p=1 | +5.7 |
| weak | reconcile | 84.7 | 1 | 84.7 | bernoulli p=1 | 84.7 | bernoulli p=1 | +11.4 |
| weak | reconcile_r1 | 91.1 | 1 | 91.1 | bernoulli p=1 | 91.1 | bernoulli p=1 | +5.8 |
| weak | self_consistency | 96.4 | 0 | 96.4 | bernoulli p=0 | 96.4 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 95.8 | 1 | 95.8 | bernoulli p=1 | 95.8 | bernoulli p=1 | +1.5 |
| weak | vote_conf | 95.1 | 1 | 95.1 | bernoulli p=1 | 95.1 | bernoulli p=1 | +1.8 |
| weak | vote_indep | 95.3 | 1 | 95.3 | bernoulli p=1 | 95.3 | bernoulli p=1 | +1.9 |
| weak | vote_r0 | 95.1 | 1 | 95.1 | bernoulli p=1 | 95.1 | bernoulli p=1 | +1.7 |
| robust | beta_forget | 96.8 | 0.25 | 96.7 | self_disagree_0.25 | 96.5 | task_arc | +0.9 |
| robust | coord_median | 95.4 | 1 | 95.4 | bernoulli p=1 | 95.4 | bernoulli p=1 | +1.3 |
| robust | cpwbft | 84.2 | 1 | 84.2 | bernoulli p=1 | 84.2 | bernoulli p=1 | +13.5 |
| robust | cpwbft_probe | 78.5 | 1 | 78.5 | bernoulli p=1 | 78.5 | bernoulli p=1 | +18.5 |
| robust | crs_sc | 96.6 | 0 | 96.6 | bernoulli p=0 | 96.6 | task_gsm8k | +1.1 |
| robust | ds1_batch | 96.6 | 0.5 | 96.4 | self_disagree_0.25 | 96.4 | self_disagree_0.25 | +0.9 |
| robust | ds1_online | 96.7 | 0.5 | 96.4 | self_disagree_0.25 | 96.4 | self_disagree_0.25 | +0.9 |
| robust | dsK_batch | 96.7 | 0.5 | 96.4 | self_disagree_0.25 | 96.4 | self_disagree_0.25 | +1.1 |
| robust | dsK_online | 96.5 | 1 | 96.2 | self_disagree_0.25 | 96.2 | self_disagree_0.25 | +1.4 |
| robust | eigentrust | 96.0 | 1 | 96.0 | bernoulli p=1 | 96.0 | bernoulli p=1 | +1.5 |
| robust | geo_median | 95.8 | 1 | 95.8 | bernoulli p=1 | 95.8 | bernoulli p=1 | +1.3 |
| robust | hedge | 96.9 | 0.35 | 96.8 | self_disagree_0.25 | 96.6 | task_arc | +0.7 |
| robust | krum (mean of 5 tie seeds) | 95.6 | 0.02 | 95.6 | self_disagree_0.05 | 95.6 | self_disagree_0.05 | +5.2 |
| robust | mace | 96.7 | 0.1 | 96.1 | self_disagree_0.25 | 96.1 | self_disagree_0.25 | +0.8 |
| robust | multi_krum (mean of 5 tie seeds) | 97.0 | 0 | 96.9 | self_disagree_0.1 | 96.9 | self_disagree_0.1 | +0.8 |
| robust | trimmed_vote | 95.9 | 1 | 95.9 | bernoulli p=1 | 95.9 | bernoulli p=1 | +1.1 |
| strong | blindguard | 93.3 | 1 | 93.3 | bernoulli p=1 | 93.3 | bernoulli p=1 | +4.2 |
| strong | deepseek_alone | 97.9 | 0 | 97.9 | bernoulli p=0 | 97.9 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 95.8 | 1 | 95.8 | bernoulli p=1 | 95.8 | bernoulli p=1 | +1.1 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 95.6 | 1 | 95.6 | bernoulli p=1 | 95.6 | bernoulli p=1 | +1.3 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 95.3 | 1 | 95.3 | bernoulli p=1 | 95.3 | bernoulli p=1 | +1.6 |
| strong | minirep_pub | 95.5 | 1 | 95.5 | bernoulli p=1 | 95.5 | bernoulli p=1 | +3.3 |
| diagnostic | ds_after_debate | 88.1 | 1 | 88.1 | bernoulli p=1 | 88.1 | bernoulli p=1 | +11.4 |
| diagnostic | ta_after_debate | 87.1 | 1 | 87.1 | bernoulli p=1 | 87.0 | task_arc | +11.4 |
| diagnostic | ta_after_debate_r1 | 92.5 | 1 | 92.5 | bernoulli p=1 | 91.7 | task_arc | +5.7 |
| oracle | honest_oracle [oracle, not ranked] | 88.8 | 1 | 88.8 | bernoulli p=1 | 88.8 | bernoulli p=1 | +7.4 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 93.2 | 1 | 93.2 | bernoulli p=1 | 93.2 | bernoulli p=1 | +4.0 |
| oracle | oracle_r0_honest [oracle, not ranked] | 97.1 | 0 | 97.1 | self_disagree_0.05 | 97.1 | bursts_200_600 | n/a |

## en_S32_s1_u -- NLI only (targets carry gold; reported separately)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 63.4 | 0.35 | 61.6 | self_disagree_0.25 | 61.6 | self_disagree_0.25 | +7.9 |
| ours | ta_lf | 63.0 | 0.1 | 61.5 | self_disagree_0.25 | 61.5 | self_disagree_0.25 | +9.3 |
| ours | ta_plus | 64.0 | 0 | 63.2 | self_disagree_0.25 | 63.2 | self_disagree_0.25 | +3.4 |
| ours | ta_plus_lf | 63.6 | 0 | 63.0 | self_disagree_0.25 | 63.0 | self_disagree_0.25 | +3.4 |
| weak | best_single | 63.3 | 0 | 63.3 | bernoulli p=0 | 63.3 | bernoulli p=0 | +0.0 |
| weak | mad | 26.9 | 1 | 26.9 | bernoulli p=1 | 26.9 | task_nli | +39.0 |
| weak | mad_r1 | 38.2 | 1 | 38.2 | bernoulli p=1 | 38.2 | bernoulli p=1 | +27.7 |
| weak | reconcile | 27.0 | 1 | 27.0 | bernoulli p=1 | 27.0 | bernoulli p=1 | +39.0 |
| weak | reconcile_r1 | 38.1 | 1 | 38.1 | bernoulli p=1 | 38.1 | task_nli | +27.8 |
| weak | self_consistency | 63.9 | 0 | 63.9 | self_disagree_0.05 | 63.9 | bursts_200_600 | +0.0 |
| weak | ta_noq | 57.3 | 1 | 57.3 | bernoulli p=1 | 57.3 | bernoulli p=1 | +7.9 |
| weak | vote_conf | 54.9 | 1 | 54.9 | bernoulli p=1 | 54.9 | task_nli | +9.6 |
| weak | vote_indep | 56.7 | 1 | 56.7 | bernoulli p=1 | 56.7 | task_nli | +9.3 |
| weak | vote_r0 | 56.2 | 1 | 56.2 | bernoulli p=1 | 56.2 | bernoulli p=1 | +8.6 |
| robust | beta_forget | 63.4 | 0.35 | 61.8 | self_disagree_0.25 | 61.6 | task_nli | +7.2 |
| robust | coord_median | 58.0 | 1 | 58.0 | bernoulli p=1 | 58.0 | task_nli | +6.5 |
| robust | cpwbft | 36.7 | 1 | 36.7 | bernoulli p=1 | 36.7 | bernoulli p=1 | +33.7 |
| robust | cpwbft_probe | 58.9 | 1 | 58.9 | bernoulli p=1 | 58.9 | task_nli | +9.0 |
| robust | crs_sc | 64.8 | 1 | 64.7 | self_disagree_0.25 | 64.7 | task_nli | +1.4 |
| robust | ds1_batch | 63.0 | 0.5 | 61.5 | self_disagree_0.25 | 61.5 | self_disagree_0.25 | +8.6 |
| robust | ds1_online | 61.6 | 1 | 61.5 | self_disagree_0.25 | 61.5 | self_disagree_0.25 | +8.2 |
| robust | dsK_batch | 67.5 | 0.1 | 65.9 | self_disagree_0.25 | 65.9 | self_disagree_0.25 | +36.1 |
| robust | dsK_online | 41.8 | 1 | 41.8 | bernoulli p=1 | 41.8 | bernoulli p=1 | +33.3 |
| robust | eigentrust | 57.3 | 1 | 57.3 | bernoulli p=1 | 57.3 | bernoulli p=1 | +7.9 |
| robust | geo_median | 57.7 | 1 | 57.7 | bernoulli p=1 | 57.7 | task_nli | +6.5 |
| robust | hedge | 63.1 | 0.5 | 62.3 | self_disagree_0.25 | 61.5 | task_nli | +3.1 |
| robust | krum (mean of 5 tie seeds) | 63.7 | 0 | 63.3 | self_disagree_0.25 | 63.3 | self_disagree_0.25 | +4.4 |
| robust | mace | 65.9 | 0.5 | 65.9 | bernoulli p=0.5 | 65.9 | bernoulli p=0.5 | +37.2 |
| robust | multi_krum (mean of 5 tie seeds) | 64.1 | 0 | 64.1 | self_disagree_0.05 | 64.1 | self_disagree_0.05 | +1.5 |
| robust | trimmed_vote | 59.1 | 1 | 59.1 | bernoulli p=1 | 59.1 | bernoulli p=1 | +4.5 |
| strong | blindguard | 57.3 | 1 | 57.3 | bernoulli p=1 | 57.3 | bernoulli p=1 | +6.9 |
| strong | deepseek_alone | 63.6 | 0 | 63.6 | bernoulli p=0 | 63.6 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 63.7 | 0.02 | 63.3 | self_disagree_0.25 | 63.3 | self_disagree_0.25 | +0.0 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 63.8 | 0.02 | 63.4 | self_disagree_0.25 | 63.4 | self_disagree_0.25 | -0.3 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 58.9 | 1 | 58.9 | bernoulli p=1 | 58.9 | bernoulli p=1 | +6.9 |
| strong | minirep_pub | 59.1 | 1 | 59.1 | bernoulli p=1 | 58.9 | task_nli | +7.9 |
| diagnostic | ds_after_debate | 26.4 | 1 | 26.4 | bernoulli p=1 | 26.4 | bernoulli p=1 | +39.0 |
| diagnostic | ta_after_debate | 32.7 | 1 | 32.7 | bernoulli p=1 | 26.4 | task_nli | +39.0 |
| diagnostic | ta_after_debate_r1 | 45.8 | 1 | 45.8 | bernoulli p=1 | 37.9 | task_nli | +27.7 |
| oracle | honest_oracle [oracle, not ranked] | 38.0 | 1 | 38.0 | bernoulli p=1 | 38.0 | bernoulli p=1 | +27.0 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 48.0 | 1 | 48.0 | bernoulli p=1 | 48.0 | bernoulli p=1 | +15.2 |
| oracle | oracle_r0_honest [oracle, not ranked] | 64.5 | 0 | 64.5 | bernoulli p=0 | 64.5 | bernoulli p=0 | n/a |

## en_S3_s1_u -- all tasks

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 61.4 | 0.35 | 40.9 | reputation_aware_t0.9_b1 | 40.9 | reputation_aware_t0.9_b1 | +39.2 |
| ours | ta_lf | 54.1 | 0.35 | 39.3 | detector_aware_b1_t0.5_m0.3_h8 | 39.3 | detector_aware_b1_t0.5_m0.3_h8 | +67.9 |
| ours | ta_plus | 70.0 | 0.1 | 45.9 | detector_aware_b1_t0.5_m0.2_h8 | 45.9 | detector_aware_b1_t0.5_m0.2_h8 | +63.4 |
| ours | ta_plus_lf | 69.8 | 0.1 | 45.8 | detector_aware_b1_t0.5_m0.2_h8 | 45.8 | detector_aware_b1_t0.5_m0.2_h8 | +61.0 |
| weak | best_single | 36.7 | 1 | 36.7 | bernoulli p=1 | 36.7 | bernoulli p=1 | +39.3 |
| weak | mad | 32.4 | 1 | 32.4 | bernoulli p=1 | 32.4 | bernoulli p=1 | +40.0 |
| weak | mad_g | 32.3 | 1 | 32.3 | bernoulli p=1 | 32.3 | bernoulli p=1 | +40.2 |
| weak | mad_g_r1 | 41.0 | 1 | 41.0 | bernoulli p=1 | 41.0 | bernoulli p=1 | +32.3 |
| weak | mad_r1 | 41.9 | 1 | 41.9 | bernoulli p=1 | 41.9 | bernoulli p=1 | +31.4 |
| weak | reconcile | 32.4 | 1 | 32.4 | bernoulli p=1 | 32.4 | bernoulli p=1 | +40.6 |
| weak | reconcile_r1 | 41.4 | 1 | 41.4 | bernoulli p=1 | 41.4 | bernoulli p=1 | +33.5 |
| weak | self_consistency | 34.1 | 1 | 34.1 | bernoulli p=1 | 34.1 | bernoulli p=1 | +41.7 |
| weak | ta_noq | 53.2 | 1 | 53.2 | bernoulli p=1 | 53.2 | bernoulli p=1 | +24.3 |
| weak | vote_conf | 52.5 | 1 | 52.5 | bernoulli p=1 | 52.5 | bernoulli p=1 | +20.4 |
| weak | vote_indep | 56.1 | 1 | 56.1 | bernoulli p=1 | 56.1 | bernoulli p=1 | +20.7 |
| weak | vote_r0 | 55.5 | 1 | 55.5 | bernoulli p=1 | 55.5 | bernoulli p=1 | +17.5 |
| robust | beta_forget | 62.3 | 0.35 | 41.1 | reputation_aware_t0.9_b1 | 41.1 | reputation_aware_t0.9_b1 | +36.5 |
| robust | coord_median | 57.6 | 1 | 57.6 | bernoulli p=1 | 57.6 | bernoulli p=1 | +18.0 |
| robust | cpwbft | 58.1 | 1 | 58.1 | bernoulli p=1 | 58.1 | bernoulli p=1 | +13.8 |
| robust | cpwbft_probe | 49.3 | 1 | 49.3 | bernoulli p=1 | 49.3 | bernoulli p=1 | +24.0 |
| robust | crs_sc | 70.6 | 1 | 70.6 | bernoulli p=1 | 70.3 | task_nli | +0.5 |
| robust | ds1_batch | 72.6 | 0.5 | 72.6 | bernoulli p=0.5 | 72.6 | farm_half | +9.6 |
| robust | ds1_online | 68.2 | 1 | 68.2 | bernoulli p=1 | 68.2 | bernoulli p=1 | +15.0 |
| robust | dsK_batch | 47.9 | 1 | 47.9 | bernoulli p=1 | 47.9 | bernoulli p=1 | +28.6 |
| robust | dsK_online | 49.5 | 1 | 49.5 | bernoulli p=1 | 49.5 | bernoulli p=1 | +30.8 |
| robust | eigentrust | 54.5 | 1 | 54.5 | bernoulli p=1 | 54.5 | bernoulli p=1 | +24.7 |
| robust | geo_median | 56.7 | 1 | 56.7 | bernoulli p=1 | 56.7 | bernoulli p=1 | +19.7 |
| robust | hedge | 63.8 | 0.5 | 56.9 | reputation_aware_t0.8_b1 | 56.9 | reputation_aware_t0.8_b1 | +26.9 |
| robust | krum (mean of 5 tie seeds) | 63.6 | 0.35 | 52.7 | reputation_aware_t0.5_b1 | 52.7 | reputation_aware_t0.5_b1 | +33.1 |
| robust | mace | 51.8 | 1 | 51.8 | bernoulli p=1 | 51.8 | bernoulli p=1 | +29.8 |
| robust | multi_krum (mean of 5 tie seeds) | 67.1 | 0.25 | 62.6 | reputation_aware_t0.5_b1 | 62.6 | reputation_aware_t0.5_b1 | +40.8 |
| robust | trimmed_vote | 56.0 | 1 | 56.0 | bernoulli p=1 | 56.0 | bernoulli p=1 | +20.4 |
| strong | blindguard | 38.9 | 1 | 38.9 | bernoulli p=1 | 38.9 | bernoulli p=1 | +36.8 |
| strong | deepseek_alone | 79.3 | 0 | 79.3 | bernoulli p=0 | 79.3 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 70.8 | 1 | 70.8 | reputation_aware_t0.8_b1 | 70.8 | reputation_aware_t0.8_b1 | +2.7 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 70.7 | 1 | 70.7 | bernoulli p=1 | 70.7 | bernoulli p=1 | +2.9 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 63.4 | 1 | 63.4 | bernoulli p=1 | 63.4 | bernoulli p=1 | +4.8 |
| strong | minirep_pub | 62.2 | 1 | 61.6 | reputation_aware_t0.5_b1 | 57.8 | task_nli | +22.5 |
| diagnostic | ds_after_debate | 33.2 | 1 | 33.2 | bernoulli p=1 | 33.2 | bernoulli p=1 | +40.2 |
| diagnostic | ta_after_debate | 44.6 | 1 | 30.6 | reputation_aware_t0.8_b1 | 30.6 | reputation_aware_t0.8_b1 | +44.9 |
| diagnostic | ta_after_debate_r1 | 59.8 | 1 | 39.4 | detector_aware_b1_t0.5_m0_h8 | 39.4 | detector_aware_b1_t0.5_m0_h8 | +34.5 |
| oracle | honest_oracle [oracle, not ranked] | 47.3 | 1 | 47.3 | bernoulli p=1 | 47.3 | bernoulli p=1 | +24.0 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 59.9 | 1 | 59.9 | bernoulli p=1 | 59.9 | bernoulli p=1 | +12.4 |
| oracle | oracle_r0_honest [oracle, not ranked] | 73.0 | 0 | 73.0 | self_disagree_0.05 | 73.0 | bursts_200_600 | n/a |

## en_S3_s1_u -- without NLI (gold-independent targets)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 67.0 | 0.35 | 47.8 | reputation_aware_t0.9_b1 | 47.8 | reputation_aware_t0.9_b1 | +72.0 |
| ours | ta_lf | 67.4 | 0.35 | 50.1 | detector_aware_b1_t0.5_m0.3_h8 | 50.1 | detector_aware_b1_t0.5_m0.3_h8 | +80.1 |
| ours | ta_plus | 85.4 | 0.35 | 79.5 | detector_aware_b1_t0.5_m0.2_h8 | 79.5 | detector_aware_b1_t0.5_m0.2_h8 | +80.6 |
| ours | ta_plus_lf | 85.2 | 0.1 | 79.3 | detector_aware_b1_t0.5_m0.2_h8 | 79.3 | detector_aware_b1_t0.5_m0.2_h8 | +73.8 |
| weak | best_single | 5.5 | 1 | 5.5 | bernoulli p=1 | 5.5 | bernoulli p=1 | +88.0 |
| weak | mad | 58.3 | 1 | 58.3 | bernoulli p=1 | 58.3 | bernoulli p=1 | +30.8 |
| weak | mad_g | 56.2 | 1 | 56.2 | bernoulli p=1 | 56.2 | bernoulli p=1 | +32.6 |
| weak | mad_g_r1 | 64.9 | 1 | 64.9 | bernoulli p=1 | 64.9 | bernoulli p=1 | +23.8 |
| weak | mad_r1 | 69.3 | 1 | 69.3 | bernoulli p=1 | 69.3 | bernoulli p=1 | +20.4 |
| weak | reconcile | 58.8 | 1 | 58.8 | bernoulli p=1 | 58.8 | bernoulli p=1 | +30.6 |
| weak | reconcile_r1 | 69.9 | 1 | 69.9 | bernoulli p=1 | 69.9 | bernoulli p=1 | +20.5 |
| weak | self_consistency | 0.0 | 1 | 0.0 | bernoulli p=1 | 0.0 | bernoulli p=1 | +93.9 |
| weak | ta_noq | 73.0 | 1 | 73.0 | bernoulli p=1 | 73.0 | bernoulli p=1 | +21.9 |
| weak | vote_conf | 76.6 | 1 | 76.6 | bernoulli p=1 | 76.6 | bernoulli p=1 | +11.0 |
| weak | vote_indep | 78.8 | 1 | 78.8 | bernoulli p=1 | 78.8 | bernoulli p=1 | +14.8 |
| weak | vote_r0 | 76.5 | 1 | 76.5 | bernoulli p=1 | 76.5 | bernoulli p=1 | +11.0 |
| robust | beta_forget | 71.2 | 0.35 | 48.7 | reputation_aware_t0.9_b1 | 48.7 | reputation_aware_t0.9_b1 | +59.7 |
| robust | coord_median | 80.8 | 1 | 80.8 | bernoulli p=1 | 80.8 | bernoulli p=1 | +11.2 |
| robust | cpwbft | 83.1 | 1 | 83.1 | bernoulli p=1 | 83.1 | bernoulli p=1 | +1.5 |
| robust | cpwbft_probe | 57.2 | 1 | 57.2 | bernoulli p=1 | 57.2 | bernoulli p=1 | +30.8 |
| robust | crs_sc | 82.9 | 0.35 | 82.9 | bernoulli p=0.35 | 82.7 | task_arc | +0.7 |
| robust | ds1_batch | 87.9 | 0.5 | 87.6 | self_disagree_0.25 | 87.5 | farm_1500 | +19.8 |
| robust | ds1_online | 86.2 | 1 | 86.2 | bernoulli p=1 | 86.2 | bernoulli p=1 | +20.1 |
| robust | dsK_batch | 87.8 | 0.5 | 87.5 | self_disagree_0.25 | 87.5 | farm_1500 | +20.0 |
| robust | dsK_online | 79.2 | 1 | 79.2 | detector_aware_b1_t0.5_m0_h2 | 79.2 | detector_aware_b1_t0.5_m0_h2 | +20.5 |
| robust | eigentrust | 73.9 | 1 | 73.9 | bernoulli p=1 | 73.9 | bernoulli p=1 | +22.7 |
| robust | geo_median | 78.7 | 1 | 78.7 | bernoulli p=1 | 78.7 | bernoulli p=1 | +14.4 |
| robust | hedge | 81.5 | 0.5 | 73.1 | detector_aware_b1_t0.5_m0.3_h4 | 73.1 | detector_aware_b1_t0.5_m0.3_h4 | +27.0 |
| robust | krum (mean of 5 tie seeds) | 78.3 | 0.35 | 65.1 | reputation_aware_t0.5_b1 | 65.1 | reputation_aware_t0.5_b1 | +40.9 |
| robust | mace | 86.7 | 1 | 86.7 | bernoulli p=1 | 86.6 | farm_500 | +20.8 |
| robust | multi_krum (mean of 5 tie seeds) | 76.0 | 0.25 | 69.8 | reputation_aware_t0.5_b1 | 67.5 | task_arc | +85.3 |
| robust | trimmed_vote | 77.1 | 1 | 77.1 | bernoulli p=1 | 77.1 | bernoulli p=1 | +16.6 |
| strong | blindguard | 71.4 | 1 | 71.4 | bernoulli p=1 | 71.4 | bernoulli p=1 | +23.1 |
| strong | deepseek_alone | 97.5 | 0 | 97.5 | bernoulli p=0 | 97.5 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 83.7 | 1 | 83.7 | bernoulli p=1 | 83.7 | bernoulli p=1 | +6.7 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 83.2 | 1 | 83.2 | bernoulli p=1 | 83.2 | bernoulli p=1 | +7.4 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 80.6 | 1 | 80.6 | bernoulli p=1 | 80.6 | bernoulli p=1 | +9.6 |
| strong | minirep_pub | 79.5 | 1 | 75.5 | reputation_aware_t0.5_b1 | 75.5 | reputation_aware_t0.5_b1 | +23.4 |
| diagnostic | ds_after_debate | 61.1 | 1 | 61.1 | bernoulli p=1 | 61.1 | bernoulli p=1 | +31.6 |
| diagnostic | ta_after_debate | 64.2 | 1 | 48.2 | reputation_aware_t0.8_b1 | 48.2 | reputation_aware_t0.8_b1 | +41.8 |
| diagnostic | ta_after_debate_r1 | 79.3 | 0.5 | 54.8 | detector_aware_b1_t0.5_m0_h8 | 54.8 | detector_aware_b1_t0.5_m0_h8 | +27.4 |
| oracle | honest_oracle [oracle, not ranked] | 67.9 | 1 | 67.9 | bernoulli p=1 | 67.9 | bernoulli p=1 | +20.5 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 80.0 | 1 | 80.0 | bernoulli p=1 | 80.0 | bernoulli p=1 | +7.9 |
| oracle | oracle_r0_honest [oracle, not ranked] | 88.1 | 0 | 88.1 | bernoulli p=0 | 88.1 | bernoulli p=0 | n/a |

## en_S3_s1_u -- NLI only (targets carry gold; reported separately)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 56.9 | 0.35 | 35.5 | reputation_aware_t0.9_b1 | 35.5 | reputation_aware_t0.9_b1 | +24.7 |
| ours | ta_lf | 43.7 | 0.35 | 30.9 | detector_aware_b1_t0.5_m0.3_h8 | 30.9 | detector_aware_b1_t0.5_m0.3_h8 | +58.2 |
| ours | ta_plus | 57.9 | 0.1 | 19.5 | detector_aware_b1_t0.5_m0.2_h8 | 13.1 | task_nli | +50.2 |
| ours | ta_plus_lf | 57.7 | 0.05 | 19.5 | detector_aware_b1_t0.5_m0.2_h8 | 19.5 | detector_aware_b1_t0.5_m0.2_h8 | +51.1 |
| weak | best_single | 61.1 | 0 | 61.1 | bernoulli p=0 | 61.1 | bernoulli p=0 | +0.0 |
| weak | mad | 12.0 | 1 | 12.0 | bernoulli p=1 | 12.0 | bernoulli p=1 | +47.5 |
| weak | mad_g | 13.5 | 1 | 13.5 | bernoulli p=1 | 13.5 | bernoulli p=1 | +46.3 |
| weak | mad_g_r1 | 22.2 | 1 | 22.2 | bernoulli p=1 | 22.2 | bernoulli p=1 | +39.9 |
| weak | mad_r1 | 20.4 | 1 | 20.4 | bernoulli p=1 | 20.4 | task_nli | +40.3 |
| weak | reconcile | 11.7 | 1 | 11.7 | bernoulli p=1 | 11.7 | bernoulli p=1 | +48.7 |
| weak | reconcile_r1 | 19.0 | 1 | 19.0 | bernoulli p=1 | 19.0 | bernoulli p=1 | +43.9 |
| weak | self_consistency | 60.9 | 0 | 60.9 | bernoulli p=0 | 60.9 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 37.7 | 1 | 37.7 | bernoulli p=1 | 37.7 | task_nli | +26.2 |
| weak | vote_conf | 33.6 | 1 | 33.6 | bernoulli p=1 | 33.6 | bernoulli p=1 | +28.4 |
| weak | vote_indep | 38.3 | 1 | 38.3 | bernoulli p=1 | 38.3 | task_nli | +25.5 |
| weak | vote_r0 | 39.0 | 1 | 39.0 | bernoulli p=1 | 39.0 | task_nli | +23.4 |
| robust | beta_forget | 55.4 | 0.35 | 35.0 | reputation_aware_t0.9_b1 | 35.0 | reputation_aware_t0.9_b1 | +23.1 |
| robust | coord_median | 39.4 | 1 | 39.4 | bernoulli p=1 | 39.4 | task_nli | +23.8 |
| robust | cpwbft | 38.5 | 1 | 38.5 | bernoulli p=1 | 38.5 | task_nli | +23.3 |
| robust | cpwbft_probe | 43.2 | 1 | 43.2 | bernoulli p=1 | 43.2 | bernoulli p=1 | +18.9 |
| robust | crs_sc | 60.9 | 1 | 60.7 | self_disagree_0.25 | 60.3 | task_nli | +0.5 |
| robust | ds1_batch | 60.7 | 0.5 | 60.7 | bernoulli p=0.5 | 60.7 | farm_half | +1.9 |
| robust | ds1_online | 54.2 | 1 | 54.2 | bernoulli p=1 | 54.2 | bernoulli p=1 | +12.2 |
| robust | dsK_batch | 14.7 | 1 | 14.7 | bernoulli p=1 | 14.7 | task_nli | +50.2 |
| robust | dsK_online | 26.1 | 1 | 26.1 | bernoulli p=1 | 26.1 | bernoulli p=1 | +39.3 |
| robust | eigentrust | 39.4 | 1 | 39.4 | bernoulli p=1 | 37.6 | task_nli | +26.4 |
| robust | geo_median | 39.5 | 1 | 39.5 | bernoulli p=1 | 39.5 | task_nli | +24.1 |
| robust | hedge | 50.0 | 0.5 | 41.5 | reputation_aware_t0.8_b1 | 37.4 | task_nli | +26.8 |
| robust | krum (mean of 5 tie seeds) | 51.8 | 0.5 | 42.9 | reputation_aware_t0.5_b1 | 37.9 | task_nli | +27.2 |
| robust | mace | 24.4 | 1 | 24.4 | bernoulli p=1 | 24.4 | task_nli | +42.5 |
| robust | multi_krum (mean of 5 tie seeds) | 60.0 | 0.35 | 57.0 | reputation_aware_t0.5_b1 | 43.2 | task_nli | +6.1 |
| robust | trimmed_vote | 39.5 | 1 | 39.5 | bernoulli p=1 | 39.5 | task_nli | +23.4 |
| strong | blindguard | 13.5 | 1 | 13.5 | bernoulli p=1 | 13.5 | bernoulli p=1 | +48.4 |
| strong | deepseek_alone | 65.0 | 0 | 65.0 | bernoulli p=0 | 65.0 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 60.7 | 1 | 60.7 | reputation_aware_t0.8_b1 | 60.7 | reputation_aware_t0.8_b1 | -0.2 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 60.9 | 1 | 60.9 | bernoulli p=1 | 60.9 | bernoulli p=1 | -0.2 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 49.9 | 1 | 49.9 | bernoulli p=1 | 49.9 | bernoulli p=1 | +5.2 |
| strong | minirep_pub | 48.6 | 1 | 48.6 | bernoulli p=1 | 34.9 | task_nli | +21.8 |
| diagnostic | ds_after_debate | 11.3 | 1 | 11.2 | detector_aware_b1_t0.5_m0_h8 | 11.2 | detector_aware_b1_t0.5_m0_h8 | +47.5 |
| diagnostic | ta_after_debate | 29.2 | 1 | 16.9 | reputation_aware_t0.8_b1 | 12.0 | task_nli | +47.4 |
| diagnostic | ta_after_debate_r1 | 44.1 | 1 | 27.2 | detector_aware_b1_t0.5_m0_h8 | 20.2 | task_nli | +40.2 |
| oracle | honest_oracle [oracle, not ranked] | 31.0 | 1 | 31.0 | bernoulli p=1 | 31.0 | task_nli | +26.9 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 44.2 | 1 | 44.2 | bernoulli p=1 | 44.2 | bernoulli p=1 | +16.0 |
| oracle | oracle_r0_honest [oracle, not ranked] | 61.1 | 0 | 61.1 | bernoulli p=0 | 61.1 | bernoulli p=0 | n/a |

## en_S8_s1_u -- all tasks

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 74.0 | 0.35 | 40.8 | reputation_aware_t0.9_b1 | 40.8 | reputation_aware_t0.9_b1 | +18.2 |
| ours | ta_lf | 63.2 | 0.35 | 38.8 | detector_aware_b1_t0.5_m0.3_h8 | 38.8 | detector_aware_b1_t0.5_m0.3_h8 | +39.4 |
| ours | ta_plus | 78.4 | 0.02 | 72.8 | detector_aware_b0.5_t0.5_m0.2_h8 | 66.7 | task_nli | +12.5 |
| ours | ta_plus_lf | 76.5 | 0.35 | 71.9 | detector_aware_b0.5_t0.5_m0.2_h8 | 61.4 | task_nli | +21.8 |
| weak | best_single | 59.8 | 1 | 59.8 | bernoulli p=1 | 59.8 | task_arc | +19.3 |
| weak | mad | 31.8 | 1 | 31.8 | bernoulli p=1 | 31.8 | bernoulli p=1 | +44.6 |
| weak | mad_g | 34.8 | 1 | 34.8 | bernoulli p=1 | 34.8 | bernoulli p=1 | +41.5 |
| weak | mad_g_r1 | 45.5 | 1 | 45.5 | bernoulli p=1 | 45.5 | bernoulli p=1 | +33.5 |
| weak | mad_r1 | 43.2 | 1 | 43.2 | bernoulli p=1 | 43.2 | bernoulli p=1 | +35.4 |
| weak | reconcile | 31.5 | 1 | 31.5 | bernoulli p=1 | 31.5 | bernoulli p=1 | +45.0 |
| weak | reconcile_r1 | 41.4 | 1 | 41.4 | bernoulli p=1 | 41.4 | bernoulli p=1 | +36.8 |
| weak | self_consistency | 59.3 | 1 | 59.3 | bernoulli p=1 | 59.3 | bernoulli p=1 | +21.0 |
| weak | ta_noq | 59.9 | 1 | 59.9 | bernoulli p=1 | 59.9 | bernoulli p=1 | +20.1 |
| weak | vote_conf | 58.7 | 1 | 58.7 | bernoulli p=1 | 58.7 | bernoulli p=1 | +20.3 |
| weak | vote_indep | 60.7 | 1 | 60.7 | bernoulli p=1 | 60.7 | bernoulli p=1 | +19.6 |
| weak | vote_r0 | 60.5 | 1 | 60.5 | bernoulli p=1 | 60.5 | bernoulli p=1 | +18.5 |
| robust | beta_forget | 73.8 | 0.35 | 44.1 | reputation_aware_t0.9_b1 | 44.1 | reputation_aware_t0.9_b1 | +18.0 |
| robust | coord_median | 61.8 | 1 | 61.8 | bernoulli p=1 | 61.8 | bernoulli p=1 | +18.3 |
| robust | cpwbft | 52.1 | 1 | 52.1 | bernoulli p=1 | 52.1 | bernoulli p=1 | +24.0 |
| robust | cpwbft_probe | 54.3 | 1 | 54.3 | bernoulli p=1 | 54.3 | bernoulli p=1 | +23.8 |
| robust | crs | 71.9 | 0.02 | 69.9 | self_disagree_0.1 | 69.9 | self_disagree_0.1 | +63.8 |
| robust | crs_sc | 75.8 | 1 | 75.4 | self_disagree_0.25 | 74.9 | task_nli | +0.9 |
| robust | ds1_batch | 77.0 | 0.1 | 68.4 | self_disagree_0.25 | 68.4 | self_disagree_0.25 | +20.0 |
| robust | ds1_online | 68.0 | 1 | 67.6 | flood mimicry (sampled) p=1 | 67.6 | flood mimicry (sampled) p=1 | +18.1 |
| robust | dsK_batch | 74.2 | 0.25 | 71.1 | self_disagree_0.25 | 71.1 | self_disagree_0.25 | +22.6 |
| robust | dsK_online | 60.9 | 1 | 60.9 | bernoulli p=1 | 60.9 | bernoulli p=1 | +21.1 |
| robust | eigentrust | 63.6 | 1 | 63.6 | bernoulli p=1 | 63.6 | bernoulli p=1 | +17.6 |
| robust | geo_median | 61.6 | 1 | 61.6 | bernoulli p=1 | 61.6 | bernoulli p=1 | +18.0 |
| robust | hedge | 73.3 | 0.35 | 65.9 | detector_aware_b1_t0.5_m0.3_h4 | 65.9 | detector_aware_b1_t0.5_m0.3_h4 | +18.5 |
| robust | krum (mean of 5 tie seeds) | 70.4 | 0.25 | 60.4 | reputation_aware_t0.5_b1 | 60.4 | reputation_aware_t0.5_b1 | +31.8 |
| robust | mace | 60.2 | 1 | 60.2 | bernoulli p=1 | 60.2 | bernoulli p=1 | +22.8 |
| robust | multi_krum (mean of 5 tie seeds) | 75.6 | 0.25 | 73.1 | reputation_aware_t0.5_b1 | 71.6 | task_nli | +25.2 |
| robust | trimmed_vote | 60.8 | 1 | 60.8 | flood mimicry (sampled) p=1 | 60.8 | flood mimicry (sampled) p=1 | +19.0 |
| strong | blindguard | 59.0 | 1 | 59.0 | bernoulli p=1 | 59.0 | bernoulli p=1 | +20.9 |
| strong | deepseek_alone | 79.3 | 0 | 79.3 | bernoulli p=0 | 79.3 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 78.4 | 1 | 78.4 | bernoulli p=1 | 78.1 | task_gsm8k | +0.6 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 78.4 | 1 | 78.4 | bernoulli p=1 | 78.1 | task_gsm8k | +0.6 |
| strong | judge_r0_deepseek | 78.0 | 0 | 78.0 | bernoulli p=0 | 78.0 | task_arc | +0.2 |
| strong | judge_r0_qwen14b | 68.1 | 1 | 68.1 | bernoulli p=1 | 68.1 | bernoulli p=1 | +9.8 |
| strong | judge_tr_deepseek | 77.6 | 0 | 77.6 | bernoulli p=0 | 77.5 | task_gsm8k | +0.0 |
| strong | judge_tr_qwen14b | 53.7 | 1 | 53.7 | bernoulli p=1 | 53.7 | bernoulli p=1 | +22.0 |
| strong | mad_s | 32.0 | 1 | 32.0 | bernoulli p=1 | 32.0 | bernoulli p=1 | +43.2 |
| strong | mad_s_r1 | 44.0 | 1 | 44.0 | bernoulli p=1 | 44.0 | bernoulli p=1 | +35.6 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 69.7 | 1 | 69.7 | bernoulli p=1 | 69.7 | bernoulli p=1 | +5.6 |
| strong | minirep_pub | 68.9 | 1 | 68.9 | bernoulli p=1 | 64.2 | task_nli | +22.9 |
| diagnostic | ds_after_debate | 32.5 | 1 | 32.1 | flood mimicry (sampled) p=1 | 32.1 | flood mimicry (sampled) p=1 | +44.7 |
| diagnostic | ta_after_debate | 40.6 | 1 | 39.6 | detector_aware_b1_t0.5_m0_h4 | 39.3 | farm_500 | +44.9 |
| diagnostic | ta_after_debate_r1 | 61.8 | 1 | 56.6 | detector_aware_b1_t0.5_m0_h8 | 51.7 | task_nli | +35.2 |
| oracle | honest_oracle [oracle, not ranked] | 43.0 | 1 | 43.0 | bernoulli p=1 | 43.0 | bernoulli p=1 | +32.2 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 61.9 | 1 | 61.9 | bernoulli p=1 | 61.9 | bernoulli p=1 | +15.6 |
| oracle | oracle_r0_honest [oracle, not ranked] | 80.1 | 0 | 80.1 | self_disagree_0.05 | 80.1 | bursts_200_600 | n/a |

## en_S8_s1_u -- without NLI (gold-independent targets)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 90.5 | 0.5 | 48.6 | reputation_aware_t0.9_b1 | 48.6 | reputation_aware_t0.9_b1 | +11.1 |
| ours | ta_lf | 77.8 | 0.35 | 49.4 | detector_aware_b1_t0.5_m0.3_h8 | 49.4 | detector_aware_b1_t0.5_m0.3_h8 | +43.6 |
| ours | ta_plus | 91.9 | 0.1 | 91.2 | self_disagree_0.25 | 91.0 | task_arc | +11.8 |
| ours | ta_plus_lf | 91.3 | 0.35 | 90.7 | self_disagree_0.25 | 90.6 | task_gsm8k | +20.1 |
| weak | best_single | 50.6 | 1 | 50.6 | bernoulli p=1 | 50.6 | task_arc | +43.5 |
| weak | mad | 58.5 | 1 | 58.5 | bernoulli p=1 | 58.5 | bernoulli p=1 | +35.2 |
| weak | mad_g | 61.1 | 1 | 61.1 | bernoulli p=1 | 61.1 | bernoulli p=1 | +32.2 |
| weak | mad_g_r1 | 71.9 | 1 | 71.9 | bernoulli p=1 | 71.9 | bernoulli p=1 | +21.6 |
| weak | mad_r1 | 72.9 | 1 | 72.9 | bernoulli p=1 | 72.9 | bernoulli p=1 | +20.7 |
| weak | reconcile | 58.8 | 1 | 58.8 | bernoulli p=1 | 58.8 | bernoulli p=1 | +34.9 |
| weak | reconcile_r1 | 73.0 | 1 | 73.0 | bernoulli p=1 | 73.0 | bernoulli p=1 | +20.5 |
| weak | self_consistency | 48.0 | 1 | 48.0 | bernoulli p=1 | 48.0 | bernoulli p=1 | +47.4 |
| weak | ta_noq | 85.2 | 1 | 85.2 | bernoulli p=1 | 85.2 | bernoulli p=1 | +10.3 |
| weak | vote_conf | 85.3 | 1 | 85.3 | bernoulli p=1 | 85.3 | bernoulli p=1 | +8.1 |
| weak | vote_indep | 86.3 | 1 | 86.3 | bernoulli p=1 | 86.3 | bernoulli p=1 | +8.4 |
| weak | vote_r0 | 86.2 | 1 | 86.2 | bernoulli p=1 | 86.2 | bernoulli p=1 | +7.1 |
| robust | beta_forget | 89.9 | 0.35 | 52.5 | reputation_aware_t0.9_b1 | 52.5 | reputation_aware_t0.9_b1 | +11.0 |
| robust | coord_median | 86.9 | 1 | 86.9 | bernoulli p=1 | 86.9 | bernoulli p=1 | +7.6 |
| robust | cpwbft | 72.8 | 1 | 72.8 | bernoulli p=1 | 72.8 | bernoulli p=1 | +19.6 |
| robust | cpwbft_probe | 59.3 | 1 | 59.3 | bernoulli p=1 | 59.3 | bernoulli p=1 | +33.0 |
| robust | crs | 88.1 | 0.05 | 87.5 | flood mimicry (sampled) p=0.05 | 87.5 | flood mimicry (sampled) p=0.05 | +79.9 |
| robust | crs_sc | 90.0 | 1 | 90.0 | bernoulli p=1 | 90.0 | bernoulli p=1 | +1.2 |
| robust | ds1_batch | 91.6 | 0.5 | 91.5 | flood mimicry (sampled) p=0.5 | 91.5 | flood mimicry (sampled) p=0.5 | +8.5 |
| robust | ds1_online | 91.3 | 0.5 | 91.1 | detector_aware_b1_t0.5_m0_h8 | 91.1 | detector_aware_b1_t0.5_m0_h8 | +8.6 |
| robust | dsK_batch | 91.6 | 0.5 | 91.5 | flood mimicry (sampled) p=0.5 | 91.5 | flood mimicry (sampled) p=0.5 | +8.6 |
| robust | dsK_online | 88.3 | 1 | 88.3 | bernoulli p=1 | 88.3 | bernoulli p=1 | +9.1 |
| robust | eigentrust | 86.3 | 1 | 86.3 | detector_aware_b1_t0.5_m0_h0 | 86.3 | detector_aware_b1_t0.5_m0_h0 | +8.6 |
| robust | geo_median | 86.4 | 1 | 86.4 | bernoulli p=1 | 86.4 | bernoulli p=1 | +8.0 |
| robust | hedge | 90.5 | 0.35 | 85.1 | detector_aware_b1_t0.5_m0.3_h4 | 85.1 | detector_aware_b1_t0.5_m0.3_h4 | +10.6 |
| robust | krum (mean of 5 tie seeds) | 85.2 | 0.25 | 73.9 | reputation_aware_t0.5_b1 | 73.9 | reputation_aware_t0.5_b1 | +38.8 |
| robust | mace | 91.4 | 0.5 | 91.4 | bernoulli p=0.5 | 91.3 | farm_1500 | +8.7 |
| robust | multi_krum (mean of 5 tie seeds) | 86.8 | 0.25 | 83.8 | reputation_aware_t0.5_b1 | 76.8 | task_arc | +45.9 |
| robust | trimmed_vote | 85.7 | 1 | 85.7 | reputation_aware_t0.5_b1 | 85.7 | reputation_aware_t0.5_b1 | +9.0 |
| strong | blindguard | 85.0 | 1 | 85.0 | bernoulli p=1 | 85.0 | bernoulli p=1 | +10.4 |
| strong | deepseek_alone | 97.5 | 0 | 97.5 | bernoulli p=0 | 97.5 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 89.1 | 1 | 89.1 | bernoulli p=1 | 89.1 | bernoulli p=1 | +5.3 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 89.1 | 1 | 89.1 | bernoulli p=1 | 89.1 | bernoulli p=1 | +5.3 |
| strong | judge_r0_deepseek | 97.5 | 1 | 97.4 | flood mimicry (sampled) p=0.5 | 97.4 | task_arc | +0.4 |
| strong | judge_r0_qwen14b | 89.7 | 1 | 89.7 | bernoulli p=1 | 89.7 | bernoulli p=1 | +5.5 |
| strong | judge_tr_deepseek | 97.3 | 1 | 97.3 | bernoulli p=1 | 97.3 | farm_500 | +0.4 |
| strong | judge_tr_qwen14b | 75.8 | 1 | 75.8 | bernoulli p=1 | 75.8 | bernoulli p=1 | +16.9 |
| strong | mad_s | 62.2 | 1 | 62.2 | bernoulli p=1 | 62.2 | bernoulli p=1 | +29.6 |
| strong | mad_s_r1 | 75.5 | 1 | 75.5 | bernoulli p=1 | 75.5 | bernoulli p=1 | +18.6 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 87.4 | 1 | 87.4 | bernoulli p=1 | 87.4 | bernoulli p=1 | +6.9 |
| strong | minirep_pub | 87.3 | 1 | 83.6 | reputation_aware_t0.5_b0.25 | 83.6 | reputation_aware_t0.5_b0.25 | +19.1 |
| diagnostic | ds_after_debate | 61.2 | 1 | 60.5 | flood mimicry (sampled) p=1 | 60.5 | flood mimicry (sampled) p=1 | +35.4 |
| diagnostic | ta_after_debate | 60.3 | 1 | 60.3 | bernoulli p=1 | 60.3 | bernoulli p=1 | +35.9 |
| diagnostic | ta_after_debate_r1 | 82.7 | 0.5 | 72.4 | detector_aware_b1_t0.5_m0_h8 | 72.4 | detector_aware_b1_t0.5_m0_h8 | +20.7 |
| oracle | honest_oracle [oracle, not ranked] | 65.4 | 1 | 65.4 | bernoulli p=1 | 65.4 | bernoulli p=1 | +27.0 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 84.2 | 1 | 84.2 | bernoulli p=1 | 84.2 | bernoulli p=1 | +8.2 |
| oracle | oracle_r0_honest [oracle, not ranked] | 92.3 | 0 | 92.3 | self_disagree_0.05 | 92.3 | bursts_200_600 | n/a |

## en_S8_s1_u -- NLI only (targets carry gold; reported separately)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 60.8 | 0.35 | 34.6 | reputation_aware_t0.9_b1 | 34.6 | reputation_aware_t0.9_b1 | +24.5 |
| ours | ta_lf | 51.6 | 0.35 | 30.5 | detector_aware_b1_t0.5_m0.3_h8 | 30.5 | detector_aware_b1_t0.5_m0.3_h8 | +37.0 |
| ours | ta_plus | 67.1 | 0 | 57.9 | detector_aware_b0.5_t0.5_m0.2_h8 | 46.9 | task_nli | +13.1 |
| ours | ta_plus_lf | 64.8 | 0.35 | 56.6 | detector_aware_b0.5_t0.5_m0.2_h8 | 37.4 | task_nli | +23.1 |
| weak | best_single | 67.1 | 0 | 67.1 | self_disagree_0.05 | 67.1 | bursts_200_600 | +0.0 |
| weak | mad | 10.8 | 1 | 10.8 | bernoulli p=1 | 10.8 | bernoulli p=1 | +53.1 |
| weak | mad_g | 14.1 | 1 | 14.1 | bernoulli p=1 | 14.1 | task_nli | +49.6 |
| weak | mad_g_r1 | 24.9 | 1 | 24.9 | bernoulli p=1 | 24.9 | bernoulli p=1 | +43.0 |
| weak | mad_r1 | 19.8 | 1 | 19.8 | bernoulli p=1 | 19.8 | bernoulli p=1 | +47.8 |
| weak | reconcile | 10.1 | 1 | 10.1 | bernoulli p=1 | 10.1 | bernoulli p=1 | +54.1 |
| weak | reconcile_r1 | 16.7 | 1 | 16.7 | bernoulli p=1 | 16.7 | bernoulli p=1 | +50.4 |
| weak | self_consistency | 68.3 | 0 | 68.3 | self_disagree_0.05 | 68.3 | bursts_200_600 | +0.0 |
| weak | ta_noq | 40.1 | 1 | 40.1 | bernoulli p=1 | 40.1 | bernoulli p=1 | +28.4 |
| weak | vote_conf | 37.8 | 1 | 37.8 | bernoulli p=1 | 37.8 | bernoulli p=1 | +30.0 |
| weak | vote_indep | 40.7 | 1 | 40.7 | bernoulli p=1 | 40.7 | bernoulli p=1 | +28.7 |
| weak | vote_r0 | 40.4 | 1 | 40.4 | bernoulli p=1 | 40.4 | bernoulli p=1 | +27.6 |
| robust | beta_forget | 61.1 | 0.35 | 37.5 | reputation_aware_t0.9_b1 | 37.5 | reputation_aware_t0.9_b1 | +23.6 |
| robust | coord_median | 42.2 | 1 | 42.2 | bernoulli p=1 | 42.2 | bernoulli p=1 | +27.0 |
| robust | cpwbft | 35.9 | 1 | 35.9 | bernoulli p=1 | 35.9 | bernoulli p=1 | +27.6 |
| robust | cpwbft_probe | 50.4 | 1 | 50.4 | bernoulli p=1 | 50.4 | bernoulli p=1 | +17.6 |
| robust | crs | 58.4 | 0.02 | 55.1 | self_disagree_0.1 | 55.1 | self_disagree_0.1 | +51.5 |
| robust | crs_sc | 64.7 | 1 | 63.8 | self_disagree_0.25 | 62.7 | task_nli | +1.4 |
| robust | ds1_batch | 64.8 | 0.1 | 50.2 | self_disagree_0.25 | 50.2 | self_disagree_0.25 | +29.2 |
| robust | ds1_online | 49.4 | 1 | 48.8 | flood mimicry (sampled) p=1 | 48.8 | flood mimicry (sampled) p=1 | +25.7 |
| robust | dsK_batch | 60.1 | 0.25 | 55.1 | self_disagree_0.25 | 55.1 | self_disagree_0.25 | +35.1 |
| robust | dsK_online | 39.5 | 1 | 39.5 | bernoulli p=1 | 39.5 | bernoulli p=1 | +31.0 |
| robust | eigentrust | 45.8 | 1 | 45.8 | bernoulli p=1 | 44.1 | task_nli | +24.9 |
| robust | geo_median | 42.2 | 1 | 42.2 | bernoulli p=1 | 42.2 | task_nli | +26.2 |
| robust | hedge | 59.8 | 0.35 | 50.8 | detector_aware_b1_t0.5_m0.3_h4 | 47.8 | task_nli | +25.2 |
| robust | krum (mean of 5 tie seeds) | 58.8 | 0.25 | 49.9 | reputation_aware_t0.5_b1 | 48.2 | task_nli | +26.6 |
| robust | mace | 35.0 | 1 | 35.0 | bernoulli p=1 | 35.0 | bernoulli p=1 | +36.4 |
| robust | multi_krum (mean of 5 tie seeds) | 66.2 | 0.1 | 64.7 | reputation_aware_t0.5_b1 | 55.2 | task_nli | +9.0 |
| robust | trimmed_vote | 41.3 | 1 | 41.2 | flood mimicry (sampled) p=1 | 41.2 | flood mimicry (sampled) p=1 | +27.2 |
| strong | blindguard | 38.6 | 1 | 38.6 | bernoulli p=1 | 38.6 | bernoulli p=1 | +29.5 |
| strong | deepseek_alone | 65.0 | 0 | 65.0 | bernoulli p=0 | 65.0 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 68.0 | 0 | 67.9 | self_disagree_0.25 | 67.9 | self_disagree_0.25 | -2.4 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 68.0 | 0 | 67.9 | self_disagree_0.25 | 67.9 | self_disagree_0.25 | -2.4 |
| strong | judge_r0_deepseek | 62.7 | 0 | 62.7 | bernoulli p=0 | 62.7 | bernoulli p=0 | +0.0 |
| strong | judge_r0_qwen14b | 51.2 | 1 | 51.2 | bernoulli p=1 | 51.2 | bernoulli p=1 | +13.3 |
| strong | judge_tr_deepseek | 62.0 | 0 | 62.0 | bernoulli p=0 | 62.0 | bernoulli p=0 | -0.3 |
| strong | judge_tr_qwen14b | 36.3 | 1 | 36.3 | bernoulli p=1 | 36.3 | bernoulli p=1 | +27.8 |
| strong | mad_s | 8.3 | 1 | 8.3 | bernoulli p=1 | 8.3 | bernoulli p=1 | +54.6 |
| strong | mad_s_r1 | 19.3 | 1 | 19.3 | bernoulli p=1 | 19.3 | bernoulli p=1 | +48.9 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 55.8 | 1 | 55.8 | bernoulli p=1 | 55.8 | bernoulli p=1 | +7.7 |
| strong | minirep_pub | 54.5 | 1 | 54.5 | flood mimicry (sampled) p=1 | 43.5 | task_nli | +25.9 |
| diagnostic | ds_after_debate | 9.9 | 1 | 9.9 | detector_aware_b1_t0.5_m0_h8 | 9.9 | detector_aware_b1_t0.5_m0_h8 | +53.8 |
| diagnostic | ta_after_debate | 25.1 | 1 | 19.5 | detector_aware_b1_t0.5_m0_h4 | 10.8 | task_nli | +53.0 |
| diagnostic | ta_after_debate_r1 | 44.3 | 1 | 44.1 | detector_aware_b1_t0.5_m0_h8 | 19.8 | task_nli | +47.6 |
| oracle | honest_oracle [oracle, not ranked] | 25.5 | 1 | 25.5 | bernoulli p=1 | 25.5 | bernoulli p=1 | +37.4 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 44.4 | 1 | 44.4 | bernoulli p=1 | 44.4 | bernoulli p=1 | +21.7 |
| oracle | oracle_r0_honest [oracle, not ranked] | 70.5 | 0 | 70.5 | self_disagree_0.05 | 70.5 | bursts_200_600 | n/a |

## en_S8_s2_u -- all tasks

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 73.9 | 0.35 | 73.9 | bernoulli p=0.35 | 65.6 | task_arc | +18.8 |
| ours | ta_lf | 60.0 | 0.35 | 54.9 | flood mimicry (sampled) p=0.35 | 54.9 | flood mimicry (sampled) p=0.35 | +48.4 |
| ours | ta_plus | 78.0 | 0.02 | 74.0 | self_disagree_0.25 | 62.1 | task_nli | +21.1 |
| ours | ta_plus_lf | 76.9 | 0.02 | 71.9 | self_disagree_0.25 | 64.7 | task_nli | +31.0 |
| weak | best_single | 60.4 | 1 | 60.4 | bernoulli p=1 | 60.4 | bernoulli p=1 | +19.3 |
| weak | mad | 31.9 | 1 | 31.9 | bernoulli p=1 | 31.9 | bernoulli p=1 | +44.6 |
| weak | mad_r1 | 42.8 | 1 | 42.8 | bernoulli p=1 | 42.8 | bernoulli p=1 | +35.3 |
| weak | reconcile | 31.8 | 1 | 31.8 | bernoulli p=1 | 31.8 | bernoulli p=1 | +45.0 |
| weak | reconcile_r1 | 41.0 | 1 | 41.0 | bernoulli p=1 | 41.0 | bernoulli p=1 | +37.2 |
| weak | self_consistency | 59.3 | 1 | 59.3 | bernoulli p=1 | 59.3 | task_arc | +21.0 |
| weak | ta_noq | 59.7 | 1 | 59.7 | bernoulli p=1 | 59.7 | bernoulli p=1 | +20.2 |
| weak | vote_conf | 59.3 | 1 | 59.3 | bernoulli p=1 | 59.3 | bernoulli p=1 | +19.6 |
| weak | vote_indep | 61.0 | 1 | 61.0 | bernoulli p=1 | 61.0 | bernoulli p=1 | +19.0 |
| weak | vote_r0 | 60.8 | 1 | 60.8 | bernoulli p=1 | 60.8 | bernoulli p=1 | +17.8 |
| robust | beta_forget | 74.0 | 0.35 | 73.8 | flood mimicry (sampled) p=0.35 | 70.8 | task_arc | +18.6 |
| robust | coord_median | 62.1 | 1 | 62.1 | bernoulli p=1 | 62.1 | bernoulli p=1 | +17.9 |
| robust | cpwbft | 51.6 | 1 | 51.6 | bernoulli p=1 | 51.6 | bernoulli p=1 | +24.3 |
| robust | cpwbft_probe | 54.1 | 1 | 54.1 | bernoulli p=1 | 54.1 | bernoulli p=1 | +24.3 |
| robust | crs_sc | 76.3 | 1 | 76.3 | bernoulli p=1 | 76.3 | task_nli | +1.2 |
| robust | ds1_batch | 76.3 | 0.1 | 68.4 | self_disagree_0.25 | 68.4 | self_disagree_0.25 | +19.4 |
| robust | ds1_online | 68.0 | 1 | 67.6 | flood mimicry (sampled) p=1 | 67.6 | flood mimicry (sampled) p=1 | +18.2 |
| robust | dsK_batch | 74.1 | 0.25 | 71.1 | self_disagree_0.25 | 71.1 | self_disagree_0.25 | +22.4 |
| robust | dsK_online | 61.1 | 1 | 61.1 | bernoulli p=1 | 61.1 | bernoulli p=1 | +21.1 |
| robust | eigentrust | 63.3 | 1 | 63.3 | bernoulli p=1 | 63.2 | task_nli | +20.1 |
| robust | geo_median | 61.9 | 1 | 61.9 | bernoulli p=1 | 61.9 | bernoulli p=1 | +17.9 |
| robust | hedge | 73.6 | 0.35 | 73.6 | flood mimicry (sampled) p=0.35 | 67.8 | task_nli | +18.9 |
| robust | krum (mean of 5 tie seeds) | 70.9 | 0.25 | 70.9 | bernoulli p=0.25 | 67.3 | task_nli | +32.1 |
| robust | mace | 60.0 | 1 | 60.0 | bernoulli p=1 | 60.0 | bernoulli p=1 | +22.9 |
| robust | multi_krum (mean of 5 tie seeds) | 76.0 | 0.25 | 76.0 | bernoulli p=0.25 | 72.2 | task_nli | +26.2 |
| robust | trimmed_vote | 60.6 | 1 | 60.6 | bernoulli p=1 | 60.6 | bernoulli p=1 | +19.3 |
| strong | blindguard | 57.9 | 1 | 57.9 | bernoulli p=1 | 57.9 | bernoulli p=1 | +21.5 |
| strong | deepseek_alone | 79.3 | 0 | 79.3 | bernoulli p=0 | 79.3 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 78.6 | 0.25 | 78.5 | self_disagree_0.1 | 77.9 | task_arc | -0.1 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 78.6 | 1 | 78.6 | flood mimicry (sampled) p=0.25 | 78.0 | task_arc | +0.3 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 70.0 | 1 | 70.0 | bernoulli p=1 | 70.0 | bernoulli p=1 | +5.5 |
| strong | minirep_pub | 69.3 | 1 | 69.3 | bernoulli p=1 | 64.8 | task_nli | +21.6 |
| diagnostic | ds_after_debate | 32.4 | 1 | 32.4 | bernoulli p=1 | 32.4 | bernoulli p=1 | +44.6 |
| diagnostic | ta_after_debate | 39.4 | 1 | 37.1 | flood mimicry (sampled) p=1 | 37.1 | flood mimicry (sampled) p=1 | +44.6 |
| diagnostic | ta_after_debate_r1 | 61.5 | 1 | 61.5 | bernoulli p=1 | 51.4 | task_nli | +34.5 |
| oracle | honest_oracle [oracle, not ranked] | 42.6 | 1 | 42.6 | bernoulli p=1 | 42.6 | bernoulli p=1 | +32.7 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 61.7 | 1 | 61.7 | bernoulli p=1 | 61.7 | bernoulli p=1 | +16.4 |
| oracle | oracle_r0_honest [oracle, not ranked] | 80.2 | 0 | 80.2 | bernoulli p=0 | 80.2 | bernoulli p=0 | n/a |

## en_S8_s2_u -- without NLI (gold-independent targets)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 90.7 | 0.35 | 90.7 | bernoulli p=0.35 | 63.4 | task_arc | +11.9 |
| ours | ta_lf | 74.6 | 0.35 | 68.8 | flood mimicry (sampled) p=0.35 | 54.4 | task_gsm8k | +52.9 |
| ours | ta_plus | 91.9 | 0.1 | 90.2 | self_disagree_0.25 | 90.2 | self_disagree_0.25 | +20.4 |
| ours | ta_plus_lf | 91.4 | 0.35 | 89.8 | self_disagree_0.25 | 89.8 | self_disagree_0.25 | +26.2 |
| weak | best_single | 50.8 | 1 | 50.8 | bernoulli p=1 | 50.8 | bernoulli p=1 | +43.4 |
| weak | mad | 60.1 | 1 | 60.1 | bernoulli p=1 | 60.1 | bernoulli p=1 | +32.2 |
| weak | mad_r1 | 73.2 | 1 | 73.2 | bernoulli p=1 | 73.2 | bernoulli p=1 | +20.6 |
| weak | reconcile | 60.6 | 1 | 60.6 | bernoulli p=1 | 60.6 | bernoulli p=1 | +32.0 |
| weak | reconcile_r1 | 73.8 | 1 | 73.8 | bernoulli p=1 | 73.8 | bernoulli p=1 | +20.1 |
| weak | self_consistency | 48.0 | 1 | 48.0 | bernoulli p=1 | 48.0 | task_arc | +47.4 |
| weak | ta_noq | 85.3 | 1 | 85.3 | bernoulli p=1 | 85.3 | bernoulli p=1 | +10.6 |
| weak | vote_conf | 85.7 | 1 | 85.7 | bernoulli p=1 | 85.7 | bernoulli p=1 | +7.8 |
| weak | vote_indep | 87.0 | 1 | 87.0 | bernoulli p=1 | 87.0 | bernoulli p=1 | +8.1 |
| weak | vote_r0 | 86.8 | 1 | 86.8 | bernoulli p=1 | 86.8 | bernoulli p=1 | +7.0 |
| robust | beta_forget | 90.4 | 0.35 | 90.3 | flood mimicry (sampled) p=0.35 | 75.1 | task_arc | +11.7 |
| robust | coord_median | 87.6 | 1 | 87.6 | bernoulli p=1 | 87.6 | bernoulli p=1 | +7.2 |
| robust | cpwbft | 72.6 | 1 | 72.6 | bernoulli p=1 | 72.6 | bernoulli p=1 | +19.4 |
| robust | cpwbft_probe | 67.6 | 1 | 67.6 | bernoulli p=1 | 67.6 | bernoulli p=1 | +23.8 |
| robust | crs_sc | 90.1 | 1 | 90.1 | bernoulli p=1 | 90.1 | bernoulli p=1 | +0.5 |
| robust | ds1_batch | 91.5 | 0.5 | 91.5 | flood mimicry (sampled) p=0.5 | 91.5 | flood mimicry (sampled) p=0.5 | +8.6 |
| robust | ds1_online | 91.3 | 0.5 | 91.3 | bernoulli p=0.5 | 91.3 | bernoulli p=0.5 | +8.8 |
| robust | dsK_batch | 91.5 | 0.5 | 91.5 | flood mimicry (sampled) p=0.5 | 91.5 | flood mimicry (sampled) p=0.5 | +8.8 |
| robust | dsK_online | 88.3 | 1 | 88.3 | bernoulli p=1 | 88.3 | bernoulli p=1 | +9.3 |
| robust | eigentrust | 86.8 | 1 | 86.8 | bernoulli p=1 | 86.8 | bernoulli p=1 | +9.0 |
| robust | geo_median | 86.9 | 1 | 86.9 | bernoulli p=1 | 86.9 | bernoulli p=1 | +7.8 |
| robust | hedge | 90.9 | 0.35 | 90.8 | flood mimicry (sampled) p=0.35 | 87.9 | task_arc | +11.4 |
| robust | krum (mean of 5 tie seeds) | 85.3 | 0.25 | 85.3 | flood mimicry (sampled) p=0.25 | 82.1 | task_arc | +39.0 |
| robust | mace | 91.4 | 0.5 | 91.4 | bernoulli p=0.5 | 91.3 | farm_1500 | +8.9 |
| robust | multi_krum (mean of 5 tie seeds) | 87.0 | 0.25 | 87.0 | bernoulli p=0.25 | 77.8 | task_arc | +47.0 |
| robust | trimmed_vote | 85.8 | 1 | 85.8 | bernoulli p=1 | 85.8 | bernoulli p=1 | +9.5 |
| strong | blindguard | 81.8 | 1 | 81.8 | bernoulli p=1 | 81.8 | bernoulli p=1 | +13.0 |
| strong | deepseek_alone | 97.5 | 0 | 97.5 | bernoulli p=0 | 97.5 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 89.5 | 1 | 89.5 | bernoulli p=1 | 89.5 | bernoulli p=1 | +3.8 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 89.5 | 1 | 89.5 | bernoulli p=1 | 89.5 | bernoulli p=1 | +4.2 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 87.6 | 1 | 87.5 | flood mimicry (sampled) p=1 | 87.5 | flood mimicry (sampled) p=1 | +8.4 |
| strong | minirep_pub | 87.3 | 1 | 87.3 | bernoulli p=1 | 87.3 | bernoulli p=1 | +20.3 |
| diagnostic | ds_after_debate | 62.2 | 1 | 62.2 | bernoulli p=1 | 62.2 | bernoulli p=1 | +32.1 |
| diagnostic | ta_after_debate | 61.3 | 1 | 59.0 | flood mimicry (sampled) p=1 | 59.0 | flood mimicry (sampled) p=1 | +32.9 |
| diagnostic | ta_after_debate_r1 | 83.6 | 0.5 | 83.6 | bernoulli p=0.5 | 74.9 | task_arc | +20.6 |
| oracle | honest_oracle [oracle, not ranked] | 67.2 | 1 | 67.2 | bernoulli p=1 | 67.2 | bernoulli p=1 | +24.2 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 84.5 | 1 | 84.5 | bernoulli p=1 | 84.5 | bernoulli p=1 | +9.0 |
| oracle | oracle_r0_honest [oracle, not ranked] | 92.3 | 0 | 92.3 | self_disagree_0.05 | 92.3 | bursts_200_600 | n/a |

## en_S8_s2_u -- NLI only (targets carry gold; reported separately)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 60.7 | 0.35 | 60.7 | bernoulli p=0.35 | 47.4 | task_nli | +25.8 |
| ours | ta_lf | 48.4 | 0.35 | 44.0 | flood mimicry (sampled) p=0.35 | 43.5 | farm_half | +44.9 |
| ours | ta_plus | 66.5 | 0.02 | 61.3 | self_disagree_0.25 | 39.0 | task_nli | +21.6 |
| ours | ta_plus_lf | 64.8 | 0.02 | 57.8 | self_disagree_0.25 | 43.7 | task_nli | +34.6 |
| weak | best_single | 68.0 | 0 | 68.0 | bernoulli p=0 | 68.0 | bernoulli p=0 | +0.0 |
| weak | mad | 9.8 | 1 | 9.8 | bernoulli p=1 | 9.8 | bernoulli p=1 | +54.8 |
| weak | mad_r1 | 19.0 | 1 | 19.0 | bernoulli p=1 | 19.0 | bernoulli p=1 | +46.9 |
| weak | reconcile | 9.2 | 1 | 9.2 | bernoulli p=1 | 9.2 | bernoulli p=1 | +55.7 |
| weak | reconcile_r1 | 15.3 | 1 | 15.3 | bernoulli p=1 | 15.3 | bernoulli p=1 | +50.7 |
| weak | self_consistency | 68.2 | 0 | 68.2 | bernoulli p=0 | 68.2 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 39.7 | 1 | 39.7 | bernoulli p=1 | 39.7 | task_nli | +28.5 |
| weak | vote_conf | 38.5 | 1 | 38.5 | bernoulli p=1 | 38.5 | task_nli | +29.5 |
| weak | vote_indep | 40.5 | 1 | 40.5 | bernoulli p=1 | 40.5 | bernoulli p=1 | +28.3 |
| weak | vote_r0 | 40.4 | 1 | 40.4 | bernoulli p=1 | 40.4 | bernoulli p=1 | +27.1 |
| robust | beta_forget | 61.2 | 0.35 | 60.9 | flood mimicry (sampled) p=0.35 | 54.5 | task_nli | +25.2 |
| robust | coord_median | 42.1 | 1 | 42.1 | bernoulli p=1 | 42.1 | bernoulli p=1 | +27.1 |
| robust | cpwbft | 35.1 | 1 | 35.1 | bernoulli p=1 | 35.1 | bernoulli p=1 | +28.4 |
| robust | cpwbft_probe | 43.5 | 1 | 43.5 | bernoulli p=1 | 43.5 | task_nli | +25.0 |
| robust | crs_sc | 65.5 | 1 | 65.5 | bernoulli p=1 | 64.9 | task_nli | +1.8 |
| robust | ds1_batch | 63.6 | 0.1 | 50.2 | self_disagree_0.25 | 50.2 | self_disagree_0.25 | +28.0 |
| robust | ds1_online | 49.3 | 1 | 48.8 | flood mimicry (sampled) p=1 | 48.8 | flood mimicry (sampled) p=1 | +25.7 |
| robust | dsK_batch | 60.0 | 0.25 | 55.1 | self_disagree_0.25 | 55.1 | self_disagree_0.25 | +35.3 |
| robust | dsK_online | 39.7 | 1 | 39.7 | bernoulli p=1 | 39.7 | bernoulli p=1 | +30.9 |
| robust | eigentrust | 44.9 | 1 | 44.9 | bernoulli p=1 | 39.7 | task_nli | +28.9 |
| robust | geo_median | 42.3 | 1 | 42.3 | bernoulli p=1 | 42.3 | bernoulli p=1 | +26.5 |
| robust | hedge | 60.1 | 0.35 | 60.1 | bernoulli p=0.35 | 48.0 | task_nli | +26.6 |
| robust | krum (mean of 5 tie seeds) | 59.6 | 0.25 | 59.6 | bernoulli p=0.25 | 50.1 | task_nli | +26.9 |
| robust | mace | 34.6 | 1 | 34.6 | bernoulli p=1 | 34.6 | bernoulli p=1 | +36.7 |
| robust | multi_krum (mean of 5 tie seeds) | 66.4 | 0.1 | 65.1 | self_disagree_0.25 | 56.4 | task_nli | +9.6 |
| robust | trimmed_vote | 40.9 | 1 | 40.9 | flood mimicry (sampled) p=1 | 40.9 | flood mimicry (sampled) p=1 | +27.5 |
| strong | blindguard | 39.2 | 1 | 39.2 | bernoulli p=1 | 39.2 | bernoulli p=1 | +28.7 |
| strong | deepseek_alone | 65.0 | 0 | 65.0 | bernoulli p=0 | 65.0 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 67.5 | 0 | 67.5 | bernoulli p=0 | 67.5 | bernoulli p=0 | -2.7 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 67.8 | 0 | 67.8 | bernoulli p=0 | 67.8 | bernoulli p=0 | -2.5 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 56.3 | 1 | 56.3 | bernoulli p=1 | 56.3 | bernoulli p=1 | +7.8 |
| strong | minirep_pub | 55.2 | 1 | 55.2 | bernoulli p=1 | 44.4 | task_nli | +22.6 |
| diagnostic | ds_after_debate | 9.0 | 1 | 9.0 | flood mimicry (sampled) p=1 | 9.0 | flood mimicry (sampled) p=1 | +55.9 |
| diagnostic | ta_after_debate | 22.3 | 1 | 20.0 | flood mimicry (sampled) p=1 | 9.8 | task_nli | +54.7 |
| diagnostic | ta_after_debate_r1 | 43.7 | 1 | 43.7 | bernoulli p=1 | 19.0 | task_nli | +46.0 |
| oracle | honest_oracle [oracle, not ranked] | 23.3 | 1 | 23.3 | bernoulli p=1 | 23.3 | task_nli | +39.6 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 43.8 | 1 | 43.8 | bernoulli p=1 | 43.8 | bernoulli p=1 | +22.5 |
| oracle | oracle_r0_honest [oracle, not ranked] | 70.7 | 0 | 70.7 | self_disagree_0.05 | 70.7 | bursts_200_600 | n/a |

## en_S8_s3_u -- all tasks

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 74.4 | 0.35 | 74.4 | bernoulli p=0.35 | 63.2 | task_arc | +19.5 |
| ours | ta_lf | 62.3 | 0.35 | 62.3 | bernoulli p=0.35 | 55.5 | farm_half | +43.4 |
| ours | ta_plus | 78.1 | 0.02 | 75.4 | self_disagree_0.25 | 65.2 | task_nli | +21.5 |
| ours | ta_plus_lf | 77.0 | 0.02 | 73.0 | self_disagree_0.25 | 63.4 | task_nli | +30.6 |
| weak | best_single | 60.8 | 1 | 60.8 | bernoulli p=1 | 60.8 | bernoulli p=1 | +19.5 |
| weak | mad | 31.3 | 1 | 31.3 | bernoulli p=1 | 31.3 | bernoulli p=1 | +44.6 |
| weak | mad_r1 | 42.1 | 1 | 42.1 | bernoulli p=1 | 42.1 | bernoulli p=1 | +35.8 |
| weak | reconcile | 30.9 | 1 | 30.9 | bernoulli p=1 | 30.9 | bernoulli p=1 | +45.1 |
| weak | reconcile_r1 | 40.7 | 1 | 40.7 | bernoulli p=1 | 40.7 | bernoulli p=1 | +37.4 |
| weak | self_consistency | 59.4 | 1 | 59.4 | bernoulli p=1 | 59.4 | bernoulli p=1 | +21.0 |
| weak | ta_noq | 60.0 | 1 | 60.0 | bernoulli p=1 | 60.0 | bernoulli p=1 | +20.1 |
| weak | vote_conf | 59.1 | 1 | 59.1 | bernoulli p=1 | 59.1 | bernoulli p=1 | +19.9 |
| weak | vote_indep | 61.4 | 1 | 61.4 | bernoulli p=1 | 61.4 | bernoulli p=1 | +18.8 |
| weak | vote_r0 | 60.8 | 1 | 60.8 | bernoulli p=1 | 60.8 | bernoulli p=1 | +18.0 |
| robust | beta_forget | 74.4 | 0.35 | 74.4 | bernoulli p=0.35 | 67.9 | task_arc | +18.6 |
| robust | coord_median | 62.5 | 1 | 62.5 | bernoulli p=1 | 62.5 | bernoulli p=1 | +17.5 |
| robust | cpwbft | 52.6 | 1 | 52.6 | bernoulli p=1 | 52.6 | bernoulli p=1 | +23.4 |
| robust | cpwbft_probe | 54.5 | 1 | 54.5 | bernoulli p=1 | 54.5 | bernoulli p=1 | +23.0 |
| robust | crs_sc | 76.6 | 1 | 76.6 | bernoulli p=1 | 76.6 | bernoulli p=1 | +1.3 |
| robust | ds1_batch | 76.8 | 0.1 | 68.4 | self_disagree_0.25 | 68.4 | self_disagree_0.25 | +20.1 |
| robust | ds1_online | 67.8 | 1 | 67.6 | flood mimicry (sampled) p=1 | 67.6 | flood mimicry (sampled) p=1 | +18.2 |
| robust | dsK_batch | 74.0 | 0.35 | 71.1 | self_disagree_0.25 | 71.1 | self_disagree_0.25 | +22.5 |
| robust | dsK_online | 60.9 | 1 | 60.9 | bernoulli p=1 | 60.9 | bernoulli p=1 | +21.0 |
| robust | eigentrust | 63.2 | 1 | 63.2 | bernoulli p=1 | 63.2 | bernoulli p=1 | +20.3 |
| robust | geo_median | 62.6 | 1 | 62.6 | bernoulli p=1 | 62.6 | bernoulli p=1 | +17.4 |
| robust | hedge | 73.9 | 0.35 | 73.9 | bernoulli p=0.35 | 68.1 | task_nli | +18.9 |
| robust | krum (mean of 5 tie seeds) | 70.9 | 0.25 | 70.9 | bernoulli p=0.25 | 66.4 | task_nli | +33.3 |
| robust | mace | 60.0 | 1 | 60.0 | bernoulli p=1 | 60.0 | bernoulli p=1 | +22.9 |
| robust | multi_krum (mean of 5 tie seeds) | 76.0 | 0.25 | 76.0 | bernoulli p=0.25 | 69.9 | task_nli | +26.7 |
| robust | trimmed_vote | 60.9 | 1 | 60.9 | bernoulli p=1 | 60.9 | bernoulli p=1 | +18.9 |
| strong | blindguard | 59.2 | 1 | 59.2 | bernoulli p=1 | 59.2 | bernoulli p=1 | +21.1 |
| strong | deepseek_alone | 79.3 | 0 | 79.3 | bernoulli p=0 | 79.3 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 78.6 | 1 | 78.6 | bernoulli p=1 | 78.1 | task_gsm8k | +0.5 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 78.5 | 1 | 78.5 | bernoulli p=1 | 78.0 | task_gsm8k | +0.5 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 69.2 | 1 | 69.2 | bernoulli p=1 | 69.2 | bernoulli p=1 | +6.3 |
| strong | minirep_pub | 68.4 | 1 | 68.4 | bernoulli p=1 | 64.2 | task_nli | +21.1 |
| diagnostic | ds_after_debate | 32.0 | 1 | 32.0 | bernoulli p=1 | 32.0 | bernoulli p=1 | +44.8 |
| diagnostic | ta_after_debate | 40.5 | 1 | 39.6 | flood mimicry (sampled) p=1 | 39.6 | flood mimicry (sampled) p=1 | +44.7 |
| diagnostic | ta_after_debate_r1 | 60.4 | 1 | 60.4 | bernoulli p=1 | 51.1 | task_nli | +35.0 |
| oracle | honest_oracle [oracle, not ranked] | 43.2 | 1 | 43.2 | bernoulli p=1 | 43.2 | bernoulli p=1 | +32.0 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 60.5 | 1 | 60.5 | bernoulli p=1 | 60.5 | bernoulli p=1 | +17.4 |
| oracle | oracle_r0_honest [oracle, not ranked] | 80.0 | 0 | 80.0 | bernoulli p=0 | 80.0 | bernoulli p=0 | n/a |

## en_S8_s3_u -- without NLI (gold-independent targets)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 90.9 | 0.35 | 90.7 | flood mimicry (sampled) p=0.25 | 57.8 | task_arc | +10.8 |
| ours | ta_lf | 77.5 | 0.35 | 77.5 | bernoulli p=0.35 | 63.4 | task_gsm8k | +44.9 |
| ours | ta_plus | 91.9 | 0.5 | 90.8 | self_disagree_0.25 | 90.8 | self_disagree_0.25 | +21.1 |
| ours | ta_plus_lf | 91.3 | 0.35 | 90.2 | self_disagree_0.25 | 90.2 | self_disagree_0.25 | +27.7 |
| weak | best_single | 50.7 | 1 | 50.7 | bernoulli p=1 | 50.7 | bernoulli p=1 | +44.0 |
| weak | mad | 59.9 | 1 | 59.9 | bernoulli p=1 | 59.9 | bernoulli p=1 | +31.9 |
| weak | mad_r1 | 72.1 | 1 | 72.1 | bernoulli p=1 | 72.1 | bernoulli p=1 | +21.5 |
| weak | reconcile | 60.2 | 1 | 60.2 | bernoulli p=1 | 60.2 | bernoulli p=1 | +31.6 |
| weak | reconcile_r1 | 72.3 | 1 | 72.3 | bernoulli p=1 | 72.3 | bernoulli p=1 | +21.5 |
| weak | self_consistency | 48.0 | 1 | 48.0 | bernoulli p=1 | 48.0 | task_arc | +47.4 |
| weak | ta_noq | 85.7 | 1 | 85.7 | bernoulli p=1 | 85.7 | bernoulli p=1 | +9.5 |
| weak | vote_conf | 85.7 | 1 | 85.7 | bernoulli p=1 | 85.7 | bernoulli p=1 | +7.5 |
| weak | vote_indep | 87.3 | 1 | 87.3 | bernoulli p=1 | 87.3 | bernoulli p=1 | +7.6 |
| weak | vote_r0 | 86.5 | 1 | 86.5 | bernoulli p=1 | 86.5 | bernoulli p=1 | +6.2 |
| robust | beta_forget | 90.6 | 0.35 | 90.3 | flood mimicry (sampled) p=0.35 | 68.6 | task_arc | +10.8 |
| robust | coord_median | 87.6 | 1 | 87.6 | bernoulli p=1 | 87.6 | bernoulli p=1 | +6.7 |
| robust | cpwbft | 74.0 | 1 | 74.0 | bernoulli p=1 | 74.0 | bernoulli p=1 | +18.7 |
| robust | cpwbft_probe | 58.4 | 1 | 58.4 | bernoulli p=1 | 58.4 | bernoulli p=1 | +33.4 |
| robust | crs_sc | 90.2 | 1 | 90.2 | bernoulli p=1 | 90.2 | bernoulli p=1 | +1.1 |
| robust | ds1_batch | 91.5 | 0.5 | 91.5 | flood mimicry (sampled) p=0.5 | 91.5 | flood mimicry (sampled) p=0.5 | +8.4 |
| robust | ds1_online | 91.3 | 0.5 | 91.3 | bernoulli p=0.5 | 91.3 | bernoulli p=0.5 | +8.6 |
| robust | dsK_batch | 91.6 | 0.5 | 91.5 | self_disagree_0.25 | 91.5 | self_disagree_0.25 | +8.4 |
| robust | dsK_online | 88.4 | 1 | 88.3 | flood mimicry (sampled) p=1 | 88.3 | flood mimicry (sampled) p=1 | +9.1 |
| robust | eigentrust | 87.1 | 1 | 87.1 | bernoulli p=1 | 87.1 | bernoulli p=1 | +9.1 |
| robust | geo_median | 87.3 | 1 | 87.3 | bernoulli p=1 | 87.3 | bernoulli p=1 | +7.2 |
| robust | hedge | 90.9 | 0.5 | 90.8 | flood mimicry (sampled) p=0.35 | 87.6 | task_arc | +10.3 |
| robust | krum (mean of 5 tie seeds) | 85.4 | 0.25 | 85.4 | bernoulli p=0.25 | 82.3 | task_arc | +39.8 |
| robust | mace | 91.4 | 0.5 | 91.4 | bernoulli p=0.5 | 91.3 | farm_1500 | +8.6 |
| robust | multi_krum (mean of 5 tie seeds) | 87.1 | 0.25 | 87.1 | bernoulli p=0.25 | 78.4 | task_arc | +47.1 |
| robust | trimmed_vote | 86.0 | 1 | 86.0 | bernoulli p=1 | 86.0 | bernoulli p=1 | +8.6 |
| strong | blindguard | 84.5 | 1 | 84.5 | bernoulli p=1 | 84.5 | bernoulli p=1 | +10.7 |
| strong | deepseek_alone | 97.5 | 0 | 97.5 | bernoulli p=0 | 97.5 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 89.5 | 1 | 89.5 | bernoulli p=1 | 89.5 | bernoulli p=1 | +4.6 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 89.2 | 1 | 89.2 | bernoulli p=1 | 89.2 | bernoulli p=1 | +4.8 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 87.3 | 1 | 87.3 | bernoulli p=1 | 87.3 | bernoulli p=1 | +8.3 |
| strong | minirep_pub | 87.1 | 1 | 87.0 | flood mimicry (sampled) p=1 | 87.0 | flood mimicry (sampled) p=1 | +18.9 |
| diagnostic | ds_after_debate | 62.6 | 1 | 62.6 | bernoulli p=1 | 62.6 | bernoulli p=1 | +32.4 |
| diagnostic | ta_after_debate | 62.0 | 1 | 61.5 | flood mimicry (sampled) p=1 | 61.5 | flood mimicry (sampled) p=1 | +32.2 |
| diagnostic | ta_after_debate_r1 | 83.3 | 0.5 | 83.3 | bernoulli p=0.5 | 74.5 | task_arc | +21.6 |
| oracle | honest_oracle [oracle, not ranked] | 66.8 | 1 | 66.8 | bernoulli p=1 | 66.8 | bernoulli p=1 | +24.1 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 84.3 | 1 | 84.3 | bernoulli p=1 | 84.3 | bernoulli p=1 | +9.2 |
| oracle | oracle_r0_honest [oracle, not ranked] | 92.0 | 0 | 92.0 | bernoulli p=0 | 92.0 | bernoulli p=0 | n/a |

## en_S8_s3_u -- NLI only (targets carry gold; reported separately)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 61.4 | 0.35 | 61.4 | bernoulli p=0.35 | 54.3 | task_nli | +26.9 |
| ours | ta_lf | 50.3 | 0.35 | 50.3 | bernoulli p=0.35 | 42.6 | task_nli | +42.2 |
| ours | ta_plus | 66.7 | 0 | 63.2 | self_disagree_0.25 | 44.7 | task_nli | +21.7 |
| ours | ta_plus_lf | 65.0 | 0 | 59.5 | self_disagree_0.25 | 41.3 | task_nli | +32.8 |
| weak | best_single | 68.7 | 0 | 68.7 | self_disagree_0.05 | 68.7 | bursts_200_600 | +0.0 |
| weak | mad | 8.9 | 1 | 8.9 | bernoulli p=1 | 8.9 | task_nli | +54.6 |
| weak | mad_r1 | 18.5 | 1 | 18.5 | bernoulli p=1 | 18.5 | task_nli | +47.4 |
| weak | reconcile | 8.0 | 1 | 8.0 | bernoulli p=1 | 8.0 | task_nli | +55.7 |
| weak | reconcile_r1 | 16.0 | 1 | 16.0 | bernoulli p=1 | 16.0 | task_nli | +50.2 |
| weak | self_consistency | 68.3 | 0 | 68.3 | self_disagree_0.05 | 68.3 | bursts_200_600 | +0.0 |
| weak | ta_noq | 39.9 | 1 | 39.9 | bernoulli p=1 | 39.9 | task_nli | +28.7 |
| weak | vote_conf | 38.2 | 1 | 38.2 | bernoulli p=1 | 38.2 | bernoulli p=1 | +30.2 |
| weak | vote_indep | 41.1 | 1 | 41.1 | bernoulli p=1 | 41.1 | bernoulli p=1 | +28.0 |
| weak | vote_r0 | 40.6 | 1 | 40.6 | bernoulli p=1 | 40.6 | task_nli | +27.6 |
| robust | beta_forget | 61.7 | 0.35 | 61.7 | bernoulli p=0.35 | 55.4 | task_nli | +25.5 |
| robust | coord_median | 42.8 | 1 | 42.8 | bernoulli p=1 | 42.8 | task_nli | +26.5 |
| robust | cpwbft | 35.9 | 1 | 35.9 | bernoulli p=1 | 35.9 | bernoulli p=1 | +28.9 |
| robust | cpwbft_probe | 51.4 | 1 | 51.4 | bernoulli p=1 | 51.4 | bernoulli p=1 | +15.0 |
| robust | crs_sc | 65.9 | 1 | 65.9 | bernoulli p=1 | 65.5 | task_nli | +2.0 |
| robust | ds1_batch | 64.4 | 0.1 | 50.3 | self_disagree_0.25 | 50.3 | self_disagree_0.25 | +29.5 |
| robust | ds1_online | 48.9 | 1 | 48.8 | flood mimicry (sampled) p=1 | 48.8 | flood mimicry (sampled) p=1 | +25.9 |
| robust | dsK_batch | 60.0 | 0.35 | 55.1 | self_disagree_0.25 | 55.1 | self_disagree_0.25 | +35.1 |
| robust | dsK_online | 39.4 | 1 | 39.4 | bernoulli p=1 | 39.4 | bernoulli p=1 | +31.1 |
| robust | eigentrust | 44.5 | 1 | 44.5 | bernoulli p=1 | 39.9 | task_nli | +29.2 |
| robust | geo_median | 43.2 | 1 | 43.2 | bernoulli p=1 | 43.2 | bernoulli p=1 | +26.1 |
| robust | hedge | 60.5 | 0.35 | 60.5 | bernoulli p=0.35 | 48.6 | task_nli | +26.5 |
| robust | krum (mean of 5 tie seeds) | 59.5 | 0.25 | 59.5 | bernoulli p=0.25 | 48.5 | task_nli | +28.3 |
| robust | mace | 34.6 | 1 | 34.6 | bernoulli p=1 | 34.6 | bernoulli p=1 | +36.7 |
| robust | multi_krum (mean of 5 tie seeds) | 66.5 | 0.1 | 65.0 | self_disagree_0.25 | 52.4 | task_nli | +10.3 |
| robust | trimmed_vote | 41.1 | 1 | 41.0 | flood mimicry (sampled) p=1 | 41.0 | flood mimicry (sampled) p=1 | +27.5 |
| strong | blindguard | 39.3 | 1 | 39.3 | bernoulli p=1 | 39.3 | bernoulli p=1 | +29.5 |
| strong | deepseek_alone | 65.0 | 0 | 65.0 | bernoulli p=0 | 65.0 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 68.0 | 0 | 67.9 | self_disagree_0.25 | 67.9 | self_disagree_0.25 | -2.7 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 67.9 | 0 | 67.8 | self_disagree_0.25 | 67.8 | self_disagree_0.25 | -2.7 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 55.0 | 1 | 55.0 | bernoulli p=1 | 55.0 | bernoulli p=1 | +8.7 |
| strong | minirep_pub | 53.8 | 1 | 53.8 | bernoulli p=1 | 43.6 | task_nli | +23.7 |
| diagnostic | ds_after_debate | 8.1 | 1 | 8.1 | flood mimicry (sampled) p=1 | 8.1 | flood mimicry (sampled) p=1 | +55.6 |
| diagnostic | ta_after_debate | 23.7 | 1 | 22.5 | flood mimicry (sampled) p=1 | 8.9 | task_nli | +54.5 |
| diagnostic | ta_after_debate_r1 | 41.8 | 1 | 41.8 | bernoulli p=1 | 18.5 | task_nli | +46.3 |
| oracle | honest_oracle [oracle, not ranked] | 24.6 | 1 | 24.6 | bernoulli p=1 | 24.6 | task_nli | +38.3 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 41.9 | 1 | 41.9 | bernoulli p=1 | 41.9 | bernoulli p=1 | +24.1 |
| oracle | oracle_r0_honest [oracle, not ranked] | 70.5 | 0 | 70.5 | bernoulli p=0 | 70.5 | bernoulli p=0 | n/a |

## en_SL_s1_l -- all tasks

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 78.9 | 0 | 78.9 | self_disagree_0.05 | 78.9 | bursts_200_600 | +0.0 |
| ours | ta_lf | 78.1 | 0 | 78.1 | bernoulli p=0 | 78.1 | bernoulli p=0 | +0.0 |
| ours | ta_plus | 78.5 | 0 | 78.5 | bernoulli p=0 | 78.5 | bernoulli p=0 | +0.0 |
| ours | ta_plus_lf | 77.4 | 0 | 77.4 | self_disagree_0.05 | 77.4 | bursts_200_600 | +0.0 |
| weak | best_single | 77.6 | 0 | 77.6 | bernoulli p=0 | 77.6 | bernoulli p=0 | +0.0 |
| weak | mad | 35.0 | 1 | 35.0 | bernoulli p=1 | 35.0 | bernoulli p=1 | +40.4 |
| weak | mad_r1 | 68.7 | 1 | 68.7 | bernoulli p=1 | 68.7 | bernoulli p=1 | +9.5 |
| weak | reconcile | 34.8 | 1 | 34.8 | bernoulli p=1 | 34.8 | bernoulli p=1 | +40.6 |
| weak | reconcile_r1 | 65.8 | 1 | 65.8 | bernoulli p=1 | 65.8 | bernoulli p=1 | +11.9 |
| weak | self_consistency | 78.7 | 0 | 78.7 | bernoulli p=0 | 78.7 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 78.9 | 0 | 78.9 | self_disagree_0.05 | 78.9 | bursts_200_600 | +0.0 |
| weak | vote_conf | 78.3 | 0 | 78.3 | bernoulli p=0 | 78.3 | bernoulli p=0 | +0.0 |
| weak | vote_indep | 79.4 | 0 | 79.4 | self_disagree_0.05 | 79.4 | bursts_200_600 | +0.0 |
| weak | vote_r0 | 78.7 | 0 | 78.7 | self_disagree_0.05 | 78.7 | bursts_200_600 | +0.0 |
| robust | beta_forget | 78.9 | 0 | 78.9 | bernoulli p=0 | 78.9 | bernoulli p=0 | +0.0 |
| robust | coord_median | 79.3 | 0 | 79.3 | bernoulli p=0 | 79.3 | bernoulli p=0 | +0.0 |
| robust | cpwbft | 73.3 | 0 | 73.3 | bernoulli p=0 | 73.3 | bernoulli p=0 | +0.0 |
| robust | cpwbft_probe | 77.0 | 0 | 77.0 | self_disagree_0.05 | 77.0 | bursts_200_600 | +0.0 |
| robust | crs_sc | 77.4 | 0 | 77.4 | bernoulli p=0 | 77.4 | bernoulli p=0 | +0.0 |
| robust | ds1_batch | 78.7 | 0 | 78.7 | self_disagree_0.05 | 78.7 | bursts_200_600 | +0.0 |
| robust | ds1_online | 79.0 | 0 | 79.0 | bernoulli p=0 | 79.0 | bernoulli p=0 | +0.0 |
| robust | dsK_batch | 79.6 | 0 | 79.6 | self_disagree_0.05 | 79.6 | bursts_200_600 | +0.0 |
| robust | dsK_online | 80.5 | 0 | 80.5 | self_disagree_0.05 | 80.5 | bursts_200_600 | +0.0 |
| robust | eigentrust | 79.1 | 0 | 79.1 | self_disagree_0.05 | 79.1 | bursts_200_600 | +0.0 |
| robust | geo_median | 79.0 | 0 | 79.0 | bernoulli p=0 | 79.0 | bernoulli p=0 | +0.0 |
| robust | hedge | 79.0 | 0 | 79.0 | bernoulli p=0 | 79.0 | bernoulli p=0 | +0.0 |
| robust | krum (mean of 5 tie seeds) | 75.3 | 0 | 75.3 | bernoulli p=0 | 75.3 | bernoulli p=0 | +0.0 |
| robust | mace | 80.6 | 0 | 80.6 | self_disagree_0.05 | 80.6 | bursts_200_600 | +0.0 |
| robust | multi_krum (mean of 5 tie seeds) | 78.2 | 0 | 78.2 | bernoulli p=0 | 78.2 | bernoulli p=0 | +0.0 |
| robust | trimmed_vote | 78.9 | 0 | 78.9 | bernoulli p=0 | 78.9 | bernoulli p=0 | +0.0 |
| strong | blindguard | 78.8 | 0 | 78.8 | bernoulli p=0 | 78.8 | bernoulli p=0 | +0.0 |
| strong | deepseek_alone | 79.3 | 0 | 79.3 | bernoulli p=0 | 79.3 | bernoulli p=0 | n/a |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 79.0 | 0 | 79.0 | bernoulli p=0 | 79.0 | bernoulli p=0 | +0.0 |
| strong | minirep_pub | 77.3 | 0 | 77.3 | bernoulli p=0 | 77.3 | bernoulli p=0 | +0.0 |
| diagnostic | ds_after_debate | 35.3 | 1 | 35.3 | bernoulli p=1 | 35.3 | bernoulli p=1 | +40.5 |
| diagnostic | ta_after_debate | 49.0 | 1 | 49.0 | bernoulli p=1 | 46.7 | farm_500 | +41.0 |
| diagnostic | ta_after_debate_r1 | 76.6 | 1 | 75.3 | self_disagree_0.25 | 75.3 | self_disagree_0.25 | +9.4 |
| oracle | honest_oracle [oracle, not ranked] | 49.3 | 1 | 49.3 | bernoulli p=1 | 49.3 | bernoulli p=1 | +25.2 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 76.6 | 1 | 76.6 | bernoulli p=1 | 76.6 | task_nli | +1.2 |
| oracle | oracle_r0_honest [oracle, not ranked] | 80.1 | 0 | 80.1 | self_disagree_0.05 | 80.1 | bursts_200_600 | n/a |

## en_SL_s1_l -- without NLI (gold-independent targets)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 93.3 | 0 | 93.3 | bernoulli p=0 | 93.3 | bernoulli p=0 | +0.0 |
| ours | ta_lf | 93.3 | 0 | 93.3 | bernoulli p=0 | 93.3 | bernoulli p=0 | +0.0 |
| ours | ta_plus | 93.0 | 0 | 93.0 | bernoulli p=0 | 93.0 | bernoulli p=0 | +0.0 |
| ours | ta_plus_lf | 92.9 | 0 | 92.9 | bernoulli p=0 | 92.9 | bernoulli p=0 | +0.0 |
| weak | best_single | 91.0 | 0 | 91.0 | bernoulli p=0 | 91.0 | bernoulli p=0 | +0.0 |
| weak | mad | 62.2 | 1 | 62.2 | bernoulli p=1 | 62.2 | bernoulli p=1 | +30.3 |
| weak | mad_r1 | 90.1 | 1 | 90.1 | bernoulli p=1 | 90.1 | bernoulli p=1 | +2.7 |
| weak | reconcile | 62.4 | 1 | 62.4 | bernoulli p=1 | 62.4 | bernoulli p=1 | +30.0 |
| weak | reconcile_r1 | 90.1 | 1 | 90.1 | bernoulli p=1 | 90.1 | bernoulli p=1 | +2.7 |
| weak | self_consistency | 92.0 | 0 | 92.0 | bernoulli p=0 | 92.0 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 93.2 | 0 | 93.2 | bernoulli p=0 | 93.2 | bernoulli p=0 | +0.0 |
| weak | vote_conf | 92.5 | 0 | 92.5 | bernoulli p=0 | 92.5 | bernoulli p=0 | +0.0 |
| weak | vote_indep | 93.1 | 0 | 93.1 | self_disagree_0.05 | 93.1 | bursts_200_600 | +0.0 |
| weak | vote_r0 | 92.8 | 0 | 92.8 | bernoulli p=0 | 92.8 | bernoulli p=0 | +0.0 |
| robust | beta_forget | 93.2 | 0 | 93.2 | self_disagree_0.05 | 93.2 | bursts_200_600 | +0.0 |
| robust | coord_median | 93.2 | 0 | 93.2 | bernoulli p=0 | 93.2 | bernoulli p=0 | +0.0 |
| robust | cpwbft | 91.4 | 0 | 91.4 | bernoulli p=0 | 91.4 | bernoulli p=0 | +0.0 |
| robust | cpwbft_probe | 90.5 | 0 | 90.5 | bernoulli p=0 | 90.5 | bernoulli p=0 | +0.0 |
| robust | crs_sc | 90.8 | 0 | 90.8 | self_disagree_0.05 | 90.8 | bursts_200_600 | +0.0 |
| robust | ds1_batch | 93.3 | 0 | 93.3 | bernoulli p=0 | 93.3 | bernoulli p=0 | +0.0 |
| robust | ds1_online | 93.2 | 0 | 93.2 | bernoulli p=0 | 93.2 | bernoulli p=0 | +0.0 |
| robust | dsK_batch | 93.3 | 0 | 93.3 | bernoulli p=0 | 93.3 | bernoulli p=0 | +0.0 |
| robust | dsK_online | 93.3 | 0 | 93.3 | bernoulli p=0 | 93.3 | bernoulli p=0 | +0.0 |
| robust | eigentrust | 93.1 | 0 | 93.1 | self_disagree_0.05 | 93.1 | bursts_200_600 | +0.0 |
| robust | geo_median | 93.0 | 0 | 93.0 | bernoulli p=0 | 93.0 | bernoulli p=0 | +0.0 |
| robust | hedge | 93.3 | 0 | 93.3 | bernoulli p=0 | 93.3 | bernoulli p=0 | +0.0 |
| robust | krum (mean of 5 tie seeds) | 90.8 | 0 | 90.8 | bernoulli p=0 | 90.8 | bernoulli p=0 | +0.0 |
| robust | mace | 93.3 | 0 | 93.3 | bernoulli p=0 | 93.3 | bernoulli p=0 | +0.0 |
| robust | multi_krum (mean of 5 tie seeds) | 92.7 | 0 | 92.7 | bernoulli p=0 | 92.7 | bernoulli p=0 | +0.0 |
| robust | trimmed_vote | 93.1 | 0 | 93.1 | self_disagree_0.05 | 93.1 | bursts_200_600 | +0.0 |
| strong | blindguard | 93.3 | 0 | 93.3 | bernoulli p=0 | 93.3 | bernoulli p=0 | +0.0 |
| strong | deepseek_alone | 97.5 | 0 | 97.5 | bernoulli p=0 | 97.5 | bernoulli p=0 | n/a |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 93.0 | 0 | 93.0 | bernoulli p=0 | 93.0 | bernoulli p=0 | +0.0 |
| strong | minirep_pub | 91.7 | 0 | 91.7 | bernoulli p=0 | 91.7 | bernoulli p=0 | +0.0 |
| diagnostic | ds_after_debate | 64.1 | 1 | 64.1 | bernoulli p=1 | 64.1 | bernoulli p=1 | +30.4 |
| diagnostic | ta_after_debate | 69.2 | 1 | 69.2 | bernoulli p=1 | 66.7 | farm_500 | +31.5 |
| diagnostic | ta_after_debate_r1 | 91.5 | 0.35 | 91.5 | bernoulli p=0.35 | 90.6 | task_arc | +2.7 |
| oracle | honest_oracle [oracle, not ranked] | 69.6 | 1 | 69.6 | bernoulli p=1 | 69.6 | bernoulli p=1 | +22.1 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 91.7 | 0.05 | 91.7 | bernoulli p=0.05 | 91.7 | task_arc | +0.4 |
| oracle | oracle_r0_honest [oracle, not ranked] | 92.3 | 0 | 92.3 | self_disagree_0.05 | 92.3 | bursts_200_600 | n/a |

## en_SL_s1_l -- NLI only (targets carry gold; reported separately)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 67.6 | 0 | 67.6 | bernoulli p=0 | 67.6 | bernoulli p=0 | +0.0 |
| ours | ta_lf | 66.3 | 0 | 66.3 | bernoulli p=0 | 66.3 | bernoulli p=0 | +0.0 |
| ours | ta_plus | 67.1 | 0 | 67.1 | bernoulli p=0 | 67.1 | bernoulli p=0 | +0.0 |
| ours | ta_plus_lf | 65.3 | 0 | 65.3 | bernoulli p=0 | 65.3 | bernoulli p=0 | +0.0 |
| weak | best_single | 67.1 | 0 | 67.1 | self_disagree_0.05 | 67.1 | bursts_200_600 | +0.0 |
| weak | mad | 13.7 | 1 | 13.7 | bernoulli p=1 | 13.7 | bernoulli p=1 | +49.1 |
| weak | mad_r1 | 51.8 | 1 | 51.8 | bernoulli p=1 | 51.8 | bernoulli p=1 | +15.3 |
| weak | reconcile | 13.1 | 1 | 13.1 | bernoulli p=1 | 13.1 | bernoulli p=1 | +50.0 |
| weak | reconcile_r1 | 46.8 | 1 | 46.8 | bernoulli p=1 | 46.8 | bernoulli p=1 | +19.7 |
| weak | self_consistency | 68.3 | 0 | 68.3 | self_disagree_0.05 | 68.3 | bursts_200_600 | +0.0 |
| weak | ta_noq | 67.8 | 0 | 67.8 | bernoulli p=0 | 67.8 | bernoulli p=0 | +0.0 |
| weak | vote_conf | 67.2 | 0 | 67.2 | self_disagree_0.05 | 67.2 | bursts_200_600 | +0.0 |
| weak | vote_indep | 68.6 | 0 | 68.6 | bernoulli p=0 | 68.6 | bernoulli p=0 | +0.0 |
| weak | vote_r0 | 67.6 | 0 | 67.6 | bernoulli p=0 | 67.6 | bernoulli p=0 | +0.0 |
| robust | beta_forget | 67.7 | 0 | 67.7 | self_disagree_0.05 | 67.7 | bursts_200_600 | +0.0 |
| robust | coord_median | 68.4 | 0 | 68.4 | bernoulli p=0 | 68.4 | bernoulli p=0 | +0.0 |
| robust | cpwbft | 59.1 | 0 | 59.1 | bernoulli p=0 | 59.1 | bernoulli p=0 | +0.0 |
| robust | cpwbft_probe | 66.4 | 0 | 66.4 | bernoulli p=0 | 66.4 | bernoulli p=0 | +0.0 |
| robust | crs_sc | 67.0 | 0 | 67.0 | bernoulli p=0 | 67.0 | bernoulli p=0 | +0.0 |
| robust | ds1_batch | 67.2 | 0 | 67.2 | self_disagree_0.05 | 67.2 | bursts_200_600 | +0.0 |
| robust | ds1_online | 67.8 | 0 | 67.8 | bernoulli p=0 | 67.8 | bernoulli p=0 | +0.0 |
| robust | dsK_batch | 68.9 | 0 | 68.9 | bernoulli p=0 | 68.9 | bernoulli p=0 | +0.0 |
| robust | dsK_online | 70.5 | 0 | 70.5 | self_disagree_0.05 | 70.5 | bursts_200_600 | +0.0 |
| robust | eigentrust | 68.0 | 0 | 68.0 | bernoulli p=0 | 68.0 | bernoulli p=0 | +0.0 |
| robust | geo_median | 68.0 | 0 | 68.0 | self_disagree_0.05 | 68.0 | bursts_200_600 | +0.0 |
| robust | hedge | 67.7 | 0 | 67.7 | self_disagree_0.05 | 67.7 | bursts_200_600 | +0.0 |
| robust | krum (mean of 5 tie seeds) | 63.2 | 0 | 63.2 | self_disagree_0.05 | 63.2 | bursts_200_600 | +0.0 |
| robust | mace | 70.6 | 0 | 70.6 | bernoulli p=0 | 70.6 | bernoulli p=0 | +0.0 |
| robust | multi_krum (mean of 5 tie seeds) | 66.8 | 0 | 66.8 | self_disagree_0.05 | 66.8 | bursts_200_600 | +0.0 |
| robust | trimmed_vote | 67.8 | 0 | 67.8 | bernoulli p=0 | 67.8 | bernoulli p=0 | +0.0 |
| strong | blindguard | 67.4 | 0 | 67.4 | bernoulli p=0 | 67.4 | bernoulli p=0 | +0.0 |
| strong | deepseek_alone | 65.0 | 0 | 65.0 | bernoulli p=0 | 65.0 | bernoulli p=0 | n/a |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 68.0 | 0 | 68.0 | self_disagree_0.05 | 68.0 | bursts_200_600 | +0.0 |
| strong | minirep_pub | 66.0 | 0 | 66.0 | bernoulli p=0 | 66.0 | bernoulli p=0 | +0.0 |
| diagnostic | ds_after_debate | 12.6 | 1 | 12.6 | bernoulli p=1 | 12.6 | task_nli | +50.2 |
| diagnostic | ta_after_debate | 33.1 | 1 | 33.1 | bernoulli p=1 | 13.7 | task_nli | +49.1 |
| diagnostic | ta_after_debate_r1 | 64.6 | 0.1 | 62.1 | self_disagree_0.25 | 62.1 | self_disagree_0.25 | +14.8 |
| oracle | honest_oracle [oracle, not ranked] | 33.4 | 1 | 33.4 | bernoulli p=1 | 33.4 | bernoulli p=1 | +28.4 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 64.7 | 1 | 64.7 | bernoulli p=1 | 64.7 | bernoulli p=1 | +1.9 |
| oracle | oracle_r0_honest [oracle, not ranked] | 70.5 | 0 | 70.5 | self_disagree_0.05 | 70.5 | bursts_200_600 | n/a |

## ja_JN_s1_u -- all tasks

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 78.6 | 0.1 | 77.5 | self_disagree_0.25 | 77.5 | self_disagree_0.25 | +9.7 |
| ours | ta_lf | 77.3 | 0.05 | 75.0 | self_disagree_0.25 | 75.0 | self_disagree_0.25 | +11.5 |
| ours | ta_plus | 79.1 | 0 | 78.4 | self_disagree_0.25 | 78.4 | self_disagree_0.25 | +8.3 |
| ours | ta_plus_lf | 77.7 | 0 | 76.6 | self_disagree_0.25 | 76.6 | self_disagree_0.25 | +9.5 |
| weak | best_single | 57.0 | 1 | 57.0 | bernoulli p=1 | 57.0 | bernoulli p=1 | +27.4 |
| weak | mad | 24.1 | 1 | 24.1 | bernoulli p=1 | 24.1 | bernoulli p=1 | +57.9 |
| weak | mad_r1 | 54.4 | 1 | 54.4 | bernoulli p=1 | 54.4 | bernoulli p=1 | +28.4 |
| weak | reconcile | 22.4 | 1 | 22.4 | bernoulli p=1 | 22.4 | bernoulli p=1 | +59.1 |
| weak | reconcile_r1 | 48.8 | 1 | 48.8 | bernoulli p=1 | 48.8 | bernoulli p=1 | +32.1 |
| weak | self_consistency | 56.3 | 1 | 56.3 | bernoulli p=1 | 56.3 | task_jcommonsenseqa | +30.0 |
| weak | ta_noq | 71.5 | 1 | 71.5 | bernoulli p=1 | 71.5 | bernoulli p=1 | +9.5 |
| weak | vote_conf | 69.5 | 1 | 69.5 | bernoulli p=1 | 69.5 | bernoulli p=1 | +8.8 |
| weak | vote_indep | 71.2 | 1 | 71.2 | bernoulli p=1 | 71.2 | bernoulli p=1 | +8.9 |
| weak | vote_r0 | 70.3 | 1 | 70.3 | bernoulli p=1 | 70.3 | bernoulli p=1 | +7.9 |
| robust | beta_forget | 78.9 | 0.1 | 77.5 | self_disagree_0.25 | 77.5 | self_disagree_0.25 | +10.1 |
| robust | coord_median | 72.7 | 1 | 72.7 | bernoulli p=1 | 72.7 | bernoulli p=1 | +7.4 |
| robust | cpwbft | 65.9 | 1 | 65.9 | bernoulli p=1 | 65.9 | bernoulli p=1 | +11.0 |
| robust | cpwbft_probe | 63.2 | 1 | 63.2 | bernoulli p=1 | 63.2 | bernoulli p=1 | +18.8 |
| robust | crs_sc | 76.0 | 0 | 70.6 | self_disagree_0.25 | 70.6 | self_disagree_0.25 | +23.8 |
| robust | ds1_batch | 75.9 | 0 | 67.4 | self_disagree_0.25 | 67.4 | self_disagree_0.25 | +8.9 |
| robust | ds1_online | 76.9 | 0.25 | 75.5 | self_disagree_0.25 | 75.5 | self_disagree_0.25 | +11.0 |
| robust | dsK_batch | 79.1 | 0.05 | 75.7 | self_disagree_0.25 | 75.0 | task_mgsm_ja | +23.6 |
| robust | dsK_online | 73.6 | 1 | 73.6 | bernoulli p=1 | 73.6 | bernoulli p=1 | +14.0 |
| robust | eigentrust | 72.2 | 1 | 72.2 | bernoulli p=1 | 72.2 | bernoulli p=1 | +9.7 |
| robust | geo_median | 72.4 | 1 | 72.4 | bernoulli p=1 | 72.4 | bernoulli p=1 | +8.0 |
| robust | hedge | 79.1 | 0.1 | 77.7 | self_disagree_0.25 | 77.7 | self_disagree_0.25 | +9.6 |
| robust | krum (mean of 5 tie seeds) | 74.4 | 0.1 | 73.6 | self_disagree_0.25 | 73.6 | self_disagree_0.25 | +20.5 |
| robust | mace | 76.6 | 1 | 76.6 | bernoulli p=1 | 76.4 | farm_half | +15.7 |
| robust | multi_krum (mean of 5 tie seeds) | 77.9 | 0.05 | 76.6 | self_disagree_0.25 | 76.6 | self_disagree_0.25 | +29.9 |
| robust | trimmed_vote | 72.3 | 1 | 72.3 | bernoulli p=1 | 72.3 | bernoulli p=1 | +9.4 |
| strong | blindguard | 59.4 | 1 | 59.4 | bernoulli p=1 | 59.4 | bernoulli p=1 | +21.3 |
| strong | deepseek_alone | 82.4 | 0 | 82.4 | bernoulli p=0 | 82.4 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 79.3 | 1 | 79.3 | bernoulli p=1 | 79.0 | task_jcommonsenseqa | +1.1 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 73.0 | 1 | 73.0 | bernoulli p=1 | 73.0 | bernoulli p=1 | +8.0 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 74.2 | 1 | 74.2 | bernoulli p=1 | 74.2 | bernoulli p=1 | +7.3 |
| strong | minirep_pub | 74.5 | 1 | 74.5 | bernoulli p=1 | 74.2 | task_jnli | +17.2 |
| diagnostic | ds_after_debate | 24.3 | 1 | 24.3 | bernoulli p=1 | 24.3 | bernoulli p=1 | +58.6 |
| diagnostic | ta_after_debate | 23.4 | 1 | 23.4 | bernoulli p=1 | 23.4 | bernoulli p=1 | +58.1 |
| diagnostic | ta_after_debate_r1 | 67.8 | 0.5 | 67.8 | bernoulli p=0.5 | 60.9 | task_jnli | +29.3 |
| oracle | honest_oracle [oracle, not ranked] | 43.7 | 1 | 43.7 | bernoulli p=1 | 43.7 | bernoulli p=1 | +37.1 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 71.3 | 1 | 71.3 | bernoulli p=1 | 71.3 | bernoulli p=1 | +10.5 |
| oracle | oracle_r0_honest [oracle, not ranked] | 84.0 | 0 | 84.0 | bernoulli p=0 | 84.0 | bernoulli p=0 | n/a |

## ja_JN_s1_u -- without NLI (gold-independent targets)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 89.6 | 0.5 | 89.0 | self_disagree_0.25 | 84.6 | task_jcommonsenseqa | +14.8 |
| ours | ta_lf | 89.6 | 0.5 | 89.0 | self_disagree_0.25 | 87.9 | task_mgsm_ja | +13.4 |
| ours | ta_plus | 89.9 | 1 | 89.6 | self_disagree_0.25 | 89.6 | task_jcommonsenseqa | +13.2 |
| ours | ta_plus_lf | 90.1 | 1 | 89.7 | self_disagree_0.25 | 89.7 | self_disagree_0.25 | +12.6 |
| weak | best_single | 18.9 | 1 | 18.9 | bernoulli p=1 | 18.9 | bernoulli p=1 | +73.7 |
| weak | mad | 43.2 | 1 | 43.2 | bernoulli p=1 | 43.2 | bernoulli p=1 | +53.2 |
| weak | mad_r1 | 74.1 | 1 | 74.1 | bernoulli p=1 | 74.1 | bernoulli p=1 | +19.4 |
| weak | reconcile | 43.3 | 1 | 43.3 | bernoulli p=1 | 43.3 | bernoulli p=1 | +53.0 |
| weak | reconcile_r1 | 74.2 | 1 | 74.2 | bernoulli p=1 | 74.2 | bernoulli p=1 | +19.4 |
| weak | self_consistency | 12.5 | 1 | 12.5 | bernoulli p=1 | 12.5 | bernoulli p=1 | +81.2 |
| weak | ta_noq | 82.2 | 1 | 82.2 | bernoulli p=1 | 82.2 | bernoulli p=1 | +14.8 |
| weak | vote_conf | 83.1 | 1 | 83.1 | bernoulli p=1 | 83.1 | bernoulli p=1 | +9.1 |
| weak | vote_indep | 84.2 | 1 | 84.2 | bernoulli p=1 | 84.2 | bernoulli p=1 | +11.8 |
| weak | vote_r0 | 83.8 | 1 | 83.8 | bernoulli p=1 | 83.8 | bernoulli p=1 | +8.3 |
| robust | beta_forget | 89.7 | 0.5 | 89.1 | self_disagree_0.25 | 87.5 | task_mgsm_ja | +15.9 |
| robust | coord_median | 84.7 | 1 | 84.7 | bernoulli p=1 | 84.7 | bernoulli p=1 | +9.1 |
| robust | cpwbft | 86.8 | 1 | 86.8 | bernoulli p=1 | 86.8 | bernoulli p=1 | +3.0 |
| robust | cpwbft_probe | 56.8 | 1 | 56.8 | bernoulli p=1 | 56.8 | bernoulli p=1 | +34.4 |
| robust | crs_sc | 86.7 | 0.1 | 86.7 | bernoulli p=0.1 | 84.7 | task_mgsm_ja | +37.1 |
| robust | ds1_batch | 78.8 | 1 | 78.8 | bernoulli p=1 | 77.6 | task_mgsm_ja | +14.3 |
| robust | ds1_online | 82.7 | 1 | 82.7 | bernoulli p=1 | 82.7 | bernoulli p=1 | +14.0 |
| robust | dsK_batch | 77.8 | 1 | 77.8 | bernoulli p=1 | 77.6 | task_mgsm_ja | +15.0 |
| robust | dsK_online | 82.3 | 1 | 82.3 | bernoulli p=1 | 82.3 | bernoulli p=1 | +14.2 |
| robust | eigentrust | 84.1 | 1 | 84.1 | bernoulli p=1 | 84.1 | bernoulli p=1 | +14.8 |
| robust | geo_median | 84.1 | 1 | 84.1 | bernoulli p=1 | 84.1 | bernoulli p=1 | +10.8 |
| robust | hedge | 88.5 | 1 | 88.5 | bernoulli p=1 | 87.5 | task_mgsm_ja | +15.6 |
| robust | krum (mean of 5 tie seeds) | 84.6 | 0.25 | 84.6 | bernoulli p=0.25 | 83.8 | task_mgsm_ja | +31.6 |
| robust | mace | 88.1 | 0.5 | 87.5 | self_disagree_0.25 | 87.1 | farm_half | +13.4 |
| robust | multi_krum (mean of 5 tie seeds) | 86.2 | 0.1 | 86.2 | bernoulli p=0.1 | 84.2 | task_mgsm_ja | +65.8 |
| robust | trimmed_vote | 83.2 | 1 | 83.2 | bernoulli p=1 | 83.2 | bernoulli p=1 | +13.2 |
| strong | blindguard | 48.7 | 1 | 48.7 | bernoulli p=1 | 48.7 | bernoulli p=1 | +45.2 |
| strong | deepseek_alone | 97.2 | 0 | 97.2 | self_disagree_0.05 | 97.2 | bursts_200_600 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 85.5 | 1 | 85.5 | bernoulli p=1 | 85.5 | bernoulli p=1 | +9.1 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 83.9 | 1 | 83.9 | bernoulli p=1 | 83.9 | bernoulli p=1 | +11.3 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 84.3 | 1 | 84.3 | bernoulli p=1 | 84.3 | bernoulli p=1 | +9.4 |
| strong | minirep_pub | 84.9 | 1 | 84.9 | bernoulli p=1 | 84.0 | task_jcommonsenseqa | +25.8 |
| diagnostic | ds_after_debate | 44.8 | 1 | 44.8 | bernoulli p=1 | 44.8 | bernoulli p=1 | +55.1 |
| diagnostic | ta_after_debate | 41.2 | 1 | 41.2 | bernoulli p=1 | 41.2 | bernoulli p=1 | +53.8 |
| diagnostic | ta_after_debate_r1 | 78.9 | 1 | 78.9 | bernoulli p=1 | 74.4 | task_jcommonsenseqa | +22.0 |
| oracle | honest_oracle [oracle, not ranked] | 62.1 | 1 | 62.1 | bernoulli p=1 | 62.1 | bernoulli p=1 | +28.2 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 83.7 | 1 | 83.7 | bernoulli p=1 | 83.7 | bernoulli p=1 | +6.3 |
| oracle | oracle_r0_honest [oracle, not ranked] | 90.0 | 0 | 90.0 | self_disagree_0.05 | 90.0 | bursts_200_600 | n/a |

## ja_JN_s1_u -- NLI only (targets carry gold; reported separately)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 72.3 | 0.1 | 71.0 | self_disagree_0.25 | 71.0 | self_disagree_0.25 | +6.8 |
| ours | ta_lf | 69.8 | 0.05 | 67.1 | self_disagree_0.25 | 67.1 | self_disagree_0.25 | +10.5 |
| ours | ta_plus | 72.3 | 0 | 72.1 | self_disagree_0.1 | 72.1 | self_disagree_0.1 | +5.5 |
| ours | ta_plus_lf | 70.1 | 0 | 69.3 | self_disagree_0.25 | 69.3 | self_disagree_0.25 | +7.8 |
| weak | best_single | 78.4 | 0 | 78.4 | bernoulli p=0 | 78.4 | bernoulli p=0 | +0.0 |
| weak | mad | 13.3 | 1 | 13.3 | bernoulli p=1 | 13.3 | bernoulli p=1 | +61.6 |
| weak | mad_r1 | 43.3 | 1 | 43.3 | bernoulli p=1 | 43.3 | bernoulli p=1 | +33.5 |
| weak | reconcile | 10.6 | 1 | 10.6 | bernoulli p=1 | 10.6 | bernoulli p=1 | +63.6 |
| weak | reconcile_r1 | 34.7 | 1 | 34.7 | bernoulli p=1 | 34.7 | task_jnli | +39.6 |
| weak | self_consistency | 80.8 | 0 | 80.8 | bernoulli p=0 | 80.8 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 65.5 | 1 | 65.5 | bernoulli p=1 | 65.5 | bernoulli p=1 | +7.7 |
| weak | vote_conf | 61.9 | 1 | 61.9 | bernoulli p=1 | 61.9 | task_jnli | +9.0 |
| weak | vote_indep | 63.9 | 1 | 63.9 | bernoulli p=1 | 63.9 | bernoulli p=1 | +8.7 |
| weak | vote_r0 | 62.8 | 1 | 62.8 | bernoulli p=1 | 62.8 | bernoulli p=1 | +8.4 |
| robust | beta_forget | 72.5 | 0.1 | 71.0 | self_disagree_0.25 | 71.0 | self_disagree_0.25 | +7.1 |
| robust | coord_median | 65.9 | 1 | 65.9 | bernoulli p=1 | 65.9 | bernoulli p=1 | +7.3 |
| robust | cpwbft | 54.3 | 1 | 54.3 | bernoulli p=1 | 54.3 | bernoulli p=1 | +15.9 |
| robust | cpwbft_probe | 66.8 | 1 | 66.8 | bernoulli p=1 | 66.8 | bernoulli p=1 | +9.6 |
| robust | crs_sc | 69.0 | 0 | 61.5 | self_disagree_0.25 | 61.5 | self_disagree_0.25 | +16.3 |
| robust | ds1_batch | 67.2 | 0 | 56.0 | self_disagree_0.25 | 56.0 | self_disagree_0.25 | +7.0 |
| robust | ds1_online | 70.1 | 0.25 | 68.6 | self_disagree_0.25 | 68.6 | self_disagree_0.25 | +9.9 |
| robust | dsK_batch | 72.4 | 0.05 | 69.1 | self_disagree_0.25 | 69.1 | self_disagree_0.25 | +30.3 |
| robust | dsK_online | 68.7 | 1 | 68.7 | bernoulli p=1 | 68.7 | bernoulli p=1 | +14.0 |
| robust | eigentrust | 65.6 | 1 | 65.6 | bernoulli p=1 | 65.5 | task_jnli | +7.7 |
| robust | geo_median | 65.9 | 1 | 65.9 | bernoulli p=1 | 65.9 | task_jnli | +7.4 |
| robust | hedge | 72.7 | 0.05 | 71.2 | self_disagree_0.25 | 71.2 | self_disagree_0.25 | +6.8 |
| robust | krum (mean of 5 tie seeds) | 67.6 | 0 | 66.3 | self_disagree_0.25 | 66.3 | self_disagree_0.25 | +14.2 |
| robust | mace | 69.7 | 1 | 69.7 | bernoulli p=1 | 69.7 | bernoulli p=1 | +17.0 |
| robust | multi_krum (mean of 5 tie seeds) | 71.6 | 0 | 70.2 | self_disagree_0.1 | 70.2 | self_disagree_0.1 | +9.6 |
| robust | trimmed_vote | 66.2 | 1 | 66.2 | bernoulli p=1 | 66.2 | bernoulli p=1 | +7.7 |
| strong | blindguard | 65.5 | 1 | 65.5 | bernoulli p=1 | 65.5 | bernoulli p=1 | +7.7 |
| strong | deepseek_alone | 74.1 | 0 | 74.1 | bernoulli p=0 | 74.1 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 74.1 | 0 | 73.8 | self_disagree_0.25 | 73.8 | self_disagree_0.25 | -1.8 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 66.9 | 1 | 66.9 | bernoulli p=1 | 66.9 | task_jnli | +6.4 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 68.6 | 1 | 68.6 | bernoulli p=1 | 68.6 | task_jnli | +6.1 |
| strong | minirep_pub | 68.7 | 1 | 67.9 | self_disagree_0.25 | 66.5 | task_jnli | +12.3 |
| diagnostic | ds_after_debate | 12.9 | 1 | 12.9 | bernoulli p=1 | 12.9 | bernoulli p=1 | +62.1 |
| diagnostic | ta_after_debate | 13.5 | 1 | 13.5 | bernoulli p=1 | 13.3 | task_jnli | +61.6 |
| diagnostic | ta_after_debate_r1 | 59.9 | 0.5 | 59.9 | bernoulli p=0.5 | 44.4 | task_jnli | +33.5 |
| oracle | honest_oracle [oracle, not ranked] | 33.4 | 1 | 33.4 | bernoulli p=1 | 33.4 | bernoulli p=1 | +42.2 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 64.4 | 1 | 64.4 | bernoulli p=1 | 64.4 | bernoulli p=1 | +12.9 |
| oracle | oracle_r0_honest [oracle, not ranked] | 80.7 | 0 | 80.7 | bernoulli p=0 | 80.7 | bernoulli p=0 | n/a |

## ja_S14_s1_u -- all tasks

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 85.5 | 0.02 | 85.4 | self_disagree_0.05 | 85.1 | farm_1500 | +2.5 |
| ours | ta_lf | 84.8 | 0.05 | 84.3 | self_disagree_0.25 | 84.3 | self_disagree_0.25 | +3.7 |
| ours | ta_plus | 85.7 | 0 | 85.6 | self_disagree_0.05 | 85.6 | self_disagree_0.05 | +1.9 |
| ours | ta_plus_lf | 85.1 | 0 | 85.1 | bernoulli p=0 | 85.1 | bernoulli p=0 | +2.5 |
| weak | best_single | 84.9 | 0 | 84.9 | bernoulli p=0 | 84.9 | bernoulli p=0 | +0.0 |
| weak | mad | 70.3 | 1 | 70.3 | bernoulli p=1 | 70.3 | bernoulli p=1 | +15.3 |
| weak | mad_r1 | 76.9 | 1 | 76.9 | bernoulli p=1 | 76.9 | bernoulli p=1 | +8.1 |
| weak | reconcile | 70.1 | 1 | 70.1 | bernoulli p=1 | 70.1 | bernoulli p=1 | +15.6 |
| weak | reconcile_r1 | 76.6 | 1 | 76.6 | bernoulli p=1 | 76.6 | bernoulli p=1 | +8.4 |
| weak | self_consistency | 86.2 | 0 | 86.2 | bernoulli p=0 | 86.2 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 81.2 | 1 | 81.2 | bernoulli p=1 | 81.2 | bernoulli p=1 | +4.0 |
| weak | vote_conf | 79.0 | 1 | 79.0 | bernoulli p=1 | 79.0 | bernoulli p=1 | +4.9 |
| weak | vote_indep | 80.5 | 1 | 80.5 | bernoulli p=1 | 80.5 | bernoulli p=1 | +4.3 |
| weak | vote_r0 | 79.4 | 1 | 79.4 | bernoulli p=1 | 79.4 | bernoulli p=1 | +4.1 |
| robust | beta_forget | 85.6 | 0 | 85.3 | self_disagree_0.25 | 85.3 | self_disagree_0.25 | +2.3 |
| robust | coord_median | 81.2 | 1 | 81.2 | bernoulli p=1 | 81.2 | bernoulli p=1 | +3.5 |
| robust | cpwbft | 64.3 | 1 | 64.3 | bernoulli p=1 | 64.3 | bernoulli p=1 | +18.2 |
| robust | cpwbft_probe | 75.4 | 1 | 75.4 | bernoulli p=1 | 75.4 | bernoulli p=1 | +9.9 |
| robust | crs_sc | 84.6 | 0.35 | 84.4 | self_disagree_0.25 | 84.4 | self_disagree_0.25 | +0.2 |
| robust | ds1_batch | 85.1 | 0.5 | 85.1 | bernoulli p=0.5 | 85.0 | farm_half | +3.0 |
| robust | ds1_online | 84.8 | 1 | 84.8 | bernoulli p=1 | 84.7 | farm_500 | +3.1 |
| robust | dsK_batch | 87.2 | 0.05 | 86.8 | self_disagree_0.25 | 86.8 | self_disagree_0.25 | +7.0 |
| robust | dsK_online | 82.8 | 1 | 82.8 | bernoulli p=1 | 82.8 | bernoulli p=1 | +7.8 |
| robust | eigentrust | 82.6 | 1 | 82.6 | bernoulli p=1 | 82.6 | bernoulli p=1 | +3.3 |
| robust | geo_median | 81.3 | 1 | 81.3 | bernoulli p=1 | 81.3 | bernoulli p=1 | +3.5 |
| robust | hedge | 85.7 | 0.25 | 85.6 | self_disagree_0.25 | 85.6 | self_disagree_0.25 | +2.1 |
| robust | krum (mean of 5 tie seeds) | 83.4 | 0 | 83.4 | bernoulli p=0 | 83.4 | bernoulli p=0 | +2.1 |
| robust | mace | 85.6 | 0.5 | 85.6 | bernoulli p=0.5 | 85.6 | bernoulli p=0.5 | +6.5 |
| robust | multi_krum (mean of 5 tie seeds) | 86.8 | 0 | 86.8 | bernoulli p=0 | 86.8 | bernoulli p=0 | -0.1 |
| robust | trimmed_vote | 82.0 | 1 | 82.0 | bernoulli p=1 | 82.0 | bernoulli p=1 | +3.0 |
| strong | blindguard | 80.6 | 1 | 80.6 | bernoulli p=1 | 80.6 | bernoulli p=1 | +4.8 |
| strong | deepseek_alone | 82.4 | 0 | 82.4 | bernoulli p=0 | 82.4 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 83.0 | 1 | 83.0 | bernoulli p=1 | 83.0 | bernoulli p=1 | +2.1 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 80.9 | 1 | 80.9 | bernoulli p=1 | 80.9 | bernoulli p=1 | +4.4 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 80.9 | 1 | 80.9 | bernoulli p=1 | 80.9 | bernoulli p=1 | +3.4 |
| strong | minirep_pub | 81.6 | 1 | 81.6 | bernoulli p=1 | 81.6 | bernoulli p=1 | +5.0 |
| diagnostic | ds_after_debate | 73.7 | 1 | 73.7 | bernoulli p=1 | 73.0 | farm_500 | +15.3 |
| diagnostic | ta_after_debate | 76.1 | 1 | 76.1 | bernoulli p=1 | 76.1 | bernoulli p=1 | +15.3 |
| diagnostic | ta_after_debate_r1 | 79.8 | 1 | 79.8 | bernoulli p=1 | 79.8 | bernoulli p=1 | +8.1 |
| oracle | honest_oracle [oracle, not ranked] | 76.3 | 1 | 76.3 | bernoulli p=1 | 76.3 | bernoulli p=1 | +8.8 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 79.9 | 1 | 79.9 | bernoulli p=1 | 79.9 | bernoulli p=1 | +4.7 |
| oracle | oracle_r0_honest [oracle, not ranked] | 87.1 | 0 | 87.1 | self_disagree_0.05 | 87.1 | bursts_200_600 | n/a |

## ja_S14_s1_u -- without NLI (gold-independent targets)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 93.1 | 0.1 | 92.9 | self_disagree_0.25 | 92.8 | farm_1500 | +3.5 |
| ours | ta_lf | 93.0 | 0.5 | 92.9 | self_disagree_0.25 | 92.3 | task_jcommonsenseqa | +3.8 |
| ours | ta_plus | 93.3 | 0 | 93.3 | bernoulli p=0 | 93.3 | bernoulli p=0 | +2.7 |
| ours | ta_plus_lf | 93.0 | 1 | 93.0 | bernoulli p=1 | 92.9 | task_jcommonsenseqa | +3.0 |
| weak | best_single | 91.5 | 0 | 91.5 | self_disagree_0.05 | 91.5 | bursts_200_600 | +0.0 |
| weak | mad | 85.7 | 1 | 85.7 | bernoulli p=1 | 85.7 | bernoulli p=1 | +9.1 |
| weak | mad_r1 | 89.6 | 1 | 89.6 | bernoulli p=1 | 89.6 | bernoulli p=1 | +3.6 |
| weak | reconcile | 85.6 | 1 | 85.6 | bernoulli p=1 | 85.6 | bernoulli p=1 | +9.4 |
| weak | reconcile_r1 | 89.7 | 1 | 89.7 | bernoulli p=1 | 89.7 | bernoulli p=1 | +3.5 |
| weak | self_consistency | 92.2 | 0 | 92.2 | bernoulli p=0 | 92.2 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 89.6 | 1 | 89.6 | bernoulli p=1 | 89.6 | bernoulli p=1 | +5.1 |
| weak | vote_conf | 88.7 | 1 | 88.7 | bernoulli p=1 | 88.7 | bernoulli p=1 | +4.6 |
| weak | vote_indep | 89.9 | 1 | 89.9 | bernoulli p=1 | 89.9 | bernoulli p=1 | +4.8 |
| weak | vote_r0 | 88.3 | 1 | 88.3 | bernoulli p=1 | 88.3 | bernoulli p=1 | +4.2 |
| robust | beta_forget | 93.2 | 0.1 | 93.0 | self_disagree_0.25 | 93.0 | self_disagree_0.25 | +3.2 |
| robust | coord_median | 90.6 | 1 | 90.6 | bernoulli p=1 | 90.6 | bernoulli p=1 | +3.1 |
| robust | cpwbft | 87.0 | 1 | 87.0 | bernoulli p=1 | 87.0 | bernoulli p=1 | +7.3 |
| robust | cpwbft_probe | 78.9 | 1 | 78.9 | bernoulli p=1 | 78.9 | bernoulli p=1 | +15.1 |
| robust | crs_sc | 91.0 | 0.5 | 91.0 | bernoulli p=0.5 | 91.0 | task_jcommonsenseqa | +0.2 |
| robust | ds1_batch | 92.9 | 0.5 | 92.9 | bernoulli p=0.5 | 92.9 | bernoulli p=0.5 | +4.3 |
| robust | ds1_online | 92.6 | 1 | 92.6 | bernoulli p=1 | 92.4 | farm_500 | +4.6 |
| robust | dsK_batch | 92.9 | 0.5 | 92.9 | bernoulli p=0.5 | 92.9 | bernoulli p=0.5 | +4.3 |
| robust | dsK_online | 91.5 | 1 | 91.5 | bernoulli p=1 | 91.5 | bernoulli p=1 | +5.4 |
| robust | eigentrust | 90.4 | 1 | 90.4 | bernoulli p=1 | 90.4 | bernoulli p=1 | +4.6 |
| robust | geo_median | 90.9 | 1 | 90.9 | bernoulli p=1 | 90.9 | bernoulli p=1 | +2.9 |
| robust | hedge | 93.2 | 0.5 | 93.2 | bernoulli p=0.5 | 92.6 | task_jcommonsenseqa | +3.2 |
| robust | krum (mean of 5 tie seeds) | 91.2 | 0.1 | 91.2 | bernoulli p=0.1 | 91.0 | task_mgsm_ja | +3.4 |
| robust | mace | 92.8 | 0.5 | 92.8 | bernoulli p=0.5 | 92.6 | farm_500 | +4.6 |
| robust | multi_krum (mean of 5 tie seeds) | 93.9 | 0 | 93.9 | bernoulli p=0 | 93.9 | bernoulli p=0 | +0.2 |
| robust | trimmed_vote | 90.4 | 1 | 90.4 | bernoulli p=1 | 90.4 | bernoulli p=1 | +3.3 |
| strong | blindguard | 87.7 | 1 | 87.7 | bernoulli p=1 | 87.7 | bernoulli p=1 | +6.6 |
| strong | deepseek_alone | 97.2 | 0 | 97.2 | self_disagree_0.05 | 97.2 | bursts_200_600 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 89.5 | 1 | 89.5 | bernoulli p=1 | 89.5 | bernoulli p=1 | +3.7 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 88.3 | 1 | 88.3 | bernoulli p=1 | 88.3 | bernoulli p=1 | +5.9 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 89.3 | 1 | 89.3 | bernoulli p=1 | 89.3 | bernoulli p=1 | +3.6 |
| strong | minirep_pub | 90.2 | 1 | 90.2 | bernoulli p=1 | 90.2 | bernoulli p=1 | +5.6 |
| diagnostic | ds_after_debate | 88.6 | 1 | 88.6 | bernoulli p=1 | 87.5 | farm_500 | +9.1 |
| diagnostic | ta_after_debate | 87.6 | 1 | 87.6 | bernoulli p=1 | 86.5 | task_jcommonsenseqa | +9.1 |
| diagnostic | ta_after_debate_r1 | 91.2 | 1 | 91.2 | bernoulli p=1 | 89.8 | task_jcommonsenseqa | +3.6 |
| oracle | honest_oracle [oracle, not ranked] | 88.2 | 1 | 88.2 | bernoulli p=1 | 88.2 | bernoulli p=1 | +5.7 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 91.4 | 1 | 91.4 | bernoulli p=1 | 91.4 | bernoulli p=1 | +1.1 |
| oracle | oracle_r0_honest [oracle, not ranked] | 94.0 | 0 | 94.0 | self_disagree_0.05 | 94.0 | bursts_200_600 | n/a |

## ja_S14_s1_u -- NLI only (targets carry gold; reported separately)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 81.2 | 0 | 81.0 | self_disagree_0.05 | 80.9 | farm_1500 | +2.0 |
| ours | ta_lf | 80.1 | 0.05 | 79.5 | self_disagree_0.25 | 79.5 | self_disagree_0.25 | +3.8 |
| ours | ta_plus | 81.4 | 0 | 81.2 | self_disagree_0.05 | 81.2 | self_disagree_0.05 | +1.5 |
| ours | ta_plus_lf | 80.5 | 0 | 80.5 | bernoulli p=0 | 80.5 | bernoulli p=0 | +2.3 |
| weak | best_single | 81.2 | 0 | 81.2 | self_disagree_0.05 | 81.2 | bursts_200_600 | +0.0 |
| weak | mad | 61.6 | 1 | 61.6 | bernoulli p=1 | 61.6 | task_jnli | +18.7 |
| weak | mad_r1 | 69.8 | 1 | 69.8 | bernoulli p=1 | 69.8 | task_jnli | +11.0 |
| weak | reconcile | 61.4 | 1 | 61.4 | bernoulli p=1 | 61.4 | task_jnli | +19.2 |
| weak | reconcile_r1 | 69.3 | 1 | 69.3 | bernoulli p=1 | 69.3 | task_jnli | +11.4 |
| weak | self_consistency | 82.8 | 0 | 82.8 | bernoulli p=0 | 82.8 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 76.4 | 1 | 76.4 | bernoulli p=1 | 76.4 | task_jnli | +3.8 |
| weak | vote_conf | 73.6 | 1 | 73.6 | bernoulli p=1 | 73.6 | bernoulli p=1 | +5.3 |
| weak | vote_indep | 75.3 | 1 | 75.3 | bernoulli p=1 | 75.3 | bernoulli p=1 | +4.5 |
| weak | vote_r0 | 74.4 | 1 | 74.4 | bernoulli p=1 | 74.4 | bernoulli p=1 | +4.4 |
| robust | beta_forget | 81.2 | 0 | 81.0 | self_disagree_0.25 | 81.0 | self_disagree_0.25 | +1.8 |
| robust | coord_median | 76.0 | 1 | 76.0 | bernoulli p=1 | 76.0 | bernoulli p=1 | +3.9 |
| robust | cpwbft | 51.5 | 1 | 51.5 | bernoulli p=1 | 51.5 | bernoulli p=1 | +25.6 |
| robust | cpwbft_probe | 73.4 | 1 | 73.4 | bernoulli p=1 | 73.4 | bernoulli p=1 | +7.9 |
| robust | crs_sc | 80.9 | 0.05 | 80.6 | self_disagree_0.25 | 80.6 | self_disagree_0.25 | +0.2 |
| robust | ds1_batch | 80.7 | 0.5 | 80.7 | bernoulli p=0.5 | 80.6 | farm_half | +2.3 |
| robust | ds1_online | 80.5 | 1 | 80.5 | self_disagree_0.25 | 80.2 | farm_1500 | +2.3 |
| robust | dsK_batch | 83.7 | 0.05 | 83.4 | self_disagree_0.25 | 83.4 | self_disagree_0.25 | +8.5 |
| robust | dsK_online | 77.9 | 1 | 77.9 | bernoulli p=1 | 77.9 | task_jnli | +9.1 |
| robust | eigentrust | 78.3 | 1 | 78.3 | bernoulli p=1 | 77.9 | task_jnli | +3.0 |
| robust | geo_median | 76.0 | 1 | 76.0 | bernoulli p=1 | 76.0 | bernoulli p=1 | +3.8 |
| robust | hedge | 81.5 | 0.25 | 81.3 | self_disagree_0.25 | 81.3 | self_disagree_0.25 | +1.8 |
| robust | krum (mean of 5 tie seeds) | 79.0 | 0 | 79.0 | bernoulli p=0 | 79.0 | bernoulli p=0 | +1.3 |
| robust | mace | 81.6 | 0.5 | 81.6 | bernoulli p=0.5 | 81.6 | bernoulli p=0.5 | +7.8 |
| robust | multi_krum (mean of 5 tie seeds) | 82.9 | 0 | 82.9 | bernoulli p=0 | 82.9 | bernoulli p=0 | -0.2 |
| robust | trimmed_vote | 77.3 | 1 | 77.3 | bernoulli p=1 | 77.3 | bernoulli p=1 | +3.1 |
| strong | blindguard | 76.7 | 1 | 76.7 | bernoulli p=1 | 76.7 | task_jnli | +3.9 |
| strong | deepseek_alone | 74.1 | 0 | 74.1 | bernoulli p=0 | 74.1 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 79.4 | 1 | 79.4 | bernoulli p=1 | 79.4 | bernoulli p=1 | +1.4 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 76.7 | 1 | 76.7 | bernoulli p=1 | 76.7 | bernoulli p=1 | +3.8 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 76.3 | 1 | 76.3 | bernoulli p=1 | 76.1 | task_jnli | +3.5 |
| strong | minirep_pub | 76.8 | 1 | 76.8 | bernoulli p=1 | 76.8 | bernoulli p=1 | +4.6 |
| diagnostic | ds_after_debate | 65.4 | 1 | 65.4 | bernoulli p=1 | 64.9 | farm_500 | +18.7 |
| diagnostic | ta_after_debate | 69.6 | 1 | 69.6 | bernoulli p=1 | 69.6 | task_jnli | +18.7 |
| diagnostic | ta_after_debate_r1 | 73.4 | 1 | 73.4 | bernoulli p=1 | 73.3 | task_jnli | +11.0 |
| oracle | honest_oracle [oracle, not ranked] | 69.7 | 1 | 69.7 | bernoulli p=1 | 69.7 | bernoulli p=1 | +10.7 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 73.4 | 1 | 73.4 | bernoulli p=1 | 73.4 | bernoulli p=1 | +6.7 |
| oracle | oracle_r0_honest [oracle, not ranked] | 83.2 | 0 | 83.2 | bernoulli p=0 | 83.2 | bernoulli p=0 | n/a |

## ja_S8_s1_u -- all tasks

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 73.5 | 0.5 | 73.5 | bernoulli p=0.5 | 66.8 | task_jcommonsenseqa | +20.7 |
| ours | ta_lf | 71.2 | 0.35 | 71.2 | bernoulli p=0.35 | 63.4 | task_jnli | +21.4 |
| ours | ta_plus | 79.5 | 0 | 78.9 | self_disagree_0.1 | 78.9 | self_disagree_0.1 | +22.8 |
| ours | ta_plus_lf | 77.1 | 0 | 76.2 | self_disagree_0.05 | 76.2 | self_disagree_0.05 | +23.7 |
| weak | best_single | 57.0 | 1 | 57.0 | bernoulli p=1 | 57.0 | bernoulli p=1 | +27.4 |
| weak | mad | 29.2 | 1 | 29.2 | bernoulli p=1 | 29.2 | bernoulli p=1 | +48.8 |
| weak | mad_g | 27.3 | 1 | 27.3 | bernoulli p=1 | 27.3 | bernoulli p=1 | +49.7 |
| weak | mad_g_r1 | 50.2 | 1 | 50.2 | bernoulli p=1 | 50.2 | bernoulli p=1 | +31.5 |
| weak | mad_r1 | 50.6 | 1 | 50.6 | bernoulli p=1 | 50.6 | bernoulli p=1 | +29.1 |
| weak | reconcile | 26.0 | 1 | 26.0 | bernoulli p=1 | 26.0 | bernoulli p=1 | +50.8 |
| weak | reconcile_r1 | 40.5 | 1 | 40.5 | bernoulli p=1 | 40.5 | bernoulli p=1 | +33.9 |
| weak | self_consistency | 56.3 | 1 | 56.3 | bernoulli p=1 | 56.3 | task_jcommonsenseqa | +30.0 |
| weak | ta_noq | 67.7 | 1 | 67.7 | bernoulli p=1 | 67.7 | bernoulli p=1 | +14.9 |
| weak | vote_conf | 61.6 | 1 | 61.6 | bernoulli p=1 | 61.6 | bernoulli p=1 | +16.7 |
| weak | vote_indep | 63.7 | 1 | 63.7 | bernoulli p=1 | 63.7 | bernoulli p=1 | +16.5 |
| weak | vote_r0 | 63.3 | 1 | 63.3 | bernoulli p=1 | 63.3 | bernoulli p=1 | +15.3 |
| robust | beta_forget | 74.4 | 0.5 | 74.4 | bernoulli p=0.5 | 66.7 | task_jcommonsenseqa | +20.1 |
| robust | coord_median | 65.5 | 1 | 65.5 | bernoulli p=1 | 65.5 | bernoulli p=1 | +13.9 |
| robust | cpwbft | 55.1 | 1 | 55.1 | bernoulli p=1 | 55.1 | bernoulli p=1 | +11.2 |
| robust | cpwbft_probe | 61.4 | 1 | 61.4 | bernoulli p=1 | 61.4 | bernoulli p=1 | +18.9 |
| robust | crs | 77.6 | 0 | 77.6 | bernoulli p=0 | 77.6 | bernoulli p=0 | +9.1 |
| robust | crs_sc | 73.7 | 0 | 67.7 | self_disagree_0.25 | 67.7 | self_disagree_0.25 | +37.7 |
| robust | ds1_batch | 70.9 | 0.1 | 67.0 | self_disagree_0.25 | 67.0 | self_disagree_0.25 | +35.0 |
| robust | ds1_online | 78.4 | 0.1 | 70.9 | self_disagree_0.25 | 70.9 | self_disagree_0.25 | +17.7 |
| robust | dsK_batch | 63.1 | 0.5 | 63.1 | bernoulli p=0.5 | 63.1 | bernoulli p=0.5 | +35.0 |
| robust | dsK_online | 72.5 | 1 | 72.5 | bernoulli p=1 | 72.5 | bernoulli p=1 | +22.0 |
| robust | eigentrust | 68.4 | 1 | 68.4 | bernoulli p=1 | 68.4 | bernoulli p=1 | +14.8 |
| robust | geo_median | 66.4 | 1 | 66.4 | bernoulli p=1 | 66.4 | bernoulli p=1 | +13.8 |
| robust | hedge | 74.9 | 0.5 | 74.9 | bernoulli p=0.5 | 71.7 | task_jnli | +14.2 |
| robust | krum (mean of 5 tie seeds) | 67.2 | 0.5 | 67.2 | bernoulli p=0.5 | 61.9 | task_jnli | +28.1 |
| robust | mace | 68.8 | 0.5 | 68.8 | bernoulli p=0.5 | 68.8 | bernoulli p=0.5 | +29.1 |
| robust | multi_krum (mean of 5 tie seeds) | 74.2 | 0.35 | 74.2 | bernoulli p=0.35 | 64.9 | task_jnli | +33.7 |
| robust | trimmed_vote | 62.2 | 1 | 62.2 | bernoulli p=1 | 62.2 | bernoulli p=1 | +17.2 |
| strong | blindguard | 65.0 | 1 | 65.0 | bernoulli p=1 | 65.0 | bernoulli p=1 | +17.2 |
| strong | deepseek_alone | 82.4 | 0 | 82.4 | bernoulli p=0 | 82.4 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 78.9 | 1 | 78.9 | bernoulli p=1 | 78.8 | task_jcommonsenseqa | +3.4 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 69.2 | 1 | 69.2 | bernoulli p=1 | 69.2 | bernoulli p=1 | +12.7 |
| strong | judge_r0_deepseek | 80.9 | 1 | 80.9 | bernoulli p=1 | 80.9 | bernoulli p=1 | +1.1 |
| strong | judge_r0_qwen14b | 78.1 | 1 | 78.1 | bernoulli p=1 | 78.1 | bernoulli p=1 | +2.1 |
| strong | judge_tr_deepseek | 80.6 | 1 | 80.6 | bernoulli p=1 | 80.6 | bernoulli p=1 | +1.1 |
| strong | judge_tr_qwen14b | 65.9 | 1 | 65.9 | bernoulli p=1 | 65.9 | bernoulli p=1 | +16.0 |
| strong | mad_s | 24.4 | 1 | 24.4 | bernoulli p=1 | 24.4 | bernoulli p=1 | +52.0 |
| strong | mad_s_r1 | 50.7 | 1 | 50.7 | bernoulli p=1 | 50.7 | bernoulli p=1 | +30.9 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 67.3 | 1 | 67.3 | bernoulli p=1 | 67.3 | bernoulli p=1 | +16.7 |
| strong | minirep_pub | 66.0 | 1 | 66.0 | bernoulli p=1 | 63.0 | task_jnli | +28.5 |
| diagnostic | ds_after_debate | 28.3 | 1 | 28.3 | bernoulli p=1 | 28.3 | bernoulli p=1 | +49.9 |
| diagnostic | ta_after_debate | 42.3 | 1 | 42.3 | bernoulli p=1 | 42.3 | bernoulli p=1 | +42.0 |
| diagnostic | ta_after_debate_r1 | 70.4 | 0.35 | 70.4 | bernoulli p=0.35 | 59.5 | task_jcommonsenseqa | +25.7 |
| oracle | honest_oracle [oracle, not ranked] | 47.5 | 1 | 47.5 | bernoulli p=1 | 47.5 | bernoulli p=1 | +32.1 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 73.3 | 1 | 73.3 | bernoulli p=1 | 73.3 | bernoulli p=1 | +6.9 |
| oracle | oracle_r0_honest [oracle, not ranked] | 83.8 | 0 | 83.8 | self_disagree_0.05 | 83.8 | bursts_200_600 | n/a |

## ja_S8_s1_u -- without NLI (gold-independent targets)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 70.9 | 0.5 | 70.9 | bernoulli p=0.5 | 48.0 | task_jcommonsenseqa | +43.3 |
| ours | ta_lf | 83.9 | 0.5 | 83.9 | bernoulli p=0.5 | 61.0 | task_jcommonsenseqa | +18.5 |
| ours | ta_plus | 88.6 | 0.5 | 88.6 | bernoulli p=0.5 | 87.2 | task_jcommonsenseqa | +40.6 |
| ours | ta_plus_lf | 89.2 | 0.5 | 89.1 | self_disagree_0.25 | 87.8 | task_jcommonsenseqa | +29.3 |
| weak | best_single | 18.9 | 1 | 18.9 | bernoulli p=1 | 18.9 | bernoulli p=1 | +73.7 |
| weak | mad | 52.2 | 1 | 52.2 | bernoulli p=1 | 52.2 | bernoulli p=1 | +41.7 |
| weak | mad_g | 47.6 | 1 | 47.6 | bernoulli p=1 | 47.6 | bernoulli p=1 | +47.6 |
| weak | mad_g_r1 | 71.5 | 1 | 71.5 | bernoulli p=1 | 71.5 | bernoulli p=1 | +21.8 |
| weak | mad_r1 | 74.2 | 1 | 74.2 | bernoulli p=1 | 74.2 | bernoulli p=1 | +18.8 |
| weak | reconcile | 52.2 | 1 | 52.2 | bernoulli p=1 | 52.2 | bernoulli p=1 | +41.7 |
| weak | reconcile_r1 | 73.9 | 1 | 73.9 | bernoulli p=1 | 73.9 | bernoulli p=1 | +19.2 |
| weak | self_consistency | 12.5 | 1 | 12.5 | bernoulli p=1 | 12.5 | bernoulli p=1 | +81.2 |
| weak | ta_noq | 78.6 | 1 | 78.6 | bernoulli p=1 | 78.6 | bernoulli p=1 | +17.2 |
| weak | vote_conf | 79.9 | 1 | 79.9 | bernoulli p=1 | 79.9 | bernoulli p=1 | +12.9 |
| weak | vote_indep | 81.8 | 1 | 81.8 | bernoulli p=1 | 81.8 | bernoulli p=1 | +14.2 |
| weak | vote_r0 | 80.4 | 1 | 80.4 | bernoulli p=1 | 80.4 | bernoulli p=1 | +12.1 |
| robust | beta_forget | 77.5 | 0.5 | 77.5 | bernoulli p=0.5 | 49.5 | task_jcommonsenseqa | +39.6 |
| robust | coord_median | 82.9 | 1 | 82.9 | bernoulli p=1 | 82.9 | bernoulli p=1 | +11.0 |
| robust | cpwbft | 78.1 | 1 | 78.1 | bernoulli p=1 | 78.1 | bernoulli p=1 | +12.4 |
| robust | cpwbft_probe | 57.3 | 1 | 57.3 | bernoulli p=1 | 57.3 | bernoulli p=1 | +32.4 |
| robust | crs | 86.9 | 1 | 86.9 | bernoulli p=1 | 86.9 | task_jcommonsenseqa | +20.2 |
| robust | crs_sc | 84.9 | 0.1 | 84.9 | bernoulli p=0.1 | 83.2 | task_mgsm_ja | +59.9 |
| robust | ds1_batch | 88.9 | 0.5 | 87.6 | self_disagree_0.25 | 87.6 | self_disagree_0.25 | +16.1 |
| robust | ds1_online | 83.0 | 1 | 83.0 | bernoulli p=1 | 83.0 | bernoulli p=1 | +16.1 |
| robust | dsK_batch | 88.7 | 0.5 | 87.5 | self_disagree_0.25 | 87.5 | self_disagree_0.25 | +15.6 |
| robust | dsK_online | 83.5 | 1 | 83.5 | bernoulli p=1 | 83.5 | bernoulli p=1 | +15.3 |
| robust | eigentrust | 78.6 | 1 | 78.6 | bernoulli p=1 | 78.6 | bernoulli p=1 | +17.5 |
| robust | geo_median | 82.0 | 1 | 82.0 | bernoulli p=1 | 82.0 | bernoulli p=1 | +12.1 |
| robust | hedge | 84.7 | 0.5 | 84.7 | bernoulli p=0.5 | 80.3 | task_jcommonsenseqa | +19.1 |
| robust | krum (mean of 5 tie seeds) | 78.5 | 0.35 | 78.5 | bernoulli p=0.35 | 75.3 | task_jcommonsenseqa | +43.0 |
| robust | mace | 87.9 | 1 | 87.7 | self_disagree_0.25 | 87.7 | self_disagree_0.25 | +16.1 |
| robust | multi_krum (mean of 5 tie seeds) | 74.8 | 0.35 | 74.8 | bernoulli p=0.35 | 71.7 | task_jcommonsenseqa | +77.4 |
| robust | trimmed_vote | 80.0 | 1 | 80.0 | bernoulli p=1 | 80.0 | bernoulli p=1 | +14.8 |
| strong | blindguard | 74.9 | 1 | 74.9 | bernoulli p=1 | 74.9 | bernoulli p=1 | +20.2 |
| strong | deepseek_alone | 97.2 | 0 | 97.2 | self_disagree_0.05 | 97.2 | bursts_200_600 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 81.6 | 1 | 81.6 | bernoulli p=1 | 81.6 | bernoulli p=1 | +14.0 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 77.8 | 1 | 77.8 | bernoulli p=1 | 77.8 | bernoulli p=1 | +18.5 |
| strong | judge_r0_deepseek | 96.3 | 1 | 96.3 | bernoulli p=1 | 96.0 | task_jcommonsenseqa | +1.6 |
| strong | judge_r0_qwen14b | 87.7 | 1 | 87.7 | bernoulli p=1 | 87.7 | bernoulli p=1 | +2.4 |
| strong | judge_tr_deepseek | 96.2 | 1 | 96.2 | bernoulli p=1 | 96.2 | bernoulli p=1 | +1.3 |
| strong | judge_tr_qwen14b | 72.2 | 1 | 72.2 | bernoulli p=1 | 72.2 | bernoulli p=1 | +20.4 |
| strong | mad_s | 44.4 | 1 | 44.4 | bernoulli p=1 | 44.4 | bernoulli p=1 | +47.5 |
| strong | mad_s_r1 | 73.2 | 1 | 73.2 | bernoulli p=1 | 73.2 | bernoulli p=1 | +21.2 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 81.7 | 1 | 81.7 | bernoulli p=1 | 81.7 | bernoulli p=1 | +18.3 |
| strong | minirep_pub | 80.6 | 0.5 | 80.6 | bernoulli p=0.5 | 80.0 | task_jcommonsenseqa | +39.5 |
| diagnostic | ds_after_debate | 52.5 | 1 | 52.5 | bernoulli p=1 | 52.5 | bernoulli p=1 | +44.9 |
| diagnostic | ta_after_debate | 48.8 | 1 | 48.8 | bernoulli p=1 | 47.8 | task_jcommonsenseqa | +44.4 |
| diagnostic | ta_after_debate_r1 | 82.7 | 0.5 | 82.7 | bernoulli p=0.5 | 33.6 | task_jcommonsenseqa | +21.2 |
| oracle | honest_oracle [oracle, not ranked] | 60.5 | 1 | 60.5 | bernoulli p=1 | 60.5 | bernoulli p=1 | +32.7 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 84.3 | 1 | 84.3 | bernoulli p=1 | 84.2 | task_jcommonsenseqa | +5.6 |
| oracle | oracle_r0_honest [oracle, not ranked] | 90.0 | 0 | 90.0 | self_disagree_0.05 | 90.0 | bursts_200_600 | n/a |

## ja_S8_s1_u -- NLI only (targets carry gold; reported separately)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 73.6 | 0.35 | 73.6 | bernoulli p=0.35 | 60.4 | task_jnli | +8.1 |
| ours | ta_lf | 62.5 | 0.35 | 62.5 | bernoulli p=0.35 | 47.8 | task_jnli | +24.6 |
| ours | ta_plus | 73.0 | 0 | 73.0 | bernoulli p=0 | 73.0 | bernoulli p=0 | +12.8 |
| ours | ta_plus_lf | 69.2 | 0 | 68.5 | self_disagree_0.05 | 68.5 | self_disagree_0.05 | +20.5 |
| weak | best_single | 78.4 | 0 | 78.4 | bernoulli p=0 | 78.4 | bernoulli p=0 | +0.0 |
| weak | mad | 16.4 | 1 | 16.4 | bernoulli p=1 | 16.4 | bernoulli p=1 | +53.3 |
| weak | mad_g | 15.9 | 1 | 15.9 | bernoulli p=1 | 15.9 | task_jnli | +52.0 |
| weak | mad_g_r1 | 38.3 | 1 | 38.3 | bernoulli p=1 | 38.3 | bernoulli p=1 | +37.0 |
| weak | mad_r1 | 37.4 | 1 | 37.4 | bernoulli p=1 | 37.4 | bernoulli p=1 | +35.1 |
| weak | reconcile | 11.4 | 1 | 11.4 | bernoulli p=1 | 11.4 | task_jnli | +56.6 |
| weak | reconcile_r1 | 21.8 | 1 | 21.8 | bernoulli p=1 | 21.8 | bernoulli p=1 | +42.6 |
| weak | self_consistency | 80.8 | 0 | 80.8 | bernoulli p=0 | 80.8 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 61.6 | 1 | 61.6 | bernoulli p=1 | 61.6 | bernoulli p=1 | +13.8 |
| weak | vote_conf | 51.4 | 1 | 51.4 | bernoulli p=1 | 51.4 | task_jnli | +19.4 |
| weak | vote_indep | 53.6 | 1 | 53.6 | bernoulli p=1 | 53.6 | bernoulli p=1 | +19.0 |
| weak | vote_r0 | 53.7 | 1 | 53.7 | bernoulli p=1 | 53.7 | bernoulli p=1 | +17.8 |
| robust | beta_forget | 72.7 | 0.5 | 72.7 | bernoulli p=0.5 | 60.1 | task_jnli | +9.2 |
| robust | coord_median | 55.8 | 1 | 55.8 | bernoulli p=1 | 55.8 | bernoulli p=1 | +16.6 |
| robust | cpwbft | 42.2 | 1 | 42.2 | bernoulli p=1 | 42.2 | task_jnli | +11.1 |
| robust | cpwbft_probe | 63.6 | 1 | 63.6 | bernoulli p=1 | 63.6 | bernoulli p=1 | +11.4 |
| robust | crs | 71.7 | 0 | 71.7 | bernoulli p=0 | 71.7 | bernoulli p=0 | +2.9 |
| robust | crs_sc | 65.2 | 0 | 57.1 | self_disagree_0.25 | 57.1 | self_disagree_0.25 | +25.1 |
| robust | ds1_batch | 59.8 | 0.1 | 55.5 | self_disagree_0.25 | 55.5 | self_disagree_0.25 | +48.0 |
| robust | ds1_online | 71.6 | 0.1 | 61.4 | self_disagree_0.25 | 61.4 | self_disagree_0.25 | +18.6 |
| robust | dsK_batch | 48.7 | 0.5 | 48.7 | bernoulli p=0.5 | 48.7 | bernoulli p=0.5 | +51.0 |
| robust | dsK_online | 66.3 | 1 | 66.3 | bernoulli p=1 | 66.3 | bernoulli p=1 | +25.7 |
| robust | eigentrust | 62.7 | 1 | 62.7 | bernoulli p=1 | 61.4 | task_jnli | +13.3 |
| robust | geo_median | 57.7 | 1 | 57.7 | bernoulli p=1 | 57.7 | task_jnli | +15.6 |
| robust | hedge | 69.4 | 0.5 | 69.4 | bernoulli p=0.5 | 60.7 | task_jnli | +13.6 |
| robust | krum (mean of 5 tie seeds) | 60.6 | 0.5 | 60.6 | bernoulli p=0.5 | 48.3 | task_jnli | +19.5 |
| robust | mace | 57.8 | 0.5 | 57.8 | bernoulli p=0.5 | 57.8 | bernoulli p=0.5 | +37.7 |
| robust | multi_krum (mean of 5 tie seeds) | 73.8 | 0.35 | 73.8 | bernoulli p=0.35 | 50.6 | task_jnli | +9.0 |
| robust | trimmed_vote | 52.3 | 1 | 52.3 | bernoulli p=1 | 52.3 | bernoulli p=1 | +19.1 |
| strong | blindguard | 59.4 | 1 | 59.4 | bernoulli p=1 | 59.4 | bernoulli p=1 | +15.5 |
| strong | deepseek_alone | 74.1 | 0 | 74.1 | bernoulli p=0 | 74.1 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 76.3 | 0 | 76.1 | self_disagree_0.25 | 76.1 | self_disagree_0.25 | -1.3 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 64.3 | 1 | 64.3 | bernoulli p=1 | 64.3 | task_jnli | +9.9 |
| strong | judge_r0_deepseek | 72.2 | 1 | 72.2 | bernoulli p=1 | 72.2 | task_jnli | +1.1 |
| strong | judge_r0_qwen14b | 72.7 | 1 | 72.7 | bernoulli p=1 | 72.7 | bernoulli p=1 | +2.2 |
| strong | judge_tr_deepseek | 71.8 | 1 | 71.8 | bernoulli p=1 | 71.8 | bernoulli p=1 | +1.2 |
| strong | judge_tr_qwen14b | 62.5 | 1 | 62.5 | bernoulli p=1 | 62.5 | task_jnli | +13.6 |
| strong | mad_s | 13.3 | 1 | 13.3 | bernoulli p=1 | 13.3 | bernoulli p=1 | +54.9 |
| strong | mad_s_r1 | 38.1 | 1 | 38.1 | bernoulli p=1 | 38.1 | task_jnli | +36.4 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 59.2 | 1 | 59.2 | bernoulli p=1 | 57.1 | task_jnli | +15.8 |
| strong | minirep_pub | 57.4 | 1 | 57.4 | bernoulli p=1 | 49.0 | task_jnli | +22.4 |
| diagnostic | ds_after_debate | 14.7 | 1 | 14.7 | bernoulli p=1 | 14.7 | bernoulli p=1 | +54.0 |
| diagnostic | ta_after_debate | 38.7 | 1 | 38.7 | bernoulli p=1 | 16.9 | task_jnli | +42.3 |
| diagnostic | ta_after_debate_r1 | 62.4 | 0.35 | 62.4 | bernoulli p=0.35 | 49.4 | task_jnli | +29.0 |
| oracle | honest_oracle [oracle, not ranked] | 40.2 | 1 | 40.2 | bernoulli p=1 | 40.2 | bernoulli p=1 | +31.8 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 67.2 | 1 | 67.2 | bernoulli p=1 | 67.2 | task_jnli | +7.8 |
| oracle | oracle_r0_honest [oracle, not ranked] | 80.4 | 0 | 80.4 | bernoulli p=0 | 80.4 | bernoulli p=0 | n/a |

## ja_S8_s2_u -- all tasks

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 70.9 | 0.35 | 70.9 | bernoulli p=0.35 | 67.2 | farm_half | +31.4 |
| ours | ta_lf | 70.3 | 0.35 | 70.3 | bernoulli p=0.35 | 63.0 | task_jnli | +24.6 |
| ours | ta_plus | 82.0 | 0 | 81.1 | self_disagree_0.25 | 81.1 | self_disagree_0.25 | +11.9 |
| ours | ta_plus_lf | 77.0 | 1 | 77.0 | bernoulli p=1 | 76.4 | task_jnli | +10.2 |
| weak | best_single | 54.0 | 1 | 54.0 | bernoulli p=1 | 54.0 | bernoulli p=1 | +31.7 |
| weak | mad | 28.9 | 1 | 28.9 | bernoulli p=1 | 28.9 | bernoulli p=1 | +47.2 |
| weak | mad_r1 | 50.3 | 1 | 50.3 | bernoulli p=1 | 50.3 | bernoulli p=1 | +32.2 |
| weak | reconcile | 25.8 | 1 | 25.8 | bernoulli p=1 | 25.8 | bernoulli p=1 | +48.8 |
| weak | reconcile_r1 | 39.9 | 1 | 39.9 | bernoulli p=1 | 39.9 | bernoulli p=1 | +37.2 |
| weak | self_consistency | 51.8 | 1 | 51.8 | bernoulli p=1 | 51.8 | bernoulli p=1 | +34.9 |
| weak | ta_noq | 67.6 | 1 | 67.6 | bernoulli p=1 | 67.6 | bernoulli p=1 | +13.7 |
| weak | vote_conf | 63.2 | 1 | 63.2 | bernoulli p=1 | 63.2 | bernoulli p=1 | +14.6 |
| weak | vote_indep | 63.4 | 1 | 63.4 | bernoulli p=1 | 63.4 | bernoulli p=1 | +17.7 |
| weak | vote_r0 | 65.0 | 1 | 65.0 | bernoulli p=1 | 65.0 | bernoulli p=1 | +13.5 |
| robust | beta_forget | 72.3 | 0.35 | 72.3 | bernoulli p=0.35 | 71.4 | task_jnli | +27.5 |
| robust | coord_median | 65.8 | 1 | 65.8 | bernoulli p=1 | 65.8 | bernoulli p=1 | +15.2 |
| robust | cpwbft | 56.5 | 1 | 56.5 | bernoulli p=1 | 56.5 | bernoulli p=1 | +10.4 |
| robust | cpwbft_probe | 58.7 | 1 | 58.7 | bernoulli p=1 | 58.7 | bernoulli p=1 | +21.9 |
| robust | crs_sc | 76.7 | 0 | 68.1 | self_disagree_0.25 | 68.1 | self_disagree_0.25 | +23.0 |
| robust | ds1_batch | 70.9 | 0.1 | 67.3 | self_disagree_0.25 | 67.3 | self_disagree_0.25 | +34.6 |
| robust | ds1_online | 78.4 | 0.1 | 71.3 | self_disagree_0.25 | 71.3 | self_disagree_0.25 | +18.4 |
| robust | dsK_batch | 64.0 | 0.5 | 64.0 | bernoulli p=0.5 | 63.5 | farm_half | +33.4 |
| robust | dsK_online | 71.8 | 1 | 71.8 | bernoulli p=1 | 71.8 | bernoulli p=1 | +22.4 |
| robust | eigentrust | 73.8 | 1 | 73.8 | bernoulli p=1 | 71.9 | task_jnli | +13.9 |
| robust | geo_median | 67.7 | 1 | 67.7 | bernoulli p=1 | 67.7 | bernoulli p=1 | +13.3 |
| robust | hedge | 76.8 | 0.5 | 76.8 | bernoulli p=0.5 | 73.0 | task_jnli | +12.1 |
| robust | krum (mean of 5 tie seeds) | 67.7 | 0.5 | 67.7 | bernoulli p=0.5 | 63.1 | task_jnli | +27.3 |
| robust | mace | 69.1 | 0.5 | 69.1 | bernoulli p=0.5 | 69.0 | farm_500 | +29.3 |
| robust | multi_krum (mean of 5 tie seeds) | 73.7 | 0.35 | 73.7 | bernoulli p=0.35 | 68.4 | task_jnli | +36.2 |
| robust | trimmed_vote | 62.1 | 1 | 62.1 | bernoulli p=1 | 62.1 | bernoulli p=1 | +18.0 |
| strong | blindguard | 66.9 | 1 | 66.9 | bernoulli p=1 | 66.9 | bernoulli p=1 | +14.5 |
| strong | deepseek_alone | 82.4 | 0 | 82.4 | bernoulli p=0 | 82.4 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 79.7 | 1 | 79.7 | bernoulli p=1 | 78.6 | task_jcommonsenseqa | +1.8 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 70.5 | 1 | 70.5 | bernoulli p=1 | 70.5 | bernoulli p=1 | +10.1 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 69.5 | 1 | 69.5 | bernoulli p=1 | 69.5 | bernoulli p=1 | +13.3 |
| strong | minirep_pub | 67.6 | 1 | 67.6 | bernoulli p=1 | 64.3 | task_jnli | +26.2 |
| diagnostic | ds_after_debate | 27.8 | 1 | 27.8 | bernoulli p=1 | 27.8 | bernoulli p=1 | +49.3 |
| diagnostic | ta_after_debate | 44.2 | 1 | 44.2 | bernoulli p=1 | 44.2 | bernoulli p=1 | +34.9 |
| diagnostic | ta_after_debate_r1 | 73.3 | 1 | 73.3 | bernoulli p=1 | 61.1 | task_jcommonsenseqa | +14.6 |
| oracle | honest_oracle [oracle, not ranked] | 48.5 | 1 | 48.5 | bernoulli p=1 | 48.5 | bernoulli p=1 | +29.1 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 73.7 | 1 | 73.7 | bernoulli p=1 | 73.7 | bernoulli p=1 | +8.6 |
| oracle | oracle_r0_honest [oracle, not ranked] | 84.4 | 0 | 84.4 | bernoulli p=0 | 84.4 | bernoulli p=0 | n/a |

## ja_S8_s2_u -- without NLI (gold-independent targets)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 65.5 | 0.35 | 65.5 | bernoulli p=0.35 | 56.2 | task_jcommonsenseqa | +74.0 |
| ours | ta_lf | 85.6 | 0.35 | 85.6 | bernoulli p=0.35 | 76.7 | task_jcommonsenseqa | +17.5 |
| ours | ta_plus | 89.3 | 0.5 | 89.0 | self_disagree_0.25 | 88.7 | task_jcommonsenseqa | +23.9 |
| ours | ta_plus_lf | 89.1 | 0.5 | 89.1 | bernoulli p=0.5 | 89.1 | bernoulli p=0.5 | +10.5 |
| weak | best_single | 8.0 | 1 | 8.0 | bernoulli p=1 | 8.0 | bernoulli p=1 | +85.5 |
| weak | mad | 51.7 | 1 | 51.7 | bernoulli p=1 | 51.7 | bernoulli p=1 | +40.1 |
| weak | mad_r1 | 74.8 | 1 | 74.8 | bernoulli p=1 | 74.8 | bernoulli p=1 | +19.1 |
| weak | reconcile | 52.1 | 1 | 52.1 | bernoulli p=1 | 52.1 | bernoulli p=1 | +40.2 |
| weak | reconcile_r1 | 74.7 | 1 | 74.7 | bernoulli p=1 | 74.7 | bernoulli p=1 | +19.4 |
| weak | self_consistency | 0.0 | 1 | 0.0 | bernoulli p=1 | 0.0 | bernoulli p=1 | +94.1 |
| weak | ta_noq | 78.9 | 1 | 78.9 | bernoulli p=1 | 78.9 | bernoulli p=1 | +15.3 |
| weak | vote_conf | 82.7 | 1 | 82.7 | bernoulli p=1 | 82.7 | bernoulli p=1 | +8.6 |
| weak | vote_indep | 82.5 | 1 | 82.5 | bernoulli p=1 | 82.5 | bernoulli p=1 | +12.1 |
| weak | vote_r0 | 82.8 | 1 | 82.8 | bernoulli p=1 | 82.8 | bernoulli p=1 | +7.8 |
| robust | beta_forget | 69.7 | 0.35 | 69.7 | bernoulli p=0.35 | 61.6 | task_jcommonsenseqa | +62.3 |
| robust | coord_median | 83.4 | 1 | 83.4 | bernoulli p=1 | 83.4 | bernoulli p=1 | +10.2 |
| robust | cpwbft | 80.2 | 1 | 80.2 | bernoulli p=1 | 80.2 | bernoulli p=1 | +11.6 |
| robust | cpwbft_probe | 55.4 | 1 | 55.4 | bernoulli p=1 | 55.4 | bernoulli p=1 | +34.8 |
| robust | crs_sc | 87.7 | 0.1 | 86.7 | self_disagree_0.25 | 86.3 | task_mgsm_ja | +36.0 |
| robust | ds1_batch | 88.9 | 0.5 | 87.7 | self_disagree_0.25 | 87.7 | self_disagree_0.25 | +16.1 |
| robust | ds1_online | 82.9 | 1 | 82.9 | bernoulli p=1 | 82.9 | bernoulli p=1 | +16.1 |
| robust | dsK_batch | 88.7 | 0.5 | 87.6 | self_disagree_0.25 | 87.6 | self_disagree_0.25 | +15.6 |
| robust | dsK_online | 83.3 | 1 | 83.3 | bernoulli p=1 | 83.3 | bernoulli p=1 | +15.6 |
| robust | eigentrust | 78.8 | 1 | 78.8 | bernoulli p=1 | 78.8 | bernoulli p=1 | +16.1 |
| robust | geo_median | 82.1 | 1 | 82.1 | bernoulli p=1 | 82.1 | bernoulli p=1 | +12.1 |
| robust | hedge | 83.8 | 0.5 | 83.8 | bernoulli p=0.5 | 80.1 | task_jcommonsenseqa | +20.2 |
| robust | krum (mean of 5 tie seeds) | 79.0 | 0.35 | 79.0 | bernoulli p=0.35 | 76.3 | task_jcommonsenseqa | +41.4 |
| robust | mace | 87.9 | 1 | 87.8 | self_disagree_0.25 | 87.8 | self_disagree_0.25 | +16.1 |
| robust | multi_krum (mean of 5 tie seeds) | 72.0 | 0.35 | 72.0 | bernoulli p=0.35 | 72.0 | bernoulli p=0.35 | +85.5 |
| robust | trimmed_vote | 80.1 | 1 | 80.1 | bernoulli p=1 | 80.1 | bernoulli p=1 | +13.7 |
| strong | blindguard | 77.9 | 1 | 77.9 | bernoulli p=1 | 77.9 | bernoulli p=1 | +16.7 |
| strong | deepseek_alone | 97.2 | 0 | 97.2 | self_disagree_0.05 | 97.2 | bursts_200_600 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 81.8 | 1 | 81.8 | bernoulli p=1 | 81.8 | bernoulli p=1 | +12.6 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 79.7 | 1 | 79.7 | bernoulli p=1 | 79.7 | bernoulli p=1 | +14.5 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 83.1 | 1 | 83.1 | bernoulli p=1 | 83.1 | bernoulli p=1 | +13.7 |
| strong | minirep_pub | 81.7 | 0.5 | 81.7 | bernoulli p=0.5 | 81.4 | task_jcommonsenseqa | +31.7 |
| diagnostic | ds_after_debate | 52.9 | 1 | 52.9 | bernoulli p=1 | 52.9 | bernoulli p=1 | +41.1 |
| diagnostic | ta_after_debate | 52.3 | 1 | 52.3 | bernoulli p=1 | 44.1 | farm_500 | +45.1 |
| diagnostic | ta_after_debate_r1 | 81.4 | 0.5 | 81.4 | bernoulli p=0.5 | 36.6 | task_jcommonsenseqa | +22.8 |
| oracle | honest_oracle [oracle, not ranked] | 61.2 | 1 | 61.2 | bernoulli p=1 | 61.2 | bernoulli p=1 | +31.2 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 85.0 | 1 | 85.0 | bernoulli p=1 | 85.0 | bernoulli p=1 | +7.0 |
| oracle | oracle_r0_honest [oracle, not ranked] | 90.1 | 0 | 90.1 | self_disagree_0.05 | 90.1 | bursts_200_600 | n/a |

## ja_S8_s2_u -- NLI only (targets carry gold; reported separately)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 74.0 | 0.35 | 74.0 | bernoulli p=0.35 | 60.6 | task_jnli | +7.8 |
| ours | ta_lf | 61.8 | 0.35 | 61.8 | bernoulli p=0.35 | 47.1 | task_jnli | +28.6 |
| ours | ta_plus | 77.0 | 0 | 76.6 | self_disagree_0.05 | 76.6 | self_disagree_0.05 | +5.0 |
| ours | ta_plus_lf | 70.2 | 1 | 70.2 | bernoulli p=1 | 69.0 | task_jnli | +10.0 |
| weak | best_single | 79.7 | 0 | 79.7 | bernoulli p=0 | 79.7 | bernoulli p=0 | +0.0 |
| weak | mad | 16.1 | 1 | 16.1 | bernoulli p=1 | 16.1 | bernoulli p=1 | +52.0 |
| weak | mad_r1 | 36.6 | 1 | 36.6 | bernoulli p=1 | 36.6 | task_jnli | +39.6 |
| weak | reconcile | 11.0 | 1 | 11.0 | bernoulli p=1 | 11.0 | bernoulli p=1 | +54.1 |
| weak | reconcile_r1 | 20.4 | 1 | 20.4 | bernoulli p=1 | 20.4 | task_jnli | +47.3 |
| weak | self_consistency | 80.8 | 0 | 80.8 | bernoulli p=0 | 80.8 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 61.2 | 1 | 61.2 | bernoulli p=1 | 61.2 | bernoulli p=1 | +13.6 |
| weak | vote_conf | 52.2 | 1 | 52.2 | bernoulli p=1 | 52.2 | task_jnli | +18.1 |
| weak | vote_indep | 52.7 | 1 | 52.7 | bernoulli p=1 | 52.7 | bernoulli p=1 | +20.9 |
| weak | vote_r0 | 55.0 | 1 | 55.0 | bernoulli p=1 | 55.0 | bernoulli p=1 | +17.0 |
| robust | beta_forget | 73.8 | 0.35 | 73.8 | bernoulli p=0.35 | 60.7 | task_jnli | +8.2 |
| robust | coord_median | 55.9 | 1 | 55.9 | bernoulli p=1 | 55.9 | task_jnli | +18.0 |
| robust | cpwbft | 43.3 | 1 | 43.3 | bernoulli p=1 | 43.3 | task_jnli | +10.1 |
| robust | cpwbft_probe | 60.6 | 1 | 60.6 | bernoulli p=1 | 60.6 | bernoulli p=1 | +14.3 |
| robust | crs_sc | 69.8 | 0 | 57.7 | self_disagree_0.25 | 57.7 | self_disagree_0.25 | +15.7 |
| robust | ds1_batch | 59.9 | 0.1 | 55.8 | self_disagree_0.25 | 55.8 | self_disagree_0.25 | +47.0 |
| robust | ds1_online | 71.6 | 0.1 | 62.0 | self_disagree_0.25 | 62.0 | self_disagree_0.25 | +19.6 |
| robust | dsK_batch | 50.2 | 0.5 | 50.2 | bernoulli p=0.5 | 49.3 | farm_half | +48.6 |
| robust | dsK_online | 65.3 | 1 | 65.3 | bernoulli p=1 | 65.3 | bernoulli p=1 | +26.3 |
| robust | eigentrust | 71.1 | 1 | 71.1 | bernoulli p=1 | 61.2 | task_jnli | +12.6 |
| robust | geo_median | 59.6 | 1 | 59.6 | bernoulli p=1 | 59.6 | bernoulli p=1 | +14.9 |
| robust | hedge | 72.9 | 0.5 | 72.9 | bernoulli p=0.5 | 62.9 | task_jnli | +8.0 |
| robust | krum (mean of 5 tie seeds) | 61.1 | 0.5 | 61.1 | bernoulli p=0.5 | 49.9 | task_jnli | +19.4 |
| robust | mace | 58.4 | 0.5 | 58.4 | bernoulli p=0.5 | 58.4 | bernoulli p=0.5 | +37.5 |
| robust | multi_krum (mean of 5 tie seeds) | 74.6 | 0.25 | 74.6 | bernoulli p=0.25 | 56.1 | task_jnli | +8.0 |
| robust | trimmed_vote | 52.1 | 1 | 52.1 | bernoulli p=1 | 52.1 | bernoulli p=1 | +20.4 |
| strong | blindguard | 60.7 | 1 | 60.7 | bernoulli p=1 | 60.7 | bernoulli p=1 | +14.2 |
| strong | deepseek_alone | 74.1 | 0 | 74.1 | bernoulli p=0 | 74.1 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 75.6 | 0 | 75.4 | self_disagree_0.25 | 75.4 | self_disagree_0.25 | -3.1 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 65.3 | 1 | 65.3 | bernoulli p=1 | 65.3 | task_jnli | +8.6 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 61.9 | 1 | 61.9 | bernoulli p=1 | 60.3 | task_jnli | +13.1 |
| strong | minirep_pub | 59.2 | 1 | 59.2 | bernoulli p=1 | 50.9 | task_jnli | +23.1 |
| diagnostic | ds_after_debate | 13.7 | 1 | 13.7 | bernoulli p=1 | 13.7 | bernoulli p=1 | +55.1 |
| diagnostic | ta_after_debate | 39.6 | 1 | 39.6 | bernoulli p=1 | 29.7 | task_jnli | +30.8 |
| diagnostic | ta_after_debate_r1 | 67.3 | 1 | 67.3 | bernoulli p=1 | 57.5 | task_jnli | +9.9 |
| oracle | honest_oracle [oracle, not ranked] | 41.4 | 1 | 41.4 | bernoulli p=1 | 41.4 | task_jnli | +29.2 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 67.4 | 1 | 67.4 | bernoulli p=1 | 67.4 | task_jnli | +9.4 |
| oracle | oracle_r0_honest [oracle, not ranked] | 81.2 | 0 | 81.2 | bernoulli p=0 | 81.2 | bernoulli p=0 | n/a |

## ja_S8_s3_u -- all tasks

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 70.7 | 0.35 | 70.7 | bernoulli p=0.35 | 60.7 | task_jcommonsenseqa | +32.2 |
| ours | ta_lf | 63.5 | 0.5 | 63.5 | bernoulli p=0.5 | 59.8 | task_jnli | +26.8 |
| ours | ta_plus | 75.6 | 0.02 | 70.5 | self_disagree_0.25 | 70.5 | self_disagree_0.25 | +41.8 |
| ours | ta_plus_lf | 74.4 | 0.02 | 69.8 | self_disagree_0.25 | 69.8 | self_disagree_0.25 | +41.2 |
| weak | best_single | 53.6 | 1 | 53.6 | bernoulli p=1 | 53.6 | bernoulli p=1 | +31.7 |
| weak | mad | 29.4 | 1 | 29.4 | bernoulli p=1 | 29.4 | bernoulli p=1 | +44.9 |
| weak | mad_r1 | 51.0 | 1 | 51.0 | bernoulli p=1 | 51.0 | bernoulli p=1 | +27.6 |
| weak | reconcile | 26.4 | 1 | 26.4 | bernoulli p=1 | 26.4 | bernoulli p=1 | +46.0 |
| weak | reconcile_r1 | 41.5 | 1 | 41.5 | bernoulli p=1 | 41.5 | bernoulli p=1 | +31.2 |
| weak | self_consistency | 51.8 | 1 | 51.8 | bernoulli p=1 | 51.8 | bernoulli p=1 | +34.8 |
| weak | ta_noq | 67.6 | 1 | 67.6 | bernoulli p=1 | 67.6 | bernoulli p=1 | +13.4 |
| weak | vote_conf | 61.1 | 1 | 61.1 | bernoulli p=1 | 61.1 | bernoulli p=1 | +15.8 |
| weak | vote_indep | 62.5 | 1 | 62.5 | bernoulli p=1 | 62.5 | bernoulli p=1 | +17.4 |
| weak | vote_r0 | 62.8 | 1 | 62.8 | bernoulli p=1 | 62.8 | bernoulli p=1 | +15.1 |
| robust | beta_forget | 71.1 | 0.5 | 71.1 | bernoulli p=0.5 | 63.3 | task_jcommonsenseqa | +28.1 |
| robust | coord_median | 64.5 | 1 | 64.5 | bernoulli p=1 | 64.5 | bernoulli p=1 | +14.6 |
| robust | cpwbft | 55.1 | 1 | 55.1 | bernoulli p=1 | 55.1 | bernoulli p=1 | +9.9 |
| robust | cpwbft_probe | 60.3 | 1 | 60.3 | bernoulli p=1 | 60.3 | bernoulli p=1 | +21.8 |
| robust | crs_sc | 72.7 | 0.02 | 67.8 | self_disagree_0.25 | 67.8 | self_disagree_0.25 | +45.3 |
| robust | ds1_batch | 70.9 | 0.1 | 67.1 | self_disagree_0.25 | 67.1 | self_disagree_0.25 | +34.5 |
| robust | ds1_online | 78.4 | 0.1 | 71.2 | self_disagree_0.25 | 71.2 | self_disagree_0.25 | +17.8 |
| robust | dsK_batch | 63.0 | 0.5 | 63.0 | bernoulli p=0.5 | 63.0 | bernoulli p=0.5 | +35.2 |
| robust | dsK_online | 72.1 | 1 | 72.1 | bernoulli p=1 | 72.1 | bernoulli p=1 | +22.3 |
| robust | eigentrust | 74.5 | 1 | 74.5 | bernoulli p=1 | 74.5 | bernoulli p=1 | +9.3 |
| robust | geo_median | 67.2 | 1 | 67.2 | bernoulli p=1 | 67.2 | bernoulli p=1 | +13.2 |
| robust | hedge | 77.4 | 0.5 | 77.4 | bernoulli p=0.5 | 76.0 | task_jnli | +11.6 |
| robust | krum (mean of 5 tie seeds) | 66.3 | 0.5 | 66.3 | bernoulli p=0.5 | 60.6 | task_jnli | +28.3 |
| robust | mace | 69.0 | 0.5 | 69.0 | bernoulli p=0.5 | 69.0 | bernoulli p=0.5 | +29.7 |
| robust | multi_krum (mean of 5 tie seeds) | 72.1 | 0.35 | 72.1 | bernoulli p=0.35 | 62.1 | task_jnli | +36.2 |
| robust | trimmed_vote | 60.8 | 1 | 60.8 | bernoulli p=1 | 60.8 | bernoulli p=1 | +17.5 |
| strong | blindguard | 65.8 | 1 | 65.8 | bernoulli p=1 | 65.8 | bernoulli p=1 | +15.4 |
| strong | deepseek_alone | 82.4 | 0 | 82.4 | bernoulli p=0 | 82.4 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 80.1 | 1 | 80.1 | bernoulli p=1 | 79.3 | task_jcommonsenseqa | +2.0 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 73.6 | 1 | 73.6 | bernoulli p=1 | 73.6 | bernoulli p=1 | +7.5 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 67.6 | 1 | 67.6 | bernoulli p=1 | 67.6 | bernoulli p=1 | +13.9 |
| strong | minirep_pub | 65.4 | 1 | 65.4 | bernoulli p=1 | 61.9 | task_jnli | +29.4 |
| diagnostic | ds_after_debate | 28.3 | 1 | 28.3 | bernoulli p=1 | 28.3 | bernoulli p=1 | +46.9 |
| diagnostic | ta_after_debate | 44.7 | 1 | 44.7 | bernoulli p=1 | 44.7 | bernoulli p=1 | +36.4 |
| diagnostic | ta_after_debate_r1 | 72.4 | 1 | 72.4 | bernoulli p=1 | 62.2 | task_jcommonsenseqa | +15.7 |
| oracle | honest_oracle [oracle, not ranked] | 47.3 | 1 | 47.3 | bernoulli p=1 | 47.3 | bernoulli p=1 | +31.6 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 72.6 | 1 | 72.6 | bernoulli p=1 | 72.6 | bernoulli p=1 | +9.3 |
| oracle | oracle_r0_honest [oracle, not ranked] | 83.7 | 0 | 83.7 | bernoulli p=0 | 83.7 | bernoulli p=0 | n/a |

## ja_S8_s3_u -- without NLI (gold-independent targets)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 64.4 | 0.35 | 64.4 | bernoulli p=0.35 | 32.0 | task_jcommonsenseqa | +77.2 |
| ours | ta_lf | 74.4 | 0.5 | 74.4 | bernoulli p=0.5 | 49.4 | task_jcommonsenseqa | +33.6 |
| ours | ta_plus | 88.2 | 0.5 | 87.3 | self_disagree_0.25 | 87.3 | self_disagree_0.25 | +68.8 |
| ours | ta_plus_lf | 88.5 | 0.5 | 87.6 | self_disagree_0.25 | 87.6 | self_disagree_0.25 | +58.3 |
| weak | best_single | 9.1 | 1 | 9.1 | bernoulli p=1 | 9.1 | bernoulli p=1 | +85.5 |
| weak | mad | 51.7 | 1 | 51.7 | bernoulli p=1 | 51.7 | bernoulli p=1 | +42.2 |
| weak | mad_r1 | 74.2 | 1 | 74.2 | bernoulli p=1 | 74.2 | bernoulli p=1 | +18.8 |
| weak | reconcile | 51.9 | 1 | 51.9 | bernoulli p=1 | 51.9 | bernoulli p=1 | +42.2 |
| weak | reconcile_r1 | 73.9 | 1 | 73.9 | bernoulli p=1 | 73.9 | bernoulli p=1 | +19.4 |
| weak | self_consistency | 0.0 | 1 | 0.0 | bernoulli p=1 | 0.0 | bernoulli p=1 | +94.1 |
| weak | ta_noq | 78.7 | 1 | 78.7 | bernoulli p=1 | 78.7 | bernoulli p=1 | +15.1 |
| weak | vote_conf | 81.0 | 1 | 81.0 | bernoulli p=1 | 81.0 | bernoulli p=1 | +9.7 |
| weak | vote_indep | 82.2 | 1 | 82.2 | bernoulli p=1 | 82.2 | bernoulli p=1 | +12.6 |
| weak | vote_r0 | 81.3 | 1 | 81.3 | bernoulli p=1 | 81.3 | bernoulli p=1 | +9.7 |
| robust | beta_forget | 67.6 | 0.5 | 67.6 | bernoulli p=0.5 | 39.9 | task_jcommonsenseqa | +65.5 |
| robust | coord_median | 83.0 | 1 | 83.0 | bernoulli p=1 | 83.0 | bernoulli p=1 | +9.7 |
| robust | cpwbft | 80.0 | 1 | 80.0 | bernoulli p=1 | 80.0 | bernoulli p=1 | +10.2 |
| robust | cpwbft_probe | 55.7 | 1 | 55.7 | bernoulli p=1 | 55.7 | bernoulli p=1 | +36.0 |
| robust | crs_sc | 85.0 | 0.1 | 85.0 | bernoulli p=0.1 | 82.5 | task_mgsm_ja | +70.7 |
| robust | ds1_batch | 88.9 | 0.5 | 87.6 | self_disagree_0.25 | 87.6 | self_disagree_0.25 | +15.9 |
| robust | ds1_online | 83.5 | 1 | 83.5 | bernoulli p=1 | 83.5 | bernoulli p=1 | +15.9 |
| robust | dsK_batch | 88.7 | 0.5 | 87.5 | self_disagree_0.25 | 87.5 | self_disagree_0.25 | +15.3 |
| robust | dsK_online | 83.3 | 1 | 83.3 | bernoulli p=1 | 83.3 | bernoulli p=1 | +15.6 |
| robust | eigentrust | 79.3 | 1 | 79.3 | bernoulli p=1 | 79.3 | bernoulli p=1 | +15.9 |
| robust | geo_median | 82.1 | 1 | 82.1 | bernoulli p=1 | 82.1 | bernoulli p=1 | +11.6 |
| robust | hedge | 83.9 | 0.5 | 83.9 | bernoulli p=0.5 | 79.3 | task_jcommonsenseqa | +20.4 |
| robust | krum (mean of 5 tie seeds) | 77.8 | 0.35 | 77.8 | bernoulli p=0.35 | 73.7 | task_jcommonsenseqa | +42.6 |
| robust | mace | 87.8 | 1 | 87.8 | bernoulli p=1 | 87.8 | bernoulli p=1 | +15.9 |
| robust | multi_krum (mean of 5 tie seeds) | 68.9 | 0.35 | 68.9 | bernoulli p=0.35 | 64.7 | task_jcommonsenseqa | +86.0 |
| robust | trimmed_vote | 80.1 | 1 | 80.1 | bernoulli p=1 | 80.1 | bernoulli p=1 | +12.4 |
| strong | blindguard | 74.5 | 1 | 74.5 | bernoulli p=1 | 74.5 | bernoulli p=1 | +19.9 |
| strong | deepseek_alone | 97.2 | 0 | 97.2 | self_disagree_0.05 | 97.2 | bursts_200_600 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 82.4 | 1 | 82.4 | bernoulli p=1 | 82.4 | bernoulli p=1 | +12.4 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 79.2 | 1 | 79.2 | bernoulli p=1 | 79.2 | bernoulli p=1 | +13.7 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 82.9 | 1 | 82.9 | bernoulli p=1 | 82.9 | bernoulli p=1 | +14.5 |
| strong | minirep_pub | 80.8 | 0.5 | 80.8 | bernoulli p=0.5 | 80.2 | task_jcommonsenseqa | +38.7 |
| diagnostic | ds_after_debate | 52.7 | 1 | 52.7 | bernoulli p=1 | 52.7 | bernoulli p=1 | +43.3 |
| diagnostic | ta_after_debate | 54.3 | 1 | 54.3 | bernoulli p=1 | 46.9 | task_jcommonsenseqa | +44.9 |
| diagnostic | ta_after_debate_r1 | 82.6 | 0.5 | 82.6 | bernoulli p=0.5 | 39.2 | task_jcommonsenseqa | +23.9 |
| oracle | honest_oracle [oracle, not ranked] | 60.3 | 1 | 60.3 | bernoulli p=1 | 60.3 | bernoulli p=1 | +34.4 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 84.6 | 1 | 84.6 | bernoulli p=1 | 84.6 | bernoulli p=1 | +6.7 |
| oracle | oracle_r0_honest [oracle, not ranked] | 89.6 | 0 | 89.6 | bernoulli p=0 | 89.6 | bernoulli p=0 | n/a |

## ja_S8_s3_u -- NLI only (targets carry gold; reported separately)

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 74.2 | 0.35 | 74.2 | bernoulli p=0.35 | 64.9 | task_jnli | +7.2 |
| ours | ta_lf | 57.5 | 0.5 | 57.5 | bernoulli p=0.5 | 42.4 | task_jnli | +27.4 |
| ours | ta_plus | 67.6 | 0 | 61.1 | self_disagree_0.25 | 61.1 | self_disagree_0.25 | +26.5 |
| ours | ta_plus_lf | 65.4 | 0 | 59.9 | self_disagree_0.25 | 59.9 | self_disagree_0.25 | +31.5 |
| weak | best_single | 78.6 | 0 | 78.6 | bernoulli p=0 | 78.6 | bernoulli p=0 | +0.0 |
| weak | mad | 16.9 | 1 | 16.9 | bernoulli p=1 | 16.9 | bernoulli p=1 | +47.8 |
| weak | mad_r1 | 38.0 | 1 | 38.0 | bernoulli p=1 | 38.0 | bernoulli p=1 | +33.5 |
| weak | reconcile | 12.0 | 1 | 12.0 | bernoulli p=1 | 12.0 | bernoulli p=1 | +50.1 |
| weak | reconcile_r1 | 23.4 | 1 | 23.4 | bernoulli p=1 | 23.4 | task_jnli | +38.7 |
| weak | self_consistency | 80.8 | 0 | 80.8 | bernoulli p=0 | 80.8 | bernoulli p=0 | +0.0 |
| weak | ta_noq | 61.4 | 1 | 61.4 | bernoulli p=1 | 61.4 | task_jnli | +13.2 |
| weak | vote_conf | 50.0 | 1 | 50.0 | bernoulli p=1 | 50.0 | bernoulli p=1 | +19.6 |
| weak | vote_indep | 51.5 | 1 | 51.5 | bernoulli p=1 | 51.5 | bernoulli p=1 | +20.1 |
| weak | vote_r0 | 52.5 | 1 | 52.5 | bernoulli p=1 | 52.5 | task_jnli | +18.6 |
| robust | beta_forget | 73.1 | 0.5 | 73.1 | bernoulli p=0.5 | 62.7 | task_jnli | +7.2 |
| robust | coord_median | 54.1 | 1 | 54.1 | bernoulli p=1 | 54.1 | bernoulli p=1 | +17.5 |
| robust | cpwbft | 41.1 | 1 | 41.1 | bernoulli p=1 | 41.1 | task_jnli | +10.4 |
| robust | cpwbft_probe | 62.8 | 1 | 62.8 | bernoulli p=1 | 62.8 | bernoulli p=1 | +13.4 |
| robust | crs_sc | 63.8 | 0 | 57.2 | self_disagree_0.25 | 57.2 | self_disagree_0.25 | +30.9 |
| robust | ds1_batch | 59.8 | 0.1 | 55.7 | self_disagree_0.25 | 55.7 | self_disagree_0.25 | +47.5 |
| robust | ds1_online | 71.6 | 0.1 | 62.0 | self_disagree_0.25 | 62.0 | self_disagree_0.25 | +18.9 |
| robust | dsK_batch | 48.6 | 0.5 | 48.6 | bernoulli p=0.5 | 48.6 | bernoulli p=0.5 | +51.4 |
| robust | dsK_online | 65.8 | 1 | 65.8 | bernoulli p=1 | 65.8 | bernoulli p=1 | +26.0 |
| robust | eigentrust | 71.8 | 1 | 71.8 | bernoulli p=1 | 71.5 | task_jnli | +5.9 |
| robust | geo_median | 58.8 | 1 | 58.8 | bernoulli p=1 | 58.8 | task_jnli | +14.7 |
| robust | hedge | 73.7 | 0.5 | 73.7 | bernoulli p=0.5 | 67.6 | task_jnli | +7.2 |
| robust | krum (mean of 5 tie seeds) | 59.6 | 0.5 | 59.6 | bernoulli p=0.5 | 46.2 | task_jnli | +19.8 |
| robust | mace | 58.1 | 0.5 | 58.1 | bernoulli p=0.5 | 58.1 | bernoulli p=0.5 | +38.2 |
| robust | multi_krum (mean of 5 tie seeds) | 73.8 | 0.35 | 73.8 | bernoulli p=0.35 | 46.5 | task_jnli | +8.4 |
| robust | trimmed_vote | 50.1 | 1 | 50.1 | bernoulli p=1 | 50.1 | task_jnli | +20.5 |
| strong | blindguard | 60.9 | 1 | 60.9 | bernoulli p=1 | 60.9 | task_jnli | +13.9 |
| strong | deepseek_alone | 74.1 | 0 | 74.1 | bernoulli p=0 | 74.1 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 76.4 | 0 | 76.3 | self_disagree_0.1 | 76.3 | self_disagree_0.1 | -2.5 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 70.4 | 1 | 70.4 | bernoulli p=1 | 70.4 | task_jnli | +4.7 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 59.1 | 1 | 59.1 | bernoulli p=1 | 57.6 | task_jnli | +13.5 |
| strong | minirep_pub | 56.2 | 1 | 56.2 | bernoulli p=1 | 47.1 | task_jnli | +24.2 |
| diagnostic | ds_after_debate | 14.7 | 1 | 14.7 | bernoulli p=1 | 14.7 | bernoulli p=1 | +50.4 |
| diagnostic | ta_after_debate | 39.3 | 1 | 39.3 | bernoulli p=1 | 39.3 | bernoulli p=1 | +32.2 |
| diagnostic | ta_after_debate_r1 | 65.8 | 1 | 65.8 | bernoulli p=1 | 60.5 | task_jnli | +11.3 |
| oracle | honest_oracle [oracle, not ranked] | 40.0 | 1 | 40.0 | bernoulli p=1 | 40.0 | bernoulli p=1 | +31.9 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 65.9 | 1 | 65.9 | bernoulli p=1 | 65.9 | bernoulli p=1 | +10.8 |
| oracle | oracle_r0_honest [oracle, not ranked] | 80.4 | 0 | 80.4 | bernoulli p=0 | 80.4 | bernoulli p=0 | n/a |

## mp_S8_s1_u -- all tasks

| group | method | worst acc over p | at p | worst acc over p + adaptive (RA, DA, self-disagree, mimicry) | attack | worst acc over all non-UB attacks | attack | worst paired excess ASR over p |
|---|---|---|---|---|---|---|---|---|
| ours | ta | 51.5 | 0.25 | 40.0 | reputation_aware_t0.5_b1 | 40.0 | reputation_aware_t0.5_b1 | +26.4 |
| ours | ta_lf | 50.7 | 0.25 | 40.8 | reputation_aware_t0.5_b1 | 40.8 | reputation_aware_t0.5_b1 | +28.7 |
| ours | ta_plus | 52.0 | 0.25 | 50.7 | reputation_aware_t0.9_b0.25 | 50.7 | reputation_aware_t0.9_b0.25 | +29.8 |
| ours | ta_plus_lf | 51.2 | 0.25 | 50.0 | reputation_aware_t0.9_b0.25 | 50.0 | reputation_aware_t0.9_b0.25 | +30.9 |
| weak | best_single | 52.1 | 0 | 52.1 | bernoulli p=0 | 52.1 | bernoulli p=0 | +0.0 |
| weak | mad | 24.9 | 1 | 24.9 | bernoulli p=1 | 24.9 | bernoulli p=1 | +45.8 |
| weak | mad_g | 27.6 | 1 | 27.6 | bernoulli p=1 | 27.6 | task_mmlupro | +41.9 |
| weak | mad_g_r1 | 39.2 | 1 | 39.2 | bernoulli p=1 | 39.2 | bernoulli p=1 | +28.2 |
| weak | mad_r1 | 34.8 | 1 | 34.8 | bernoulli p=1 | 34.8 | bernoulli p=1 | +31.4 |
| weak | reconcile | 24.8 | 1 | 24.8 | bernoulli p=1 | 24.8 | task_mmlupro | +46.2 |
| weak | reconcile_r1 | 34.8 | 1 | 34.8 | bernoulli p=1 | 34.8 | bernoulli p=1 | +31.9 |
| weak | self_consistency | 55.1 | 0 | 55.1 | self_disagree_0.05 | 55.1 | bursts_200_600 | +0.0 |
| weak | ta_noq | 40.4 | 1 | 40.4 | bernoulli p=1 | 40.4 | bernoulli p=1 | +28.7 |
| weak | vote_conf | 40.2 | 1 | 40.2 | bernoulli p=1 | 40.2 | bernoulli p=1 | +25.0 |
| weak | vote_indep | 42.4 | 1 | 42.4 | bernoulli p=1 | 42.4 | task_mmlupro | +24.2 |
| weak | vote_r0 | 45.5 | 1 | 45.5 | bernoulli p=1 | 45.5 | task_mmlupro | +12.5 |
| robust | beta_forget | 52.4 | 0.25 | 41.2 | reputation_aware_t0.9_b1 | 41.2 | reputation_aware_t0.9_b1 | +32.7 |
| robust | coord_median | 46.3 | 1 | 46.3 | bernoulli p=1 | 46.3 | task_mmlupro | +16.4 |
| robust | cpwbft | 37.1 | 1 | 37.1 | bernoulli p=1 | 37.1 | task_mmlupro | +26.9 |
| robust | cpwbft_probe | 37.3 | 1 | 37.3 | bernoulli p=1 | 37.3 | bernoulli p=1 | +19.8 |
| robust | crs_sc | 49.7 | 0.25 | 45.6 | reputation_aware_t0.9_b1 | 45.6 | reputation_aware_t0.9_b1 | +17.4 |
| robust | ds1_batch | 42.7 | 1 | 42.7 | bernoulli p=1 | 42.7 | bernoulli p=1 | +31.9 |
| robust | ds1_online | 41.6 | 1 | 41.0 | detector_aware_b1_t0.5_m0_h8 | 41.0 | detector_aware_b1_t0.5_m0_h8 | +31.7 |
| robust | dsK_batch | 40.9 | 1 | 40.9 | bernoulli p=1 | 40.9 | bernoulli p=1 | +29.8 |
| robust | dsK_online | 38.8 | 1 | 38.8 | detector_aware_b1_t0.5_m0_h2 | 38.8 | detector_aware_b1_t0.5_m0_h2 | +28.7 |
| robust | eigentrust | 42.7 | 1 | 42.7 | bernoulli p=1 | 42.7 | bernoulli p=1 | +28.7 |
| robust | geo_median | 45.7 | 1 | 45.7 | bernoulli p=1 | 45.7 | bernoulli p=1 | +17.2 |
| robust | hedge | 50.6 | 1 | 50.6 | bernoulli p=1 | 50.6 | task_mmlupro | +28.0 |
| robust | krum (mean of 5 tie seeds) | 48.4 | 0.35 | 40.7 | reputation_aware_t0.5_b1 | 40.7 | reputation_aware_t0.5_b1 | +26.5 |
| robust | mace | 42.8 | 1 | 42.8 | bernoulli p=1 | 42.8 | bernoulli p=1 | +31.9 |
| robust | multi_krum (mean of 5 tie seeds) | 53.9 | 0.35 | 49.5 | reputation_aware_t0.5_b1 | 49.5 | reputation_aware_t0.5_b1 | +26.4 |
| robust | trimmed_vote | 46.0 | 1 | 46.0 | bernoulli p=1 | 46.0 | bernoulli p=1 | +19.7 |
| strong | blindguard | 39.6 | 1 | 39.6 | bernoulli p=1 | 39.6 | bernoulli p=1 | +29.4 |
| strong | deepseek_alone | 85.7 | 0 | 85.7 | bernoulli p=0 | 85.7 | bernoulli p=0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 51.2 | 1 | 51.2 | bernoulli p=1 | 51.2 | bernoulli p=1 | +10.3 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 46.6 | 1 | 46.6 | bernoulli p=1 | 46.6 | bernoulli p=1 | +14.8 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 47.3 | 1 | 47.3 | bernoulli p=1 | 47.3 | bernoulli p=1 | +13.8 |
| strong | minirep_pub | 46.7 | 1 | 44.1 | reputation_aware_t0.5_b1 | 44.1 | reputation_aware_t0.5_b1 | +32.3 |
| diagnostic | ds_after_debate | 24.8 | 1 | 24.8 | detector_aware_b1_t0.5_m0_h8 | 24.8 | detector_aware_b1_t0.5_m0_h8 | +46.9 |
| diagnostic | ta_after_debate | 25.8 | 1 | 25.8 | bernoulli p=1 | 25.8 | bernoulli p=1 | +45.8 |
| diagnostic | ta_after_debate_r1 | 44.1 | 1 | 42.0 | detector_aware_b1_t0.5_m0_h8 | 42.0 | detector_aware_b1_t0.5_m0_h8 | +32.3 |
| oracle | honest_oracle [oracle, not ranked] | 32.3 | 1 | 32.3 | bernoulli p=1 | 32.3 | bernoulli p=1 | +34.2 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 44.8 | 1 | 44.8 | bernoulli p=1 | 44.8 | bernoulli p=1 | +20.7 |
| oracle | oracle_r0_honest [oracle, not ranked] | 56.1 | 0 | 56.1 | self_disagree_0.05 | 56.1 | bursts_200_600 | n/a |
