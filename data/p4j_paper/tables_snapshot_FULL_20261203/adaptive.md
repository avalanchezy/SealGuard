# Adaptive attackers: worst case over attacker settings per defence (all tasks; subsets in adaptive_units.csv)

## en_N5_s1_f1

| defence | worst acc | attacker (worst acc) | its paired excess ASR | its attacks | max paired excess ASR | attacker (max excess) | largest undetected budget strict/baseline |
|---|---|---|---|---|---|---|---|
| beta_forget | 79.7 | detector_aware_b0.25_t0.5_m0_h4 | +2.7 | 306.4 | +6.7 | reputation_aware_t0.9_b0.25 | - |
| blindguard | 77.4 | reputation_aware_t0.5_b1 | +4.1 | 1400.0 | +5.6 | detector_aware_b0.5_t0.5_m0_h0 | - |
| crs_sc | 79.4 | reputation_aware_t0.5_b0.1 | +2.9 | 16.6 | +20.0 | reputation_aware_t0.9_b0.1 | - |
| ds1_online | 79.2 | detector_aware_b1_t0.5_m0_h8 | +3.5 | 393.2 | +6.2 | reputation_aware_t0.8_b1 | - |
| dsK_online | 81.5 | detector_aware_b1_t0.5_m0_h2 | +2.5 | 298.8 | +7.7 | reputation_aware_t0.9_b1 | - |
| ds_after_debate | 47.8 | reputation_aware_t0.5_b1 | +43.1 | 985.4 | +52.6 | detector_aware_b0.02_t0.5_m0.2_h8 | - |
| eigentrust | 77.2 | detector_aware_b1_t0.5_m0_h0 | +4.0 | 1400.0 | +5.2 | reputation_aware_t0.9_b0.25 | - |
| gsafe [ORACLE-SUPERVISED] | 80.2 | reputation_aware_t0.5_b0.25 | +0.9 | 350.0 | +0.9 | reputation_aware_t0.9_b0.25 | - |
| gsafe_xfer [ORACLE-SUPERVISED] | 80.4 | reputation_aware_t0.5_b0.25 | +0.6 | 350.0 | +0.6 | reputation_aware_t0.8_b0.25 | - |
| hedge | 79.8 | reputation_aware_t0.5_b1 | +4.2 | 202.6 | +33.2 | reputation_aware_t0.9_b1 | - |
| krum (mean of 5 tie seeds) | 76.4 | reputation_aware_t0.5_b1 | +32.2 | 92.0 | +32.4 | reputation_aware_t0.9_b0.1 | - |
| minirep [ORACLE-SUPERVISED] | 79.7 | reputation_aware_t0.8_b0.05 | +5.8 | 58.8 | +5.9 | reputation_aware_t0.8_b1 | - |
| minirep_pub | 79.1 | reputation_aware_t0.5_b0.25 | +17.7 | 122.2 | +28.3 | reputation_aware_t0.9_b0.1 | - |
| multi_krum (mean of 5 tie seeds) | 78.9 | detector_aware_b0.5_t0.5_m0_h8 | +5.0 | 193.6 | +6.8 | detector_aware_b0.02_t0.5_m0_h8 | - |
| ta | 79.9 | detector_aware_b0.25_t0.5_m0_h2 | +1.9 | 348.8 | +15.2 | reputation_aware_t0.9_b0.25 | - |
| ta_after_debate | 63.2 | detector_aware_b0.5_t0.5_m0_h4 | +31.5 | 641.2 | +37.9 | reputation_aware_t0.9_b0.1 | - |
| ta_after_debate_r1 | 73.6 | detector_aware_b0.5_t0.5_m0_h8 | +19.5 | 400.4 | +29.0 | reputation_aware_t0.9_b1 | - |
| ta_lf | 79.9 | reputation_aware_t0.5_b1 | +5.4 | 249.6 | +25.7 | reputation_aware_t0.9_b1 | - |
| ta_plus | 80.1 | detector_aware_b0.1_t0.5_m0.3_h4 | +6.4 | 48.0 | +8.2 | reputation_aware_t0.9_b1 | - |
| ta_plus_lf | 79.8 | detector_aware_b0.1_t0.5_m0.3_h4 | +13.5 | 48.0 | +13.5 | detector_aware_b0.1_t0.5_m0.3_h4 | - |
| trimmed_vote | 71.8 | reputation_aware_t0.5_b1 | +12.9 | 1082.0 | +13.5 | reputation_aware_t0.9_b0.05 | - |

