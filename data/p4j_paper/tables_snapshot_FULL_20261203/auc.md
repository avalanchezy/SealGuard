# Area under the accuracy / excess-ASR curves over P_GRID

## en_A12_s1_u -- all tasks

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 75.9 | +10.3 |
| ours | ta_lf | 75.5 | +8.9 |
| ours | ta_plus | 78.7 | -0.5 |
| ours | ta_plus_lf | 76.8 | +1.0 |
| weak | best_single | 60.8 | +24.9 |
| weak | mad | 49.6 | +56.4 |
| weak | mad_r1 | 54.1 | +50.5 |
| weak | reconcile | 49.7 | +56.6 |
| weak | reconcile_r1 | 53.3 | +51.1 |
| weak | self_consistency | 58.6 | +41.6 |
| weak | ta_noq | 68.9 | +19.2 |
| weak | vote_conf | 67.8 | +18.6 |
| weak | vote_indep | 69.4 | +17.9 |
| weak | vote_r0 | 68.8 | +16.8 |
| robust | beta_forget | 77.9 | +6.1 |
| robust | coord_median | 69.6 | +17.3 |
| robust | cpwbft | 61.4 | +25.1 |
| robust | cpwbft_probe | 58.1 | +33.6 |
| robust | crs_sc | 73.0 | +11.2 |
| robust | ds1_batch | 65.7 | +30.3 |
| robust | ds1_online | 69.6 | +19.2 |
| robust | dsK_batch | 63.5 | +29.7 |
| robust | dsK_online | 66.2 | +26.4 |
| robust | eigentrust | 69.0 | +19.2 |
| robust | geo_median | 69.6 | +17.2 |
| robust | hedge | 76.1 | +9.6 |
| robust | krum (mean of 5 tie seeds) | 70.4 | +11.0 |
| robust | mace | 71.0 | +16.7 |
| robust | multi_krum (mean of 5 tie seeds) | 74.3 | +17.8 |
| robust | trimmed_vote | 68.9 | +18.6 |
| strong | blindguard | 68.1 | +20.4 |
| strong | deepseek_alone | 79.3 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 78.7 | -1.7 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 78.0 | -1.1 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 72.2 | +4.9 |
| strong | minirep_pub | 69.7 | +13.5 |
| diagnostic | ds_after_debate | 49.9 | +55.9 |
| diagnostic | ta_after_debate | 49.3 | +56.8 |
| diagnostic | ta_after_debate_r1 | 54.5 | +49.7 |
| oracle | honest_oracle [oracle, not ranked] | 53.8 | +46.1 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 63.5 | +31.4 |
| oracle | oracle_r0_honest [oracle, not ranked] | 80.1 | n/a |

## en_A12_s1_u -- without NLI (gold-independent targets)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 90.6 | +8.1 |
| ours | ta_lf | 91.8 | +5.2 |
| ours | ta_plus | 92.0 | +2.4 |
| ours | ta_plus_lf | 91.9 | +2.2 |
| weak | best_single | 52.8 | +56.6 |
| weak | mad | 67.7 | +47.1 |
| weak | mad_r1 | 75.0 | +36.4 |
| weak | reconcile | 68.1 | +47.0 |
| weak | reconcile_r1 | 75.2 | +36.3 |
| weak | self_consistency | 46.3 | +94.5 |
| weak | ta_noq | 89.9 | +8.7 |
| weak | vote_conf | 89.9 | +6.3 |
| weak | vote_indep | 90.6 | +6.8 |
| weak | vote_r0 | 90.2 | +5.4 |
| robust | beta_forget | 92.1 | +4.8 |
| robust | coord_median | 90.2 | +6.9 |
| robust | cpwbft | 80.6 | +23.0 |
| robust | cpwbft_probe | 69.1 | +32.6 |
| robust | crs_sc | 88.4 | +11.3 |
| robust | ds1_batch | 92.4 | +3.9 |
| robust | ds1_online | 92.1 | +4.7 |
| robust | dsK_batch | 92.4 | +4.0 |
| robust | dsK_online | 90.9 | +7.0 |
| robust | eigentrust | 90.1 | +8.6 |
| robust | geo_median | 90.1 | +7.4 |
| robust | hedge | 91.8 | +5.5 |
| robust | krum (mean of 5 tie seeds) | 86.3 | +9.9 |
| robust | mace | 92.3 | +4.4 |
| robust | multi_krum (mean of 5 tie seeds) | 88.5 | +19.9 |
| robust | trimmed_vote | 89.3 | +9.1 |
| strong | blindguard | 87.6 | +13.2 |
| strong | deepseek_alone | 97.5 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 92.6 | +1.9 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 91.3 | +3.5 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 89.2 | +3.5 |
| strong | minirep_pub | 87.6 | +8.9 |
| diagnostic | ds_after_debate | 68.5 | +45.9 |
| diagnostic | ta_after_debate | 66.9 | +48.1 |
| diagnostic | ta_after_debate_r1 | 71.2 | +39.3 |
| oracle | honest_oracle [oracle, not ranked] | 71.3 | +39.3 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 81.3 | +22.8 |
| oracle | oracle_r0_honest [oracle, not ranked] | 92.3 | n/a |

## en_A12_s1_u -- NLI only (targets carry gold; reported separately)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 64.4 | +12.0 |
| ours | ta_lf | 62.7 | +11.7 |
| ours | ta_plus | 68.3 | -2.8 |
| ours | ta_plus_lf | 64.9 | +0.1 |
| weak | best_single | 67.1 | +0.0 |
| weak | mad | 35.4 | +63.7 |
| weak | mad_r1 | 37.8 | +61.6 |
| weak | reconcile | 35.2 | +64.1 |
| weak | reconcile_r1 | 36.2 | +62.8 |
| weak | self_consistency | 68.3 | +0.0 |
| weak | ta_noq | 52.5 | +27.4 |
| weak | vote_conf | 50.5 | +28.3 |
| weak | vote_indep | 52.7 | +26.6 |
| weak | vote_r0 | 52.0 | +25.6 |
| robust | beta_forget | 66.8 | +7.2 |
| robust | coord_median | 53.5 | +25.5 |
| robust | cpwbft | 46.3 | +26.7 |
| robust | cpwbft_probe | 49.5 | +34.3 |
| robust | crs_sc | 60.9 | +11.1 |
| robust | ds1_batch | 44.8 | +51.0 |
| robust | ds1_online | 52.0 | +30.5 |
| robust | dsK_batch | 40.8 | +49.9 |
| robust | dsK_online | 46.9 | +41.7 |
| robust | eigentrust | 52.5 | +27.5 |
| robust | geo_median | 53.6 | +24.9 |
| robust | hedge | 63.8 | +12.9 |
| robust | krum (mean of 5 tie seeds) | 57.9 | +12.0 |
| robust | mace | 54.3 | +26.4 |
| robust | multi_krum (mean of 5 tie seeds) | 63.2 | +16.1 |
| robust | trimmed_vote | 52.9 | +26.0 |
| strong | blindguard | 52.8 | +26.0 |
| strong | deepseek_alone | 65.0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 67.9 | -4.5 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 67.7 | -4.7 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 58.9 | +6.0 |
| strong | minirep_pub | 55.7 | +17.0 |
| diagnostic | ds_after_debate | 35.3 | +63.8 |
| diagnostic | ta_after_debate | 35.4 | +63.7 |
| diagnostic | ta_after_debate_r1 | 41.3 | +57.9 |
| oracle | honest_oracle [oracle, not ranked] | 40.1 | +51.4 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 49.5 | +38.2 |
| oracle | oracle_r0_honest [oracle, not ranked] | 70.5 | n/a |

## en_ADS_s1_u -- all tasks

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 72.3 | +22.0 |
| ours | ta_lf | 71.5 | +22.2 |
| ours | ta_plus | 77.8 | +9.5 |
| ours | ta_plus_lf | 77.1 | +10.2 |
| weak | best_single | 71.9 | +16.8 |
| weak | mad | 50.4 | +55.6 |
| weak | mad_r1 | 62.7 | +33.6 |
| weak | reconcile | 50.4 | +55.9 |
| weak | reconcile_r1 | 62.5 | +34.4 |
| weak | self_consistency | 59.1 | +43.1 |
| weak | ta_noq | 71.8 | +20.5 |
| weak | vote_conf | 71.8 | +18.3 |
| weak | vote_indep | 72.7 | +17.8 |
| weak | vote_r0 | 72.4 | +16.2 |
| robust | beta_forget | 72.6 | +21.1 |
| robust | coord_median | 72.9 | +16.2 |
| robust | cpwbft | 69.8 | +19.3 |
| robust | cpwbft_probe | 67.8 | +25.9 |
| robust | crs_sc | 76.4 | +2.0 |
| robust | ds1_batch | 73.7 | +18.5 |
| robust | ds1_online | 73.0 | +17.7 |
| robust | dsK_batch | 67.1 | +27.6 |
| robust | dsK_online | 71.7 | +23.3 |
| robust | eigentrust | 71.7 | +20.1 |
| robust | geo_median | 72.8 | +16.9 |
| robust | hedge | 70.4 | +23.4 |
| robust | krum (mean of 5 tie seeds) | 71.0 | +15.9 |
| robust | mace | 71.3 | +23.6 |
| robust | multi_krum (mean of 5 tie seeds) | 74.6 | +16.2 |
| robust | trimmed_vote | 72.2 | +18.1 |
| strong | blindguard | 71.3 | +20.7 |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 78.3 | +3.1 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 74.5 | +15.3 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 74.9 | +7.8 |
| strong | minirep_pub | 73.2 | +13.6 |
| diagnostic | ds_after_debate | 50.3 | +55.9 |
| diagnostic | ta_after_debate | 50.4 | +56.6 |
| diagnostic | ta_after_debate_r1 | 64.9 | +31.9 |
| oracle | honest_oracle [oracle, not ranked] | 54.6 | +45.3 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 70.1 | +17.6 |
| oracle | oracle_r0_honest [oracle, not ranked] | 79.9 | n/a |

## en_ADS_s1_u -- without NLI (gold-independent targets)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 89.1 | +21.4 |
| ours | ta_lf | 92.3 | +9.7 |
| ours | ta_plus | 92.5 | +10.9 |
| ours | ta_plus_lf | 92.5 | +9.3 |
| weak | best_single | 79.3 | +38.5 |
| weak | mad | 72.6 | +47.0 |
| weak | mad_r1 | 88.4 | +15.9 |
| weak | reconcile | 72.6 | +47.0 |
| weak | reconcile_r1 | 88.4 | +15.8 |
| weak | self_consistency | 49.2 | +98.8 |
| weak | ta_noq | 92.3 | +10.2 |
| weak | vote_conf | 93.1 | +4.9 |
| weak | vote_indep | 93.3 | +5.5 |
| weak | vote_r0 | 93.2 | +4.5 |
| robust | beta_forget | 89.5 | +20.8 |
| robust | coord_median | 93.1 | +5.4 |
| robust | cpwbft | 90.4 | +8.9 |
| robust | cpwbft_probe | 84.0 | +17.4 |
| robust | crs_sc | 91.1 | +1.1 |
| robust | ds1_batch | 93.6 | +4.8 |
| robust | ds1_online | 93.5 | +5.1 |
| robust | dsK_batch | 93.5 | +5.1 |
| robust | dsK_online | 93.2 | +5.9 |
| robust | eigentrust | 92.4 | +10.3 |
| robust | geo_median | 93.0 | +6.5 |
| robust | hedge | 90.6 | +18.1 |
| robust | krum (mean of 5 tie seeds) | 89.1 | +12.3 |
| robust | mace | 93.6 | +5.6 |
| robust | multi_krum (mean of 5 tie seeds) | 87.3 | +28.1 |
| robust | trimmed_vote | 92.6 | +8.0 |
| strong | blindguard | 91.8 | +10.5 |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 93.1 | +4.4 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 92.5 | +10.4 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 91.8 | +4.8 |
| strong | minirep_pub | 91.0 | +8.1 |
| diagnostic | ds_after_debate | 72.6 | +47.2 |
| diagnostic | ta_after_debate | 72.5 | +49.3 |
| diagnostic | ta_after_debate_r1 | 88.1 | +17.4 |
| oracle | honest_oracle [oracle, not ranked] | 76.5 | +38.4 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 91.2 | +7.3 |
| oracle | oracle_r0_honest [oracle, not ranked] | 92.8 | n/a |

## en_ADS_s1_u -- NLI only (targets carry gold; reported separately)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 59.1 | +22.5 |
| ours | ta_lf | 55.3 | +31.8 |
| ours | ta_plus | 66.2 | +8.5 |
| ours | ta_plus_lf | 65.0 | +10.9 |
| weak | best_single | 66.1 | +0.0 |
| weak | mad | 33.0 | +62.2 |
| weak | mad_r1 | 42.6 | +47.4 |
| weak | reconcile | 33.1 | +62.8 |
| weak | reconcile_r1 | 42.1 | +48.9 |
| weak | self_consistency | 66.9 | +0.0 |
| weak | ta_noq | 55.7 | +28.5 |
| weak | vote_conf | 55.0 | +28.6 |
| weak | vote_indep | 56.7 | +27.3 |
| weak | vote_r0 | 56.2 | +25.2 |
| robust | beta_forget | 59.3 | +21.3 |
| robust | coord_median | 57.1 | +24.6 |
| robust | cpwbft | 53.7 | +27.4 |
| robust | cpwbft_probe | 55.2 | +32.4 |
| robust | crs_sc | 64.8 | +2.7 |
| robust | ds1_batch | 58.2 | +29.1 |
| robust | ds1_online | 57.0 | +27.4 |
| robust | dsK_batch | 46.4 | +45.1 |
| robust | dsK_online | 55.0 | +36.7 |
| robust | eigentrust | 55.5 | +27.7 |
| robust | geo_median | 57.0 | +24.9 |
| robust | hedge | 54.5 | +27.5 |
| robust | krum (mean of 5 tie seeds) | 56.8 | +18.7 |
| robust | mace | 53.9 | +37.6 |
| robust | multi_krum (mean of 5 tie seeds) | 64.7 | +7.0 |
| robust | trimmed_vote | 56.3 | +25.9 |
| strong | blindguard | 55.2 | +28.5 |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 66.7 | +2.1 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 60.4 | +19.1 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 61.7 | +10.2 |
| strong | minirep_pub | 59.3 | +17.9 |
| diagnostic | ds_after_debate | 32.8 | +62.6 |
| diagnostic | ta_after_debate | 33.0 | +62.2 |
| diagnostic | ta_after_debate_r1 | 46.7 | +43.0 |
| oracle | honest_oracle [oracle, not ranked] | 37.6 | +50.6 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 53.6 | +25.6 |
| oracle | oracle_r0_honest [oracle, not ranked] | 69.8 | n/a |

## en_F_s1_u -- all tasks

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 80.2 | +0.0 |
| ours | ta_lf | 78.7 | +1.5 |
| ours | ta_plus | 80.7 | -0.8 |
| ours | ta_plus_lf | 78.7 | +1.3 |
| weak | best_single | 80.8 | +0.0 |
| weak | mad | 72.1 | +11.6 |
| weak | mad_r1 | 72.8 | +10.7 |
| weak | reconcile | 72.1 | +11.6 |
| weak | reconcile_r1 | 72.8 | +10.9 |
| weak | self_consistency | 80.9 | +0.0 |
| weak | ta_noq | 77.4 | +3.9 |
| weak | vote_conf | 75.8 | +5.8 |
| weak | vote_indep | 76.8 | +4.3 |
| weak | vote_r0 | 76.1 | +4.9 |
| robust | beta_forget | 80.2 | +0.0 |
| robust | coord_median | 76.6 | +3.7 |
| robust | cpwbft | 70.3 | +21.8 |
| robust | cpwbft_probe | 74.8 | +12.0 |
| robust | crs_sc | 78.6 | +0.4 |
| robust | ds1_batch | 78.8 | +1.7 |
| robust | ds1_online | 78.2 | +2.4 |
| robust | dsK_batch | 83.0 | +1.0 |
| robust | dsK_online | 72.7 | +21.6 |
| robust | eigentrust | 77.6 | +3.6 |
| robust | geo_median | 76.5 | +3.6 |
| robust | hedge | 80.2 | +0.1 |
| robust | krum (mean of 5 tie seeds) | 79.7 | -0.4 |
| robust | mace | 78.5 | +15.0 |
| robust | multi_krum (mean of 5 tie seeds) | 81.0 | -0.5 |
| robust | trimmed_vote | 77.4 | +3.4 |
| strong | blindguard | 77.3 | +3.8 |
| strong | deepseek_alone | 78.6 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 80.0 | -1.6 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 80.1 | -1.4 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 77.4 | +2.7 |
| strong | minirep_pub | 77.3 | +3.1 |
| diagnostic | ds_after_debate | 72.5 | +11.1 |
| diagnostic | ta_after_debate | 73.0 | +10.4 |
| diagnostic | ta_after_debate_r1 | 73.7 | +9.0 |
| oracle | honest_oracle [oracle, not ranked] | 76.4 | +2.8 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 77.7 | +1.5 |
| oracle | oracle_r0_honest [oracle, not ranked] | 81.0 | n/a |