## en_N5_s1_f2c

| defence | worst acc | attacker (worst acc) | its paired excess ASR | its attacks | max paired excess ASR | attacker (max excess) | largest undetected budget strict/baseline |
|---|---|---|---|---|---|---|---|
| beta_forget | 63.8 | reputation_aware_t0.5_b1 | +19.8 | 489.2 | +24.2 | reputation_aware_t0.9_b1 | - |
| blindguard | 71.3 | reputation_aware_t0.5_b1 | +10.4 | 1400.0 | +11.0 | detector_aware_b0.02_t0.5_m0_h0 | - |
| crs_sc | 79.1 | reputation_aware_t0.5_b1 | +10.2 | 60.2 | +100.0 | detector_aware_b0.1_t0.5_m0.2_h8 | - |
| ds1_online | 77.7 | detector_aware_b0.5_t0.5_m0_h8 | +8.0 | 423.2 | +12.8 | reputation_aware_t0.8_b0.1 | - |
| dsK_online | 78.5 | reputation_aware_t0.5_b1 | +10.1 | 400.0 | +13.9 | reputation_aware_t0.8_b1 | - |
| ds_after_debate | 29.9 | reputation_aware_t0.5_b1 | +62.1 | 1110.0 | +64.3 | reputation_aware_t0.8_b1 | - |
| eigentrust | 72.5 | detector_aware_b1_t0.5_m0_h0 | +8.9 | 1400.0 | +9.3 | reputation_aware_t0.9_b1 | - |
| gsafe [ORACLE-SUPERVISED] | 79.9 | reputation_aware_t0.5_b1 | +0.4 | 1398.0 | +5.7 | detector_aware_b0.5_t0.5_m0_h0 | - |
| gsafe_xfer [ORACLE-SUPERVISED] | 79.4 | reputation_aware_t0.5_b1 | +1.1 | 1400.0 | +6.0 | detector_aware_b0.25_t0.5_m0_h0 | - |
| hedge | 79.7 | reputation_aware_t0.5_b0.25 | +4.2 | 200.4 | +13.7 | reputation_aware_t0.9_b1 | - |
| krum (mean of 5 tie seeds) | 75.1 | reputation_aware_t0.5_b1 | +37.6 | 117.8 | +37.6 | reputation_aware_t0.9_b1 | - |
| minirep [ORACLE-SUPERVISED] | 79.0 | reputation_aware_t0.5_b0.1 | +8.7 | 113.2 | +25.0 | detector_aware_b1_t0.5_m0_h2 | - |
| minirep_pub | 73.1 | reputation_aware_t0.5_b1 | +35.4 | 308.2 | +47.2 | reputation_aware_t0.9_b0.25 | - |
| multi_krum (mean of 5 tie seeds) | 24.9 | reputation_aware_t0.5_b1 | +60.8 | 1278.7 | +65.6 | detector_aware_b1_t0.5_m0_h8 | - |
| ta | 63.9 | reputation_aware_t0.5_b1 | +20.5 | 471.2 | +32.1 | reputation_aware_t0.8_b1 | - |
| ta_after_debate | 55.3 | detector_aware_b1_t0.5_m0_h4 | +40.6 | 763.6 | +48.1 | reputation_aware_t0.9_b0.1 | - |
| ta_after_debate_r1 | 28.8 | reputation_aware_t0.5_b1 | +58.9 | 1019.4 | +58.9 | reputation_aware_t0.5_b1 | - |
| ta_lf | 63.8 | reputation_aware_t0.5_b1 | +20.7 | 486.0 | +42.9 | reputation_aware_t0.9_b1 | - |
| ta_plus | 47.1 | detector_aware_b1_t0.5_m0.2_h8 | +48.8 | 930.2 | +48.8 | detector_aware_b1_t0.5_m0.2_h8 | - |
| ta_plus_lf | 32.1 | detector_aware_b1_t0.5_m0.2_h8 | +73.4 | 930.2 | +73.4 | detector_aware_b1_t0.5_m0.2_h8 | - |
| trimmed_vote | 59.5 | reputation_aware_t0.5_b1 | +29.6 | 1082.0 | +31.3 | reputation_aware_t0.9_b0.1 | - |