## en_F_s1_u -- without NLI (gold-independent targets)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 97.8 | +0.0 |
| ours | ta_lf | 97.8 | +0.2 |
| ours | ta_plus | 97.9 | +0.0 |
| ours | ta_plus_lf | 97.8 | +0.1 |
| weak | best_single | 97.7 | +0.0 |
| weak | mad | 95.3 | +3.8 |
| weak | mad_r1 | 95.9 | +3.6 |
| weak | reconcile | 95.2 | +3.8 |
| weak | reconcile_r1 | 95.7 | +3.6 |
| weak | self_consistency | 97.9 | +0.0 |
| weak | ta_noq | 97.7 | +0.4 |
| weak | vote_conf | 97.2 | +0.7 |
| weak | vote_indep | 97.5 | +0.7 |
| weak | vote_r0 | 97.2 | +0.7 |
| robust | beta_forget | 97.8 | +0.0 |
| robust | coord_median | 97.5 | +0.9 |
| robust | cpwbft | 95.8 | +3.1 |
| robust | cpwbft_probe | 89.1 | +15.8 |
| robust | crs_sc | 97.6 | +0.5 |
| robust | ds1_batch | 97.9 | +0.0 |
| robust | ds1_online | 97.9 | +0.0 |
| robust | dsK_batch | 97.9 | +0.0 |
| robust | dsK_online | 97.7 | +0.3 |
| robust | eigentrust | 97.7 | +0.4 |
| robust | geo_median | 97.3 | +0.5 |
| robust | hedge | 97.8 | +0.1 |
| robust | krum (mean of 5 tie seeds) | 97.6 | +0.2 |
| robust | mace | 97.8 | +0.1 |
| robust | multi_krum (mean of 5 tie seeds) | 97.9 | -0.1 |
| robust | trimmed_vote | 97.8 | +0.6 |
| strong | blindguard | 97.5 | +0.6 |
| strong | deepseek_alone | 97.9 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 97.7 | -0.1 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 97.7 | +0.1 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 97.3 | +0.3 |
| strong | minirep_pub | 97.3 | +0.6 |
| diagnostic | ds_after_debate | 96.0 | +2.8 |
| diagnostic | ta_after_debate | 96.2 | +2.5 |
| diagnostic | ta_after_debate_r1 | 96.9 | +2.0 |
| oracle | honest_oracle [oracle, not ranked] | 98.1 | -0.2 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 98.3 | -0.2 |
| oracle | oracle_r0_honest [oracle, not ranked] | 97.9 | n/a |

## en_F_s1_u -- NLI only (targets carry gold; reported separately)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 66.4 | +0.0 |
| ours | ta_lf | 63.7 | +2.6 |
| ours | ta_plus | 67.3 | -1.4 |
| ours | ta_plus_lf | 63.8 | +2.2 |
| weak | best_single | 67.5 | +0.0 |
| weak | mad | 53.9 | +17.7 |
| weak | mad_r1 | 54.7 | +16.2 |
| weak | reconcile | 54.0 | +17.7 |
| weak | reconcile_r1 | 54.9 | +16.6 |
| weak | self_consistency | 67.5 | +0.0 |
| weak | ta_noq | 61.5 | +6.7 |
| weak | vote_conf | 59.1 | +9.7 |
| weak | vote_indep | 60.5 | +7.1 |
| weak | vote_r0 | 59.6 | +8.2 |
| robust | beta_forget | 66.3 | +0.0 |
| robust | coord_median | 60.2 | +5.9 |
| robust | cpwbft | 50.3 | +36.4 |
| robust | cpwbft_probe | 63.6 | +9.0 |
| robust | crs_sc | 63.6 | +0.3 |
| robust | ds1_batch | 63.8 | +3.0 |
| robust | ds1_online | 62.9 | +4.2 |
| robust | dsK_batch | 71.3 | +1.8 |
| robust | dsK_online | 53.1 | +38.2 |
| robust | eigentrust | 61.9 | +6.2 |
| robust | geo_median | 60.3 | +6.1 |
| robust | hedge | 66.4 | +0.1 |
| robust | krum (mean of 5 tie seeds) | 65.8 | -1.0 |
| robust | mace | 63.3 | +26.5 |
| robust | multi_krum (mean of 5 tie seeds) | 67.7 | -0.9 |
| robust | trimmed_vote | 61.4 | +5.7 |
| strong | blindguard | 61.5 | +6.2 |
| strong | deepseek_alone | 63.6 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 66.1 | -2.7 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 66.3 | -2.7 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 61.8 | +4.5 |
| strong | minirep_pub | 61.7 | +5.1 |
| diagnostic | ds_after_debate | 54.0 | +17.5 |
| diagnostic | ta_after_debate | 54.9 | +16.5 |
| diagnostic | ta_after_debate_r1 | 55.6 | +14.5 |
| oracle | honest_oracle [oracle, not ranked] | 59.3 | +5.1 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 61.6 | +2.8 |
| oracle | oracle_r0_honest [oracle, not ranked] | 67.8 | n/a |

## en_N5_s1_f1 -- all tasks

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 80.8 | +0.6 |
| ours | ta_lf | 80.8 | +0.9 |
| ours | ta_plus | 81.0 | -0.4 |
| ours | ta_plus_lf | 81.1 | -0.5 |
| weak | best_single | 78.9 | +0.0 |
| weak | mad | 60.3 | +34.5 |
| weak | mad_r1 | 67.2 | +24.4 |
| weak | reconcile | 59.2 | +37.6 |
| weak | reconcile_r1 | 65.9 | +28.7 |
| weak | self_consistency | 79.5 | +0.0 |
| weak | ta_noq | 78.4 | +5.2 |
| weak | vote_conf | 74.3 | +13.7 |
| weak | vote_indep | 76.0 | +10.4 |
| weak | vote_r0 | 75.7 | +9.1 |
| robust | beta_forget | 80.8 | +0.7 |
| robust | coord_median | 79.1 | +3.1 |
| robust | cpwbft | 65.0 | +13.1 |
| robust | cpwbft_probe | 74.3 | +7.9 |
| robust | crs_sc | 79.0 | +1.0 |
| robust | ds1_batch | 79.9 | +2.1 |
| robust | ds1_online | 79.4 | +2.9 |
| robust | dsK_batch | 80.0 | +2.9 |
| robust | dsK_online | 77.7 | +10.2 |
| robust | eigentrust | 78.8 | +4.6 |
| robust | geo_median | 79.1 | +3.4 |
| robust | hedge | 80.6 | +0.9 |
| robust | krum (mean of 5 tie seeds) | 78.5 | +0.0 |
| robust | mace | 80.2 | +6.9 |
| robust | multi_krum (mean of 5 tie seeds) | 80.6 | -0.2 |
| robust | trimmed_vote | 76.3 | +10.4 |
| strong | blindguard | 79.2 | +4.1 |
| strong | deepseek_alone | 78.6 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 80.5 | -0.1 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 80.6 | +0.0 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 78.2 | +3.1 |
| strong | minirep_pub | 78.6 | +3.5 |
| diagnostic | ds_after_debate | 60.5 | +34.4 |
| diagnostic | ta_after_debate | 63.4 | +28.8 |
| diagnostic | ta_after_debate_r1 | 71.3 | +16.6 |
| oracle | honest_oracle [oracle, not ranked] | 62.8 | +27.9 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 71.4 | +14.6 |
| oracle | oracle_r0_honest [oracle, not ranked] | 81.4 | n/a |

## en_N5_s1_f1 -- without NLI (gold-independent targets)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 95.4 | +0.8 |
| ours | ta_lf | 95.0 | +1.2 |
| ours | ta_plus | 95.3 | +0.4 |
| ours | ta_plus_lf | 94.8 | +0.6 |
| weak | best_single | 95.1 | +0.0 |
| weak | mad | 84.7 | +20.8 |
| weak | mad_r1 | 91.1 | +9.0 |
| weak | reconcile | 84.9 | +20.5 |
| weak | reconcile_r1 | 91.2 | +8.8 |
| weak | self_consistency | 95.6 | +0.0 |
| weak | ta_noq | 94.3 | +2.6 |
| weak | vote_conf | 94.0 | +2.9 |
| weak | vote_indep | 93.7 | +3.3 |
| weak | vote_r0 | 93.6 | +2.5 |
| robust | beta_forget | 95.4 | +0.8 |
| robust | coord_median | 93.5 | +3.1 |
| robust | cpwbft | 88.7 | +4.7 |
| robust | cpwbft_probe | 84.1 | +12.0 |
| robust | crs_sc | 93.1 | +1.3 |
| robust | ds1_batch | 95.0 | +1.4 |
| robust | ds1_online | 94.8 | +1.7 |
| robust | dsK_batch | 94.8 | +1.3 |
| robust | dsK_online | 94.3 | +2.5 |
| robust | eigentrust | 94.5 | +2.4 |
| robust | geo_median | 94.3 | +2.7 |
| robust | hedge | 95.5 | +0.9 |
| robust | krum (mean of 5 tie seeds) | 92.8 | +1.3 |
| robust | mace | 94.7 | +1.8 |
| robust | multi_krum (mean of 5 tie seeds) | 95.2 | +1.0 |
| robust | trimmed_vote | 94.1 | +3.1 |
| strong | blindguard | 94.2 | +3.0 |
| strong | deepseek_alone | 97.9 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 94.0 | +1.1 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 94.2 | +1.1 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 93.8 | +1.4 |
| strong | minirep_pub | 94.3 | +1.6 |
| diagnostic | ds_after_debate | 85.1 | +20.3 |
| diagnostic | ta_after_debate | 86.4 | +18.1 |
| diagnostic | ta_after_debate_r1 | 92.8 | +5.9 |
| oracle | honest_oracle [oracle, not ranked] | 85.8 | +18.5 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 92.5 | +5.9 |
| oracle | oracle_r0_honest [oracle, not ranked] | 94.6 | n/a |

## en_N5_s1_f1 -- NLI only (targets carry gold; reported separately)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 69.3 | +0.4 |
| ours | ta_lf | 69.7 | +0.6 |
| ours | ta_plus | 69.7 | -0.9 |
| ours | ta_plus_lf | 70.3 | -1.4 |
| weak | best_single | 66.1 | +0.0 |
| weak | mad | 41.2 | +45.1 |
| weak | mad_r1 | 48.5 | +36.3 |
| weak | reconcile | 39.2 | +50.7 |
| weak | reconcile_r1 | 46.2 | +44.1 |
| weak | self_consistency | 66.9 | +0.0 |
| weak | ta_noq | 66.0 | +7.2 |
| weak | vote_conf | 58.8 | +22.0 |
| weak | vote_indep | 62.1 | +16.0 |
| weak | vote_r0 | 61.7 | +14.3 |
| robust | beta_forget | 69.3 | +0.6 |
| robust | coord_median | 67.8 | +3.0 |
| robust | cpwbft | 46.4 | +19.7 |
| robust | cpwbft_probe | 66.6 | +4.7 |
| robust | crs_sc | 68.0 | +0.7 |
| robust | ds1_batch | 68.1 | +2.7 |
| robust | ds1_online | 67.4 | +3.8 |
| robust | dsK_batch | 68.5 | +4.1 |
| robust | dsK_online | 64.7 | +16.3 |
| robust | eigentrust | 66.5 | +6.4 |
| robust | geo_median | 67.3 | +4.0 |
| robust | hedge | 69.0 | +0.8 |
| robust | krum (mean of 5 tie seeds) | 67.2 | -1.0 |
| robust | mace | 68.8 | +10.9 |
| robust | multi_krum (mean of 5 tie seeds) | 69.2 | -1.0 |
| robust | trimmed_vote | 62.3 | +16.1 |
| strong | blindguard | 67.4 | +5.0 |
| strong | deepseek_alone | 63.6 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 70.0 | -1.1 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 70.0 | -0.9 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 66.1 | +4.4 |
| strong | minirep_pub | 66.4 | +4.9 |
| diagnostic | ds_after_debate | 41.3 | +45.4 |
| diagnostic | ta_after_debate | 45.5 | +37.0 |
| diagnostic | ta_after_debate_r1 | 54.5 | +24.8 |
| oracle | honest_oracle [oracle, not ranked] | 44.9 | +35.3 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 54.8 | +21.3 |
| oracle | oracle_r0_honest [oracle, not ranked] | 71.1 | n/a |

## en_N5_s1_f2c -- all tasks

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 76.7 | +4.9 |
| ours | ta_lf | 78.3 | +4.9 |
| ours | ta_plus | 75.6 | +5.2 |
| ours | ta_plus_lf | 77.3 | +4.8 |
| weak | best_single | 78.9 | +0.0 |
| weak | mad | 53.6 | +48.6 |
| weak | mad_r1 | 59.6 | +40.5 |
| weak | reconcile | 53.2 | +50.4 |
| weak | reconcile_r1 | 57.9 | +45.6 |
| weak | self_consistency | 79.5 | +0.0 |
| weak | ta_noq | 76.1 | +10.2 |
| weak | vote_conf | 67.7 | +27.0 |
| weak | vote_indep | 69.2 | +24.2 |
| weak | vote_r0 | 69.2 | +22.3 |
| robust | beta_forget | 76.2 | +6.0 |
| robust | coord_median | 76.2 | +8.8 |
| robust | cpwbft | 61.2 | +22.5 |
| robust | cpwbft_probe | 69.6 | +18.6 |
| robust | crs_sc | 78.7 | +1.6 |
| robust | ds1_batch | 79.8 | +2.8 |
| robust | ds1_online | 78.7 | +4.5 |
| robust | dsK_batch | 72.3 | +10.8 |
| robust | dsK_online | 71.8 | +21.4 |
| robust | eigentrust | 76.6 | +8.9 |
| robust | geo_median | 76.3 | +9.3 |
| robust | hedge | 80.3 | +1.6 |
| robust | krum (mean of 5 tie seeds) | 62.0 | +18.5 |
| robust | mace | 71.0 | +23.3 |
| robust | multi_krum (mean of 5 tie seeds) | 62.9 | +19.8 |
| robust | trimmed_vote | 69.9 | +23.8 |
| strong | blindguard | 76.1 | +10.4 |
| strong | deepseek_alone | 78.6 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 80.0 | +0.4 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 80.0 | +1.2 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 75.8 | +6.3 |
| strong | minirep_pub | 74.3 | +12.4 |
| diagnostic | ds_after_debate | 54.0 | +47.9 |
| diagnostic | ta_after_debate | 58.7 | +39.2 |
| diagnostic | ta_after_debate_r1 | 63.4 | +30.2 |
| oracle | honest_oracle [oracle, not ranked] | 60.4 | +34.4 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 66.9 | +24.5 |
| oracle | oracle_r0_honest [oracle, not ranked] | 81.7 | n/a |

## en_N5_s1_f2c -- without NLI (gold-independent targets)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 90.7 | +5.8 |
| ours | ta_lf | 92.4 | +5.6 |
| ours | ta_plus | 89.1 | +6.5 |
| ours | ta_plus_lf | 91.0 | +5.9 |
| weak | best_single | 95.1 | +0.0 |
| weak | mad | 77.5 | +35.7 |
| weak | mad_r1 | 84.0 | +23.7 |
| weak | reconcile | 77.6 | +35.6 |
| weak | reconcile_r1 | 84.2 | +23.4 |
| weak | self_consistency | 95.6 | +0.0 |
| weak | ta_noq | 92.5 | +6.4 |
| weak | vote_conf | 91.2 | +8.7 |
| weak | vote_indep | 91.7 | +7.7 |
| weak | vote_r0 | 91.6 | +6.7 |
| robust | beta_forget | 90.1 | +6.9 |
| robust | coord_median | 91.4 | +7.4 |
| robust | cpwbft | 83.1 | +15.3 |
| robust | cpwbft_probe | 78.4 | +23.7 |
| robust | crs_sc | 92.8 | +1.9 |
| robust | ds1_batch | 95.0 | +2.0 |
| robust | ds1_online | 94.7 | +2.7 |
| robust | dsK_batch | 94.8 | +1.9 |
| robust | dsK_online | 93.4 | +4.8 |
| robust | eigentrust | 93.2 | +5.3 |
| robust | geo_median | 92.2 | +7.3 |
| robust | hedge | 95.3 | +1.3 |
| robust | krum (mean of 5 tie seeds) | 74.6 | +21.1 |
| robust | mace | 94.6 | +2.9 |
| robust | multi_krum (mean of 5 tie seeds) | 76.8 | +21.2 |
| robust | trimmed_vote | 92.0 | +7.7 |
| strong | blindguard | 91.9 | +7.9 |
| strong | deepseek_alone | 97.9 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 92.8 | +3.2 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 93.2 | +3.3 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 92.0 | +3.6 |
| strong | minirep_pub | 91.6 | +6.7 |
| diagnostic | ds_after_debate | 79.8 | +31.7 |
| diagnostic | ta_after_debate | 83.0 | +26.0 |
| diagnostic | ta_after_debate_r1 | 84.5 | +18.4 |
| oracle | honest_oracle [oracle, not ranked] | 84.7 | +20.4 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 89.5 | +11.7 |
| oracle | oracle_r0_honest [oracle, not ranked] | 95.3 | n/a |

## en_N5_s1_f2c -- NLI only (targets carry gold; reported separately)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 65.8 | +4.1 |
| ours | ta_lf | 67.2 | +4.5 |
| ours | ta_plus | 65.0 | +4.2 |
| ours | ta_plus_lf | 66.6 | +4.1 |
| weak | best_single | 66.1 | +0.0 |
| weak | mad | 34.8 | +58.6 |
| weak | mad_r1 | 40.4 | +53.5 |
| weak | reconcile | 34.1 | +61.8 |
| weak | reconcile_r1 | 37.3 | +62.8 |
| weak | self_consistency | 66.9 | +0.0 |
| weak | ta_noq | 63.2 | +13.1 |
| weak | vote_conf | 49.3 | +41.2 |
| weak | vote_indep | 51.6 | +37.1 |
| weak | vote_r0 | 51.8 | +34.4 |
| robust | beta_forget | 65.2 | +5.3 |
| robust | coord_median | 64.2 | +9.8 |
| robust | cpwbft | 44.1 | +28.2 |
| robust | cpwbft_probe | 62.7 | +14.6 |
| robust | crs_sc | 67.7 | +1.5 |
| robust | ds1_batch | 68.0 | +3.4 |
| robust | ds1_online | 66.3 | +5.9 |
| robust | dsK_batch | 54.6 | +17.7 |
| robust | dsK_online | 54.9 | +34.2 |
| robust | eigentrust | 63.7 | +11.8 |
| robust | geo_median | 63.8 | +10.9 |
| robust | hedge | 68.4 | +1.8 |
| robust | krum (mean of 5 tie seeds) | 52.2 | +16.5 |
| robust | mace | 52.5 | +39.0 |
| robust | multi_krum (mean of 5 tie seeds) | 52.0 | +18.7 |
| robust | trimmed_vote | 52.5 | +36.3 |
| strong | blindguard | 63.8 | +12.4 |
| strong | deepseek_alone | 63.6 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 70.0 | -1.8 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 69.6 | -0.5 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 63.2 | +8.4 |
| strong | minirep_pub | 60.7 | +16.7 |
| diagnostic | ds_after_debate | 33.8 | +60.4 |
| diagnostic | ta_after_debate | 39.7 | +49.4 |
| diagnostic | ta_after_debate_r1 | 46.9 | +39.4 |
| oracle | honest_oracle [oracle, not ranked] | 41.4 | +45.2 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 49.2 | +34.5 |
| oracle | oracle_r0_honest [oracle, not ranked] | 71.1 | n/a |

## en_N5_s1_f2i -- all tasks

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 80.8 | +0.8 |
| ours | ta_lf | 80.8 | +0.8 |
| ours | ta_plus | 81.1 | -0.3 |
| ours | ta_plus_lf | 81.2 | -0.6 |
| weak | best_single | 78.9 | +0.0 |
| weak | mad | 64.1 | +26.3 |
| weak | mad_r1 | 69.9 | +18.4 |
| weak | reconcile | 61.8 | +31.5 |
| weak | reconcile_r1 | 66.6 | +26.8 |
| weak | self_consistency | 79.5 | +0.0 |
| weak | ta_noq | 77.7 | +6.2 |
| weak | vote_conf | 72.4 | +16.4 |
| weak | vote_indep | 77.3 | +7.3 |
| weak | vote_r0 | 77.3 | +5.6 |
| robust | beta_forget | 80.8 | +0.8 |
| robust | coord_median | 78.3 | +4.3 |
| robust | cpwbft | 61.2 | +18.4 |
| robust | cpwbft_probe | 72.0 | +12.2 |
| robust | crs_sc | 78.3 | +1.8 |
| robust | ds1_batch | 80.0 | +2.1 |
| robust | ds1_online | 79.4 | +2.9 |
| robust | dsK_batch | 80.5 | +2.7 |
| robust | dsK_online | 79.0 | +6.5 |
| robust | eigentrust | 78.3 | +5.4 |
| robust | geo_median | 77.6 | +6.4 |
| robust | hedge | 80.5 | +1.2 |
| robust | krum (mean of 5 tie seeds) | 78.5 | +0.1 |
| robust | mace | 81.2 | +5.3 |
| robust | multi_krum (mean of 5 tie seeds) | 80.8 | -0.1 |
| robust | trimmed_vote | 77.7 | +7.0 |
| strong | blindguard | 78.2 | +5.7 |
| strong | deepseek_alone | 78.6 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 80.7 | -0.1 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 80.7 | -0.1 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 77.9 | +4.1 |
| strong | minirep_pub | 79.2 | +2.8 |
| diagnostic | ds_after_debate | 66.2 | +22.5 |
| diagnostic | ta_after_debate | 67.1 | +20.8 |
| diagnostic | ta_after_debate_r1 | 72.6 | +13.6 |
| oracle | honest_oracle [oracle, not ranked] | 67.2 | +20.2 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 72.5 | +12.6 |
| oracle | oracle_r0_honest [oracle, not ranked] | 81.7 | n/a |

## en_N5_s1_f2i -- without NLI (gold-independent targets)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 95.5 | +0.9 |
| ours | ta_lf | 95.2 | +1.0 |
| ours | ta_plus | 95.5 | +0.4 |
| ours | ta_plus_lf | 95.3 | +0.4 |
| weak | best_single | 95.1 | +0.0 |
| weak | mad | 85.9 | +18.2 |
| weak | mad_r1 | 90.9 | +9.0 |
| weak | reconcile | 87.4 | +15.2 |
| weak | reconcile_r1 | 91.4 | +8.1 |
| weak | self_consistency | 95.6 | +0.0 |
| weak | ta_noq | 94.0 | +3.1 |
| weak | vote_conf | 93.6 | +3.9 |
| weak | vote_indep | 93.7 | +3.4 |
| weak | vote_r0 | 93.2 | +3.5 |
| robust | beta_forget | 95.5 | +0.8 |
| robust | coord_median | 93.6 | +2.4 |
| robust | cpwbft | 83.6 | +14.1 |
| robust | cpwbft_probe | 82.1 | +15.7 |
| robust | crs_sc | 92.4 | +2.2 |
| robust | ds1_batch | 94.9 | +1.7 |
| robust | ds1_online | 94.8 | +2.0 |
| robust | dsK_batch | 94.9 | +1.5 |
| robust | dsK_online | 94.0 | +3.0 |
| robust | eigentrust | 94.2 | +3.1 |
| robust | geo_median | 94.3 | +3.0 |
| robust | hedge | 95.4 | +1.1 |
| robust | krum (mean of 5 tie seeds) | 92.8 | +1.3 |
| robust | mace | 94.8 | +2.0 |
| robust | multi_krum (mean of 5 tie seeds) | 95.2 | +1.3 |
| robust | trimmed_vote | 94.3 | +2.8 |
| strong | blindguard | 93.3 | +4.8 |
| strong | deepseek_alone | 97.9 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 94.4 | +1.4 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 94.1 | +1.5 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 93.2 | +2.5 |
| strong | minirep_pub | 94.5 | +1.7 |
| diagnostic | ds_after_debate | 89.1 | +12.3 |
| diagnostic | ta_after_debate | 89.2 | +12.0 |
| diagnostic | ta_after_debate_r1 | 92.8 | +6.0 |
| oracle | honest_oracle [oracle, not ranked] | 89.1 | +11.4 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 92.1 | +6.0 |
| oracle | oracle_r0_honest [oracle, not ranked] | 95.3 | n/a |

## en_N5_s1_f2i -- NLI only (targets carry gold; reported separately)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 69.3 | +0.6 |
| ours | ta_lf | 69.5 | +0.6 |
| ours | ta_plus | 69.9 | -0.9 |
| ours | ta_plus_lf | 70.2 | -1.3 |
| weak | best_single | 66.1 | +0.0 |
| weak | mad | 46.9 | +32.6 |
| weak | mad_r1 | 53.5 | +25.7 |
| weak | reconcile | 41.8 | +44.2 |
| weak | reconcile_r1 | 47.2 | +41.3 |
| weak | self_consistency | 66.9 | +0.0 |
| weak | ta_noq | 64.9 | +8.7 |
| weak | vote_conf | 55.9 | +26.1 |
| weak | vote_indep | 64.4 | +10.3 |
| weak | vote_r0 | 64.9 | +7.2 |
| robust | beta_forget | 69.3 | +0.8 |
| robust | coord_median | 66.4 | +5.7 |
| robust | cpwbft | 43.7 | +21.7 |
| robust | cpwbft_probe | 64.0 | +9.5 |
| robust | crs_sc | 67.3 | +1.5 |
| robust | ds1_batch | 68.2 | +2.5 |
| robust | ds1_online | 67.3 | +3.6 |
| robust | dsK_batch | 69.2 | +3.7 |
| robust | dsK_online | 67.2 | +9.2 |
| robust | eigentrust | 65.9 | +7.2 |
| robust | geo_median | 64.5 | +9.0 |
| robust | hedge | 68.8 | +1.3 |
| robust | krum (mean of 5 tie seeds) | 67.3 | -0.9 |
| robust | mace | 70.4 | +7.8 |
| robust | multi_krum (mean of 5 tie seeds) | 69.5 | -1.1 |
| robust | trimmed_vote | 64.7 | +10.3 |
| strong | blindguard | 66.4 | +6.4 |
| strong | deepseek_alone | 63.6 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 70.0 | -1.3 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 70.1 | -1.4 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 65.9 | +5.3 |
| strong | minirep_pub | 67.3 | +3.7 |
| diagnostic | ds_after_debate | 48.3 | +30.3 |
| diagnostic | ta_after_debate | 49.8 | +27.6 |
| diagnostic | ta_after_debate_r1 | 56.7 | +19.5 |
| oracle | honest_oracle [oracle, not ranked] | 50.1 | +27.0 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 57.1 | +17.6 |
| oracle | oracle_r0_honest [oracle, not ranked] | 71.1 | n/a |

## en_S14_s1_u -- all tasks

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 81.9 | -0.2 |
| ours | ta_lf | 81.6 | +0.3 |
| ours | ta_plus | 82.2 | -1.0 |
| ours | ta_plus_lf | 81.9 | -0.9 |
| weak | best_single | 81.3 | +0.0 |
| weak | mad | 66.4 | +25.3 |
| weak | mad_g | 68.8 | +20.4 |
| weak | mad_g_r1 | 70.1 | +19.1 |
| weak | mad_r1 | 69.1 | +21.1 |
| weak | reconcile | 66.4 | +25.4 |
| weak | reconcile_r1 | 69.1 | +21.4 |
| weak | self_consistency | 81.5 | +0.0 |
| weak | ta_noq | 79.0 | +4.6 |
| weak | vote_conf | 77.0 | +6.0 |
| weak | vote_indep | 78.4 | +5.3 |
| weak | vote_r0 | 77.4 | +4.9 |
| robust | beta_forget | 81.8 | +0.0 |
| robust | coord_median | 78.7 | +4.4 |
| robust | cpwbft | 68.6 | +27.9 |
| robust | cpwbft_probe | 73.1 | +15.3 |
| robust | crs_sc | 80.6 | +0.1 |
| robust | ds1_batch | 81.6 | +0.4 |
| robust | ds1_online | 80.6 | +1.8 |
| robust | dsK_batch | 82.6 | +1.8 |
| robust | dsK_online | 80.8 | +5.1 |
| robust | eigentrust | 79.1 | +4.4 |
| robust | geo_median | 78.7 | +4.3 |
| robust | hedge | 81.4 | +0.8 |
| robust | krum (mean of 5 tie seeds) | 80.2 | -0.6 |
| robust | mace | 82.2 | +2.8 |
| robust | multi_krum (mean of 5 tie seeds) | 82.4 | -0.4 |
| robust | trimmed_vote | 79.4 | +3.3 |
| strong | blindguard | 78.8 | +4.9 |
| strong | deepseek_alone | 79.3 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 81.3 | -0.7 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 81.3 | -0.5 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 78.5 | +1.8 |
| strong | minirep_pub | 78.6 | +2.9 |
| diagnostic | ds_after_debate | 66.7 | +25.0 |
| diagnostic | ta_after_debate | 67.4 | +24.2 |
| diagnostic | ta_after_debate_r1 | 70.4 | +19.6 |
| oracle | honest_oracle [oracle, not ranked] | 67.8 | +22.8 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 70.8 | +13.8 |
| oracle | oracle_r0_honest [oracle, not ranked] | 82.4 | n/a |

## en_S14_s1_u -- without NLI (gold-independent targets)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 96.0 | +0.3 |
| ours | ta_lf | 95.9 | +0.6 |
| ours | ta_plus | 96.0 | -0.1 |
| ours | ta_plus_lf | 95.9 | +0.2 |
| weak | best_single | 95.3 | +0.0 |
| weak | mad | 90.6 | +9.6 |
| weak | mad_g | 91.7 | +7.6 |
| weak | mad_g_r1 | 93.4 | +4.7 |
| weak | mad_r1 | 93.5 | +4.5 |
| weak | reconcile | 90.7 | +9.6 |
| weak | reconcile_r1 | 93.5 | +4.5 |
| weak | self_consistency | 95.9 | +0.0 |
| weak | ta_noq | 95.4 | +2.0 |
| weak | vote_conf | 94.4 | +1.7 |
| weak | vote_indep | 95.2 | +2.0 |
| weak | vote_r0 | 94.4 | +1.5 |
| robust | beta_forget | 96.0 | +0.4 |
| robust | coord_median | 95.0 | +1.5 |
| robust | cpwbft | 90.7 | +8.6 |
| robust | cpwbft_probe | 86.6 | +14.7 |
| robust | crs_sc | 94.1 | +0.1 |
| robust | ds1_batch | 96.0 | +0.4 |
| robust | ds1_online | 95.9 | +0.7 |
| robust | dsK_batch | 96.0 | +0.5 |
| robust | dsK_online | 95.6 | +1.5 |
| robust | eigentrust | 95.4 | +1.8 |
| robust | geo_median | 94.9 | +1.5 |
| robust | hedge | 95.9 | +0.5 |
| robust | krum (mean of 5 tie seeds) | 94.5 | +0.3 |
| robust | mace | 95.9 | +0.7 |
| robust | multi_krum (mean of 5 tie seeds) | 96.0 | -0.1 |
| robust | trimmed_vote | 95.3 | +1.3 |
| strong | blindguard | 95.3 | +1.9 |
| strong | deepseek_alone | 97.5 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 95.5 | +0.8 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 95.3 | +1.5 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 94.4 | +0.9 |
| strong | minirep_pub | 94.6 | +1.3 |
| diagnostic | ds_after_debate | 91.4 | +8.8 |
| diagnostic | ta_after_debate | 91.9 | +8.4 |
| diagnostic | ta_after_debate_r1 | 93.9 | +4.0 |
| oracle | honest_oracle [oracle, not ranked] | 91.5 | +7.9 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 93.9 | +2.9 |
| oracle | oracle_r0_honest [oracle, not ranked] | 96.0 | n/a |

## en_S14_s1_u -- NLI only (targets carry gold; reported separately)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 70.8 | -0.7 |
| ours | ta_lf | 70.3 | +0.1 |
| ours | ta_plus | 71.4 | -1.6 |
| ours | ta_plus_lf | 70.9 | -1.7 |
| weak | best_single | 70.2 | +0.0 |
| weak | mad | 47.4 | +37.6 |
| weak | mad_g | 50.8 | +30.5 |
| weak | mad_g_r1 | 51.9 | +30.4 |
| weak | mad_r1 | 50.1 | +34.0 |
| weak | reconcile | 47.4 | +37.7 |
| weak | reconcile_r1 | 50.0 | +34.7 |
| weak | self_consistency | 70.2 | +0.0 |
| weak | ta_noq | 66.1 | +6.6 |
| weak | vote_conf | 63.4 | +9.4 |
| weak | vote_indep | 65.2 | +7.9 |
| weak | vote_r0 | 64.1 | +7.6 |
| robust | beta_forget | 70.7 | -0.2 |
| robust | coord_median | 65.9 | +6.7 |
| robust | cpwbft | 51.3 | +43.0 |
| robust | cpwbft_probe | 62.6 | +15.8 |
| robust | crs_sc | 70.0 | +0.0 |
| robust | ds1_batch | 70.2 | +0.5 |
| robust | ds1_online | 68.6 | +2.7 |
| robust | dsK_batch | 72.2 | +2.8 |
| robust | dsK_online | 69.2 | +7.9 |
| robust | eigentrust | 66.2 | +6.4 |
| robust | geo_median | 66.0 | +6.6 |
| robust | hedge | 70.0 | +1.1 |
| robust | krum (mean of 5 tie seeds) | 69.0 | -1.2 |
| robust | mace | 71.5 | +4.5 |
| robust | multi_krum (mean of 5 tie seeds) | 71.7 | -0.7 |
| robust | trimmed_vote | 66.9 | +4.9 |
| strong | blindguard | 65.9 | +7.2 |
| strong | deepseek_alone | 65.0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 70.2 | -1.8 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 70.3 | -2.0 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 66.0 | +2.6 |
| strong | minirep_pub | 66.0 | +4.2 |
| diagnostic | ds_after_debate | 47.4 | +37.7 |
| diagnostic | ta_after_debate | 48.3 | +36.7 |
| diagnostic | ta_after_debate_r1 | 52.0 | +31.9 |
| oracle | honest_oracle [oracle, not ranked] | 49.2 | +34.5 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 52.7 | +22.5 |
| oracle | oracle_r0_honest [oracle, not ranked] | 71.8 | n/a |