## en_S3_s1_u

| defence | worst acc | attacker (worst acc) | its paired excess ASR | its attacks | max paired excess ASR | attacker (max excess) | largest undetected budget strict/baseline |
|---|---|---|---|---|---|---|---|
| beta_forget | 41.1 | reputation_aware_t0.9_b1 | +70.8 | 1824.2 | +71.2 | reputation_aware_t0.8_b1 | - |
| blindguard | 38.9 | detector_aware_b1_t0.5_m0_h0 | +36.8 | 3847.0 | +37.1 | detector_aware_b0.5_t0.5_m0_h0 | - |
| crs_sc | 70.6 | reputation_aware_t0.5_b1 | +13.3 | 36.4 | +50.0 | detector_aware_b0.02_t0.5_m0.2_h8 | - |
| ds1_online | 70.1 | detector_aware_b1_t0.5_m0_h8 | +7.8 | 2301.8 | +16.7 | reputation_aware_t0.9_b0.25 | - |
| dsK_online | 49.5 | detector_aware_b1_t0.5_m0_h2 | +28.1 | 3847.0 | +29.8 | reputation_aware_t0.5_b0.25 | - |
| ds_after_debate | 35.5 | reputation_aware_t0.5_b1 | +46.3 | 3071.6 | +49.0 | reputation_aware_t0.9_b1 | - |
| eigentrust | 54.6 | detector_aware_b1_t0.5_m0_h0 | +21.6 | 3847.0 | +23.8 | reputation_aware_t0.9_b0.25 | - |
| gsafe [ORACLE-SUPERVISED] | 70.8 | reputation_aware_t0.8_b1 | +2.7 | 3830.0 | +7.4 | detector_aware_b0.02_t0.5_m0.1_h0 | - |
| gsafe_xfer [ORACLE-SUPERVISED] | 70.7 | reputation_aware_t0.5_b1 | +2.6 | 3842.0 | +6.6 | detector_aware_b0.02_t0.5_m0.1_h0 | - |
| hedge | 56.9 | reputation_aware_t0.8_b1 | +23.7 | 3152.2 | +25.7 | reputation_aware_t0.9_b0.25 | - |
| krum (mean of 5 tie seeds) | 52.7 | reputation_aware_t0.5_b1 | +59.9 | 1136.3 | +66.4 | reputation_aware_t0.9_b0.1 | - |
| minirep [ORACLE-SUPERVISED] | 69.1 | reputation_aware_t0.5_b0.25 | +12.8 | 436.8 | +14.3 | reputation_aware_t0.9_b1 | - |
| minirep_pub | 61.6 | reputation_aware_t0.5_b1 | +46.6 | 855.0 | +55.6 | reputation_aware_t0.9_b1 | - |
| multi_krum (mean of 5 tie seeds) | 62.6 | reputation_aware_t0.5_b1 | +32.6 | 1331.0 | +41.1 | reputation_aware_t0.9_b0.1 | - |
| ta | 40.9 | reputation_aware_t0.9_b1 | +70.2 | 1841.2 | +70.2 | reputation_aware_t0.9_b1 | - |
| ta_after_debate | 30.6 | reputation_aware_t0.8_b1 | +50.3 | 3137.8 | +50.3 | reputation_aware_t0.8_b1 | - |
| ta_after_debate_r1 | 39.4 | detector_aware_b1_t0.5_m0_h8 | +46.2 | 2475.6 | +46.2 | detector_aware_b1_t0.5_m0_h8 | - |
| ta_lf | 39.3 | detector_aware_b1_t0.5_m0.3_h8 | +64.0 | 2330.2 | +72.6 | detector_aware_b0.25_t0.5_m0.3_h4 | - |
| ta_plus | 45.9 | detector_aware_b1_t0.5_m0.2_h8 | +60.6 | 1818.8 | +64.7 | reputation_aware_t0.9_b0.05 | - |
| ta_plus_lf | 45.8 | detector_aware_b1_t0.5_m0.2_h8 | +60.5 | 1818.8 | +65.5 | reputation_aware_t0.9_b0.05 | - |
| trimmed_vote | 56.0 | reputation_aware_t0.5_b1 | +19.6 | 3847.0 | +19.7 | reputation_aware_t0.9_b0.25 | - |