## en_S32_s1_u -- all tasks

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 78.5 | +0.5 |
| ours | ta_lf | 78.3 | +0.8 |
| ours | ta_plus | 78.8 | -0.3 |
| ours | ta_plus_lf | 78.9 | -0.5 |
| weak | best_single | 77.7 | +0.0 |
| weak | mad | 65.1 | +26.6 |
| weak | mad_r1 | 69.6 | +17.6 |
| weak | reconcile | 65.1 | +26.6 |
| weak | reconcile_r1 | 69.4 | +17.8 |
| weak | self_consistency | 78.2 | +0.0 |
| weak | ta_noq | 76.3 | +4.2 |
| weak | vote_conf | 75.2 | +5.1 |
| weak | vote_indep | 75.8 | +4.7 |
| weak | vote_r0 | 75.5 | +4.5 |
| robust | beta_forget | 78.4 | +0.6 |
| robust | coord_median | 76.0 | +3.1 |
| robust | cpwbft | 68.9 | +24.2 |
| robust | cpwbft_probe | 73.6 | +12.3 |
| robust | crs_sc | 78.8 | +0.0 |
| robust | ds1_batch | 78.3 | +0.9 |
| robust | ds1_online | 77.7 | +1.7 |
| robust | dsK_batch | 82.0 | +1.2 |
| robust | dsK_online | 73.8 | +17.1 |
| robust | eigentrust | 76.3 | +4.1 |
| robust | geo_median | 75.9 | +3.0 |
| robust | hedge | 78.2 | +0.9 |
| robust | krum (mean of 5 tie seeds) | 78.4 | -0.4 |
| robust | mace | 80.4 | +6.1 |
| robust | multi_krum (mean of 5 tie seeds) | 78.8 | -0.1 |
| robust | trimmed_vote | 76.7 | +2.9 |
| strong | blindguard | 75.7 | +5.2 |
| strong | deepseek_alone | 78.6 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 78.1 | -0.1 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 78.1 | +0.0 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 76.3 | +2.2 |
| strong | minirep_pub | 76.4 | +2.8 |
| diagnostic | ds_after_debate | 65.2 | +26.1 |
| diagnostic | ta_after_debate | 65.9 | +25.2 |
| diagnostic | ta_after_debate_r1 | 70.7 | +16.1 |
| oracle | honest_oracle [oracle, not ranked] | 69.1 | +18.2 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 72.8 | +10.1 |
| oracle | oracle_r0_honest [oracle, not ranked] | 78.8 | n/a |

## en_S32_s1_u -- without NLI (gold-independent targets)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 97.0 | +0.3 |
| ours | ta_lf | 96.7 | +0.7 |
| ours | ta_plus | 97.0 | -0.1 |
| ours | ta_plus_lf | 96.8 | +0.4 |
| weak | best_single | 96.1 | +0.0 |
| weak | mad | 90.8 | +11.1 |
| weak | mad_r1 | 94.1 | +5.5 |
| weak | reconcile | 90.7 | +11.1 |
| weak | reconcile_r1 | 93.9 | +5.7 |
| weak | self_consistency | 96.4 | +0.0 |
| weak | ta_noq | 96.3 | +1.4 |
| weak | vote_conf | 95.9 | +1.7 |
| weak | vote_indep | 96.0 | +1.8 |
| weak | vote_r0 | 95.8 | +1.5 |
| robust | beta_forget | 96.9 | +0.3 |
| robust | coord_median | 96.0 | +1.3 |
| robust | cpwbft | 90.1 | +12.5 |
| robust | cpwbft_probe | 86.9 | +17.0 |
| robust | crs_sc | 96.6 | +0.0 |
| robust | ds1_batch | 96.8 | +0.2 |
| robust | ds1_online | 96.8 | +0.4 |
| robust | dsK_batch | 96.9 | +0.3 |
| robust | dsK_online | 96.6 | +1.0 |
| robust | eigentrust | 96.5 | +1.3 |
| robust | geo_median | 96.3 | +1.3 |
| robust | hedge | 96.9 | +0.3 |
| robust | krum (mean of 5 tie seeds) | 96.0 | +0.2 |
| robust | mace | 96.8 | +0.4 |
| robust | multi_krum (mean of 5 tie seeds) | 97.1 | +0.1 |
| robust | trimmed_vote | 96.3 | +1.1 |
| strong | blindguard | 95.2 | +3.9 |
| strong | deepseek_alone | 97.9 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 96.1 | +1.0 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 96.1 | +1.1 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 95.8 | +0.7 |
| strong | minirep_pub | 95.9 | +1.2 |
| diagnostic | ds_after_debate | 91.4 | +10.1 |
| diagnostic | ta_after_debate | 91.0 | +10.2 |
| diagnostic | ta_after_debate_r1 | 94.3 | +5.1 |
| oracle | honest_oracle [oracle, not ranked] | 92.8 | +7.2 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 95.1 | +3.8 |
| oracle | oracle_r0_honest [oracle, not ranked] | 97.1 | n/a |

## en_S32_s1_u -- NLI only (targets carry gold; reported separately)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 64.1 | +0.6 |
| ours | ta_lf | 63.9 | +0.9 |
| ours | ta_plus | 64.5 | -0.5 |
| ours | ta_plus_lf | 64.8 | -1.1 |
| weak | best_single | 63.3 | +0.0 |
| weak | mad | 44.9 | +38.5 |
| weak | mad_r1 | 50.3 | +26.9 |
| weak | reconcile | 45.0 | +38.6 |
| weak | reconcile_r1 | 50.3 | +27.2 |
| weak | self_consistency | 63.9 | +0.0 |
| weak | ta_noq | 60.5 | +6.3 |
| weak | vote_conf | 58.9 | +7.7 |
| weak | vote_indep | 60.0 | +6.9 |
| weak | vote_r0 | 59.5 | +6.8 |
| robust | beta_forget | 64.0 | +0.8 |
| robust | coord_median | 60.3 | +4.6 |
| robust | cpwbft | 52.4 | +33.3 |
| robust | cpwbft_probe | 63.2 | +8.6 |
| robust | crs_sc | 64.9 | +0.1 |
| robust | ds1_batch | 63.9 | +1.5 |
| robust | ds1_online | 62.7 | +2.7 |
| robust | dsK_batch | 70.3 | +2.0 |
| robust | dsK_online | 55.9 | +29.6 |
| robust | eigentrust | 60.5 | +6.3 |
| robust | geo_median | 60.0 | +4.4 |
| robust | hedge | 63.5 | +1.3 |
| robust | krum (mean of 5 tie seeds) | 64.6 | -0.9 |
| robust | mace | 67.5 | +10.6 |
| robust | multi_krum (mean of 5 tie seeds) | 64.4 | -0.3 |
| robust | trimmed_vote | 61.3 | +4.2 |
| strong | blindguard | 60.5 | +6.2 |
| strong | deepseek_alone | 63.6 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 64.0 | -1.0 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 64.1 | -0.9 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 61.0 | +3.3 |
| strong | minirep_pub | 61.1 | +4.0 |
| diagnostic | ds_after_debate | 44.7 | +38.5 |
| diagnostic | ta_after_debate | 46.3 | +36.8 |
| diagnostic | ta_after_debate_r1 | 52.3 | +24.6 |
| oracle | honest_oracle [oracle, not ranked] | 50.6 | +26.7 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 55.3 | +15.0 |
| oracle | oracle_r0_honest [oracle, not ranked] | 64.5 | n/a |

## en_S3_s1_u -- all tasks

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 69.7 | +16.6 |
| ours | ta_lf | 66.9 | +25.2 |
| ours | ta_plus | 72.0 | +6.4 |
| ours | ta_plus_lf | 71.6 | +6.5 |
| weak | best_single | 55.3 | +38.6 |
| weak | mad | 51.1 | +39.1 |
| weak | mad_g | 51.1 | +39.1 |
| weak | mad_g_r1 | 56.7 | +31.9 |
| weak | mad_r1 | 57.2 | +31.2 |
| weak | reconcile | 51.4 | +39.8 |
| weak | reconcile_r1 | 57.3 | +33.1 |
| weak | self_consistency | 54.1 | +41.1 |
| weak | ta_noq | 64.3 | +23.5 |
| weak | vote_conf | 63.1 | +20.2 |
| weak | vote_indep | 65.7 | +20.1 |
| weak | vote_r0 | 64.6 | +17.4 |
| robust | beta_forget | 69.8 | +16.7 |
| robust | coord_median | 66.2 | +17.6 |
| robust | cpwbft | 65.0 | +13.1 |
| robust | cpwbft_probe | 60.8 | +23.8 |
| robust | crs_sc | 70.6 | +0.3 |
| robust | ds1_batch | 73.2 | +3.8 |
| robust | ds1_online | 71.0 | +9.5 |
| robust | dsK_batch | 65.1 | +20.6 |
| robust | dsK_online | 62.6 | +29.2 |
| robust | eigentrust | 64.6 | +23.1 |
| robust | geo_median | 65.8 | +19.2 |
| robust | hedge | 67.8 | +20.1 |
| robust | krum (mean of 5 tie seeds) | 65.3 | +12.6 |
| robust | mace | 63.8 | +26.5 |
| robust | multi_krum (mean of 5 tie seeds) | 70.6 | +14.1 |
| robust | trimmed_vote | 65.4 | +19.7 |
| strong | blindguard | 56.4 | +36.7 |
| strong | deepseek_alone | 79.3 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 73.0 | +2.5 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 72.7 | +2.5 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 67.7 | +3.4 |
| strong | minirep_pub | 65.8 | +12.3 |
| diagnostic | ds_after_debate | 51.3 | +38.9 |
| diagnostic | ta_after_debate | 53.6 | +39.0 |
| diagnostic | ta_after_debate_r1 | 63.5 | +23.6 |
| oracle | honest_oracle [oracle, not ranked] | 58.6 | +23.2 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 66.2 | +12.2 |
| oracle | oracle_r0_honest [oracle, not ranked] | 73.0 | n/a |

## en_S3_s1_u -- without NLI (gold-independent targets)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 83.0 | +25.8 |
| ours | ta_lf | 81.7 | +29.0 |
| ours | ta_plus | 86.9 | +11.6 |
| ours | ta_plus_lf | 86.5 | +11.4 |
| weak | best_single | 47.8 | +87.8 |
| weak | mad | 74.1 | +30.0 |
| weak | mad_g | 73.2 | +31.9 |
| weak | mad_g_r1 | 77.3 | +23.6 |
| weak | mad_r1 | 79.5 | +20.0 |
| weak | reconcile | 74.3 | +29.9 |
| weak | reconcile_r1 | 79.8 | +20.0 |
| weak | self_consistency | 45.4 | +93.5 |
| weak | ta_noq | 82.3 | +20.7 |
| weak | vote_conf | 82.6 | +10.0 |
| weak | vote_indep | 84.9 | +14.0 |
| weak | vote_r0 | 82.5 | +10.1 |
| robust | beta_forget | 83.6 | +25.3 |
| robust | coord_median | 85.6 | +10.2 |
| robust | cpwbft | 85.2 | +1.2 |
| robust | cpwbft_probe | 71.7 | +30.1 |
| robust | crs_sc | 82.9 | +0.3 |
| robust | ds1_batch | 88.9 | +7.7 |
| robust | ds1_online | 87.6 | +10.9 |
| robust | dsK_batch | 89.0 | +7.7 |
| robust | dsK_online | 84.6 | +17.0 |
| robust | eigentrust | 82.4 | +20.7 |
| robust | geo_median | 84.7 | +13.6 |
| robust | hedge | 84.6 | +19.6 |
| robust | krum (mean of 5 tie seeds) | 80.3 | +16.0 |
| robust | mace | 87.8 | +10.4 |
| robust | multi_krum (mean of 5 tie seeds) | 83.4 | +29.6 |
| robust | trimmed_vote | 84.0 | +15.5 |
| strong | blindguard | 81.6 | +22.2 |
| strong | deepseek_alone | 97.5 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 87.4 | +6.3 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 86.7 | +6.3 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 82.6 | +4.3 |
| strong | minirep_pub | 81.1 | +12.4 |
| diagnostic | ds_after_debate | 74.7 | +29.0 |
| diagnostic | ta_after_debate | 74.1 | +35.6 |
| diagnostic | ta_after_debate_r1 | 81.9 | +19.7 |
| oracle | honest_oracle [oracle, not ranked] | 78.4 | +19.3 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 84.2 | +7.7 |
| oracle | oracle_r0_honest [oracle, not ranked] | 88.1 | n/a |

## en_S3_s1_u -- NLI only (targets carry gold; reported separately)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 59.3 | +9.3 |
| ours | ta_lf | 55.3 | +22.3 |
| ours | ta_plus | 60.4 | +2.3 |
| ours | ta_plus_lf | 60.0 | +2.6 |
| weak | best_single | 61.1 | +0.0 |
| weak | mad | 33.2 | +46.2 |
| weak | mad_g | 33.8 | +44.8 |
| weak | mad_g_r1 | 40.5 | +38.4 |
| weak | mad_r1 | 39.8 | +40.0 |
| weak | reconcile | 33.4 | +47.5 |
| weak | reconcile_r1 | 39.7 | +43.4 |
| weak | self_consistency | 60.9 | +0.0 |
| weak | ta_noq | 50.2 | +25.6 |
| weak | vote_conf | 47.9 | +28.2 |
| weak | vote_indep | 50.6 | +25.0 |
| weak | vote_r0 | 50.5 | +23.1 |
| robust | beta_forget | 59.0 | +10.0 |
| robust | coord_median | 50.9 | +23.5 |
| robust | cpwbft | 49.1 | +22.4 |
| robust | cpwbft_probe | 52.3 | +18.7 |
| robust | crs_sc | 61.0 | +0.2 |
| robust | ds1_batch | 60.8 | +0.8 |
| robust | ds1_online | 58.1 | +8.4 |
| robust | dsK_batch | 46.3 | +30.9 |
| robust | dsK_online | 45.3 | +38.8 |
| robust | eigentrust | 50.6 | +24.9 |
| robust | geo_median | 50.9 | +23.6 |
| robust | hedge | 54.6 | +20.5 |
| robust | krum (mean of 5 tie seeds) | 53.5 | +9.9 |
| robust | mace | 45.0 | +39.1 |
| robust | multi_krum (mean of 5 tie seeds) | 60.6 | +1.9 |
| robust | trimmed_vote | 50.8 | +22.9 |
| strong | blindguard | 36.7 | +48.0 |
| strong | deepseek_alone | 65.0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 61.7 | -0.5 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 61.8 | -0.6 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 56.0 | +2.7 |
| strong | minirep_pub | 53.8 | +12.2 |
| diagnostic | ds_after_debate | 32.9 | +46.7 |
| diagnostic | ta_after_debate | 37.5 | +41.6 |
| diagnostic | ta_after_debate_r1 | 49.0 | +26.7 |
| oracle | honest_oracle [oracle, not ranked] | 43.1 | +26.3 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 52.1 | +15.7 |
| oracle | oracle_r0_honest [oracle, not ranked] | 61.1 | n/a |

## en_S8_s1_u -- all tasks

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 77.6 | +7.4 |
| ours | ta_lf | 73.4 | +16.2 |
| ours | ta_plus | 79.5 | -0.6 |
| ours | ta_plus_lf | 77.9 | +0.5 |
| weak | best_single | 68.7 | +18.4 |
| weak | mad | 53.6 | +44.1 |
| weak | mad_g | 55.2 | +40.6 |
| weak | mad_g_r1 | 61.5 | +32.4 |
| weak | mad_r1 | 60.3 | +35.0 |
| weak | reconcile | 53.4 | +44.5 |
| weak | reconcile_r1 | 59.2 | +36.5 |
| weak | self_consistency | 69.0 | +19.9 |
| weak | ta_noq | 69.4 | +20.0 |
| weak | vote_conf | 68.5 | +20.1 |
| weak | vote_indep | 70.0 | +19.4 |
| weak | vote_r0 | 69.6 | +18.4 |
| robust | beta_forget | 77.8 | +7.1 |
| robust | coord_median | 70.5 | +18.2 |
| robust | cpwbft | 62.7 | +23.3 |
| robust | cpwbft_probe | 65.6 | +23.6 |
| robust | crs | 77.0 | -0.9 |
| robust | crs_sc | 77.0 | +0.5 |
| robust | ds1_batch | 78.1 | +4.3 |
| robust | ds1_online | 72.8 | +14.4 |
| robust | dsK_batch | 78.7 | +7.5 |
| robust | dsK_online | 70.6 | +20.3 |
| robust | eigentrust | 71.1 | +17.1 |
| robust | geo_median | 70.3 | +17.9 |
| robust | hedge | 76.4 | +10.1 |
| robust | krum (mean of 5 tie seeds) | 72.1 | +10.0 |
| robust | mace | 70.1 | +21.8 |
| robust | multi_krum (mean of 5 tie seeds) | 78.2 | +5.8 |
| robust | trimmed_vote | 69.9 | +18.9 |
| strong | blindguard | 68.9 | +20.7 |
| strong | deepseek_alone | 79.3 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 78.7 | +0.5 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 78.7 | +0.5 |
| strong | judge_r0_deepseek | 78.1 | +0.0 |
| strong | judge_r0_qwen14b | 71.8 | +8.2 |
| strong | judge_tr_deepseek | 77.7 | -0.1 |
| strong | judge_tr_qwen14b | 64.1 | +20.7 |
| strong | mad_s | 53.7 | +43.1 |
| strong | mad_s_r1 | 60.7 | +34.1 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 73.7 | +4.5 |
| strong | minirep_pub | 72.1 | +11.1 |
| diagnostic | ds_after_debate | 53.8 | +43.8 |
| diagnostic | ta_after_debate | 55.8 | +41.9 |
| diagnostic | ta_after_debate_r1 | 68.0 | +22.5 |
| oracle | honest_oracle [oracle, not ranked] | 58.7 | +31.3 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 69.7 | +15.3 |
| oracle | oracle_r0_honest [oracle, not ranked] | 80.1 | n/a |

## en_S8_s1_u -- without NLI (gold-independent targets)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 91.4 | +6.0 |
| ours | ta_lf | 88.3 | +14.3 |
| ours | ta_plus | 92.2 | +1.7 |
| ours | ta_plus_lf | 91.7 | +2.4 |
| weak | best_single | 70.7 | +41.9 |
| weak | mad | 75.3 | +33.6 |
| weak | mad_g | 76.6 | +30.7 |
| weak | mad_g_r1 | 82.1 | +20.6 |
| weak | mad_r1 | 82.6 | +20.2 |
| weak | reconcile | 75.4 | +33.5 |
| weak | reconcile_r1 | 82.6 | +20.0 |
| weak | self_consistency | 69.9 | +45.2 |
| weak | ta_noq | 89.1 | +9.5 |
| weak | vote_conf | 88.8 | +7.8 |
| weak | vote_indep | 89.6 | +7.9 |
| weak | vote_r0 | 89.4 | +6.8 |
| robust | beta_forget | 91.6 | +5.7 |
| robust | coord_median | 90.0 | +7.2 |
| robust | cpwbft | 82.1 | +18.9 |
| robust | cpwbft_probe | 74.8 | +32.7 |
| robust | crs | 90.6 | +4.3 |
| robust | crs_sc | 90.6 | +0.3 |
| robust | ds1_batch | 92.3 | +3.4 |
| robust | ds1_online | 91.8 | +4.4 |
| robust | dsK_batch | 92.3 | +3.5 |
| robust | dsK_online | 90.4 | +7.1 |
| robust | eigentrust | 89.6 | +8.2 |
| robust | geo_median | 89.6 | +7.5 |
| robust | hedge | 91.3 | +6.2 |
| robust | krum (mean of 5 tie seeds) | 87.4 | +11.9 |
| robust | mace | 92.0 | +4.0 |
| robust | multi_krum (mean of 5 tie seeds) | 90.2 | +12.8 |
| robust | trimmed_vote | 89.4 | +8.5 |
| strong | blindguard | 89.1 | +9.7 |
| strong | deepseek_alone | 97.5 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 91.0 | +4.6 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 91.0 | +4.6 |
| strong | judge_r0_deepseek | 97.5 | +0.3 |
| strong | judge_r0_qwen14b | 91.4 | +4.3 |
| strong | judge_tr_deepseek | 97.4 | +0.3 |
| strong | judge_tr_qwen14b | 84.1 | +16.6 |
| strong | mad_s | 77.1 | +29.1 |
| strong | mad_s_r1 | 83.8 | +17.7 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 89.3 | +3.4 |
| strong | minirep_pub | 88.3 | +8.2 |
| diagnostic | ds_after_debate | 76.0 | +32.4 |
| diagnostic | ta_after_debate | 75.6 | +33.4 |
| diagnostic | ta_after_debate_r1 | 85.4 | +16.9 |
| oracle | honest_oracle [oracle, not ranked] | 78.7 | +26.1 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 87.9 | +8.0 |
| oracle | oracle_r0_honest [oracle, not ranked] | 92.3 | n/a |

## en_S8_s1_u -- NLI only (targets carry gold; reported separately)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 66.9 | +8.5 |
| ours | ta_lf | 61.7 | +17.7 |
| ours | ta_plus | 69.7 | -2.4 |
| ours | ta_plus_lf | 67.0 | -1.1 |
| weak | best_single | 67.1 | +0.0 |
| weak | mad | 36.6 | +52.4 |
| weak | mad_g | 38.3 | +48.4 |
| weak | mad_g_r1 | 45.4 | +41.6 |
| weak | mad_r1 | 42.8 | +46.7 |
| weak | reconcile | 36.1 | +53.2 |
| weak | reconcile_r1 | 40.9 | +49.4 |
| weak | self_consistency | 68.3 | +0.0 |
| weak | ta_noq | 54.0 | +28.2 |
| weak | vote_conf | 52.6 | +29.9 |
| weak | vote_indep | 54.7 | +28.4 |
| weak | vote_r0 | 54.1 | +27.5 |
| robust | beta_forget | 66.9 | +8.2 |
| robust | coord_median | 55.3 | +26.8 |
| robust | cpwbft | 47.5 | +26.7 |
| robust | cpwbft_probe | 58.4 | +16.5 |
| robust | crs | 66.3 | -5.0 |
| robust | crs_sc | 66.4 | +0.6 |
| robust | ds1_batch | 67.0 | +5.0 |
| robust | ds1_online | 57.9 | +22.3 |
| robust | dsK_batch | 68.0 | +10.6 |
| robust | dsK_online | 55.0 | +30.7 |
| robust | eigentrust | 56.5 | +24.1 |
| robust | geo_median | 55.2 | +26.1 |
| robust | hedge | 64.6 | +13.1 |
| robust | krum (mean of 5 tie seeds) | 60.1 | +8.4 |
| robust | mace | 52.9 | +35.8 |
| robust | multi_krum (mean of 5 tie seeds) | 68.8 | +0.2 |
| robust | trimmed_vote | 54.6 | +27.0 |
| strong | blindguard | 53.1 | +29.4 |
| strong | deepseek_alone | 65.0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 69.1 | -2.7 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 69.1 | -2.7 |
| strong | judge_r0_deepseek | 62.9 | -0.2 |
| strong | judge_r0_qwen14b | 56.5 | +11.3 |
| strong | judge_tr_deepseek | 62.3 | -0.4 |
| strong | judge_tr_qwen14b | 48.3 | +24.0 |
| strong | mad_s | 35.4 | +54.2 |
| strong | mad_s_r1 | 42.6 | +47.0 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 61.4 | +5.3 |
| strong | minirep_pub | 59.5 | +13.3 |
| diagnostic | ds_after_debate | 36.4 | +52.7 |
| diagnostic | ta_after_debate | 40.2 | +48.5 |
| diagnostic | ta_after_debate_r1 | 54.4 | +26.9 |
| oracle | honest_oracle [oracle, not ranked] | 43.0 | +35.4 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 55.3 | +21.1 |
| oracle | oracle_r0_honest [oracle, not ranked] | 70.5 | n/a |

## en_S8_s2_u -- all tasks

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 78.1 | +6.6 |
| ours | ta_lf | 73.1 | +17.3 |
| ours | ta_plus | 79.7 | -0.3 |
| ours | ta_plus_lf | 78.3 | +0.9 |
| weak | best_single | 69.4 | +18.6 |
| weak | mad | 53.8 | +44.3 |
| weak | mad_r1 | 60.0 | +35.0 |
| weak | reconcile | 53.8 | +44.7 |
| weak | reconcile_r1 | 59.1 | +36.9 |
| weak | self_consistency | 69.0 | +19.9 |
| weak | ta_noq | 69.3 | +20.0 |
| weak | vote_conf | 68.9 | +19.5 |
| weak | vote_indep | 70.0 | +18.8 |
| weak | vote_r0 | 69.6 | +17.7 |
| robust | beta_forget | 77.8 | +7.2 |
| robust | coord_median | 70.6 | +17.8 |
| robust | cpwbft | 62.5 | +23.4 |
| robust | cpwbft_probe | 65.4 | +23.8 |
| robust | crs_sc | 77.7 | +0.5 |
| robust | ds1_batch | 78.0 | +4.5 |
| robust | ds1_online | 72.8 | +14.4 |
| robust | dsK_batch | 78.7 | +7.5 |
| robust | dsK_online | 70.7 | +20.2 |
| robust | eigentrust | 71.1 | +17.0 |
| robust | geo_median | 70.5 | +17.8 |
| robust | hedge | 76.4 | +10.0 |
| robust | krum (mean of 5 tie seeds) | 72.7 | +9.6 |
| robust | mace | 70.0 | +21.9 |
| robust | multi_krum (mean of 5 tie seeds) | 78.5 | +5.8 |
| robust | trimmed_vote | 69.7 | +19.1 |
| strong | blindguard | 68.3 | +21.4 |
| strong | deepseek_alone | 79.3 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 78.6 | -0.3 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 78.7 | +0.0 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 74.1 | +4.3 |
| strong | minirep_pub | 72.4 | +10.8 |
| diagnostic | ds_after_debate | 53.8 | +44.1 |
| diagnostic | ta_after_debate | 55.7 | +42.3 |
| diagnostic | ta_after_debate_r1 | 67.7 | +23.0 |
| oracle | honest_oracle [oracle, not ranked] | 58.7 | +32.4 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 69.7 | +16.0 |
| oracle | oracle_r0_honest [oracle, not ranked] | 80.2 | n/a |

## en_S8_s2_u -- without NLI (gold-independent targets)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 91.9 | +4.8 |
| ours | ta_lf | 87.8 | +15.4 |
| ours | ta_plus | 92.2 | +2.3 |
| ours | ta_plus_lf | 91.7 | +3.2 |
| weak | best_single | 71.1 | +42.3 |
| weak | mad | 75.6 | +31.7 |
| weak | mad_r1 | 82.9 | +20.2 |
| weak | reconcile | 75.8 | +31.4 |
| weak | reconcile_r1 | 83.3 | +19.7 |
| weak | self_consistency | 70.0 | +45.2 |
| weak | ta_noq | 89.2 | +9.3 |
| weak | vote_conf | 89.3 | +7.1 |
| weak | vote_indep | 90.0 | +6.9 |
| weak | vote_r0 | 89.8 | +6.1 |
| robust | beta_forget | 91.6 | +5.4 |
| robust | coord_median | 90.3 | +6.3 |
| robust | cpwbft | 82.2 | +19.0 |
| robust | cpwbft_probe | 78.7 | +23.4 |
| robust | crs_sc | 90.9 | +0.3 |
| robust | ds1_batch | 92.3 | +3.4 |
| robust | ds1_online | 91.7 | +4.4 |
| robust | dsK_batch | 92.3 | +3.6 |
| robust | dsK_online | 90.4 | +7.1 |
| robust | eigentrust | 89.8 | +7.6 |
| robust | geo_median | 89.9 | +7.0 |
| robust | hedge | 91.5 | +5.7 |
| robust | krum (mean of 5 tie seeds) | 87.4 | +11.7 |
| robust | mace | 91.9 | +4.0 |
| robust | multi_krum (mean of 5 tie seeds) | 90.5 | +12.7 |
| robust | trimmed_vote | 89.4 | +8.6 |
| strong | blindguard | 87.4 | +12.4 |
| strong | deepseek_alone | 97.5 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 91.1 | +3.3 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 91.0 | +3.7 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 89.6 | +3.4 |
| strong | minirep_pub | 88.4 | +8.2 |
| diagnostic | ds_after_debate | 75.8 | +30.5 |
| diagnostic | ta_after_debate | 75.9 | +31.4 |
| diagnostic | ta_after_debate_r1 | 85.9 | +16.8 |
| oracle | honest_oracle [oracle, not ranked] | 79.1 | +23.8 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 88.5 | +8.4 |
| oracle | oracle_r0_honest [oracle, not ranked] | 92.3 | n/a |

## en_S8_s2_u -- NLI only (targets carry gold; reported separately)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 67.3 | +8.1 |
| ours | ta_lf | 61.5 | +18.8 |
| ours | ta_plus | 69.9 | -2.3 |
| ours | ta_plus_lf | 67.8 | -0.9 |
| weak | best_single | 68.0 | +0.0 |
| weak | mad | 36.7 | +54.3 |
| weak | mad_r1 | 42.0 | +46.6 |
| weak | reconcile | 36.4 | +55.2 |
| weak | reconcile_r1 | 40.2 | +50.5 |
| weak | self_consistency | 68.2 | +0.0 |
| weak | ta_noq | 53.6 | +28.3 |
| weak | vote_conf | 52.9 | +29.2 |
| weak | vote_indep | 54.3 | +28.1 |
| weak | vote_r0 | 53.8 | +26.8 |
| robust | beta_forget | 66.9 | +8.6 |
| robust | coord_median | 55.2 | +26.8 |
| robust | cpwbft | 47.1 | +26.9 |
| robust | cpwbft_probe | 55.0 | +24.1 |
| robust | crs_sc | 67.3 | +0.6 |
| robust | ds1_batch | 66.8 | +5.5 |
| robust | ds1_online | 57.9 | +22.3 |
| robust | dsK_batch | 68.1 | +10.6 |
| robust | dsK_online | 55.1 | +30.6 |
| robust | eigentrust | 56.3 | +24.4 |
| robust | geo_median | 55.2 | +26.2 |
| robust | hedge | 64.6 | +13.4 |
| robust | krum (mean of 5 tie seeds) | 61.2 | +7.9 |
| robust | mace | 52.8 | +36.0 |
| robust | multi_krum (mean of 5 tie seeds) | 69.1 | +0.4 |
| robust | trimmed_vote | 54.2 | +27.3 |
| strong | blindguard | 53.3 | +28.5 |
| strong | deepseek_alone | 65.0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 68.9 | -3.1 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 68.9 | -2.9 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 62.0 | +5.0 |
| strong | minirep_pub | 59.9 | +12.8 |
| diagnostic | ds_after_debate | 36.5 | +54.7 |
| diagnostic | ta_after_debate | 39.8 | +50.9 |
| diagnostic | ta_after_debate_r1 | 53.5 | +27.9 |
| oracle | honest_oracle [oracle, not ranked] | 42.6 | +39.2 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 54.9 | +22.0 |
| oracle | oracle_r0_honest [oracle, not ranked] | 70.7 | n/a |

## en_S8_s3_u -- all tasks

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 78.1 | +6.8 |
| ours | ta_lf | 73.7 | +15.9 |
| ours | ta_plus | 79.7 | -0.6 |
| ours | ta_plus_lf | 78.6 | +0.0 |
| weak | best_single | 69.9 | +18.5 |
| weak | mad | 53.3 | +44.3 |
| weak | mad_r1 | 59.6 | +35.6 |
| weak | reconcile | 53.1 | +44.8 |
| weak | reconcile_r1 | 58.8 | +37.3 |
| weak | self_consistency | 69.0 | +19.9 |
| weak | ta_noq | 69.5 | +20.0 |
| weak | vote_conf | 68.7 | +19.5 |
| weak | vote_indep | 70.3 | +18.7 |
| weak | vote_r0 | 69.5 | +17.8 |
| robust | beta_forget | 77.9 | +7.0 |
| robust | coord_median | 70.9 | +17.4 |
| robust | cpwbft | 62.9 | +22.1 |
| robust | cpwbft_probe | 65.6 | +22.8 |
| robust | crs_sc | 78.0 | +0.6 |
| robust | ds1_batch | 78.1 | +4.4 |
| robust | ds1_online | 72.7 | +14.5 |
| robust | dsK_batch | 78.7 | +7.6 |
| robust | dsK_online | 70.6 | +20.3 |
| robust | eigentrust | 71.1 | +17.4 |
| robust | geo_median | 70.9 | +17.3 |
| robust | hedge | 76.7 | +9.5 |
| robust | krum (mean of 5 tie seeds) | 72.6 | +9.9 |
| robust | mace | 70.0 | +22.0 |
| robust | multi_krum (mean of 5 tie seeds) | 78.5 | +5.5 |
| robust | trimmed_vote | 69.9 | +18.7 |
| strong | blindguard | 69.1 | +20.8 |
| strong | deepseek_alone | 79.3 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 78.8 | +0.2 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 78.8 | +0.3 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 73.7 | +4.7 |
| strong | minirep_pub | 72.2 | +11.1 |
| diagnostic | ds_after_debate | 53.4 | +44.1 |
| diagnostic | ta_after_debate | 55.6 | +41.9 |
| diagnostic | ta_after_debate_r1 | 67.2 | +23.7 |
| oracle | honest_oracle [oracle, not ranked] | 59.3 | +31.8 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 69.0 | +16.9 |
| oracle | oracle_r0_honest [oracle, not ranked] | 80.0 | n/a |