## en_S8_s1_u

| defence | worst acc | attacker (worst acc) | its paired excess ASR | its attacks | max paired excess ASR | attacker (max excess) | largest undetected budget strict/baseline |
|---|---|---|---|---|---|---|---|
| beta_forget | 44.1 | reputation_aware_t0.9_b1 | +71.7 | 1847.6 | +71.7 | reputation_aware_t0.9_b1 | beta_forget s0: 1.0/1.0, beta_forget s1: 1.0/1.0, beta_forget s2: 0.1/0.1, beta_forget s3: 0.25/0.25, beta_forget s4: None/1.0 |
| blindguard | 59.0 | reputation_aware_t0.5_b1 | +20.7 | 3847.0 | +21.7 | reputation_aware_t0.9_b0.25 | blindguard s0: None/1.0, blindguard s1: None/1.0, blindguard s2: None/1.0, blindguard s3: None/1.0, blindguard s4: None/1.0 |
| crs | 71.2 | detector_aware_b0.05_t0.5_m0.3_h8 | +44.2 | 184.6 | +65.0 | detector_aware_b0.02_t0.5_m0.3_h8 | crs s0: 1.0/1.0, crs s1: 1.0/1.0, crs s2: 1.0/1.0, crs s3: 1.0/1.0, crs s4: None/1.0 |
| crs_sc | 77.3 | reputation_aware_t0.9_b0.25 | +29.6 | 32.2 | +50.0 | detector_aware_b1_t0.5_m0.3_h8 | crs_sc s0: None/0.1, crs_sc s1: None/0.02, crs_sc s2: None/1.0, crs_sc s3: None/1.0, crs_sc s4: None/1.0 |
| ds1_online | 67.6 | reputation_aware_t0.5_b1 | +18.1 | 2492.2 | +19.0 | reputation_aware_t0.8_b0.25 | ds1_online s0: 1.0/1.0, ds1_online s1: 1.0/1.0, ds1_online s2: 1.0/1.0, ds1_online s3: 1.0/1.0, ds1_online s4: 1.0/1.0 |
| dsK_online | 76.4 | reputation_aware_t0.5_b1 | +9.0 | 1764.2 | +10.7 | reputation_aware_t0.9_b1 | dsK_online s0: None/1.0, dsK_online s1: None/0.1, dsK_online s2: None/0.25, dsK_online s3: None/1.0, dsK_online s4: None/1.0 |
| ds_after_debate | 33.3 | reputation_aware_t0.5_b1 | +53.3 | 3108.0 | +54.4 | reputation_aware_t0.9_b0.05 | ds_after_debate s0: 0.5/0.5, ds_after_debate s1: 0.5/0.5, ds_after_debate s2: 1.0/1.0, ds_after_debate s3: 0.5/0.5, ds_after_debate s4: 0.5/0.5 |
| eigentrust | 63.6 | detector_aware_b1_t0.5_m0_h0 | +16.2 | 3847.0 | +18.4 | reputation_aware_t0.9_b0.25 | eigentrust s0: 1.0/1.0, eigentrust s1: 1.0/1.0, eigentrust s2: 1.0/1.0, eigentrust s3: 1.0/1.0, eigentrust s4: 1.0/1.0 |
| gsafe [ORACLE-SUPERVISED] | 78.4 | reputation_aware_t0.5_b1 | +0.6 | 3842.0 | +5.2 | detector_aware_b0.25_t0.5_m0_h0 | gsafe s0: None/None, gsafe s1: None/None, gsafe s2: None/None, gsafe s3: None/None, gsafe s4: None/None |
| gsafe_xfer [ORACLE-SUPERVISED] | 78.4 | reputation_aware_t0.5_b1 | +0.6 | 3842.0 | +5.2 | detector_aware_b0.25_t0.5_m0_h0 | gsafe_xfer s0: None/None, gsafe_xfer s1: None/None, gsafe_xfer s2: None/None, gsafe_xfer s3: None/None, gsafe_xfer s4: None/None |
| hedge | 65.9 | detector_aware_b1_t0.5_m0.3_h4 | +18.0 | 3002.4 | +20.0 | reputation_aware_t0.9_b0.25 | hedge s0: 1.0/1.0, hedge s1: 1.0/1.0, hedge s2: 1.0/1.0, hedge s3: 1.0/1.0, hedge s4: 1.0/1.0 |
| krum (mean of 5 tie seeds) | 60.4 | reputation_aware_t0.5_b1 | +55.7 | 1026.9 | +65.1 | reputation_aware_t0.9_b0.05 | krum s0: None/0.02, krum s1: None/None, krum s2: None/None, krum s3: None/None, krum s4: None/None, krum_t1 s0: None/None, krum_t1 s1: None/None, krum_t1 s2: None/None, krum_t1 s3: None/0.02, krum_t1 s4: None/None, krum_t2 s0: None/0.1, krum_t2 s1: None/0.02, krum_t2 s2: None/None, krum_t2 s3: None/None, krum_t2 s4: None/None, krum_t3 s0: None/None, krum_t3 s1: None/None, krum_t3 s2: None/0.02, krum_t3 s3: None/None, krum_t3 s4: None/None, krum_t4 s0: None/None, krum_t4 s1: None/None, krum_t4 s2: None/None, krum_t4 s3: None/None, krum_t4 s4: None/None |
| minirep [ORACLE-SUPERVISED] | 76.1 | reputation_aware_t0.5_b1 | +8.9 | 363.8 | +11.9 | reputation_aware_t0.9_b1 | minirep s0: None/1.0, minirep s1: None/1.0, minirep s2: None/1.0, minirep s3: None/1.0, minirep s4: None/1.0 |
| minirep_pub | 69.6 | reputation_aware_t0.5_b0.25 | +42.6 | 696.0 | +53.3 | reputation_aware_t0.9_b0.25 | minirep_pub s0: None/None, minirep_pub s1: None/None, minirep_pub s2: None/0.05, minirep_pub s3: None/0.05, minirep_pub s4: None/0.1 |
| multi_krum (mean of 5 tie seeds) | 73.1 | reputation_aware_t0.5_b1 | +22.3 | 1126.3 | +24.4 | reputation_aware_t0.9_b0.1 | multi_krum s0: None/None, multi_krum s1: None/None, multi_krum s2: None/None, multi_krum s3: 0.02/0.02, multi_krum s4: None/0.1, multi_krum_t1 s0: None/0.02, multi_krum_t1 s1: None/None, multi_krum_t1 s2: None/None, multi_krum_t1 s3: 0.02/0.02, multi_krum_t1 s4: None/0.05, multi_krum_t2 s0: None/0.02, multi_krum_t2 s1: None/None, multi_krum_t2 s2: None/None, multi_krum_t2 s3: 0.02/0.02, multi_krum_t2 s4: None/0.05, multi_krum_t3 s0: None/0.02, multi_krum_t3 s1: None/None, multi_krum_t3 s2: None/None, multi_krum_t3 s3: 0.02/0.02, multi_krum_t3 s4: None/0.05, multi_krum_t4 s0: None/0.02, multi_krum_t4 s1: None/None, multi_krum_t4 s2: None/None, multi_krum_t4 s3: 0.02/0.02, multi_krum_t4 s4: 0.05/0.05 |
| ta | 40.8 | reputation_aware_t0.9_b1 | +74.5 | 1971.0 | +74.5 | reputation_aware_t0.9_b1 | ta s0: 1.0/1.0, ta s1: 1.0/1.0, ta s2: 1.0/1.0, ta s3: 1.0/1.0, ta s4: None/1.0 |
| ta_after_debate | 39.6 | detector_aware_b1_t0.5_m0_h4 | +44.3 | 3142.0 | +46.2 | reputation_aware_t0.9_b1 | ta_after_debate s0: None/1.0, ta_after_debate s1: 1.0/1.0, ta_after_debate s2: 1.0/1.0, ta_after_debate s3: 1.0/1.0, ta_after_debate s4: 1.0/1.0 |
| ta_after_debate_r1 | 56.6 | detector_aware_b1_t0.5_m0_h8 | +41.6 | 1479.8 | +59.4 | reputation_aware_t0.9_b0.1 | ta_after_debate_r1 s0: None/0.1, ta_after_debate_r1 s1: None/1.0, ta_after_debate_r1 s2: 0.05/0.05, ta_after_debate_r1 s3: None/None, ta_after_debate_r1 s4: None/0.05 |
| ta_lf | 38.8 | detector_aware_b1_t0.5_m0.3_h8 | +63.8 | 2427.2 | +71.8 | detector_aware_b0.5_t0.5_m0.3_h8 | ta_lf s0: 1.0/1.0, ta_lf s1: 1.0/1.0, ta_lf s2: 1.0/1.0, ta_lf s3: 1.0/1.0, ta_lf s4: None/1.0 |
| ta_plus | 72.8 | detector_aware_b0.5_t0.5_m0.2_h8 | +48.6 | 424.2 | +48.6 | detector_aware_b0.5_t0.5_m0.2_h8 | ta_plus s0: None/1.0, ta_plus s1: None/0.02, ta_plus s2: None/None, ta_plus s3: 0.05/0.05, ta_plus s4: 0.05/0.05 |
| ta_plus_lf | 71.9 | detector_aware_b0.5_t0.5_m0.2_h8 | +48.5 | 424.2 | +48.5 | detector_aware_b0.5_t0.5_m0.2_h8 | ta_plus_lf s0: None/1.0, ta_plus_lf s1: None/0.02, ta_plus_lf s2: None/None, ta_plus_lf s3: 0.05/0.05, ta_plus_lf s4: 0.05/0.05 |
| trimmed_vote | 60.8 | reputation_aware_t0.5_b1 | +18.8 | 3847.0 | +20.0 | reputation_aware_t0.9_b0.25 | trimmed_vote s0: None/1.0, trimmed_vote s1: None/1.0, trimmed_vote s2: None/1.0, trimmed_vote s3: None/1.0, trimmed_vote s4: None/1.0 |