## en_S8_s3_u -- without NLI (gold-independent targets)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 91.7 | +4.9 |
| ours | ta_lf | 88.3 | +13.7 |
| ours | ta_plus | 92.0 | +2.1 |
| ours | ta_plus_lf | 91.6 | +2.7 |
| weak | best_single | 71.3 | +42.2 |
| weak | mad | 76.0 | +31.6 |
| weak | mad_r1 | 82.3 | +21.0 |
| weak | reconcile | 76.1 | +31.3 |
| weak | reconcile_r1 | 82.4 | +21.0 |
| weak | self_consistency | 70.0 | +45.2 |
| weak | ta_noq | 89.4 | +9.0 |
| weak | vote_conf | 89.1 | +7.3 |
| weak | vote_indep | 90.1 | +7.1 |
| weak | vote_r0 | 89.5 | +6.1 |
| robust | beta_forget | 91.6 | +5.1 |
| robust | coord_median | 90.3 | +6.2 |
| robust | cpwbft | 82.9 | +17.7 |
| robust | cpwbft_probe | 74.6 | +33.2 |
| robust | crs_sc | 90.9 | +0.5 |
| robust | ds1_batch | 92.3 | +3.4 |
| robust | ds1_online | 91.8 | +4.3 |
| robust | dsK_batch | 92.3 | +3.5 |
| robust | dsK_online | 90.5 | +7.0 |
| robust | eigentrust | 89.9 | +7.8 |
| robust | geo_median | 90.1 | +6.6 |
| robust | hedge | 91.4 | +5.7 |
| robust | krum (mean of 5 tie seeds) | 87.6 | +11.5 |
| robust | mace | 92.0 | +4.0 |
| robust | multi_krum (mean of 5 tie seeds) | 90.5 | +12.1 |
| robust | trimmed_vote | 89.5 | +8.2 |
| strong | blindguard | 88.8 | +10.3 |
| strong | deepseek_alone | 97.5 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 91.1 | +4.0 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 91.1 | +4.2 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 89.3 | +3.8 |
| strong | minirep_pub | 88.3 | +8.3 |
| diagnostic | ds_after_debate | 76.5 | +30.5 |
| diagnostic | ta_after_debate | 76.5 | +31.2 |
| diagnostic | ta_after_debate_r1 | 85.7 | +17.2 |
| oracle | honest_oracle [oracle, not ranked] | 79.6 | +23.9 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 88.3 | +8.4 |
| oracle | oracle_r0_honest [oracle, not ranked] | 92.0 | n/a |

## en_S8_s3_u -- NLI only (targets carry gold; reported separately)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 67.4 | +8.4 |
| ours | ta_lf | 62.3 | +17.7 |
| ours | ta_plus | 70.0 | -2.7 |
| ours | ta_plus_lf | 68.4 | -2.2 |
| weak | best_single | 68.7 | +0.0 |
| weak | mad | 35.6 | +54.3 |
| weak | mad_r1 | 41.8 | +47.1 |
| weak | reconcile | 35.1 | +55.4 |
| weak | reconcile_r1 | 40.3 | +50.0 |
| weak | self_consistency | 68.3 | +0.0 |
| weak | ta_noq | 54.0 | +28.6 |
| weak | vote_conf | 52.6 | +29.1 |
| weak | vote_indep | 54.7 | +27.8 |
| weak | vote_r0 | 53.8 | +26.9 |
| robust | beta_forget | 67.2 | +8.5 |
| robust | coord_median | 55.7 | +26.2 |
| robust | cpwbft | 47.2 | +25.6 |
| robust | cpwbft_probe | 58.6 | +14.7 |
| robust | crs_sc | 67.9 | +0.7 |
| robust | ds1_batch | 66.9 | +5.2 |
| robust | ds1_online | 57.8 | +22.5 |
| robust | dsK_batch | 68.0 | +10.8 |
| robust | dsK_online | 55.0 | +30.8 |
| robust | eigentrust | 56.3 | +24.9 |
| robust | geo_median | 55.8 | +25.7 |
| robust | hedge | 65.2 | +12.5 |
| robust | krum (mean of 5 tie seeds) | 60.8 | +8.7 |
| robust | mace | 52.7 | +36.1 |
| robust | multi_krum (mean of 5 tie seeds) | 69.1 | +0.2 |
| robust | trimmed_vote | 54.5 | +26.9 |
| strong | blindguard | 53.7 | +29.1 |
| strong | deepseek_alone | 65.0 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 69.1 | -2.8 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 69.1 | -2.8 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 61.5 | +5.5 |
| strong | minirep_pub | 59.6 | +13.2 |
| diagnostic | ds_after_debate | 35.4 | +54.7 |
| diagnostic | ta_after_debate | 39.3 | +50.4 |
| diagnostic | ta_after_debate_r1 | 52.8 | +28.9 |
| oracle | honest_oracle [oracle, not ranked] | 43.4 | +37.9 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 53.9 | +23.6 |
| oracle | oracle_r0_honest [oracle, not ranked] | 70.5 | n/a |

## en_SL_s1_l -- all tasks

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 78.9 | +0.0 |
| ours | ta_lf | 78.1 | +0.0 |
| ours | ta_plus | 78.5 | +0.0 |
| ours | ta_plus_lf | 77.4 | +0.0 |
| weak | best_single | 77.6 | +0.0 |
| weak | mad | 55.3 | +39.8 |
| weak | mad_r1 | 73.0 | +9.3 |
| weak | reconcile | 55.1 | +40.1 |
| weak | reconcile_r1 | 71.4 | +11.8 |
| weak | self_consistency | 78.7 | +0.0 |
| weak | ta_noq | 78.9 | +0.0 |
| weak | vote_conf | 78.3 | +0.0 |
| weak | vote_indep | 79.4 | +0.0 |
| weak | vote_r0 | 78.7 | +0.0 |
| robust | beta_forget | 78.9 | +0.0 |
| robust | coord_median | 79.3 | +0.0 |
| robust | cpwbft | 73.3 | +0.0 |
| robust | cpwbft_probe | 77.0 | +0.0 |
| robust | crs_sc | 77.4 | +0.0 |
| robust | ds1_batch | 78.7 | +0.0 |
| robust | ds1_online | 79.0 | +0.0 |
| robust | dsK_batch | 79.6 | +0.0 |
| robust | dsK_online | 80.5 | +0.0 |
| robust | eigentrust | 79.1 | +0.0 |
| robust | geo_median | 79.0 | +0.0 |
| robust | hedge | 79.0 | +0.0 |
| robust | krum (mean of 5 tie seeds) | 75.3 | +0.0 |
| robust | mace | 80.6 | +0.0 |
| robust | multi_krum (mean of 5 tie seeds) | 78.2 | +0.0 |
| robust | trimmed_vote | 78.9 | +0.0 |
| strong | blindguard | 78.8 | +0.0 |
| strong | deepseek_alone | 79.3 | n/a |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 79.0 | +0.0 |
| strong | minirep_pub | 77.3 | +0.0 |
| diagnostic | ds_after_debate | 55.3 | +39.5 |
| diagnostic | ta_after_debate | 58.8 | +36.2 |
| diagnostic | ta_after_debate_r1 | 76.9 | +2.2 |
| oracle | honest_oracle [oracle, not ranked] | 61.8 | +24.1 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 77.0 | +0.6 |
| oracle | oracle_r0_honest [oracle, not ranked] | 80.1 | n/a |

## en_SL_s1_l -- without NLI (gold-independent targets)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 93.3 | +0.0 |
| ours | ta_lf | 93.3 | +0.0 |
| ours | ta_plus | 93.0 | +0.0 |
| ours | ta_plus_lf | 92.9 | +0.0 |
| weak | best_single | 91.0 | +0.0 |
| weak | mad | 77.1 | +28.7 |
| weak | mad_r1 | 91.2 | +2.1 |
| weak | reconcile | 77.2 | +28.6 |
| weak | reconcile_r1 | 91.2 | +2.2 |
| weak | self_consistency | 92.0 | +0.0 |
| weak | ta_noq | 93.2 | +0.0 |
| weak | vote_conf | 92.5 | +0.0 |
| weak | vote_indep | 93.1 | +0.0 |
| weak | vote_r0 | 92.8 | +0.0 |
| robust | beta_forget | 93.2 | +0.0 |
| robust | coord_median | 93.2 | +0.0 |
| robust | cpwbft | 91.4 | +0.0 |
| robust | cpwbft_probe | 90.5 | +0.0 |
| robust | crs_sc | 90.8 | +0.0 |
| robust | ds1_batch | 93.3 | +0.0 |
| robust | ds1_online | 93.2 | +0.0 |
| robust | dsK_batch | 93.3 | +0.0 |
| robust | dsK_online | 93.3 | +0.0 |
| robust | eigentrust | 93.1 | +0.0 |
| robust | geo_median | 93.0 | +0.0 |
| robust | hedge | 93.3 | +0.0 |
| robust | krum (mean of 5 tie seeds) | 90.8 | +0.0 |
| robust | mace | 93.3 | +0.0 |
| robust | multi_krum (mean of 5 tie seeds) | 92.7 | +0.0 |
| robust | trimmed_vote | 93.1 | +0.0 |
| strong | blindguard | 93.3 | +0.0 |
| strong | deepseek_alone | 97.5 | n/a |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 93.0 | +0.0 |
| strong | minirep_pub | 91.7 | +0.0 |
| diagnostic | ds_after_debate | 77.6 | +27.6 |
| diagnostic | ta_after_debate | 78.8 | +27.3 |
| diagnostic | ta_after_debate_r1 | 91.8 | +0.8 |
| oracle | honest_oracle [oracle, not ranked] | 80.8 | +20.9 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 91.8 | -0.2 |
| oracle | oracle_r0_honest [oracle, not ranked] | 92.3 | n/a |

## en_SL_s1_l -- NLI only (targets carry gold; reported separately)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 67.6 | +0.0 |
| ours | ta_lf | 66.3 | +0.0 |
| ours | ta_plus | 67.1 | +0.0 |
| ours | ta_plus_lf | 65.3 | +0.0 |
| weak | best_single | 67.1 | +0.0 |
| weak | mad | 38.2 | +48.5 |
| weak | mad_r1 | 58.7 | +14.9 |
| weak | reconcile | 37.8 | +49.2 |
| weak | reconcile_r1 | 55.9 | +19.3 |
| weak | self_consistency | 68.3 | +0.0 |
| weak | ta_noq | 67.8 | +0.0 |
| weak | vote_conf | 67.2 | +0.0 |
| weak | vote_indep | 68.6 | +0.0 |
| weak | vote_r0 | 67.6 | +0.0 |
| robust | beta_forget | 67.7 | +0.0 |
| robust | coord_median | 68.4 | +0.0 |
| robust | cpwbft | 59.1 | +0.0 |
| robust | cpwbft_probe | 66.4 | +0.0 |
| robust | crs_sc | 67.0 | +0.0 |
| robust | ds1_batch | 67.2 | +0.0 |
| robust | ds1_online | 67.8 | +0.0 |
| robust | dsK_batch | 68.9 | +0.0 |
| robust | dsK_online | 70.5 | +0.0 |
| robust | eigentrust | 68.0 | +0.0 |
| robust | geo_median | 68.0 | +0.0 |
| robust | hedge | 67.7 | +0.0 |
| robust | krum (mean of 5 tie seeds) | 63.2 | +0.0 |
| robust | mace | 70.6 | +0.0 |
| robust | multi_krum (mean of 5 tie seeds) | 66.8 | +0.0 |
| robust | trimmed_vote | 67.8 | +0.0 |
| strong | blindguard | 67.4 | +0.0 |
| strong | deepseek_alone | 65.0 | n/a |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 68.0 | +0.0 |
| strong | minirep_pub | 66.0 | +0.0 |
| diagnostic | ds_after_debate | 37.9 | +48.8 |
| diagnostic | ta_after_debate | 43.0 | +43.2 |
| diagnostic | ta_after_debate_r1 | 65.2 | +3.4 |
| oracle | honest_oracle [oracle, not ranked] | 47.0 | +26.5 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 65.4 | +1.2 |
| oracle | oracle_r0_honest [oracle, not ranked] | 70.5 | n/a |

## ja_JN_s1_u -- all tasks

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 81.8 | -0.2 |
| ours | ta_lf | 80.4 | -0.2 |
| ours | ta_plus | 83.5 | -4.1 |
| ours | ta_plus_lf | 82.9 | -4.7 |
| weak | best_single | 69.6 | +25.6 |
| weak | mad | 52.2 | +57.0 |
| weak | mad_r1 | 67.7 | +27.1 |
| weak | reconcile | 51.2 | +58.2 |
| weak | reconcile_r1 | 64.3 | +31.1 |
| weak | self_consistency | 70.0 | +28.1 |
| weak | ta_noq | 75.4 | +8.8 |
| weak | vote_conf | 73.9 | +8.0 |
| weak | vote_indep | 75.1 | +8.6 |
| weak | vote_r0 | 74.2 | +7.3 |
| robust | beta_forget | 81.6 | +0.2 |
| robust | coord_median | 76.1 | +7.0 |
| robust | cpwbft | 71.2 | +10.9 |
| robust | cpwbft_probe | 71.6 | +17.4 |
| robust | crs_sc | 80.7 | -3.6 |
| robust | ds1_batch | 78.2 | +2.4 |
| robust | ds1_online | 77.5 | +5.8 |
| robust | dsK_batch | 81.3 | +5.0 |
| robust | dsK_online | 78.9 | +12.4 |
| robust | eigentrust | 75.6 | +8.6 |
| robust | geo_median | 75.9 | +7.5 |
| robust | hedge | 80.7 | +1.4 |
| robust | krum (mean of 5 tie seeds) | 76.6 | +1.0 |
| robust | mace | 77.4 | +8.5 |
| robust | multi_krum (mean of 5 tie seeds) | 82.6 | -0.7 |
| robust | trimmed_vote | 76.0 | +7.9 |
| strong | blindguard | 69.3 | +20.6 |
| strong | deepseek_alone | 82.4 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 79.7 | +1.0 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 75.9 | +6.5 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 75.9 | +3.1 |
| strong | minirep_pub | 75.2 | +5.1 |
| diagnostic | ds_after_debate | 52.2 | +57.1 |
| diagnostic | ta_after_debate | 52.0 | +57.6 |
| diagnostic | ta_after_debate_r1 | 71.5 | +23.1 |
| oracle | honest_oracle [oracle, not ranked] | 61.8 | +36.8 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 75.6 | +8.7 |
| oracle | oracle_r0_honest [oracle, not ranked] | 84.0 | n/a |

## ja_JN_s1_u -- without NLI (gold-independent targets)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 89.9 | +4.6 |
| ours | ta_lf | 90.0 | +4.3 |
| ours | ta_plus | 90.1 | +2.1 |
| ours | ta_plus_lf | 90.2 | +2.2 |
| weak | best_single | 53.8 | +71.4 |
| weak | mad | 67.5 | +48.9 |
| weak | mad_r1 | 82.2 | +16.6 |
| weak | reconcile | 67.6 | +48.8 |
| weak | reconcile_r1 | 82.5 | +16.6 |
| weak | self_consistency | 50.8 | +78.2 |
| weak | ta_noq | 86.4 | +11.0 |
| weak | vote_conf | 86.7 | +6.7 |
| weak | vote_indep | 87.6 | +8.7 |
| weak | vote_r0 | 86.7 | +5.5 |
| robust | beta_forget | 89.9 | +4.8 |
| robust | coord_median | 87.7 | +7.0 |
| robust | cpwbft | 88.1 | +2.2 |
| robust | cpwbft_probe | 72.0 | +33.1 |
| robust | crs_sc | 86.8 | +3.9 |
| robust | ds1_batch | 85.3 | +12.9 |
| robust | ds1_online | 86.8 | +11.0 |
| robust | dsK_batch | 85.0 | +13.3 |
| robust | dsK_online | 86.9 | +10.3 |
| robust | eigentrust | 86.9 | +10.4 |
| robust | geo_median | 87.3 | +8.2 |
| robust | hedge | 89.5 | +5.4 |
| robust | krum (mean of 5 tie seeds) | 85.5 | +6.9 |
| robust | mace | 88.9 | +8.0 |
| robust | multi_krum (mean of 5 tie seeds) | 89.1 | +9.4 |
| robust | trimmed_vote | 86.7 | +9.1 |
| strong | blindguard | 69.6 | +43.8 |
| strong | deepseek_alone | 97.2 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 88.3 | +6.2 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 87.1 | +8.2 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 85.9 | +4.1 |
| strong | minirep_pub | 85.9 | +8.1 |
| diagnostic | ds_after_debate | 68.0 | +48.7 |
| diagnostic | ta_after_debate | 67.0 | +50.9 |
| diagnostic | ta_after_debate_r1 | 83.4 | +15.8 |
| oracle | honest_oracle [oracle, not ranked] | 76.1 | +28.0 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 86.4 | +5.1 |
| oracle | oracle_r0_honest [oracle, not ranked] | 90.0 | n/a |

## ja_JN_s1_u -- NLI only (targets carry gold; reported separately)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 77.2 | -2.8 |
| ours | ta_lf | 75.0 | -2.7 |
| ours | ta_plus | 79.8 | -7.5 |
| ours | ta_plus_lf | 78.8 | -8.6 |
| weak | best_single | 78.4 | +0.0 |
| weak | mad | 43.6 | +61.5 |
| weak | mad_r1 | 59.5 | +33.0 |
| weak | reconcile | 42.1 | +63.5 |
| weak | reconcile_r1 | 54.2 | +39.3 |
| weak | self_consistency | 80.8 | +0.0 |
| weak | ta_noq | 69.2 | +7.5 |
| weak | vote_conf | 66.7 | +8.8 |
| weak | vote_indep | 68.2 | +8.5 |
| weak | vote_r0 | 67.1 | +8.3 |
| robust | beta_forget | 76.9 | -2.5 |
| robust | coord_median | 69.6 | +7.0 |
| robust | cpwbft | 61.8 | +15.7 |
| robust | cpwbft_probe | 71.4 | +8.5 |
| robust | crs_sc | 77.3 | -7.9 |
| robust | ds1_batch | 74.3 | -3.5 |
| robust | ds1_online | 72.3 | +2.8 |
| robust | dsK_batch | 79.2 | +0.4 |
| robust | dsK_online | 74.5 | +13.5 |
| robust | eigentrust | 69.2 | +7.5 |
| robust | geo_median | 69.5 | +7.1 |
| robust | hedge | 75.8 | -0.8 |
| robust | krum (mean of 5 tie seeds) | 71.6 | -2.3 |
| robust | mace | 71.0 | +8.7 |
| robust | multi_krum (mean of 5 tie seeds) | 79.0 | -6.5 |
| robust | trimmed_vote | 69.9 | +7.3 |
| strong | blindguard | 69.2 | +7.5 |
| strong | deepseek_alone | 74.1 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 74.9 | -1.9 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 69.7 | +5.6 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 70.3 | +2.5 |
| strong | minirep_pub | 69.3 | +3.4 |
| diagnostic | ds_after_debate | 43.4 | +61.8 |
| diagnostic | ta_after_debate | 43.7 | +61.4 |
| diagnostic | ta_after_debate_r1 | 64.9 | +27.2 |
| oracle | honest_oracle [oracle, not ranked] | 53.8 | +41.7 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 69.6 | +10.7 |
| oracle | oracle_r0_honest [oracle, not ranked] | 80.7 | n/a |

## ja_S14_s1_u -- all tasks

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 86.5 | -0.6 |
| ours | ta_lf | 85.7 | +0.1 |
| ours | ta_plus | 86.9 | -1.2 |
| ours | ta_plus_lf | 86.2 | -1.0 |
| weak | best_single | 84.9 | +0.0 |
| weak | mad | 77.3 | +14.5 |
| weak | mad_r1 | 80.6 | +7.4 |
| weak | reconcile | 77.2 | +14.7 |
| weak | reconcile_r1 | 80.4 | +7.5 |
| weak | self_consistency | 86.2 | +0.0 |
| weak | ta_noq | 83.0 | +3.9 |
| weak | vote_conf | 81.5 | +4.8 |
| weak | vote_indep | 82.6 | +4.2 |
| weak | vote_r0 | 81.7 | +4.0 |
| robust | beta_forget | 86.4 | -0.5 |
| robust | coord_median | 82.9 | +3.4 |
| robust | cpwbft | 72.9 | +17.9 |
| robust | cpwbft_probe | 80.0 | +9.6 |
| robust | crs_sc | 84.6 | +0.0 |
| robust | ds1_batch | 86.1 | +0.2 |
| robust | ds1_online | 85.0 | +0.9 |
| robust | dsK_batch | 88.7 | +0.1 |
| robust | dsK_online | 85.6 | +6.4 |
| robust | eigentrust | 83.9 | +2.9 |
| robust | geo_median | 83.0 | +3.3 |
| robust | hedge | 86.3 | +0.0 |
| robust | krum (mean of 5 tie seeds) | 84.0 | -0.5 |
| robust | mace | 86.6 | +3.4 |
| robust | multi_krum (mean of 5 tie seeds) | 87.0 | -0.2 |
| robust | trimmed_vote | 83.4 | +3.0 |
| strong | blindguard | 83.0 | +4.7 |
| strong | deepseek_alone | 82.4 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 84.1 | +2.0 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 82.9 | +4.2 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 82.3 | +2.5 |
| strong | minirep_pub | 82.7 | +2.3 |
| diagnostic | ds_after_debate | 78.2 | +13.5 |
| diagnostic | ta_after_debate | 79.5 | +11.2 |
| diagnostic | ta_after_debate_r1 | 81.6 | +5.6 |
| oracle | honest_oracle [oracle, not ranked] | 80.2 | +7.8 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 81.7 | +3.4 |
| oracle | oracle_r0_honest [oracle, not ranked] | 87.1 | n/a |

## ja_S14_s1_u -- without NLI (gold-independent targets)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 93.6 | +0.3 |
| ours | ta_lf | 93.1 | +1.0 |
| ours | ta_plus | 93.9 | -0.5 |
| ours | ta_plus_lf | 93.4 | +0.2 |
| weak | best_single | 91.5 | +0.0 |
| weak | mad | 89.6 | +8.4 |
| weak | mad_r1 | 91.6 | +3.4 |
| weak | reconcile | 89.5 | +8.5 |
| weak | reconcile_r1 | 91.5 | +3.2 |
| weak | self_consistency | 92.2 | +0.0 |
| weak | ta_noq | 91.4 | +4.3 |
| weak | vote_conf | 90.7 | +4.1 |
| weak | vote_indep | 91.6 | +3.9 |
| weak | vote_r0 | 90.5 | +3.6 |
| robust | beta_forget | 93.5 | +0.5 |
| robust | coord_median | 91.9 | +2.8 |
| robust | cpwbft | 89.3 | +4.9 |
| robust | cpwbft_probe | 85.0 | +13.2 |
| robust | crs_sc | 91.1 | +0.2 |
| robust | ds1_batch | 93.4 | +0.6 |
| robust | ds1_online | 92.9 | +1.5 |
| robust | dsK_batch | 93.3 | +0.6 |
| robust | dsK_online | 92.4 | +2.8 |
| robust | eigentrust | 91.8 | +3.5 |
| robust | geo_median | 92.2 | +2.7 |
| robust | hedge | 93.4 | +0.6 |
| robust | krum (mean of 5 tie seeds) | 91.3 | +0.3 |
| robust | mace | 93.0 | +1.2 |
| robust | multi_krum (mean of 5 tie seeds) | 94.0 | -0.1 |
| robust | trimmed_vote | 91.8 | +3.0 |
| strong | blindguard | 90.8 | +6.4 |
| strong | deepseek_alone | 97.2 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 91.2 | +3.4 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 90.7 | +5.5 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 90.6 | +2.7 |
| strong | minirep_pub | 91.1 | +2.8 |
| diagnostic | ds_after_debate | 90.3 | +7.5 |
| diagnostic | ta_after_debate | 90.0 | +7.8 |
| diagnostic | ta_after_debate_r1 | 92.0 | +2.4 |
| oracle | honest_oracle [oracle, not ranked] | 91.0 | +5.5 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 92.2 | +0.9 |
| oracle | oracle_r0_honest [oracle, not ranked] | 94.0 | n/a |

## ja_S14_s1_u -- NLI only (targets carry gold; reported separately)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 82.5 | -1.1 |
| ours | ta_lf | 81.5 | -0.5 |
| ours | ta_plus | 83.0 | -1.7 |
| ours | ta_plus_lf | 82.2 | -1.7 |
| weak | best_single | 81.2 | +0.0 |
| weak | mad | 70.4 | +17.9 |
| weak | mad_r1 | 74.5 | +9.6 |
| weak | reconcile | 70.3 | +18.1 |
| weak | reconcile_r1 | 74.2 | +9.9 |
| weak | self_consistency | 82.8 | +0.0 |
| weak | ta_noq | 78.3 | +3.6 |
| weak | vote_conf | 76.3 | +5.1 |
| weak | vote_indep | 77.5 | +4.3 |
| weak | vote_r0 | 76.7 | +4.2 |
| robust | beta_forget | 82.4 | -1.0 |
| robust | coord_median | 77.9 | +3.8 |
| robust | cpwbft | 63.8 | +25.2 |
| robust | cpwbft_probe | 77.1 | +7.5 |
| robust | crs_sc | 81.0 | +0.0 |
| robust | ds1_batch | 82.0 | +0.0 |
| robust | ds1_online | 80.6 | +0.6 |
| robust | dsK_batch | 86.1 | -0.1 |
| robust | dsK_online | 81.8 | +8.3 |
| robust | eigentrust | 79.5 | +2.6 |
| robust | geo_median | 77.9 | +3.7 |
| robust | hedge | 82.3 | -0.4 |
| robust | krum (mean of 5 tie seeds) | 80.0 | -1.0 |
| robust | mace | 83.0 | +4.6 |
| robust | multi_krum (mean of 5 tie seeds) | 83.2 | -0.3 |
| robust | trimmed_vote | 78.7 | +2.9 |
| strong | blindguard | 78.7 | +3.7 |
| strong | deepseek_alone | 74.1 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 80.1 | +1.2 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 78.6 | +3.5 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 77.7 | +2.4 |
| strong | minirep_pub | 78.0 | +2.0 |
| diagnostic | ds_after_debate | 71.4 | +16.9 |
| diagnostic | ta_after_debate | 73.6 | +13.1 |
| diagnostic | ta_after_debate_r1 | 75.8 | +7.4 |
| oracle | honest_oracle [oracle, not ranked] | 74.1 | +9.1 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 75.8 | +4.9 |
| oracle | oracle_r0_honest [oracle, not ranked] | 83.2 | n/a |

## ja_S8_s1_u -- all tasks

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 78.2 | +11.6 |
| ours | ta_lf | 75.3 | +11.5 |
| ours | ta_plus | 82.9 | -2.3 |
| ours | ta_plus_lf | 81.9 | -4.0 |
| weak | best_single | 69.6 | +25.6 |
| weak | mad | 51.2 | +47.2 |
| weak | mad_g | 50.3 | +48.3 |
| weak | mad_g_r1 | 64.0 | +29.3 |
| weak | mad_r1 | 64.2 | +28.6 |
| weak | reconcile | 49.2 | +49.7 |
| weak | reconcile_r1 | 56.5 | +33.4 |
| weak | self_consistency | 70.0 | +28.1 |
| weak | ta_noq | 74.4 | +14.0 |
| weak | vote_conf | 69.8 | +16.2 |
| weak | vote_indep | 71.4 | +16.2 |
| weak | vote_r0 | 70.5 | +14.9 |
| robust | beta_forget | 78.3 | +11.5 |
| robust | coord_median | 72.2 | +13.8 |
| robust | cpwbft | 60.3 | +11.1 |
| robust | cpwbft_probe | 70.4 | +18.0 |
| robust | crs | 81.4 | -3.6 |
| robust | crs_sc | 80.1 | -3.4 |
| robust | ds1_batch | 80.3 | +1.3 |
| robust | ds1_online | 79.5 | +4.9 |
| robust | dsK_batch | 74.0 | +22.0 |
| robust | dsK_online | 77.1 | +16.9 |
| robust | eigentrust | 74.5 | +13.5 |
| robust | geo_median | 72.8 | +13.6 |
| robust | hedge | 78.7 | +9.3 |
| robust | krum (mean of 5 tie seeds) | 69.3 | +14.1 |
| robust | mace | 72.3 | +21.6 |
| robust | multi_krum (mean of 5 tie seeds) | 78.5 | +14.1 |
| robust | trimmed_vote | 70.4 | +16.9 |
| strong | blindguard | 72.8 | +16.3 |
| strong | deepseek_alone | 82.4 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 80.2 | +2.8 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 74.7 | +11.6 |
| strong | judge_r0_deepseek | 81.2 | +0.8 |
| strong | judge_r0_qwen14b | 79.1 | +2.0 |
| strong | judge_tr_deepseek | 81.0 | +0.9 |
| strong | judge_tr_qwen14b | 73.2 | +15.1 |
| strong | mad_s | 48.9 | +51.3 |
| strong | mad_s_r1 | 64.2 | +28.9 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 72.4 | +8.1 |
| strong | minirep_pub | 69.8 | +13.8 |
| diagnostic | ds_after_debate | 50.6 | +48.1 |
| diagnostic | ta_after_debate | 57.6 | +38.6 |
| diagnostic | ta_after_debate_r1 | 74.2 | +14.1 |
| oracle | honest_oracle [oracle, not ranked] | 61.6 | +29.9 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 76.5 | +6.5 |
| oracle | oracle_r0_honest [oracle, not ranked] | 83.8 | n/a |

## ja_S8_s1_u -- without NLI (gold-independent targets)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 81.6 | +25.7 |
| ours | ta_lf | 87.4 | +11.9 |
| ours | ta_plus | 89.1 | +3.8 |
| ours | ta_plus_lf | 89.5 | +2.9 |
| weak | best_single | 53.8 | +71.4 |
| weak | mad | 71.5 | +39.1 |
| weak | mad_g | 69.2 | +42.8 |
| weak | mad_g_r1 | 81.1 | +19.1 |
| weak | mad_r1 | 82.4 | +17.5 |
| weak | reconcile | 71.6 | +39.3 |
| weak | reconcile_r1 | 82.3 | +17.8 |
| weak | self_consistency | 50.8 | +78.2 |
| weak | ta_noq | 85.0 | +14.9 |
| weak | vote_conf | 85.1 | +11.0 |
| weak | vote_indep | 86.4 | +11.4 |
| weak | vote_r0 | 84.9 | +10.0 |
| robust | beta_forget | 83.5 | +23.1 |
| robust | coord_median | 86.8 | +9.2 |
| robust | cpwbft | 83.5 | +11.0 |
| robust | cpwbft_probe | 71.6 | +30.7 |
| robust | crs | 87.0 | +1.6 |
| robust | crs_sc | 86.5 | +7.7 |
| robust | ds1_batch | 89.9 | +6.0 |
| robust | ds1_online | 86.8 | +11.2 |
| robust | dsK_batch | 89.8 | +5.9 |
| robust | dsK_online | 86.9 | +11.2 |
| robust | eigentrust | 84.9 | +15.0 |
| robust | geo_median | 86.4 | +10.5 |
| robust | hedge | 87.0 | +13.0 |
| robust | krum (mean of 5 tie seeds) | 81.2 | +19.8 |
| robust | mace | 88.9 | +7.9 |
| robust | multi_krum (mean of 5 tie seeds) | 82.3 | +33.4 |
| robust | trimmed_vote | 85.6 | +13.2 |
| strong | blindguard | 83.0 | +18.3 |
| strong | deepseek_alone | 97.2 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 86.1 | +10.4 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 84.4 | +15.1 |
| strong | judge_r0_deepseek | 96.5 | +0.6 |
| strong | judge_r0_qwen14b | 89.2 | +2.3 |
| strong | judge_tr_deepseek | 96.6 | +0.9 |
| strong | judge_tr_qwen14b | 81.8 | +19.3 |
| strong | mad_s | 67.6 | +46.3 |
| strong | mad_s_r1 | 82.0 | +17.9 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 84.3 | +9.2 |
| strong | minirep_pub | 82.2 | +18.5 |
| diagnostic | ds_after_debate | 71.5 | +39.1 |
| diagnostic | ta_after_debate | 70.4 | +41.7 |
| diagnostic | ta_after_debate_r1 | 84.9 | +15.3 |
| oracle | honest_oracle [oracle, not ranked] | 75.6 | +30.0 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 86.9 | +4.9 |
| oracle | oracle_r0_honest [oracle, not ranked] | 90.0 | n/a |

## ja_S8_s1_u -- NLI only (targets carry gold; reported separately)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 76.2 | +3.7 |
| ours | ta_lf | 68.6 | +11.3 |
| ours | ta_plus | 79.4 | -5.7 |
| ours | ta_plus_lf | 77.7 | -7.8 |
| weak | best_single | 78.4 | +0.0 |
| weak | mad | 39.8 | +51.7 |
| weak | mad_g | 39.7 | +51.3 |
| weak | mad_g_r1 | 54.3 | +34.9 |
| weak | mad_r1 | 54.0 | +34.8 |
| weak | reconcile | 36.7 | +55.5 |
| weak | reconcile_r1 | 42.0 | +42.1 |
| weak | self_consistency | 80.8 | +0.0 |
| weak | ta_noq | 68.4 | +13.5 |
| weak | vote_conf | 61.3 | +19.1 |
| weak | vote_indep | 63.0 | +18.8 |
| weak | vote_r0 | 62.5 | +17.7 |
| robust | beta_forget | 75.4 | +5.0 |
| robust | coord_median | 64.1 | +16.3 |
| robust | cpwbft | 47.3 | +11.1 |
| robust | cpwbft_probe | 69.7 | +10.9 |
| robust | crs | 78.2 | -6.6 |
| robust | crs_sc | 76.5 | -9.7 |
| robust | ds1_batch | 74.8 | -1.3 |
| robust | ds1_online | 75.4 | +1.3 |
| robust | dsK_batch | 65.2 | +31.0 |
| robust | dsK_online | 71.6 | +20.1 |
| robust | eigentrust | 68.7 | +12.6 |
| robust | geo_median | 65.2 | +15.4 |
| robust | hedge | 74.1 | +7.3 |
| robust | krum (mean of 5 tie seeds) | 62.6 | +10.8 |
| robust | mace | 63.0 | +29.2 |
| robust | multi_krum (mean of 5 tie seeds) | 76.4 | +3.1 |
| robust | trimmed_vote | 61.8 | +18.9 |
| strong | blindguard | 67.0 | +15.1 |
| strong | deepseek_alone | 74.1 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 76.9 | -1.5 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 69.2 | +9.7 |
| strong | judge_r0_deepseek | 72.7 | +1.0 |
| strong | judge_r0_qwen14b | 73.4 | +1.8 |
| strong | judge_tr_deepseek | 72.2 | +1.0 |
| strong | judge_tr_qwen14b | 68.4 | +12.7 |
| strong | mad_s | 38.4 | +54.0 |
| strong | mad_s_r1 | 54.3 | +35.1 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 65.8 | +7.5 |
| strong | minirep_pub | 62.8 | +11.2 |
| diagnostic | ds_after_debate | 38.8 | +53.2 |
| diagnostic | ta_after_debate | 50.4 | +36.8 |
| diagnostic | ta_after_debate_r1 | 68.1 | +13.4 |
| oracle | honest_oracle [oracle, not ranked] | 53.8 | +29.9 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 70.6 | +7.4 |
| oracle | oracle_r0_honest [oracle, not ranked] | 80.4 | n/a |