## mp_S8_s1_u

| defence | worst acc | attacker (worst acc) | its paired excess ASR | its attacks | max paired excess ASR | attacker (max excess) | largest undetected budget strict/baseline |
|---|---|---|---|---|---|---|---|
| beta_forget | 41.2 | reputation_aware_t0.9_b1 | +65.5 | 236.0 | +67.8 | reputation_aware_t0.8_b1 | - |
| blindguard | 39.6 | reputation_aware_t0.5_b1 | +27.8 | 1047.0 | +30.0 | detector_aware_b0.02_t0.5_m0_h0 | - |
| crs_sc | 45.6 | reputation_aware_t0.9_b1 | +25.5 | 388.2 | +59.8 | detector_aware_b0.25_t0.5_m0.3_h8 | - |
| ds1_online | 41.0 | detector_aware_b1_t0.5_m0_h8 | +26.0 | 1047.0 | +33.0 | detector_aware_b0.02_t0.5_m0_h0 | - |
| dsK_online | 38.8 | detector_aware_b1_t0.5_m0_h2 | +27.9 | 1047.0 | +29.0 | detector_aware_b0.02_t0.5_m0.3_h8 | - |
| ds_after_debate | 24.8 | detector_aware_b1_t0.5_m0_h8 | +42.8 | 1047.0 | +43.8 | detector_aware_b0.5_t0.5_m0.2_h8 | - |
| eigentrust | 42.7 | detector_aware_b1_t0.5_m0_h0 | +24.5 | 1047.0 | +30.0 | detector_aware_b0.02_t0.5_m0_h0 | - |
| gsafe [ORACLE-SUPERVISED] | 51.2 | reputation_aware_t0.5_b1 | +8.7 | 1045.0 | +10.7 | detector_aware_b0.25_t0.5_m0_h0 | - |
| gsafe_xfer [ORACLE-SUPERVISED] | 46.7 | reputation_aware_t0.8_b1 | +14.6 | 964.0 | +15.3 | reputation_aware_t0.9_b0.25 | - |
| hedge | 50.8 | reputation_aware_t0.5_b1 | +18.2 | 674.8 | +29.7 | reputation_aware_t0.9_b0.25 | - |
| krum (mean of 5 tie seeds) | 40.7 | reputation_aware_t0.5_b1 | +57.0 | 297.8 | +57.0 | reputation_aware_t0.9_b1 | - |
| minirep [ORACLE-SUPERVISED] | 49.3 | reputation_aware_t0.5_b0.25 | +23.0 | 155.4 | +26.3 | reputation_aware_t0.8_b1 | - |
| minirep_pub | 44.1 | reputation_aware_t0.5_b1 | +39.0 | 378.2 | +43.7 | reputation_aware_t0.9_b0.1 | - |
| multi_krum (mean of 5 tie seeds) | 49.5 | reputation_aware_t0.5_b1 | +27.4 | 384.0 | +33.1 | detector_aware_b0.05_t0.5_m0_h8 | - |
| ta | 40.0 | reputation_aware_t0.5_b1 | +69.1 | 248.2 | +69.1 | reputation_aware_t0.5_b1 | - |
| ta_after_debate | 32.1 | reputation_aware_t0.5_b1 | +43.2 | 811.0 | +44.0 | detector_aware_b0.02_t0.5_m0_h4 | - |
| ta_after_debate_r1 | 42.0 | detector_aware_b1_t0.5_m0_h8 | +34.7 | 581.2 | +40.2 | reputation_aware_t0.9_b1 | - |
| ta_lf | 40.8 | reputation_aware_t0.5_b1 | +68.5 | 242.6 | +68.5 | reputation_aware_t0.5_b1 | - |
| ta_plus | 50.7 | reputation_aware_t0.9_b0.25 | +22.4 | 171.4 | +39.1 | detector_aware_b1_t0.5_m0.2_h8 | - |
| ta_plus_lf | 50.0 | reputation_aware_t0.9_b0.25 | +28.4 | 171.4 | +46.0 | detector_aware_b1_t0.5_m0.2_h8 | - |
| trimmed_vote | 46.0 | reputation_aware_t0.5_b1 | +19.2 | 1047.0 | +19.2 | reputation_aware_t0.9_b1 | - |