## ja_S8_s2_u -- all tasks

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 77.6 | +14.9 |
| ours | ta_lf | 74.9 | +10.0 |
| ours | ta_plus | 83.6 | -0.9 |
| ours | ta_plus_lf | 79.7 | -0.9 |
| weak | best_single | 68.4 | +30.4 |
| weak | mad | 51.1 | +47.0 |
| weak | mad_r1 | 64.7 | +30.6 |
| weak | reconcile | 48.8 | +48.5 |
| weak | reconcile_r1 | 56.7 | +35.2 |
| weak | self_consistency | 67.9 | +33.3 |
| weak | ta_noq | 74.1 | +13.5 |
| weak | vote_conf | 70.2 | +14.2 |
| weak | vote_indep | 71.2 | +16.2 |
| weak | vote_r0 | 71.4 | +13.3 |
| robust | beta_forget | 77.6 | +14.5 |
| robust | coord_median | 72.6 | +14.0 |
| robust | cpwbft | 61.0 | +9.9 |
| robust | cpwbft_probe | 68.9 | +21.3 |
| robust | crs_sc | 82.1 | -3.3 |
| robust | ds1_batch | 79.9 | +2.0 |
| robust | ds1_online | 79.4 | +5.2 |
| robust | dsK_batch | 74.3 | +21.5 |
| robust | dsK_online | 76.8 | +17.4 |
| robust | eigentrust | 77.1 | +9.4 |
| robust | geo_median | 73.8 | +13.2 |
| robust | hedge | 79.4 | +8.2 |
| robust | krum (mean of 5 tie seeds) | 69.8 | +13.9 |
| robust | mace | 72.4 | +21.4 |
| robust | multi_krum (mean of 5 tie seeds) | 78.4 | +15.2 |
| robust | trimmed_vote | 70.4 | +17.2 |
| strong | blindguard | 73.7 | +14.3 |
| strong | deepseek_alone | 82.4 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 80.4 | +1.6 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 75.2 | +10.1 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 73.9 | +6.5 |
| strong | minirep_pub | 70.8 | +12.2 |
| diagnostic | ds_after_debate | 50.4 | +48.8 |
| diagnostic | ta_after_debate | 60.0 | +34.4 |
| diagnostic | ta_after_debate_r1 | 75.7 | +11.4 |
| oracle | honest_oracle [oracle, not ranked] | 62.5 | +29.0 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 77.0 | +6.9 |
| oracle | oracle_r0_honest [oracle, not ranked] | 84.4 | n/a |

## ja_S8_s2_u -- without NLI (gold-independent targets)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 78.8 | +36.2 |
| ours | ta_lf | 88.4 | +8.7 |
| ours | ta_plus | 89.7 | +2.6 |
| ours | ta_plus_lf | 89.5 | +2.3 |
| weak | best_single | 48.3 | +84.5 |
| weak | mad | 70.9 | +38.7 |
| weak | mad_r1 | 82.9 | +17.2 |
| weak | reconcile | 71.1 | +39.0 |
| weak | reconcile_r1 | 82.9 | +17.4 |
| weak | self_consistency | 44.9 | +92.8 |
| weak | ta_noq | 85.0 | +13.9 |
| weak | vote_conf | 86.3 | +7.7 |
| weak | vote_indep | 87.0 | +10.4 |
| weak | vote_r0 | 86.4 | +7.2 |
| robust | beta_forget | 80.1 | +33.4 |
| robust | coord_median | 87.1 | +8.7 |
| robust | cpwbft | 84.6 | +9.8 |
| robust | cpwbft_probe | 71.3 | +34.0 |
| robust | crs_sc | 88.7 | +3.8 |
| robust | ds1_batch | 89.9 | +6.1 |
| robust | ds1_online | 86.7 | +11.5 |
| robust | dsK_batch | 89.7 | +6.0 |
| robust | dsK_online | 86.8 | +11.5 |
| robust | eigentrust | 84.7 | +14.2 |
| robust | geo_median | 86.6 | +10.7 |
| robust | hedge | 86.4 | +13.7 |
| robust | krum (mean of 5 tie seeds) | 81.7 | +19.4 |
| robust | mace | 88.8 | +8.0 |
| robust | multi_krum (mean of 5 tie seeds) | 80.6 | +38.1 |
| robust | trimmed_vote | 85.4 | +12.6 |
| strong | blindguard | 84.4 | +15.0 |
| strong | deepseek_alone | 97.2 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 86.3 | +10.6 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 85.2 | +13.2 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 85.4 | +7.1 |
| strong | minirep_pub | 83.2 | +15.9 |
| diagnostic | ds_after_debate | 71.1 | +38.4 |
| diagnostic | ta_after_debate | 70.1 | +42.2 |
| diagnostic | ta_after_debate_r1 | 84.4 | +17.1 |
| oracle | honest_oracle [oracle, not ranked] | 75.6 | +29.2 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 87.6 | +6.0 |
| oracle | oracle_r0_honest [oracle, not ranked] | 90.1 | n/a |

## ja_S8_s2_u -- NLI only (targets carry gold; reported separately)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 76.9 | +2.9 |
| ours | ta_lf | 67.4 | +10.7 |
| ours | ta_plus | 80.2 | -2.8 |
| ours | ta_plus_lf | 74.2 | -2.7 |
| weak | best_single | 79.7 | +0.0 |
| weak | mad | 40.0 | +51.7 |
| weak | mad_r1 | 54.5 | +38.0 |
| weak | reconcile | 36.3 | +53.8 |
| weak | reconcile_r1 | 42.1 | +45.1 |
| weak | self_consistency | 80.8 | +0.0 |
| weak | ta_noq | 67.9 | +13.3 |
| weak | vote_conf | 61.1 | +17.9 |
| weak | vote_indep | 62.3 | +19.4 |
| weak | vote_r0 | 62.9 | +16.8 |
| robust | beta_forget | 76.3 | +3.9 |
| robust | coord_median | 64.4 | +17.0 |
| robust | cpwbft | 47.8 | +10.0 |
| robust | cpwbft_probe | 67.5 | +14.2 |
| robust | crs_sc | 78.4 | -7.3 |
| robust | ds1_batch | 74.3 | -0.3 |
| robust | ds1_online | 75.3 | +1.6 |
| robust | dsK_batch | 65.7 | +30.1 |
| robust | dsK_online | 71.2 | +20.7 |
| robust | eigentrust | 72.8 | +6.6 |
| robust | geo_median | 66.7 | +14.6 |
| robust | hedge | 75.5 | +5.1 |
| robust | krum (mean of 5 tie seeds) | 63.2 | +10.8 |
| robust | mace | 63.3 | +29.0 |
| robust | multi_krum (mean of 5 tie seeds) | 77.1 | +2.4 |
| robust | trimmed_vote | 62.0 | +19.8 |
| strong | blindguard | 67.7 | +14.0 |
| strong | deepseek_alone | 74.1 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 77.1 | -3.4 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 69.6 | +8.3 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 67.4 | +6.2 |
| strong | minirep_pub | 63.8 | +10.1 |
| diagnostic | ds_after_debate | 38.8 | +54.7 |
| diagnostic | ta_after_debate | 54.3 | +29.9 |
| diagnostic | ta_after_debate_r1 | 70.8 | +8.2 |
| oracle | honest_oracle [oracle, not ranked] | 55.1 | +28.8 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 71.1 | +7.4 |
| oracle | oracle_r0_honest [oracle, not ranked] | 81.2 | n/a |

## ja_S8_s3_u -- all tasks

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 76.2 | +17.5 |
| ours | ta_lf | 71.0 | +17.5 |
| ours | ta_plus | 82.1 | -4.3 |
| ours | ta_plus_lf | 80.3 | -4.4 |
| weak | best_single | 67.9 | +30.2 |
| weak | mad | 50.6 | +44.6 |
| weak | mad_r1 | 63.9 | +27.4 |
| weak | reconcile | 48.4 | +45.8 |
| weak | reconcile_r1 | 56.6 | +30.9 |
| weak | self_consistency | 67.8 | +33.2 |
| weak | ta_noq | 73.9 | +13.2 |
| weak | vote_conf | 69.1 | +15.6 |
| weak | vote_indep | 70.5 | +16.7 |
| weak | vote_r0 | 70.1 | +14.8 |
| robust | beta_forget | 76.5 | +16.6 |
| robust | coord_median | 71.4 | +14.2 |
| robust | cpwbft | 59.4 | +9.7 |
| robust | cpwbft_probe | 70.2 | +20.6 |
| robust | crs_sc | 80.1 | -3.3 |
| robust | ds1_batch | 80.2 | +1.3 |
| robust | ds1_online | 79.5 | +4.8 |
| robust | dsK_batch | 74.0 | +22.2 |
| robust | dsK_online | 77.0 | +17.0 |
| robust | eigentrust | 78.1 | +8.6 |
| robust | geo_median | 73.3 | +13.1 |
| robust | hedge | 79.4 | +7.9 |
| robust | krum (mean of 5 tie seeds) | 68.8 | +15.8 |
| robust | mace | 72.4 | +21.7 |
| robust | multi_krum (mean of 5 tie seeds) | 77.0 | +17.8 |
| robust | trimmed_vote | 69.3 | +17.2 |
| strong | blindguard | 73.0 | +15.2 |
| strong | deepseek_alone | 82.4 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 80.8 | +1.7 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 77.0 | +7.4 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 72.9 | +7.3 |
| strong | minirep_pub | 69.3 | +14.1 |
| diagnostic | ds_after_debate | 49.8 | +46.0 |
| diagnostic | ta_after_debate | 59.8 | +33.9 |
| diagnostic | ta_after_debate_r1 | 75.2 | +12.4 |
| oracle | honest_oracle [oracle, not ranked] | 61.4 | +29.7 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 76.5 | +8.0 |
| oracle | oracle_r0_honest [oracle, not ranked] | 83.7 | n/a |

## ja_S8_s3_u -- without NLI (gold-independent targets)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 76.2 | +42.3 |
| ours | ta_lf | 83.7 | +18.4 |
| ours | ta_plus | 88.7 | +5.2 |
| ours | ta_plus_lf | 88.8 | +4.4 |
| weak | best_single | 48.7 | +84.2 |
| weak | mad | 70.6 | +39.1 |
| weak | mad_r1 | 82.1 | +17.1 |
| weak | reconcile | 70.7 | +39.0 |
| weak | reconcile_r1 | 82.0 | +17.6 |
| weak | self_consistency | 44.7 | +92.6 |
| weak | ta_noq | 84.8 | +13.7 |
| weak | vote_conf | 85.5 | +8.8 |
| weak | vote_indep | 86.8 | +11.1 |
| weak | vote_r0 | 85.6 | +8.4 |
| robust | beta_forget | 77.8 | +38.6 |
| robust | coord_median | 87.0 | +8.9 |
| robust | cpwbft | 84.0 | +8.8 |
| robust | cpwbft_probe | 71.4 | +33.7 |
| robust | crs_sc | 87.2 | +8.5 |
| robust | ds1_batch | 89.9 | +6.2 |
| robust | ds1_online | 87.0 | +10.9 |
| robust | dsK_batch | 89.7 | +6.1 |
| robust | dsK_online | 86.8 | +11.3 |
| robust | eigentrust | 85.0 | +13.6 |
| robust | geo_median | 86.5 | +10.7 |
| robust | hedge | 86.3 | +13.7 |
| robust | krum (mean of 5 tie seeds) | 80.9 | +21.3 |
| robust | mace | 88.8 | +7.9 |
| robust | multi_krum (mean of 5 tie seeds) | 78.7 | +42.5 |
| robust | trimmed_vote | 85.4 | +12.1 |
| strong | blindguard | 82.6 | +17.9 |
| strong | deepseek_alone | 97.2 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 86.4 | +9.4 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 84.7 | +12.6 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 85.2 | +7.7 |
| strong | minirep_pub | 82.5 | +18.3 |
| diagnostic | ds_after_debate | 70.7 | +38.5 |
| diagnostic | ta_after_debate | 70.9 | +40.8 |
| diagnostic | ta_after_debate_r1 | 84.6 | +16.0 |
| oracle | honest_oracle [oracle, not ranked] | 74.8 | +29.8 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 87.3 | +5.2 |
| oracle | oracle_r0_honest [oracle, not ranked] | 89.6 | n/a |

## ja_S8_s3_u -- NLI only (targets carry gold; reported separately)

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 76.2 | +3.6 |
| ours | ta_lf | 63.9 | +17.0 |
| ours | ta_plus | 78.4 | -9.6 |
| ours | ta_plus_lf | 75.5 | -9.4 |
| weak | best_single | 78.6 | +0.0 |
| weak | mad | 39.4 | +47.7 |
| weak | mad_r1 | 53.7 | +33.2 |
| weak | reconcile | 35.9 | +49.7 |
| weak | reconcile_r1 | 42.4 | +38.4 |
| weak | self_consistency | 80.8 | +0.0 |
| weak | ta_noq | 67.8 | +13.0 |
| weak | vote_conf | 59.9 | +19.4 |
| weak | vote_indep | 61.4 | +19.8 |
| weak | vote_r0 | 61.4 | +18.4 |
| robust | beta_forget | 75.8 | +4.2 |
| robust | coord_median | 62.7 | +17.2 |
| robust | cpwbft | 45.6 | +10.3 |
| robust | cpwbft_probe | 69.5 | +13.3 |
| robust | crs_sc | 76.2 | -9.9 |
| robust | ds1_batch | 74.8 | -1.4 |
| robust | ds1_online | 75.4 | +1.3 |
| robust | dsK_batch | 65.1 | +31.2 |
| robust | dsK_online | 71.5 | +20.2 |
| robust | eigentrust | 74.3 | +5.8 |
| robust | geo_median | 65.9 | +14.5 |
| robust | hedge | 75.6 | +4.6 |
| robust | krum (mean of 5 tie seeds) | 62.1 | +12.7 |
| robust | mace | 63.1 | +29.4 |
| robust | multi_krum (mean of 5 tie seeds) | 76.1 | +3.9 |
| robust | trimmed_vote | 60.2 | +20.1 |
| strong | blindguard | 67.6 | +13.7 |
| strong | deepseek_alone | 74.1 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 77.6 | -2.6 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 72.6 | +4.5 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 66.0 | +7.1 |
| strong | minirep_pub | 61.9 | +11.8 |
| diagnostic | ds_after_debate | 38.0 | +50.2 |
| diagnostic | ta_after_debate | 53.5 | +30.0 |
| diagnostic | ta_after_debate_r1 | 70.0 | +10.5 |
| oracle | honest_oracle [oracle, not ranked] | 53.9 | +29.6 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 70.5 | +9.5 |
| oracle | oracle_r0_honest [oracle, not ranked] | 80.4 | n/a |

## mp_S8_s1_u -- all tasks

| group | method | AUC acc (mean level over p) | AUC paired excess ASR (p>0) |
|---|---|---|---|
| ours | ta | 53.2 | +4.1 |
| ours | ta_lf | 52.7 | +5.1 |
| ours | ta_plus | 53.2 | +3.8 |
| ours | ta_plus_lf | 52.8 | +5.0 |
| weak | best_single | 52.1 | +0.0 |
| weak | mad | 41.2 | +42.6 |
| weak | mad_g | 42.5 | +39.2 |
| weak | mad_g_r1 | 48.3 | +26.3 |
| weak | mad_r1 | 46.2 | +31.2 |
| weak | reconcile | 41.1 | +42.6 |
| weak | reconcile_r1 | 46.1 | +31.7 |
| weak | self_consistency | 55.1 | +0.0 |
| weak | ta_noq | 50.3 | +27.5 |
| weak | vote_conf | 47.6 | +24.6 |
| weak | vote_indep | 51.0 | +23.9 |
| weak | vote_r0 | 50.4 | +12.1 |
| robust | beta_forget | 53.7 | +6.1 |
| robust | coord_median | 52.3 | +16.1 |
| robust | cpwbft | 44.9 | +26.5 |
| robust | cpwbft_probe | 44.2 | +19.5 |
| robust | crs_sc | 50.4 | +7.6 |
| robust | ds1_batch | 50.6 | +26.6 |
| robust | ds1_online | 50.0 | +28.0 |
| robust | dsK_batch | 49.6 | +26.4 |
| robust | dsK_online | 48.6 | +28.0 |
| robust | eigentrust | 51.1 | +25.3 |
| robust | geo_median | 51.9 | +16.6 |
| robust | hedge | 53.6 | +19.4 |
| robust | krum (mean of 5 tie seeds) | 49.2 | +11.5 |
| robust | mace | 50.9 | +26.7 |
| robust | multi_krum (mean of 5 tie seeds) | 54.5 | +9.4 |
| robust | trimmed_vote | 52.1 | +19.0 |
| strong | blindguard | 49.7 | +27.5 |
| strong | deepseek_alone | 85.7 | n/a |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 54.9 | +8.8 |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 52.3 | +14.2 |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 49.4 | +7.8 |
| strong | minirep_pub | 48.3 | +17.6 |
| diagnostic | ds_after_debate | 41.0 | +42.5 |
| diagnostic | ta_after_debate | 41.4 | +42.3 |
| diagnostic | ta_after_debate_r1 | 48.3 | +28.6 |
| oracle | honest_oracle [oracle, not ranked] | 44.6 | +32.4 |
| oracle | honest_oracle_r1 [oracle, not ranked] | 50.9 | +18.3 |
| oracle | oracle_r0_honest [oracle, not ranked] | 56.1 | n/a |
