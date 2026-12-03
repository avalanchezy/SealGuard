# Detection after farm-then-strike (persistent rule, null control = p0 stream; [ours-ablation] = our ablations, never ranked with the baselines)

## en_A12_s1_u farm_1500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 53.5 | 23.100 | 0.0 |
| blindguard | 20 | 15.0 | 2346.0 | 960.750 | 0.0 |
| crs_sc | 20 | 100.0 | 216.0 | 147.400 | 0.0 |
| ds1_batch | 20 | 50.0 | 2345.5 | 1391.100 | 0.0 |
| ds1_online | 20 | 50.0 | 2345.5 | 859.050 | 0.0 |
| dsK_batch | 20 | 50.0 | 2345.5 | 1151.400 | 0.0 |
| dsK_online | 20 | 0.0 |  | 1070.850 | 0.0 |
| ds_after_debate | 20 | 20.0 | 2346.0 | 1785.400 | 0.0 |
| eigentrust | 20 | 0.0 |  | 929.300 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 100.0 | 2306.0 | 431.650 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 95.0 | 2340.0 | 466.000 | 5.0 |
| hedge | 20 | 100.0 | 244.0 | 97.950 | 0.0 |
| krum | 100 | 100.0 | 1089.0 | 243.040 | 56.0 |
| mace | 20 | 50.0 | 2345.5 | 851.750 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 0.450 | 25.0 |
| minirep_pub | 20 | 100.0 | 2185.0 | 598.200 | 25.0 |
| multi_krum | 100 | 100.0 | 39.0 | 30.020 | 0.0 |
| ta | 20 | 100.0 | 1062.0 | 524.550 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 1789.100 | 0.0 |
| ta_after_debate_r1 | 20 | 20.0 | 1555.0 | 1558.100 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 1965.350 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 1976.850 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 50.0 | 2344.5 | 622.200 | 0.0 |
| ta_lf | 20 | 100.0 | 1240.0 | 514.100 | 0.0 |
| ta_plus | 20 | 100.0 | 23.5 | 19.750 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 23.5 | 18.750 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 23.5 | 19.450 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 23.5 | 13.000 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 14.0 | 7.700 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 23.5 | 18.650 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 23.5 | 15.900 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 23.5 | 19.650 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 23.5 | 19.700 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 156.5 | 74.800 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 100.0 | 45.0 | 20.350 | 0.0 |
| trimmed_vote | 20 | 70.0 | 2344.0 | 913.750 | 0.0 |

## en_A12_s1_u farm_500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 56.5 | 25.000 | 0.0 |
| blindguard | 20 | 15.0 | 3346.0 | 1372.300 | 0.0 |
| crs_sc | 20 | 100.0 | 98.0 | 57.350 | 0.0 |
| ds1_batch | 20 | 95.0 | 1.0 | 58.550 | 0.0 |
| ds1_online | 20 | 50.0 | 3345.5 | 1191.900 | 0.0 |
| dsK_batch | 20 | 50.0 | 3345.5 | 1603.300 | 0.0 |
| dsK_online | 20 | 5.0 | 3346.0 | 1520.700 | 0.0 |
| ds_after_debate | 20 | 20.0 | 3346.0 | 2512.550 | 0.0 |
| eigentrust | 20 | 0.0 |  | 1324.400 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 100.0 | 3306.0 | 623.350 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 95.0 | 3340.0 | 667.800 | 5.0 |
| hedge | 20 | 100.0 | 217.0 | 96.800 | 0.0 |
| krum | 100 | 100.0 | 2089.0 | 437.610 | 56.0 |
| mace | 20 | 50.0 | 3345.5 | 1056.650 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 0.500 | 25.0 |
| minirep_pub | 20 | 100.0 | 3184.5 | 866.950 | 25.0 |
| multi_krum | 100 | 100.0 | 41.0 | 32.180 | 0.0 |
| ta | 20 | 100.0 | 373.5 | 182.350 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 2549.250 | 0.0 |
| ta_after_debate_r1 | 20 | 55.0 | 693.0 | 1332.650 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 2784.050 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 2808.450 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 50.0 | 3344.5 | 701.550 | 0.0 |
| ta_lf | 20 | 100.0 | 411.0 | 202.400 | 0.0 |
| ta_plus | 20 | 100.0 | 15.0 | 7.300 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 15.0 | 6.450 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 15.0 | 7.000 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 15.0 | 7.350 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 15.0 | 6.600 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 15.0 | 9.500 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 15.0 | 6.650 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 15.0 | 7.250 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 15.0 | 7.100 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 135.0 | 77.750 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 100.0 | 45.0 | 21.600 | 0.0 |
| trimmed_vote | 20 | 70.0 | 3344.0 | 1306.150 | 0.0 |

## en_A12_s1_u farm_half

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 44.0 | 19.950 | 0.0 |
| blindguard | 20 | 15.0 | 1923.0 | 784.300 | 0.0 |
| crs_sc | 20 | 100.0 | 240.5 | 169.400 | 0.0 |
| ds1_batch | 20 | 50.0 | 1922.5 | 1147.200 | 0.0 |
| ds1_online | 20 | 50.0 | 1922.5 | 708.100 | 0.0 |
| dsK_batch | 20 | 50.0 | 1922.5 | 954.600 | 0.0 |
| dsK_online | 20 | 0.0 |  | 876.850 | 0.0 |
| ds_after_debate | 20 | 20.0 | 1923.0 | 1463.900 | 0.0 |
| eigentrust | 20 | 0.0 |  | 758.750 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 100.0 | 1883.0 | 350.350 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 95.0 | 1917.0 | 380.250 | 5.0 |
| hedge | 20 | 100.0 | 210.0 | 91.550 | 0.0 |
| krum | 100 | 100.0 | 666.0 | 167.640 | 56.0 |
| mace | 20 | 20.0 | 1923.0 | 725.950 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 0.600 | 25.0 |
| minirep_pub | 20 | 100.0 | 1777.0 | 480.500 | 25.0 |
| multi_krum | 100 | 100.0 | 26.0 | 24.890 | 0.0 |
| ta | 20 | 85.0 | 1351.0 | 594.850 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 1464.200 | 0.0 |
| ta_after_debate_r1 | 20 | 5.0 | 1905.0 | 1346.750 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 1617.550 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 1624.000 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 50.0 | 1921.5 | 561.900 | 0.0 |
| ta_lf | 20 | 80.0 | 1580.0 | 678.050 | 0.0 |
| ta_plus | 20 | 100.0 | 23.0 | 18.500 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 23.0 | 18.200 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 23.0 | 18.200 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 23.0 | 10.550 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 11.5 | 6.550 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 23.0 | 16.650 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 23.0 | 14.500 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 23.0 | 18.350 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 23.0 | 18.550 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 158.5 | 72.250 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 100.0 | 44.0 | 17.550 | 0.0 |
| trimmed_vote | 20 | 70.0 | 1921.0 | 744.900 | 0.0 |

## en_ADS_s1_u farm_500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 85.0 | 729.0 | 237.550 | 0.0 |
| blindguard | 20 | 0.0 |  | 340.000 | 15.0 |
| crs_sc | 20 | 100.0 | 26.5 | 7.250 | 80.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 26.100 | 0.0 |
| ds1_online | 20 | 55.0 | 889.0 | 332.200 | 0.0 |
| dsK_batch | 20 | 55.0 | 1.0 | 302.750 | 0.0 |
| dsK_online | 20 | 35.0 | 899.0 | 345.500 | 0.0 |
| ds_after_debate | 20 | 10.0 | 898.5 | 682.500 | 0.0 |
| eigentrust | 20 | 0.0 |  | 335.650 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 75.0 | 897.0 | 192.700 | 15.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 25.0 | 899.0 | 288.650 | 0.0 |
| hedge | 20 | 0.0 |  | 344.350 | 0.0 |
| krum | 100 | 78.0 | 818.5 | 218.590 | 57.0 |
| mace | 20 | 15.0 | 899.0 | 346.200 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 845.5 | 198.650 | 45.0 |
| minirep_pub | 20 | 100.0 | 875.0 | 237.400 | 40.0 |
| multi_krum | 100 | 90.0 | 720.0 | 155.980 | 0.0 |
| ta | 20 | 0.0 |  | 401.300 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 686.500 | 0.0 |
| ta_after_debate_r1 | 20 | 0.0 |  | 473.100 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 179.150 | 100.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 162.550 | 100.0 |
| ta_cooldown [ours-ablation] | 20 | 25.0 | 899.0 | 373.100 | 0.0 |
| ta_lf | 20 | 0.0 |  | 379.400 | 0.0 |
| ta_plus | 20 | 100.0 | 49.5 | 27.850 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 49.5 | 26.000 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 49.5 | 26.900 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 49.5 | 28.050 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 43.5 | 21.150 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 49.5 | 19.550 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 49.5 | 23.800 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 49.5 | 27.850 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 49.5 | 27.850 | 0.0 |
| ta_win [ours-ablation] | 20 | 0.0 |  | 401.300 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 40.0 | 440.5 | 322.950 | 0.0 |
| trimmed_vote | 20 | 55.0 | 898.0 | 319.100 | 20.0 |

## en_ADS_s1_u farm_half

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 80.0 | 572.5 | 223.150 | 0.0 |
| blindguard | 20 | 0.0 |  | 264.850 | 15.0 |
| crs_sc | 20 | 95.0 | 22.0 | 18.250 | 80.0 |
| ds1_batch | 20 | 90.0 | 1.0 | 109.550 | 0.0 |
| ds1_online | 20 | 40.0 | 699.0 | 281.600 | 0.0 |
| dsK_batch | 20 | 65.0 | 1.0 | 197.800 | 0.0 |
| dsK_online | 20 | 35.0 | 699.0 | 268.600 | 0.0 |
| ds_after_debate | 20 | 0.0 |  | 528.300 | 0.0 |
| eigentrust | 20 | 0.0 |  | 261.600 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 75.0 | 697.0 | 148.950 | 15.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 25.0 | 699.0 | 225.150 | 0.0 |
| hedge | 20 | 0.0 |  | 272.700 | 0.0 |
| krum | 100 | 78.0 | 618.5 | 167.040 | 57.0 |
| mace | 20 | 5.0 | 699.0 | 271.050 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 652.0 | 153.250 | 45.0 |
| minirep_pub | 20 | 100.0 | 675.0 | 184.850 | 40.0 |
| multi_krum | 100 | 90.0 | 520.0 | 120.480 | 0.0 |
| ta | 20 | 0.0 |  | 311.400 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 531.850 | 0.0 |
| ta_after_debate_r1 | 20 | 0.0 |  | 368.200 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 140.500 | 100.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 127.550 | 100.0 |
| ta_cooldown [ours-ablation] | 20 | 25.0 | 699.0 | 290.400 | 0.0 |
| ta_lf | 20 | 0.0 |  | 294.150 | 0.0 |
| ta_plus | 20 | 100.0 | 66.0 | 30.600 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 66.0 | 29.000 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 66.0 | 29.950 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 66.0 | 31.200 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 52.0 | 22.400 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 66.0 | 22.150 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 66.0 | 26.750 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 66.0 | 30.600 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 66.0 | 30.650 | 0.0 |
| ta_win [ours-ablation] | 20 | 0.0 |  | 311.400 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 35.0 | 301.0 | 255.650 | 0.0 |
| trimmed_vote | 20 | 55.0 | 698.0 | 247.850 | 20.0 |

## en_F_s1_u farm_500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 19.0 | 3.700 | 0.0 |
| blindguard | 20 | 0.0 |  | 208.450 | 0.0 |
| crs_sc | 20 | 0.0 |  | 177.600 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.100 | 0.0 |
| ds1_online | 20 | 100.0 | 101.0 | 23.800 | 0.0 |
| dsK_batch | 20 | 100.0 | 1.0 | 0.100 | 65.0 |
| dsK_online | 20 | 35.0 | 898.0 | 328.550 | 65.0 |
| ds_after_debate | 20 | 100.0 | 562.5 | 180.750 | 0.0 |
| eigentrust | 20 | 0.0 |  | 204.650 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 85.0 | 876.0 | 156.600 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 85.0 | 880.0 | 154.300 | 0.0 |
| hedge | 20 | 100.0 | 22.5 | 4.150 | 0.0 |
| krum | 100 | 100.0 | 1.0 | 0.760 | 78.0 |
| mace | 20 | 60.0 | 1.0 | 216.250 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 0.150 | 75.0 |
| minirep_pub | 20 | 100.0 | 1.0 | 4.950 | 70.0 |
| multi_krum | 100 | 100.0 | 1.0 | 0.400 | 63.0 |
| ta | 20 | 100.0 | 101.5 | 20.950 | 0.0 |
| ta_after_debate | 20 | 100.0 | 137.0 | 43.200 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 87.5 | 26.100 | 0.0 |
| ta_asym [ours-ablation] | 20 | 100.0 | 348.0 | 75.950 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 100.0 | 348.0 | 75.950 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 65.0 | 897.0 | 164.100 | 0.0 |
| ta_lf | 20 | 100.0 | 124.5 | 56.750 | 0.0 |
| ta_plus | 20 | 100.0 | 12.5 | 2.600 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 12.5 | 2.950 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 12.5 | 2.700 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 12.5 | 2.900 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 12.5 | 2.600 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 12.5 | 2.550 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 12.5 | 2.700 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 12.5 | 2.600 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 12.5 | 2.600 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 41.5 | 7.750 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 100.0 | 30.5 | 6.000 | 0.0 |
| trimmed_vote | 20 | 35.0 | 887.0 | 205.350 | 75.0 |

## en_F_s1_u farm_half

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 22.0 | 5.400 | 0.0 |
| blindguard | 20 | 0.0 |  | 164.150 | 0.0 |
| crs_sc | 20 | 0.0 |  | 139.450 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.300 | 0.0 |
| ds1_online | 20 | 100.0 | 116.5 | 27.600 | 0.0 |
| dsK_batch | 20 | 100.0 | 1.0 | 0.250 | 65.0 |
| dsK_online | 20 | 35.0 | 698.0 | 254.550 | 65.0 |
| ds_after_debate | 20 | 50.0 | 691.5 | 223.200 | 0.0 |
| eigentrust | 20 | 0.0 |  | 162.550 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 85.0 | 676.0 | 123.550 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 85.0 | 680.0 | 121.450 | 0.0 |
| hedge | 20 | 100.0 | 24.5 | 6.350 | 0.0 |
| krum | 100 | 100.0 | 1.0 | 0.940 | 78.0 |
| mace | 20 | 55.0 | 699.0 | 220.800 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 0.350 | 75.0 |
| minirep_pub | 20 | 100.0 | 1.0 | 2.900 | 70.0 |
| multi_krum | 100 | 100.0 | 1.0 | 0.760 | 63.0 |
| ta | 20 | 100.0 | 142.0 | 32.000 | 0.0 |
| ta_after_debate | 20 | 100.0 | 201.0 | 63.550 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 128.0 | 40.200 | 0.0 |
| ta_asym [ours-ablation] | 20 | 100.0 | 409.0 | 92.350 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 100.0 | 409.0 | 92.350 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 65.0 | 697.0 | 133.800 | 0.0 |
| ta_lf | 20 | 85.0 | 169.0 | 62.050 | 0.0 |
| ta_plus | 20 | 100.0 | 15.5 | 4.700 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 15.5 | 4.950 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 15.5 | 4.700 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 15.5 | 4.850 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 15.5 | 4.300 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 15.5 | 4.450 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 15.5 | 4.950 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 15.5 | 4.700 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 15.5 | 4.700 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 47.0 | 11.750 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 100.0 | 34.0 | 8.400 | 0.0 |
| trimmed_vote | 20 | 35.0 | 687.0 | 161.600 | 75.0 |

## en_N5_s1_f1 farm_500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 16.0 | 3.450 | 0.0 |
| blindguard | 20 | 25.0 | 899.0 | 193.500 | 10.0 |
| crs_sc | 20 | 30.0 | 1.0 | 119.650 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.200 | 0.0 |
| ds1_online | 20 | 100.0 | 140.0 | 31.700 | 0.0 |
| dsK_batch | 20 | 100.0 | 1.0 | 0.150 | 65.0 |
| dsK_online | 20 | 100.0 | 519.5 | 139.400 | 65.0 |
| ds_after_debate | 20 | 35.0 | 899.0 | 490.250 | 0.0 |
| eigentrust | 20 | 0.0 |  | 200.200 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 80.0 | 885.5 | 158.300 | 5.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 85.0 | 886.0 | 157.050 | 0.0 |
| hedge | 20 | 100.0 | 20.5 | 5.050 | 0.0 |
| krum | 100 | 100.0 | 1.0 | 15.550 | 75.0 |
| mace | 20 | 100.0 | 1.0 | 0.250 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 0.200 | 75.0 |
| minirep_pub | 20 | 100.0 | 1.0 | 9.000 | 70.0 |
| multi_krum | 100 | 100.0 | 25.0 | 5.420 | 0.0 |
| ta | 20 | 100.0 | 98.5 | 20.550 | 0.0 |
| ta_after_debate | 20 | 100.0 | 327.5 | 164.800 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 138.0 | 50.800 | 0.0 |
| ta_asym [ours-ablation] | 20 | 100.0 | 203.5 | 49.250 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 25.0 | 892.0 | 201.800 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 50.0 | 898.5 | 158.450 | 5.0 |
| ta_lf | 20 | 100.0 | 105.0 | 23.950 | 0.0 |
| ta_plus | 20 | 100.0 | 9.5 | 1.950 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 9.5 | 1.950 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 9.5 | 1.850 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 9.5 | 2.250 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 9.5 | 2.000 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 9.5 | 1.900 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 9.5 | 2.250 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 9.5 | 1.950 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 9.5 | 1.950 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 45.0 | 9.600 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 95.0 | 30.0 | 14.450 | 0.0 |
| trimmed_vote | 20 | 55.0 | 896.0 | 246.800 | 50.0 |

## en_N5_s1_f1 farm_half

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 17.0 | 5.050 | 0.0 |
| blindguard | 20 | 25.0 | 699.0 | 151.350 | 10.0 |
| crs_sc | 20 | 0.0 |  | 131.350 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.300 | 0.0 |
| ds1_online | 20 | 100.0 | 168.0 | 36.750 | 0.0 |
| dsK_batch | 20 | 100.0 | 1.0 | 0.250 | 65.0 |
| dsK_online | 20 | 100.0 | 475.5 | 131.600 | 65.0 |
| ds_after_debate | 20 | 20.0 | 699.0 | 381.050 | 0.0 |
| eigentrust | 20 | 0.0 |  | 157.700 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 80.0 | 685.5 | 124.400 | 5.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 85.0 | 686.0 | 123.350 | 0.0 |
| hedge | 20 | 100.0 | 19.5 | 5.750 | 0.0 |
| krum | 100 | 100.0 | 1.0 | 9.110 | 75.0 |
| mace | 20 | 80.0 | 698.5 | 151.750 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 5.250 | 75.0 |
| minirep_pub | 20 | 100.0 | 1.0 | 11.250 | 70.0 |
| multi_krum | 100 | 100.0 | 19.0 | 5.830 | 0.0 |
| ta | 20 | 100.0 | 125.0 | 28.850 | 0.0 |
| ta_after_debate | 20 | 100.0 | 424.0 | 221.950 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 170.5 | 66.000 | 0.0 |
| ta_asym [ours-ablation] | 20 | 100.0 | 241.0 | 60.900 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 163.300 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 50.0 | 698.5 | 128.600 | 5.0 |
| ta_lf | 20 | 100.0 | 145.5 | 34.500 | 0.0 |
| ta_plus | 20 | 100.0 | 9.5 | 2.800 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 9.5 | 2.900 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 9.5 | 2.950 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 9.5 | 3.150 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 9.5 | 2.900 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 9.5 | 2.750 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 9.5 | 2.950 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 9.5 | 2.800 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 9.5 | 2.850 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 45.0 | 10.500 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 75.0 | 29.0 | 41.650 | 0.0 |
| trimmed_vote | 20 | 55.0 | 696.0 | 193.600 | 50.0 |

## en_N5_s1_f2c farm_500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 16.0 | 3.500 | 0.0 |
| blindguard | 20 | 0.0 |  | 249.400 | 0.0 |
| crs_sc | 20 | 30.0 | 6.5 | 122.050 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.200 | 0.0 |
| ds1_online | 20 | 100.0 | 149.5 | 36.650 | 0.0 |
| dsK_batch | 20 | 55.0 | 898.0 | 255.300 | 65.0 |
| dsK_online | 20 | 40.0 | 899.0 | 336.600 | 65.0 |
| ds_after_debate | 20 | 15.0 | 899.0 | 606.550 | 0.0 |
| eigentrust | 20 | 0.0 |  | 239.400 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 85.0 | 893.0 | 164.700 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 65.0 | 897.0 | 169.650 | 0.0 |
| hedge | 20 | 100.0 | 21.5 | 5.150 | 0.0 |
| krum | 100 | 19.0 | 894.0 | 697.600 | 75.0 |
| mace | 20 | 35.0 | 899.0 | 341.900 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 17.200 | 70.0 |
| minirep_pub | 20 | 85.0 | 849.0 | 247.050 | 70.0 |
| multi_krum | 100 | 0.0 |  | 723.850 | 0.0 |
| ta | 20 | 100.0 | 101.0 | 21.350 | 0.0 |
| ta_after_debate | 20 | 100.0 | 491.5 | 303.150 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 202.0 | 96.000 | 0.0 |
| ta_asym [ours-ablation] | 20 | 100.0 | 203.5 | 49.250 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 25.0 | 892.0 | 201.800 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 0.0 |  | 161.950 | 0.0 |
| ta_lf | 20 | 100.0 | 119.5 | 29.150 | 0.0 |
| ta_plus | 20 | 0.0 |  | 172.500 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 0.0 |  | 178.700 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 0.0 |  | 172.950 | 0.0 |
| ta_plus_lf | 20 | 0.0 |  | 172.100 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 0.0 |  | 172.100 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 0.0 |  | 171.100 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 0.0 |  | 232.050 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 0.0 |  | 172.350 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 0.0 |  | 172.300 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 121.5 | 33.550 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 95.0 | 38.0 | 16.050 | 0.0 |
| trimmed_vote | 20 | 25.0 | 899.0 | 367.600 | 25.0 |

## en_N5_s1_f2c farm_half

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 18.0 | 5.100 | 0.0 |
| blindguard | 20 | 0.0 |  | 194.200 | 0.0 |
| crs_sc | 20 | 0.0 |  | 136.300 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.300 | 0.0 |
| ds1_online | 20 | 100.0 | 171.0 | 41.350 | 0.0 |
| dsK_batch | 20 | 100.0 | 1.0 | 0.250 | 65.0 |
| dsK_online | 20 | 40.0 | 699.0 | 262.250 | 65.0 |
| ds_after_debate | 20 | 15.0 | 699.0 | 471.000 | 0.0 |
| eigentrust | 20 | 0.0 |  | 186.950 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 85.0 | 693.0 | 129.700 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 65.0 | 697.0 | 133.700 | 0.0 |
| hedge | 20 | 100.0 | 22.0 | 5.900 | 0.0 |
| krum | 100 | 19.0 | 694.0 | 535.470 | 75.0 |
| mace | 20 | 15.0 | 699.0 | 262.500 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 13.500 | 70.0 |
| minirep_pub | 20 | 85.0 | 649.0 | 189.750 | 70.0 |
| multi_krum | 100 | 0.0 |  | 546.310 | 0.0 |
| ta | 20 | 100.0 | 129.0 | 29.900 | 0.0 |
| ta_after_debate | 20 | 70.0 | 646.0 | 399.500 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 264.0 | 130.800 | 0.0 |
| ta_asym [ours-ablation] | 20 | 100.0 | 241.0 | 60.900 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 163.300 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 0.0 |  | 133.600 | 0.0 |
| ta_lf | 20 | 100.0 | 160.5 | 38.550 | 0.0 |
| ta_plus | 20 | 0.0 |  | 137.100 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 0.0 |  | 140.700 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 0.0 |  | 135.150 | 0.0 |
| ta_plus_lf | 20 | 0.0 |  | 135.650 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 0.0 |  | 136.350 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 0.0 |  | 134.550 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 0.0 |  | 170.600 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 0.0 |  | 137.150 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 0.0 |  | 137.150 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 138.5 | 35.250 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 75.0 | 34.0 | 42.650 | 0.0 |
| trimmed_vote | 20 | 25.0 | 699.0 | 285.750 | 25.0 |

## en_N5_s1_f2i farm_500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 16.0 | 3.500 | 0.0 |
| blindguard | 20 | 0.0 |  | 215.750 | 0.0 |
| crs_sc | 20 | 30.0 | 1.0 | 137.000 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.200 | 0.0 |
| ds1_online | 20 | 100.0 | 138.0 | 33.250 | 0.0 |
| dsK_batch | 20 | 100.0 | 1.0 | 0.100 | 65.0 |
| dsK_online | 20 | 100.0 | 423.0 | 110.050 | 65.0 |
| ds_after_debate | 20 | 35.0 | 899.0 | 400.450 | 0.0 |
| eigentrust | 20 | 0.0 |  | 220.100 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 80.0 | 892.0 | 166.350 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 85.0 | 896.0 | 168.100 | 0.0 |
| hedge | 20 | 100.0 | 20.5 | 5.300 | 0.0 |
| krum | 100 | 100.0 | 1.0 | 18.270 | 75.0 |
| mace | 20 | 100.0 | 1.0 | 0.200 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 0.200 | 75.0 |
| minirep_pub | 20 | 100.0 | 1.0 | 7.250 | 70.0 |
| multi_krum | 100 | 100.0 | 28.0 | 6.960 | 0.0 |
| ta | 20 | 100.0 | 99.0 | 21.250 | 0.0 |
| ta_after_debate | 20 | 100.0 | 244.0 | 106.350 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 116.0 | 40.150 | 0.0 |
| ta_asym [ours-ablation] | 20 | 100.0 | 203.5 | 51.350 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 25.0 | 892.0 | 212.600 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 0.0 |  | 170.950 | 0.0 |
| ta_lf | 20 | 100.0 | 109.0 | 25.700 | 0.0 |
| ta_plus | 20 | 100.0 | 65.0 | 12.750 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 65.0 | 13.300 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 65.0 | 12.500 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 65.0 | 13.000 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 65.0 | 12.550 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 65.0 | 12.950 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 65.0 | 13.450 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 65.0 | 12.700 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 65.0 | 12.750 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 39.0 | 8.450 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 95.0 | 24.0 | 14.650 | 0.0 |
| trimmed_vote | 20 | 40.0 | 898.0 | 229.450 | 25.0 |

## en_N5_s1_f2i farm_half

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 18.0 | 5.250 | 0.0 |
| blindguard | 20 | 0.0 |  | 169.150 | 0.0 |
| crs_sc | 20 | 0.0 |  | 151.450 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.350 | 0.0 |
| ds1_online | 20 | 100.0 | 169.0 | 39.900 | 0.0 |
| dsK_batch | 20 | 100.0 | 1.0 | 0.300 | 65.0 |
| dsK_online | 20 | 100.0 | 463.5 | 108.950 | 65.0 |
| ds_after_debate | 20 | 35.0 | 699.0 | 315.700 | 0.0 |
| eigentrust | 20 | 0.0 |  | 173.400 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 80.0 | 692.0 | 131.250 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 85.0 | 696.0 | 132.150 | 0.0 |
| hedge | 20 | 100.0 | 21.5 | 5.950 | 0.0 |
| krum | 100 | 100.0 | 1.0 | 10.220 | 75.0 |
| mace | 20 | 80.0 | 698.5 | 145.050 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 0.350 | 75.0 |
| minirep_pub | 20 | 100.0 | 1.0 | 7.200 | 70.0 |
| multi_krum | 100 | 100.0 | 20.0 | 6.610 | 0.0 |
| ta | 20 | 100.0 | 125.0 | 30.500 | 0.0 |
| ta_after_debate | 20 | 100.0 | 325.5 | 147.600 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 159.5 | 59.400 | 0.0 |
| ta_asym [ours-ablation] | 20 | 100.0 | 241.0 | 63.800 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 171.450 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 0.0 |  | 138.650 | 0.0 |
| ta_lf | 20 | 100.0 | 146.5 | 35.850 | 0.0 |
| ta_plus | 20 | 100.0 | 65.0 | 12.600 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 65.0 | 12.450 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 65.0 | 12.400 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 65.0 | 13.050 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 65.0 | 12.600 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 65.0 | 13.200 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 65.0 | 12.700 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 65.0 | 12.600 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 65.0 | 12.650 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 37.5 | 9.250 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 75.0 | 25.0 | 43.700 | 0.0 |
| trimmed_vote | 20 | 40.0 | 698.0 | 179.250 | 25.0 |

## en_S14_s1_u farm_1500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 18.0 | 3.850 | 0.0 |
| blindguard | 20 | 0.0 |  | 525.000 | 5.0 |
| crs_sc | 20 | 0.0 |  | 396.150 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.200 | 0.0 |
| ds1_online | 20 | 100.0 | 173.0 | 38.000 | 0.0 |
| dsK_batch | 20 | 100.0 | 1.0 | 0.150 | 50.0 |
| dsK_online | 20 | 100.0 | 2164.0 | 400.550 | 50.0 |
| ds_after_debate | 20 | 50.0 | 2345.5 | 1024.200 | 0.0 |
| eigentrust | 20 | 0.0 |  | 516.000 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 100.0 | 2330.0 | 394.050 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 100.0 | 2323.5 | 395.250 | 0.0 |
| hedge | 20 | 100.0 | 26.0 | 4.900 | 0.0 |
| krum | 100 | 100.0 | 1.0 | 0.530 | 84.0 |
| mace | 20 | 100.0 | 1.0 | 0.150 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 0.300 | 50.0 |
| minirep_pub | 20 | 100.0 | 1.0 | 22.550 | 55.0 |
| multi_krum | 100 | 100.0 | 1.0 | 0.200 | 90.0 |
| ta | 20 | 100.0 | 270.5 | 56.050 | 0.0 |
| ta_after_debate | 20 | 100.0 | 506.0 | 224.950 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 417.5 | 167.400 | 0.0 |
| ta_asym [ours-ablation] | 20 | 100.0 | 777.0 | 168.350 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 100.0 | 777.0 | 168.350 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 50.0 | 2345.5 | 393.400 | 0.0 |
| ta_lf | 20 | 100.0 | 293.0 | 109.000 | 0.0 |
| ta_plus | 20 | 100.0 | 15.0 | 2.850 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 15.0 | 3.350 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 15.0 | 3.200 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 15.0 | 3.300 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 15.0 | 2.850 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 15.0 | 2.800 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 15.0 | 3.100 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 15.0 | 2.850 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 15.0 | 2.850 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 43.0 | 9.850 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 100.0 | 32.0 | 7.250 | 0.0 |
| trimmed_vote | 20 | 35.0 | 2338.0 | 489.750 | 85.0 |

## en_S14_s1_u farm_500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 18.0 | 4.600 | 0.0 |
| blindguard | 20 | 0.0 |  | 749.400 | 5.0 |
| crs_sc | 20 | 0.0 |  | 568.500 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.300 | 0.0 |
| ds1_online | 20 | 100.0 | 151.0 | 30.350 | 0.0 |
| dsK_batch | 20 | 100.0 | 1.0 | 0.100 | 50.0 |
| dsK_online | 20 | 100.0 | 3164.0 | 592.350 | 50.0 |
| ds_after_debate | 20 | 100.0 | 2160.5 | 941.550 | 0.0 |
| eigentrust | 20 | 0.0 |  | 737.200 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 100.0 | 3330.0 | 566.550 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 100.0 | 3323.5 | 568.850 | 0.0 |
| hedge | 20 | 100.0 | 23.0 | 5.250 | 0.0 |
| krum | 100 | 100.0 | 1.0 | 1.040 | 84.0 |
| mace | 20 | 100.0 | 1.0 | 0.100 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 8.950 | 50.0 |
| minirep_pub | 20 | 100.0 | 1.0 | 58.150 | 55.0 |
| multi_krum | 100 | 100.0 | 1.0 | 0.820 | 90.0 |
| ta | 20 | 100.0 | 92.5 | 19.000 | 0.0 |
| ta_after_debate | 20 | 100.0 | 176.0 | 79.650 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 154.0 | 58.700 | 0.0 |
| ta_asym [ours-ablation] | 20 | 100.0 | 548.0 | 119.850 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 100.0 | 548.0 | 119.850 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 50.0 | 3345.5 | 540.750 | 0.0 |
| ta_lf | 20 | 100.0 | 101.0 | 47.600 | 0.0 |
| ta_plus | 20 | 100.0 | 20.5 | 4.250 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 20.5 | 4.750 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 20.5 | 4.350 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 20.5 | 4.600 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 20.5 | 4.300 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 20.5 | 4.050 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 20.5 | 4.350 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 20.5 | 4.300 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 20.5 | 4.250 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 45.5 | 9.700 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 100.0 | 32.5 | 7.400 | 0.0 |
| trimmed_vote | 20 | 35.0 | 3338.0 | 700.200 | 85.0 |

## en_S14_s1_u farm_half

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 15.5 | 3.000 | 0.0 |
| blindguard | 20 | 0.0 |  | 427.650 | 5.0 |
| crs_sc | 20 | 0.0 |  | 323.800 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.100 | 0.0 |
| ds1_online | 20 | 100.0 | 156.0 | 32.250 | 0.0 |
| dsK_batch | 20 | 100.0 | 1.0 | 0.150 | 50.0 |
| dsK_online | 20 | 100.0 | 1741.0 | 315.600 | 50.0 |
| ds_after_debate | 20 | 50.0 | 1922.5 | 837.750 | 0.0 |
| eigentrust | 20 | 0.0 |  | 420.600 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 100.0 | 1907.0 | 321.150 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 100.0 | 1900.5 | 322.350 | 0.0 |
| hedge | 20 | 100.0 | 21.0 | 4.050 | 0.0 |
| krum | 100 | 100.0 | 1.0 | 0.600 | 84.0 |
| mace | 20 | 70.0 | 1919.5 | 311.350 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 0.200 | 50.0 |
| minirep_pub | 20 | 100.0 | 1.0 | 10.350 | 55.0 |
| multi_krum | 100 | 100.0 | 1.0 | 0.190 | 90.0 |
| ta | 20 | 100.0 | 336.5 | 66.300 | 0.0 |
| ta_after_debate | 20 | 100.0 | 683.0 | 294.550 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 570.5 | 224.550 | 0.0 |
| ta_asym [ours-ablation] | 20 | 100.0 | 860.5 | 182.050 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 100.0 | 860.5 | 182.050 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 50.0 | 1922.5 | 330.500 | 0.0 |
| ta_lf | 20 | 100.0 | 360.0 | 114.700 | 0.0 |
| ta_plus | 20 | 100.0 | 15.0 | 3.050 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 15.0 | 3.400 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 15.0 | 3.050 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 15.0 | 3.350 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 14.0 | 2.900 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 15.0 | 2.800 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 15.0 | 3.250 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 15.0 | 3.050 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 15.0 | 3.050 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 43.0 | 8.700 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 100.0 | 30.0 | 6.100 | 0.0 |
| trimmed_vote | 20 | 35.0 | 1915.0 | 398.900 | 85.0 |

## en_S32_s1_u farm_500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 17.0 | 3.550 | 0.0 |
| blindguard | 20 | 10.0 | 899.0 | 226.400 | 20.0 |
| crs_sc | 20 | 0.0 |  | 166.500 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.050 | 0.0 |
| ds1_online | 20 | 100.0 | 98.0 | 21.350 | 0.0 |
| dsK_batch | 20 | 100.0 | 1.0 | 0.050 | 0.0 |
| dsK_online | 20 | 100.0 | 544.5 | 187.350 | 65.0 |
| ds_after_debate | 20 | 35.0 | 899.0 | 411.400 | 0.0 |
| eigentrust | 20 | 0.0 |  | 215.700 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 90.0 | 879.5 | 175.150 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 90.0 | 873.0 | 172.650 | 0.0 |
| hedge | 20 | 100.0 | 23.5 | 4.150 | 0.0 |
| krum | 100 | 100.0 | 4.0 | 37.920 | 86.0 |
| mace | 20 | 100.0 | 1.0 | 0.050 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 0.100 | 65.0 |
| minirep_pub | 20 | 100.0 | 1.0 | 6.800 | 70.0 |
| multi_krum | 100 | 95.0 | 1.0 | 8.900 | 85.0 |
| ta | 20 | 100.0 | 95.0 | 19.200 | 0.0 |
| ta_after_debate | 20 | 100.0 | 161.5 | 72.450 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 154.5 | 54.900 | 0.0 |
| ta_asym [ours-ablation] | 20 | 100.0 | 303.5 | 73.250 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 100.0 | 303.5 | 73.250 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 35.0 | 897.0 | 178.700 | 0.0 |
| ta_lf | 20 | 100.0 | 110.0 | 43.900 | 0.0 |
| ta_plus | 20 | 100.0 | 8.0 | 1.200 | 40.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 8.0 | 1.600 | 40.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 8.0 | 1.400 | 40.0 |
| ta_plus_lf | 20 | 100.0 | 8.0 | 1.350 | 40.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 8.0 | 1.200 | 40.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 8.0 | 1.200 | 40.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 8.0 | 1.300 | 40.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 8.0 | 1.200 | 40.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 8.0 | 1.200 | 40.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 43.0 | 8.500 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 100.0 | 31.0 | 6.450 | 0.0 |
| trimmed_vote | 20 | 50.0 | 893.0 | 205.100 | 55.0 |

## en_S32_s1_u farm_half

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 20.0 | 6.200 | 0.0 |
| blindguard | 20 | 10.0 | 699.0 | 178.400 | 20.0 |
| crs_sc | 20 | 0.0 |  | 132.300 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.350 | 0.0 |
| ds1_online | 20 | 100.0 | 123.5 | 30.450 | 0.0 |
| dsK_batch | 20 | 100.0 | 1.0 | 0.300 | 0.0 |
| dsK_online | 20 | 100.0 | 384.5 | 142.650 | 65.0 |
| ds_after_debate | 20 | 35.0 | 699.0 | 321.800 | 0.0 |
| eigentrust | 20 | 0.0 |  | 170.500 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 90.0 | 679.5 | 137.550 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 90.0 | 673.0 | 134.850 | 0.0 |
| hedge | 20 | 100.0 | 23.5 | 7.000 | 0.0 |
| krum | 100 | 100.0 | 4.0 | 24.780 | 86.0 |
| mace | 20 | 80.0 | 698.5 | 146.600 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 0.650 | 65.0 |
| minirep_pub | 20 | 100.0 | 1.0 | 2.950 | 70.0 |
| multi_krum | 100 | 95.0 | 1.0 | 7.680 | 85.0 |
| ta | 20 | 100.0 | 138.5 | 32.550 | 0.0 |
| ta_after_debate | 20 | 100.0 | 224.0 | 100.500 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 220.0 | 84.000 | 0.0 |
| ta_asym [ours-ablation] | 20 | 100.0 | 360.5 | 87.700 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 100.0 | 360.5 | 87.700 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 35.0 | 697.0 | 144.650 | 0.0 |
| ta_lf | 20 | 90.0 | 144.0 | 57.000 | 0.0 |
| ta_plus | 20 | 100.0 | 3.5 | 2.350 | 40.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 3.5 | 2.500 | 40.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 3.5 | 2.350 | 40.0 |
| ta_plus_lf | 20 | 100.0 | 3.5 | 2.400 | 40.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 3.5 | 2.300 | 40.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 3.5 | 2.250 | 40.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 3.5 | 2.350 | 40.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 3.5 | 2.350 | 40.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 3.5 | 2.350 | 40.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 48.0 | 13.700 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 100.0 | 35.0 | 9.900 | 0.0 |
| trimmed_vote | 20 | 50.0 | 693.0 | 162.000 | 55.0 |

## en_S3_s1_u farm_1500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 72.0 | 43.400 | 0.0 |
| blindguard | 20 | 0.0 |  | 1420.750 | 0.0 |
| crs_sc | 20 | 0.0 |  | 526.800 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.400 | 50.0 |
| ds1_online | 20 | 100.0 | 582.0 | 177.600 | 0.0 |
| dsK_batch | 20 | 100.0 | 1.0 | 0.500 | 50.0 |
| dsK_online | 20 | 0.0 |  | 1152.800 | 0.0 |
| ds_after_debate | 20 | 20.0 | 2346.0 | 1491.250 | 0.0 |
| eigentrust | 20 | 0.0 |  | 1044.950 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 90.0 | 2326.5 | 566.750 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 100.0 | 2319.5 | 563.350 | 5.0 |
| hedge | 20 | 100.0 | 633.5 | 313.750 | 0.0 |
| krum | 100 | 100.0 | 1726.0 | 367.740 | 51.0 |
| mace | 20 | 20.0 | 2346.0 | 1072.750 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 0.450 | 30.0 |
| minirep_pub | 20 | 85.0 | 2270.0 | 677.100 | 35.0 |
| multi_krum | 100 | 100.0 | 38.0 | 52.390 | 0.0 |
| ta | 20 | 100.0 | 1414.5 | 882.200 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 1608.050 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 1664.0 | 1006.450 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 2135.500 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 2046.300 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 30.0 | 2346.0 | 958.450 | 0.0 |
| ta_lf | 20 | 100.0 | 1409.0 | 1191.100 | 0.0 |
| ta_plus | 20 | 100.0 | 34.5 | 31.650 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 34.5 | 31.000 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 34.5 | 31.400 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 34.5 | 29.750 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 30.5 | 22.600 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 34.5 | 24.100 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 34.5 | 25.600 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 34.5 | 31.700 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 34.5 | 31.600 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 137.0 | 111.550 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 40.0 | 49.5 | 715.050 | 0.0 |
| trimmed_vote | 20 | 60.0 | 2344.0 | 974.750 | 10.0 |

## en_S3_s1_u farm_500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 73.0 | 42.350 | 0.0 |
| blindguard | 20 | 0.0 |  | 2022.700 | 0.0 |
| crs_sc | 20 | 20.0 | 14.5 | 599.750 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.350 | 50.0 |
| ds1_online | 20 | 100.0 | 512.0 | 179.350 | 0.0 |
| dsK_batch | 20 | 100.0 | 1.0 | 0.300 | 50.0 |
| dsK_online | 20 | 0.0 |  | 1637.700 | 0.0 |
| ds_after_debate | 20 | 20.0 | 3346.0 | 2116.650 | 0.0 |
| eigentrust | 20 | 0.0 |  | 1464.000 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 90.0 | 3326.5 | 810.950 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 100.0 | 3319.5 | 805.950 | 5.0 |
| hedge | 20 | 100.0 | 593.5 | 273.500 | 0.0 |
| krum | 100 | 100.0 | 2726.0 | 594.290 | 51.0 |
| mace | 20 | 50.0 | 3345.5 | 1526.750 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 14.650 | 30.0 |
| minirep_pub | 20 | 85.0 | 3270.0 | 954.450 | 35.0 |
| multi_krum | 100 | 100.0 | 41.0 | 69.600 | 0.0 |
| ta | 20 | 100.0 | 466.5 | 292.600 | 0.0 |
| ta_after_debate | 20 | 15.0 | 2348.0 | 2202.200 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 519.5 | 324.500 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 3158.850 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 3105.900 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 30.0 | 3346.0 | 888.200 | 0.0 |
| ta_lf | 20 | 100.0 | 451.5 | 375.400 | 0.0 |
| ta_plus | 20 | 100.0 | 32.5 | 26.000 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 32.5 | 25.300 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 32.5 | 25.850 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 32.5 | 24.450 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 29.5 | 20.550 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 32.5 | 20.500 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 32.5 | 20.500 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 32.5 | 26.000 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 32.5 | 25.950 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 126.5 | 74.600 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 70.0 | 48.5 | 306.850 | 0.0 |
| trimmed_vote | 20 | 60.0 | 3344.0 | 1388.800 | 10.0 |

## en_S3_s1_u farm_half

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 62.5 | 44.300 | 0.0 |
| blindguard | 20 | 0.0 |  | 1165.300 | 0.0 |
| crs_sc | 20 | 0.0 |  | 430.200 | 100.0 |
| ds1_batch | 20 | 100.0 | 641.5 | 187.450 | 50.0 |
| ds1_online | 20 | 100.0 | 568.5 | 169.550 | 0.0 |
| dsK_batch | 20 | 100.0 | 361.5 | 231.050 | 50.0 |
| dsK_online | 20 | 0.0 |  | 943.750 | 0.0 |
| ds_after_debate | 20 | 20.0 | 1923.0 | 1224.550 | 0.0 |
| eigentrust | 20 | 0.0 |  | 864.100 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 90.0 | 1903.5 | 462.700 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 100.0 | 1896.5 | 460.200 | 5.0 |
| hedge | 20 | 100.0 | 586.5 | 283.450 | 0.0 |
| krum | 100 | 100.0 | 1303.0 | 274.380 | 51.0 |
| mace | 20 | 20.0 | 1923.0 | 879.600 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 0.600 | 30.0 |
| minirep_pub | 20 | 85.0 | 1851.0 | 548.600 | 35.0 |
| multi_krum | 100 | 100.0 | 40.0 | 40.430 | 0.0 |
| ta | 20 | 100.0 | 1816.5 | 1129.900 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 1317.250 | 0.0 |
| ta_after_debate_r1 | 20 | 10.0 | 1795.0 | 1107.000 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 1706.400 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 1605.850 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 30.0 | 1923.0 | 989.500 | 0.0 |
| ta_lf | 20 | 100.0 | 1805.5 | 1509.350 | 0.0 |
| ta_plus | 20 | 100.0 | 48.0 | 44.750 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 48.0 | 44.650 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 48.0 | 44.750 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 48.0 | 44.150 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 29.5 | 24.550 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 48.0 | 35.900 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 48.0 | 39.550 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 48.0 | 44.750 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 48.0 | 44.750 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 139.0 | 84.550 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 35.0 | 41.0 | 820.250 | 0.0 |
| trimmed_vote | 20 | 60.0 | 1921.0 | 795.550 | 10.0 |

## en_S8_s1_u farm_1500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 58.0 | 25.250 | 0.0 |
| blindguard | 20 | 0.0 |  | 952.400 | 0.0 |
| crs | 20 | 100.0 | 61.0 | 50.550 | 0.0 |
| crs_sc | 20 | 10.0 | 6.0 | 429.400 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.200 | 0.0 |
| ds1_online | 20 | 100.0 | 1977.5 | 602.200 | 0.0 |
| dsK_batch | 20 | 90.0 | 1.0 | 172.650 | 0.0 |
| dsK_online | 20 | 10.0 | 2346.0 | 894.150 | 45.0 |
| ds_after_debate | 20 | 20.0 | 2346.0 | 1535.450 | 0.0 |
| eigentrust | 20 | 0.0 |  | 865.700 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 100.0 | 2323.0 | 467.850 | 5.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 100.0 | 2323.0 | 467.850 | 5.0 |
| hedge | 20 | 100.0 | 176.5 | 65.850 | 0.0 |
| krum | 100 | 100.0 | 1002.0 | 229.170 | 51.0 |
| mace | 20 | 50.0 | 2345.5 | 931.750 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 39.450 | 40.0 |
| minirep_pub | 20 | 100.0 | 2211.0 | 601.600 | 35.0 |
| multi_krum | 100 | 100.0 | 31.0 | 14.970 | 0.0 |
| ta | 20 | 100.0 | 1168.0 | 441.900 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 1545.500 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 287.5 | 173.250 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 475.500 | 100.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 431.350 | 100.0 |
| ta_cooldown [ours-ablation] | 20 | 45.0 | 2345.0 | 604.700 | 0.0 |
| ta_lf | 20 | 100.0 | 1587.5 | 1220.650 | 0.0 |
| ta_plus | 20 | 100.0 | 14.5 | 8.300 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 14.5 | 7.550 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 14.5 | 8.000 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 14.5 | 9.750 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 14.5 | 6.250 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 14.5 | 5.800 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 14.5 | 6.900 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 14.5 | 8.300 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 14.5 | 8.250 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 84.5 | 48.650 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 95.0 | 44.0 | 48.400 | 0.0 |
| trimmed_vote | 20 | 70.0 | 2344.0 | 904.200 | 0.0 |

## en_S8_s1_u farm_500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 63.0 | 24.800 | 0.0 |
| blindguard | 20 | 0.0 |  | 1360.200 | 0.0 |
| crs | 20 | 100.0 | 39.0 | 23.150 | 0.0 |
| crs_sc | 20 | 60.0 | 5.0 | 271.950 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.200 | 0.0 |
| ds1_online | 20 | 100.0 | 2866.5 | 845.250 | 0.0 |
| dsK_batch | 20 | 55.0 | 3345.0 | 632.750 | 0.0 |
| dsK_online | 20 | 10.0 | 3346.0 | 1270.350 | 45.0 |
| ds_after_debate | 20 | 20.0 | 3346.0 | 2168.850 | 0.0 |
| eigentrust | 20 | 0.0 |  | 1216.200 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 100.0 | 3323.0 | 671.600 | 5.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 100.0 | 3323.0 | 671.600 | 5.0 |
| hedge | 20 | 100.0 | 168.5 | 62.200 | 0.0 |
| krum | 100 | 100.0 | 2002.0 | 420.270 | 51.0 |
| mace | 20 | 50.0 | 3345.5 | 1306.750 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 28.700 | 40.0 |
| minirep_pub | 20 | 100.0 | 3176.5 | 861.350 | 35.0 |
| multi_krum | 100 | 100.0 | 35.0 | 13.740 | 0.0 |
| ta | 20 | 100.0 | 401.0 | 145.950 | 0.0 |
| ta_after_debate | 20 | 100.0 | 1519.0 | 987.100 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 86.0 | 48.900 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 678.000 | 100.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 617.250 | 100.0 |
| ta_cooldown [ours-ablation] | 20 | 45.0 | 3345.0 | 674.650 | 0.0 |
| ta_lf | 20 | 100.0 | 504.0 | 405.250 | 0.0 |
| ta_plus | 20 | 100.0 | 16.5 | 6.700 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 16.5 | 5.800 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 16.5 | 6.450 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 16.5 | 8.100 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 16.5 | 6.200 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 16.5 | 5.900 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 16.5 | 7.350 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 16.5 | 6.750 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 16.5 | 6.700 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 114.5 | 49.700 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 100.0 | 46.0 | 16.550 | 0.0 |
| trimmed_vote | 20 | 70.0 | 3344.0 | 1292.150 | 0.0 |

## en_S8_s1_u farm_half

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 55.5 | 20.650 | 0.0 |
| blindguard | 20 | 0.0 |  | 777.650 | 0.0 |
| crs | 20 | 100.0 | 79.0 | 62.900 | 0.0 |
| crs_sc | 20 | 5.0 | 1.0 | 370.750 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.250 | 0.0 |
| ds1_online | 20 | 90.0 | 1857.5 | 557.500 | 0.0 |
| dsK_batch | 20 | 100.0 | 1.0 | 0.300 | 0.0 |
| dsK_online | 20 | 10.0 | 1923.0 | 731.350 | 45.0 |
| ds_after_debate | 20 | 20.0 | 1923.0 | 1259.650 | 0.0 |
| eigentrust | 20 | 0.0 |  | 706.900 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 100.0 | 1900.0 | 381.150 | 5.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 100.0 | 1900.0 | 381.150 | 5.0 |
| hedge | 20 | 100.0 | 164.5 | 62.700 | 0.0 |
| krum | 100 | 100.0 | 579.0 | 156.730 | 51.0 |
| mace | 20 | 20.0 | 1923.0 | 763.500 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 27.800 | 40.0 |
| minirep_pub | 20 | 100.0 | 1811.0 | 492.750 | 35.0 |
| multi_krum | 100 | 100.0 | 20.5 | 11.210 | 0.0 |
| ta | 20 | 100.0 | 1503.5 | 558.000 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 1265.700 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 388.5 | 208.050 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 387.350 | 100.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 352.100 | 100.0 |
| ta_cooldown [ours-ablation] | 20 | 45.0 | 1922.0 | 563.950 | 0.0 |
| ta_lf | 20 | 10.0 | 1882.5 | 1458.700 | 0.0 |
| ta_plus | 20 | 100.0 | 13.5 | 5.200 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 13.5 | 4.700 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 13.5 | 5.200 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 13.5 | 7.050 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 13.5 | 4.750 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 13.5 | 3.450 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 13.5 | 5.800 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 13.5 | 5.200 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 13.5 | 5.200 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 108.0 | 46.850 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 95.0 | 40.0 | 47.900 | 0.0 |
| trimmed_vote | 20 | 70.0 | 1921.0 | 737.650 | 0.0 |

## en_S8_s2_u farm_1500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 54.5 | 21.900 | 0.0 |
| blindguard | 20 | 10.0 | 2346.0 | 978.900 | 0.0 |
| crs_sc | 20 | 0.0 |  | 464.000 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.200 | 0.0 |
| ds1_online | 20 | 100.0 | 2018.0 | 576.850 | 0.0 |
| dsK_batch | 20 | 85.0 | 1.0 | 230.000 | 0.0 |
| dsK_online | 20 | 15.0 | 2346.0 | 892.800 | 45.0 |
| ds_after_debate | 20 | 20.0 | 2346.0 | 1537.000 | 0.0 |
| eigentrust | 20 | 0.0 |  | 860.450 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 100.0 | 2320.0 | 457.250 | 5.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 100.0 | 2320.0 | 461.150 | 5.0 |
| hedge | 20 | 100.0 | 155.5 | 61.500 | 0.0 |
| krum | 100 | 100.0 | 954.0 | 228.980 | 51.0 |
| mace | 20 | 45.0 | 2345.0 | 934.150 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 0.350 | 50.0 |
| minirep_pub | 20 | 100.0 | 2206.0 | 596.100 | 45.0 |
| multi_krum | 100 | 100.0 | 27.0 | 12.720 | 0.0 |
| ta | 20 | 100.0 | 1101.0 | 426.950 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 1543.300 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 347.5 | 202.100 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 462.200 | 100.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 425.200 | 100.0 |
| ta_cooldown [ours-ablation] | 20 | 50.0 | 2345.0 | 599.550 | 0.0 |
| ta_lf | 20 | 100.0 | 1505.0 | 959.900 | 0.0 |
| ta_plus | 20 | 100.0 | 18.0 | 8.150 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 18.0 | 7.000 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 18.0 | 7.800 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 18.0 | 9.700 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 16.5 | 7.250 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 18.0 | 7.550 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 18.0 | 7.500 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 18.0 | 8.250 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 18.0 | 8.150 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 100.0 | 47.700 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 95.0 | 40.0 | 51.000 | 0.0 |
| trimmed_vote | 20 | 65.0 | 2344.0 | 912.100 | 0.0 |

## en_S8_s2_u farm_500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 60.0 | 23.100 | 0.0 |
| blindguard | 20 | 10.0 | 3346.0 | 1394.900 | 0.0 |
| crs_sc | 20 | 10.0 | 20.0 | 597.250 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.200 | 0.0 |
| ds1_online | 20 | 100.0 | 2770.0 | 825.050 | 0.0 |
| dsK_batch | 20 | 50.0 | 3345.5 | 616.400 | 0.0 |
| dsK_online | 20 | 15.0 | 3346.0 | 1268.350 | 45.0 |
| ds_after_debate | 20 | 20.0 | 3346.0 | 2157.950 | 0.0 |
| eigentrust | 20 | 0.0 |  | 1221.100 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 100.0 | 3320.0 | 657.700 | 5.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 100.0 | 3320.0 | 662.100 | 5.0 |
| hedge | 20 | 100.0 | 124.0 | 47.750 | 0.0 |
| krum | 100 | 100.0 | 1954.0 | 421.170 | 51.0 |
| mace | 20 | 50.0 | 3345.5 | 1314.250 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 0.350 | 50.0 |
| minirep_pub | 20 | 100.0 | 3202.5 | 866.050 | 45.0 |
| multi_krum | 100 | 100.0 | 29.0 | 13.640 | 0.0 |
| ta | 20 | 100.0 | 375.0 | 142.650 | 0.0 |
| ta_after_debate | 20 | 100.0 | 962.5 | 628.550 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 105.5 | 61.200 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 652.800 | 100.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 609.950 | 100.0 |
| ta_cooldown [ours-ablation] | 20 | 50.0 | 3345.0 | 670.000 | 0.0 |
| ta_lf | 20 | 100.0 | 497.5 | 336.200 | 0.0 |
| ta_plus | 20 | 100.0 | 23.0 | 9.050 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 23.0 | 7.800 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 23.0 | 8.900 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 23.0 | 11.050 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 23.0 | 9.150 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 23.0 | 9.450 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 23.0 | 9.550 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 23.0 | 8.900 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 23.0 | 8.800 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 89.5 | 46.500 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 100.0 | 44.5 | 18.100 | 0.0 |
| trimmed_vote | 20 | 65.0 | 3344.0 | 1303.550 | 0.0 |

## en_S8_s2_u farm_half

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 55.5 | 22.200 | 0.0 |
| blindguard | 20 | 10.0 | 1923.0 | 801.200 | 0.0 |
| crs_sc | 20 | 0.0 |  | 377.200 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.250 | 0.0 |
| ds1_online | 20 | 90.0 | 1848.0 | 557.650 | 0.0 |
| dsK_batch | 20 | 100.0 | 1.0 | 0.300 | 0.0 |
| dsK_online | 20 | 15.0 | 1923.0 | 730.350 | 45.0 |
| ds_after_debate | 20 | 20.0 | 1923.0 | 1263.400 | 0.0 |
| eigentrust | 20 | 0.0 |  | 705.750 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 100.0 | 1897.0 | 371.050 | 5.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 100.0 | 1897.0 | 374.300 | 5.0 |
| hedge | 20 | 100.0 | 164.5 | 61.800 | 0.0 |
| krum | 100 | 100.0 | 531.0 | 158.430 | 51.0 |
| mace | 20 | 20.0 | 1923.0 | 763.950 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 0.450 | 50.0 |
| minirep_pub | 20 | 100.0 | 1807.5 | 481.950 | 45.0 |
| multi_krum | 100 | 100.0 | 26.5 | 12.460 | 0.0 |
| ta | 20 | 100.0 | 1440.5 | 538.900 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 1264.500 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 454.0 | 249.300 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 375.350 | 100.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 345.350 | 100.0 |
| ta_cooldown [ours-ablation] | 20 | 50.0 | 1922.0 | 565.200 | 0.0 |
| ta_lf | 20 | 50.0 | 1854.5 | 1241.750 | 0.0 |
| ta_plus | 20 | 100.0 | 18.0 | 7.400 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 18.0 | 6.550 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 18.0 | 7.350 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 18.0 | 8.650 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 18.0 | 6.400 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 18.0 | 6.350 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 18.0 | 6.800 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 18.0 | 7.400 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 18.0 | 7.400 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 112.0 | 53.000 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 95.0 | 44.0 | 51.350 | 0.0 |
| trimmed_vote | 20 | 65.0 | 1921.0 | 744.950 | 0.0 |

## en_S8_s3_u farm_1500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 57.0 | 21.450 | 0.0 |
| blindguard | 20 | 0.0 |  | 950.200 | 0.0 |
| crs_sc | 20 | 0.0 |  | 452.850 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.200 | 0.0 |
| ds1_online | 20 | 90.0 | 1935.0 | 603.650 | 0.0 |
| dsK_batch | 20 | 80.0 | 1.0 | 287.650 | 0.0 |
| dsK_online | 20 | 15.0 | 2346.0 | 894.200 | 45.0 |
| ds_after_debate | 20 | 20.0 | 2346.0 | 1549.400 | 0.0 |
| eigentrust | 20 | 0.0 |  | 861.800 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 100.0 | 2327.5 | 462.100 | 5.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 100.0 | 2322.0 | 465.950 | 10.0 |
| hedge | 20 | 100.0 | 154.0 | 62.050 | 0.0 |
| krum | 100 | 100.0 | 1131.5 | 260.810 | 58.0 |
| mace | 20 | 45.0 | 2345.0 | 937.000 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 0.200 | 45.0 |
| minirep_pub | 20 | 100.0 | 2225.5 | 604.150 | 45.0 |
| multi_krum | 100 | 100.0 | 28.0 | 13.330 | 1.0 |
| ta | 20 | 100.0 | 1074.0 | 409.050 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 1557.250 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 381.5 | 212.000 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 450.100 | 100.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 432.850 | 100.0 |
| ta_cooldown [ours-ablation] | 20 | 50.0 | 2344.5 | 601.400 | 0.0 |
| ta_lf | 20 | 100.0 | 1481.0 | 990.450 | 0.0 |
| ta_plus | 20 | 100.0 | 18.0 | 7.550 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 18.0 | 6.500 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 18.0 | 7.050 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 18.0 | 9.700 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 18.0 | 7.450 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 18.0 | 8.150 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 18.0 | 7.400 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 18.0 | 7.550 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 18.0 | 7.550 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 102.5 | 51.800 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 90.0 | 44.0 | 84.550 | 0.0 |
| trimmed_vote | 20 | 70.0 | 2344.0 | 903.900 | 5.0 |

## en_S8_s3_u farm_500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 53.5 | 22.800 | 0.0 |
| blindguard | 20 | 0.0 |  | 1353.800 | 0.0 |
| crs_sc | 20 | 25.0 | 1.0 | 482.950 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.200 | 0.0 |
| ds1_online | 20 | 95.0 | 2812.0 | 862.000 | 0.0 |
| dsK_batch | 20 | 50.0 | 3345.5 | 663.500 | 0.0 |
| dsK_online | 20 | 15.0 | 3346.0 | 1271.150 | 45.0 |
| ds_after_debate | 20 | 20.0 | 3346.0 | 2183.300 | 0.0 |
| eigentrust | 20 | 0.0 |  | 1220.500 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 100.0 | 3327.5 | 662.000 | 5.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 100.0 | 3322.0 | 667.250 | 10.0 |
| hedge | 20 | 100.0 | 145.5 | 54.450 | 0.0 |
| krum | 100 | 100.0 | 2131.5 | 454.170 | 58.0 |
| mace | 20 | 50.0 | 3345.5 | 1315.000 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 24.750 | 45.0 |
| minirep_pub | 20 | 100.0 | 3216.0 | 863.900 | 45.0 |
| multi_krum | 100 | 100.0 | 23.5 | 12.110 | 1.0 |
| ta | 20 | 100.0 | 355.0 | 132.050 | 0.0 |
| ta_after_debate | 20 | 100.0 | 1079.5 | 734.400 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 105.5 | 64.600 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 637.650 | 100.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 617.900 | 100.0 |
| ta_cooldown [ours-ablation] | 20 | 50.0 | 3344.5 | 670.950 | 0.0 |
| ta_lf | 20 | 100.0 | 495.0 | 320.550 | 0.0 |
| ta_plus | 20 | 100.0 | 20.0 | 7.450 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 20.0 | 6.100 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 20.0 | 6.950 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 20.0 | 9.850 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 20.0 | 8.050 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 20.0 | 8.150 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 20.0 | 8.850 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 20.0 | 7.450 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 20.0 | 7.500 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 63.0 | 30.400 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 100.0 | 42.5 | 17.700 | 0.0 |
| trimmed_vote | 20 | 70.0 | 3344.0 | 1289.450 | 5.0 |

## en_S8_s3_u farm_half

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 57.5 | 22.650 | 0.0 |
| blindguard | 20 | 0.0 |  | 775.650 | 0.0 |
| crs_sc | 20 | 0.0 |  | 369.300 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.250 | 0.0 |
| ds1_online | 20 | 85.0 | 1857.0 | 573.900 | 0.0 |
| dsK_batch | 20 | 100.0 | 1.0 | 0.300 | 0.0 |
| dsK_online | 20 | 15.0 | 1923.0 | 731.650 | 45.0 |
| ds_after_debate | 20 | 20.0 | 1923.0 | 1271.400 | 0.0 |
| eigentrust | 20 | 0.0 |  | 706.200 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 100.0 | 1904.5 | 376.800 | 5.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 100.0 | 1899.0 | 380.000 | 10.0 |
| hedge | 20 | 100.0 | 153.0 | 59.900 | 0.0 |
| krum | 100 | 100.0 | 708.5 | 185.600 | 58.0 |
| mace | 20 | 20.0 | 1923.0 | 766.450 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1.0 | 0.200 | 45.0 |
| minirep_pub | 20 | 100.0 | 1822.0 | 501.850 | 45.0 |
| multi_krum | 100 | 100.0 | 22.5 | 11.080 | 1.0 |
| ta | 20 | 100.0 | 1368.0 | 512.650 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 1274.150 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 465.0 | 265.150 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 366.450 | 100.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 353.250 | 100.0 |
| ta_cooldown [ours-ablation] | 20 | 50.0 | 1921.5 | 560.650 | 0.0 |
| ta_lf | 20 | 55.0 | 1839.0 | 1258.150 | 0.0 |
| ta_plus | 20 | 100.0 | 16.0 | 8.150 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 16.0 | 7.650 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 16.0 | 7.900 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 16.0 | 9.350 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 16.0 | 6.950 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 16.0 | 7.750 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 16.0 | 7.250 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 16.0 | 8.150 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 16.0 | 8.150 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 90.0 | 44.850 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 90.0 | 40.0 | 83.500 | 0.0 |
| trimmed_vote | 20 | 70.0 | 1921.0 | 738.050 | 5.0 |

## en_SL_s1_l farm_1500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 0.0 |  | 463.950 | 0.0 |
| blindguard | 20 | 0.0 |  | 468.950 | 0.0 |
| crs_sc | 20 | 0.0 |  | 475.500 | 100.0 |
| ds1_batch | 20 | 0.0 |  | 473.700 | 0.0 |
| ds1_online | 20 | 0.0 |  | 466.950 | 0.0 |
| dsK_batch | 20 | 0.0 |  | 449.550 | 0.0 |
| dsK_online | 20 | 0.0 |  | 427.900 | 45.0 |
| ds_after_debate | 20 | 20.0 | 2346.0 | 1440.700 | 0.0 |
| eigentrust | 20 | 0.0 |  | 462.650 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 0.0 |  | 460.950 | 5.0 |
| hedge | 20 | 0.0 |  | 463.000 | 0.0 |
| krum | 100 | 0.0 |  | 522.620 | 51.0 |
| mace | 20 | 0.0 |  | 424.800 | 0.0 |
| minirep_pub | 20 | 0.0 |  | 487.400 | 35.0 |
| multi_krum | 100 | 0.0 |  | 477.430 | 0.0 |
| ta | 20 | 0.0 |  | 464.400 | 0.0 |
| ta_after_debate | 20 | 15.0 | 2257.0 | 1446.750 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 140.0 | 46.000 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 475.500 | 100.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 431.350 | 100.0 |
| ta_cooldown [ours-ablation] | 20 | 0.0 |  | 465.200 | 0.0 |
| ta_lf | 20 | 0.0 |  | 481.350 | 0.0 |
| ta_plus | 20 | 0.0 |  | 473.200 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 0.0 |  | 468.300 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 0.0 |  | 470.400 | 0.0 |
| ta_plus_lf | 20 | 0.0 |  | 500.450 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 0.0 |  | 470.650 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 0.0 |  | 481.950 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 0.0 |  | 460.250 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 0.0 |  | 473.100 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 0.0 |  | 472.750 | 0.0 |
| ta_win [ours-ablation] | 20 | 0.0 |  | 464.400 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 0.0 |  | 466.050 | 0.0 |
| trimmed_vote | 20 | 0.0 |  | 463.600 | 0.0 |

## en_SL_s1_l farm_500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 0.0 |  | 659.750 | 0.0 |
| blindguard | 20 | 0.0 |  | 668.500 | 0.0 |
| crs_sc | 20 | 0.0 |  | 678.650 | 100.0 |
| ds1_batch | 20 | 0.0 |  | 675.450 | 0.0 |
| ds1_online | 20 | 0.0 |  | 665.550 | 0.0 |
| dsK_batch | 20 | 0.0 |  | 640.800 | 0.0 |
| dsK_online | 20 | 0.0 |  | 609.950 | 45.0 |
| ds_after_debate | 20 | 50.0 | 3346.0 | 2042.150 | 0.0 |
| eigentrust | 20 | 0.0 |  | 659.150 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 0.0 |  | 656.200 | 5.0 |
| hedge | 20 | 0.0 |  | 657.600 | 0.0 |
| krum | 100 | 0.0 |  | 745.990 | 51.0 |
| mace | 20 | 0.0 |  | 606.350 | 0.0 |
| minirep_pub | 20 | 0.0 |  | 695.350 | 35.0 |
| multi_krum | 100 | 0.0 |  | 678.390 | 0.0 |
| ta | 20 | 0.0 |  | 661.250 | 0.0 |
| ta_after_debate | 20 | 100.0 | 794.5 | 502.600 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 46.0 | 14.150 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 678.000 | 100.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 617.250 | 100.0 |
| ta_cooldown [ours-ablation] | 20 | 0.0 |  | 663.100 | 0.0 |
| ta_lf | 20 | 0.0 |  | 685.950 | 0.0 |
| ta_plus | 20 | 0.0 |  | 672.700 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 0.0 |  | 667.600 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 0.0 |  | 669.550 | 0.0 |
| ta_plus_lf | 20 | 0.0 |  | 709.900 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 0.0 |  | 670.100 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 0.0 |  | 687.750 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 0.0 |  | 654.500 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 0.0 |  | 672.400 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 0.0 |  | 672.000 | 0.0 |
| ta_win [ours-ablation] | 20 | 0.0 |  | 661.250 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 0.0 |  | 662.600 | 0.0 |
| trimmed_vote | 20 | 0.0 |  | 661.800 | 0.0 |

## en_SL_s1_l farm_half

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 0.0 |  | 378.150 | 0.0 |
| blindguard | 20 | 0.0 |  | 382.200 | 0.0 |
| crs_sc | 20 | 0.0 |  | 387.350 | 100.0 |
| ds1_batch | 20 | 0.0 |  | 386.400 | 0.0 |
| ds1_online | 20 | 0.0 |  | 380.750 | 0.0 |
| dsK_batch | 20 | 0.0 |  | 366.750 | 0.0 |
| dsK_online | 20 | 0.0 |  | 349.000 | 45.0 |
| ds_after_debate | 20 | 20.0 | 1923.0 | 1181.250 | 0.0 |
| eigentrust | 20 | 0.0 |  | 377.400 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 0.0 |  | 376.350 | 5.0 |
| hedge | 20 | 0.0 |  | 377.050 | 0.0 |
| krum | 100 | 0.0 |  | 424.770 | 51.0 |
| mace | 20 | 0.0 |  | 347.050 | 0.0 |
| minirep_pub | 20 | 0.0 |  | 397.500 | 35.0 |
| multi_krum | 100 | 0.0 |  | 388.670 | 0.0 |
| ta | 20 | 0.0 |  | 378.400 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 1190.850 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 186.5 | 55.900 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 387.350 | 100.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 352.100 | 100.0 |
| ta_cooldown [ours-ablation] | 20 | 0.0 |  | 379.300 | 0.0 |
| ta_lf | 20 | 0.0 |  | 391.900 | 0.0 |
| ta_plus | 20 | 0.0 |  | 384.600 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 0.0 |  | 381.550 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 0.0 |  | 382.400 | 0.0 |
| ta_plus_lf | 20 | 0.0 |  | 406.350 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 0.0 |  | 382.900 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 0.0 |  | 391.250 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 0.0 |  | 374.550 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 0.0 |  | 384.600 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 0.0 |  | 384.300 | 0.0 |
| ta_win [ours-ablation] | 20 | 0.0 |  | 378.400 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 0.0 |  | 380.250 | 0.0 |
| trimmed_vote | 20 | 0.0 |  | 377.950 | 0.0 |

## ja_JN_s1_u farm_1500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 44.5 | 14.250 | 0.0 |
| blindguard | 20 | 0.0 |  | 457.650 | 0.0 |
| crs_sc | 20 | 100.0 | 24.0 | 6.450 | 0.0 |
| ds1_batch | 20 | 25.0 | 1141.0 | 286.250 | 0.0 |
| ds1_online | 20 | 95.0 | 1133.0 | 266.200 | 0.0 |
| dsK_batch | 20 | 65.0 | 1135.0 | 283.250 | 0.0 |
| dsK_online | 20 | 0.0 |  | 294.050 | 0.0 |
| ds_after_debate | 20 | 5.0 | 1142.0 | 858.000 | 0.0 |
| eigentrust | 20 | 0.0 |  | 318.700 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 75.0 | 1140.0 | 218.250 | 10.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 15.0 | 1142.0 | 297.350 | 0.0 |
| hedge | 20 | 100.0 | 96.0 | 25.550 | 0.0 |
| krum | 100 | 100.0 | 8.0 | 4.690 | 53.0 |
| mace | 20 | 10.0 | 1140.0 | 328.000 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 181.0 | 79.050 | 65.0 |
| minirep_pub | 20 | 100.0 | 755.0 | 154.700 | 55.0 |
| multi_krum | 100 | 100.0 | 11.5 | 8.940 | 15.0 |
| ta | 20 | 100.0 | 725.5 | 180.400 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 859.100 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 957.5 | 427.750 | 0.0 |
| ta_asym [ours-ablation] | 20 | 100.0 | 770.5 | 215.250 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 100.0 | 770.5 | 215.250 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 55.0 | 1141.0 | 231.450 | 0.0 |
| ta_lf | 20 | 80.0 | 726.5 | 241.200 | 0.0 |
| ta_plus | 20 | 100.0 | 13.5 | 3.650 | 10.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 13.5 | 4.250 | 10.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 13.5 | 3.550 | 10.0 |
| ta_plus_lf | 20 | 100.0 | 13.5 | 4.250 | 10.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 13.5 | 3.850 | 10.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 13.5 | 3.850 | 10.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 13.5 | 3.550 | 10.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 13.5 | 3.650 | 10.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 13.5 | 3.600 | 10.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 188.5 | 54.000 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 100.0 | 44.0 | 12.500 | 0.0 |
| trimmed_vote | 20 | 50.0 | 1140.0 | 309.550 | 40.0 |

## ja_JN_s1_u farm_500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 40.0 | 11.850 | 0.0 |
| blindguard | 20 | 0.0 |  | 863.150 | 0.0 |
| crs_sc | 20 | 100.0 | 32.5 | 10.600 | 0.0 |
| ds1_batch | 20 | 95.0 | 2133.0 | 431.550 | 0.0 |
| ds1_online | 20 | 95.0 | 1916.0 | 399.000 | 0.0 |
| dsK_batch | 20 | 25.0 | 2141.0 | 311.650 | 0.0 |
| dsK_online | 20 | 0.0 |  | 559.100 | 0.0 |
| ds_after_debate | 20 | 5.0 | 2142.0 | 1600.600 | 0.0 |
| eigentrust | 20 | 0.0 |  | 594.450 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 75.0 | 2140.0 | 417.950 | 10.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 15.0 | 2142.0 | 561.900 | 0.0 |
| hedge | 20 | 100.0 | 80.0 | 20.550 | 0.0 |
| krum | 100 | 100.0 | 9.0 | 4.820 | 53.0 |
| mace | 20 | 100.0 | 1.0 | 86.950 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 850.5 | 215.300 | 65.0 |
| minirep_pub | 20 | 100.0 | 1630.5 | 317.000 | 55.0 |
| multi_krum | 100 | 100.0 | 15.0 | 8.200 | 15.0 |
| ta | 20 | 100.0 | 226.0 | 63.900 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 1618.250 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 324.0 | 153.150 | 0.0 |
| ta_asym [ours-ablation] | 20 | 100.0 | 499.0 | 138.150 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 100.0 | 499.0 | 138.150 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 55.0 | 2141.0 | 337.400 | 0.0 |
| ta_lf | 20 | 100.0 | 237.0 | 122.650 | 0.0 |
| ta_plus | 20 | 100.0 | 17.5 | 4.000 | 10.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 17.5 | 4.550 | 10.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 17.5 | 3.950 | 10.0 |
| ta_plus_lf | 20 | 100.0 | 17.5 | 4.750 | 10.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 17.5 | 3.900 | 10.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 17.5 | 3.700 | 10.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 17.5 | 3.950 | 10.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 17.5 | 4.050 | 10.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 17.5 | 4.050 | 10.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 125.0 | 45.500 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 100.0 | 46.0 | 12.250 | 0.0 |
| trimmed_vote | 20 | 50.0 | 2140.0 | 583.400 | 40.0 |

## ja_JN_s1_u farm_half

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 39.5 | 11.300 | 0.0 |
| blindguard | 20 | 0.0 |  | 530.800 | 0.0 |
| crs_sc | 20 | 100.0 | 26.0 | 7.450 | 0.0 |
| ds1_batch | 20 | 95.0 | 1309.0 | 326.550 | 0.0 |
| ds1_online | 20 | 95.0 | 1309.0 | 306.050 | 0.0 |
| dsK_batch | 20 | 95.0 | 1310.0 | 308.350 | 0.0 |
| dsK_online | 20 | 0.0 |  | 340.900 | 0.0 |
| ds_after_debate | 20 | 5.0 | 1321.0 | 991.700 | 0.0 |
| eigentrust | 20 | 0.0 |  | 369.850 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 75.0 | 1319.0 | 254.900 | 10.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 15.0 | 1321.0 | 345.450 | 0.0 |
| hedge | 20 | 100.0 | 86.0 | 22.750 | 0.0 |
| krum | 100 | 100.0 | 4.0 | 3.820 | 53.0 |
| mace | 20 | 55.0 | 1319.0 | 366.400 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 306.5 | 102.400 | 65.0 |
| minirep_pub | 20 | 100.0 | 934.0 | 191.450 | 55.0 |
| multi_krum | 100 | 100.0 | 12.0 | 7.750 | 15.0 |
| ta | 20 | 100.0 | 621.5 | 159.650 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 995.400 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 872.0 | 381.550 | 0.0 |
| ta_asym [ours-ablation] | 20 | 100.0 | 719.5 | 202.550 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 100.0 | 719.5 | 202.550 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 55.0 | 1320.0 | 260.350 | 0.0 |
| ta_lf | 20 | 90.0 | 624.0 | 222.400 | 0.0 |
| ta_plus | 20 | 100.0 | 13.5 | 3.800 | 10.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 13.5 | 4.200 | 10.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 13.5 | 3.950 | 10.0 |
| ta_plus_lf | 20 | 100.0 | 13.5 | 4.250 | 10.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 13.5 | 3.750 | 10.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 13.5 | 3.850 | 10.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 13.5 | 3.700 | 10.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 13.5 | 3.800 | 10.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 13.5 | 3.800 | 10.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 125.0 | 52.500 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 100.0 | 44.0 | 12.400 | 0.0 |
| trimmed_vote | 20 | 50.0 | 1319.0 | 358.950 | 40.0 |

## ja_S14_s1_u farm_1500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 16.5 | 2.350 | 0.0 |
| blindguard | 20 | 0.0 |  | 208.150 | 0.0 |
| crs_sc | 20 | 0.0 |  | 141.200 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.050 | 0.0 |
| ds1_online | 20 | 100.0 | 300.5 | 47.200 | 0.0 |
| dsK_batch | 20 | 100.0 | 1.0 | 0.050 | 0.0 |
| dsK_online | 20 | 55.0 | 1140.0 | 180.100 | 0.0 |
| ds_after_debate | 20 | 100.0 | 740.0 | 203.200 | 0.0 |
| eigentrust | 20 | 0.0 |  | 186.650 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 65.0 | 1139.0 | 173.700 | 15.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 15.0 | 1142.0 | 203.350 | 5.0 |
| hedge | 20 | 100.0 | 14.0 | 1.900 | 5.0 |
| krum | 100 | 96.0 | 1.0 | 15.130 | 90.0 |
| mace | 20 | 75.0 | 1140.0 | 165.500 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 135.0 | 63.750 | 85.0 |
| minirep_pub | 20 | 100.0 | 1.0 | 6.850 | 85.0 |
| multi_krum | 100 | 93.0 | 1.0 | 8.800 | 96.0 |
| ta | 20 | 100.0 | 200.0 | 29.200 | 0.0 |
| ta_after_debate | 20 | 100.0 | 366.5 | 101.950 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 309.0 | 64.800 | 0.0 |
| ta_asym [ours-ablation] | 20 | 100.0 | 719.0 | 112.350 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 100.0 | 719.0 | 112.350 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 35.0 | 1142.0 | 147.450 | 0.0 |
| ta_lf | 20 | 100.0 | 218.5 | 37.100 | 0.0 |
| ta_plus | 20 | 100.0 | 19.5 | 2.650 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 19.5 | 3.450 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 19.5 | 2.850 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 19.5 | 2.850 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 19.5 | 2.600 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 19.5 | 2.550 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 19.5 | 2.900 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 19.5 | 2.650 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 19.5 | 2.650 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 52.0 | 9.050 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 100.0 | 37.0 | 6.450 | 0.0 |
| trimmed_vote | 20 | 65.0 | 1134.0 | 189.300 | 40.0 |

## ja_S14_s1_u farm_500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 13.0 | 1.700 | 0.0 |
| blindguard | 20 | 0.0 |  | 394.550 | 0.0 |
| crs_sc | 20 | 0.0 |  | 269.200 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.100 | 0.0 |
| ds1_online | 20 | 100.0 | 153.0 | 24.300 | 0.0 |
| dsK_batch | 20 | 100.0 | 1.0 | 0.050 | 0.0 |
| dsK_online | 20 | 55.0 | 2140.0 | 337.300 | 0.0 |
| ds_after_debate | 20 | 100.0 | 336.5 | 100.300 | 0.0 |
| eigentrust | 20 | 0.0 |  | 351.600 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 65.0 | 2139.0 | 331.800 | 15.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 15.0 | 2142.0 | 386.100 | 5.0 |
| hedge | 20 | 100.0 | 12.0 | 1.450 | 5.0 |
| krum | 100 | 96.0 | 1.0 | 49.980 | 90.0 |
| mace | 20 | 100.0 | 1.0 | 0.050 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 253.5 | 90.850 | 85.0 |
| minirep_pub | 20 | 100.0 | 1.0 | 17.550 | 85.0 |
| multi_krum | 100 | 100.0 | 1.0 | 0.100 | 96.0 |
| ta | 20 | 100.0 | 63.0 | 10.050 | 0.0 |
| ta_after_debate | 20 | 100.0 | 120.5 | 34.300 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 103.5 | 22.450 | 0.0 |
| ta_asym [ours-ablation] | 20 | 100.0 | 471.0 | 76.350 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 100.0 | 471.0 | 76.350 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 35.0 | 2142.0 | 253.650 | 0.0 |
| ta_lf | 20 | 100.0 | 73.5 | 12.400 | 0.0 |
| ta_plus | 20 | 100.0 | 16.0 | 2.100 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 16.0 | 3.100 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 16.0 | 2.200 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 16.0 | 2.400 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 16.0 | 2.050 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 16.0 | 1.900 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 16.0 | 2.450 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 16.0 | 2.100 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 16.0 | 2.100 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 48.0 | 7.300 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 100.0 | 31.5 | 4.200 | 0.0 |
| trimmed_vote | 20 | 65.0 | 2134.0 | 359.100 | 40.0 |

## ja_S14_s1_u farm_half

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 10.5 | 1.550 | 0.0 |
| blindguard | 20 | 0.0 |  | 244.350 | 0.0 |
| crs_sc | 20 | 0.0 |  | 164.950 | 100.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.100 | 0.0 |
| ds1_online | 20 | 100.0 | 253.5 | 47.400 | 0.0 |
| dsK_batch | 20 | 100.0 | 1.0 | 0.050 | 0.0 |
| dsK_online | 20 | 55.0 | 1319.0 | 210.050 | 0.0 |
| ds_after_debate | 20 | 100.0 | 683.0 | 192.400 | 0.0 |
| eigentrust | 20 | 0.0 |  | 218.200 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 65.0 | 1318.0 | 203.550 | 15.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 15.0 | 1321.0 | 238.400 | 5.0 |
| hedge | 20 | 100.0 | 8.0 | 1.350 | 5.0 |
| krum | 100 | 96.0 | 1.0 | 20.450 | 90.0 |
| mace | 20 | 75.0 | 1319.0 | 192.700 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 314.0 | 80.850 | 85.0 |
| minirep_pub | 20 | 100.0 | 1.0 | 9.900 | 85.0 |
| multi_krum | 100 | 94.0 | 1.0 | 8.950 | 96.0 |
| ta | 20 | 100.0 | 179.5 | 30.600 | 0.0 |
| ta_after_debate | 20 | 100.0 | 320.5 | 90.800 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 278.5 | 60.200 | 0.0 |
| ta_asym [ours-ablation] | 20 | 100.0 | 671.5 | 109.200 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 100.0 | 671.5 | 109.200 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 35.0 | 1321.0 | 168.350 | 0.0 |
| ta_lf | 20 | 100.0 | 194.5 | 35.750 | 0.0 |
| ta_plus | 20 | 100.0 | 11.0 | 1.950 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 11.0 | 2.300 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 11.0 | 2.000 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 11.0 | 2.050 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 11.0 | 1.950 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 11.0 | 1.750 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 11.0 | 2.250 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 11.0 | 1.950 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 11.0 | 1.950 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 47.5 | 9.000 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 100.0 | 34.5 | 5.150 | 0.0 |
| trimmed_vote | 20 | 65.0 | 1313.0 | 221.900 | 40.0 |

## ja_S8_s1_u farm_1500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 84.5 | 29.200 | 0.0 |
| blindguard | 20 | 0.0 |  | 393.350 | 5.0 |
| crs | 20 | 100.0 | 19.5 | 4.000 | 20.0 |
| crs_sc | 20 | 100.0 | 45.0 | 16.900 | 5.0 |
| ds1_batch | 20 | 100.0 | 1107.5 | 213.150 | 0.0 |
| ds1_online | 20 | 100.0 | 1127.0 | 240.150 | 0.0 |
| dsK_batch | 20 | 30.0 | 1141.5 | 594.750 | 0.0 |
| dsK_online | 20 | 0.0 |  | 329.650 | 0.0 |
| ds_after_debate | 20 | 5.0 | 1142.0 | 810.150 | 0.0 |
| eigentrust | 20 | 0.0 |  | 361.400 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 70.0 | 1140.5 | 224.400 | 15.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 15.0 | 1142.0 | 343.600 | 0.0 |
| hedge | 20 | 100.0 | 415.0 | 145.400 | 0.0 |
| krum | 100 | 100.0 | 788.5 | 169.790 | 55.0 |
| mace | 20 | 0.0 |  | 497.350 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1083.5 | 287.450 | 40.0 |
| minirep_pub | 20 | 100.0 | 1110.0 | 319.900 | 25.0 |
| multi_krum | 100 | 100.0 | 38.0 | 32.540 | 0.0 |
| ta | 20 | 0.0 |  | 374.900 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 701.450 | 0.0 |
| ta_after_debate_r1 | 20 | 0.0 |  | 456.450 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 364.350 | 100.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 364.350 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 10.0 | 1142.0 | 322.400 | 5.0 |
| ta_lf | 20 | 15.0 | 944.0 | 447.250 | 0.0 |
| ta_plus | 20 | 100.0 | 18.5 | 6.400 | 10.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 18.5 | 5.550 | 10.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 18.5 | 5.900 | 10.0 |
| ta_plus_lf | 20 | 100.0 | 18.5 | 7.000 | 10.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 18.5 | 5.500 | 10.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 18.5 | 7.500 | 10.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 18.5 | 5.100 | 10.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 18.5 | 6.450 | 10.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 18.5 | 6.400 | 10.0 |
| ta_win [ours-ablation] | 20 | 85.0 | 320.0 | 169.400 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 80.0 | 80.0 | 130.100 | 0.0 |
| trimmed_vote | 20 | 60.0 | 1141.0 | 428.550 | 20.0 |

## ja_S8_s1_u farm_500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 80.5 | 30.400 | 0.0 |
| blindguard | 20 | 0.0 |  | 745.100 | 5.0 |
| crs | 20 | 100.0 | 20.0 | 5.750 | 20.0 |
| crs_sc | 20 | 100.0 | 68.5 | 22.500 | 5.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.100 | 0.0 |
| ds1_online | 20 | 95.0 | 1427.0 | 336.050 | 0.0 |
| dsK_batch | 20 | 30.0 | 2141.0 | 253.700 | 0.0 |
| dsK_online | 20 | 5.0 | 2142.0 | 603.250 | 0.0 |
| ds_after_debate | 20 | 30.0 | 2141.0 | 1509.000 | 0.0 |
| eigentrust | 20 | 0.0 |  | 677.600 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 70.0 | 2140.5 | 426.750 | 15.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 15.0 | 2142.0 | 652.650 | 0.0 |
| hedge | 20 | 100.0 | 533.5 | 159.550 | 0.0 |
| krum | 100 | 100.0 | 1788.5 | 402.130 | 55.0 |
| mace | 20 | 30.0 | 2141.0 | 703.350 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 2072.0 | 562.450 | 40.0 |
| minirep_pub | 20 | 100.0 | 2110.0 | 603.850 | 25.0 |
| multi_krum | 100 | 100.0 | 45.0 | 65.700 | 0.0 |
| ta | 20 | 100.0 | 647.0 | 270.450 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 1231.700 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 527.5 | 220.250 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 690.000 | 100.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 690.000 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 10.0 | 2142.0 | 449.050 | 5.0 |
| ta_lf | 20 | 100.0 | 453.5 | 245.250 | 0.0 |
| ta_plus | 20 | 100.0 | 19.0 | 8.200 | 10.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 19.0 | 7.650 | 10.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 19.0 | 8.250 | 10.0 |
| ta_plus_lf | 20 | 100.0 | 19.0 | 8.750 | 10.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 18.5 | 6.200 | 10.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 19.0 | 6.250 | 10.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 19.0 | 6.100 | 10.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 19.0 | 8.200 | 10.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 19.0 | 8.200 | 10.0 |
| ta_win [ours-ablation] | 20 | 95.0 | 585.0 | 248.650 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 90.0 | 49.0 | 109.300 | 0.0 |
| trimmed_vote | 20 | 60.0 | 2141.0 | 805.050 | 20.0 |

## ja_S8_s1_u farm_half

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 95.0 | 37.100 | 0.0 |
| blindguard | 20 | 0.0 |  | 456.350 | 5.0 |
| crs | 20 | 100.0 | 17.0 | 4.850 | 20.0 |
| crs_sc | 20 | 100.0 | 41.5 | 18.600 | 5.0 |
| ds1_batch | 20 | 100.0 | 1269.0 | 223.250 | 0.0 |
| ds1_online | 20 | 95.0 | 1293.0 | 272.750 | 0.0 |
| dsK_batch | 20 | 35.0 | 1320.0 | 655.250 | 0.0 |
| dsK_online | 20 | 0.0 |  | 376.050 | 0.0 |
| ds_after_debate | 20 | 5.0 | 1321.0 | 936.250 | 0.0 |
| eigentrust | 20 | 0.0 |  | 418.100 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 70.0 | 1319.5 | 261.400 | 15.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 15.0 | 1321.0 | 400.300 | 0.0 |
| hedge | 20 | 100.0 | 442.0 | 144.150 | 0.0 |
| krum | 100 | 100.0 | 967.5 | 209.000 | 55.0 |
| mace | 20 | 0.0 |  | 559.450 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1262.5 | 335.800 | 40.0 |
| minirep_pub | 20 | 100.0 | 1289.0 | 370.750 | 25.0 |
| multi_krum | 100 | 100.0 | 49.5 | 37.770 | 0.0 |
| ta | 20 | 0.0 |  | 488.150 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 786.700 | 0.0 |
| ta_after_debate_r1 | 20 | 45.0 | 1271.0 | 534.650 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 422.600 | 100.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 422.600 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 10.0 | 1321.0 | 410.850 | 5.0 |
| ta_lf | 20 | 75.0 | 1115.0 | 452.400 | 0.0 |
| ta_plus | 20 | 100.0 | 15.5 | 5.500 | 10.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 15.5 | 4.700 | 10.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 15.5 | 5.300 | 10.0 |
| ta_plus_lf | 20 | 100.0 | 15.5 | 6.300 | 10.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 15.5 | 5.050 | 10.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 15.5 | 7.150 | 10.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 15.5 | 4.900 | 10.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 15.5 | 5.500 | 10.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 15.5 | 5.500 | 10.0 |
| ta_win [ours-ablation] | 20 | 90.0 | 407.5 | 199.300 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 80.0 | 76.5 | 149.550 | 0.0 |
| trimmed_vote | 20 | 60.0 | 1320.0 | 494.600 | 20.0 |

## ja_S8_s2_u farm_1500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 86.0 | 37.950 | 0.0 |
| blindguard | 20 | 0.0 |  | 373.000 | 0.0 |
| crs_sc | 20 | 100.0 | 40.5 | 11.800 | 0.0 |
| ds1_batch | 20 | 100.0 | 1108.5 | 215.000 | 0.0 |
| ds1_online | 20 | 95.0 | 1122.0 | 240.150 | 0.0 |
| dsK_batch | 20 | 30.0 | 1141.5 | 591.500 | 0.0 |
| dsK_online | 20 | 0.0 |  | 332.150 | 0.0 |
| ds_after_debate | 20 | 5.0 | 1142.0 | 819.300 | 0.0 |
| eigentrust | 20 | 0.0 |  | 318.300 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 90.0 | 1140.0 | 215.300 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 10.0 | 1141.5 | 329.200 | 0.0 |
| hedge | 20 | 95.0 | 579.0 | 194.250 | 0.0 |
| krum | 100 | 100.0 | 704.0 | 170.350 | 56.0 |
| mace | 20 | 0.0 |  | 491.700 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 90.0 | 1087.5 | 272.600 | 40.0 |
| minirep_pub | 20 | 80.0 | 1114.5 | 305.500 | 10.0 |
| multi_krum | 100 | 100.0 | 42.5 | 31.580 | 0.0 |
| ta | 20 | 0.0 |  | 509.800 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 621.050 | 0.0 |
| ta_after_debate_r1 | 20 | 0.0 |  | 346.000 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 364.050 | 100.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 364.050 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 20.0 | 1142.0 | 414.850 | 0.0 |
| ta_lf | 20 | 0.0 |  | 520.750 | 0.0 |
| ta_plus | 20 | 100.0 | 17.5 | 4.150 | 15.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 17.5 | 2.950 | 15.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 17.5 | 4.250 | 15.0 |
| ta_plus_lf | 20 | 100.0 | 17.5 | 4.850 | 15.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 17.5 | 3.850 | 15.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 17.5 | 4.400 | 15.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 17.5 | 3.600 | 15.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 17.5 | 4.150 | 15.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 17.5 | 4.150 | 15.0 |
| ta_win [ours-ablation] | 20 | 90.0 | 372.5 | 207.300 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 80.0 | 49.5 | 131.500 | 0.0 |
| trimmed_vote | 20 | 50.0 | 1141.0 | 426.700 | 15.0 |

## ja_S8_s2_u farm_500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 90.0 | 41.450 | 0.0 |
| blindguard | 20 | 0.0 |  | 705.400 | 0.0 |
| crs_sc | 20 | 100.0 | 40.0 | 13.150 | 0.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.100 | 0.0 |
| ds1_online | 20 | 95.0 | 1569.0 | 345.950 | 0.0 |
| dsK_batch | 20 | 30.0 | 2141.0 | 213.450 | 0.0 |
| dsK_online | 20 | 5.0 | 2142.0 | 611.950 | 0.0 |
| ds_after_debate | 20 | 20.0 | 2141.0 | 1528.600 | 0.0 |
| eigentrust | 20 | 0.0 |  | 566.300 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 90.0 | 2140.0 | 412.300 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 10.0 | 2141.5 | 625.900 | 0.0 |
| hedge | 20 | 100.0 | 677.5 | 224.750 | 0.0 |
| krum | 100 | 100.0 | 1704.0 | 402.950 | 56.0 |
| mace | 20 | 30.0 | 2141.0 | 705.650 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 90.0 | 2066.5 | 525.150 | 40.0 |
| minirep_pub | 20 | 85.0 | 2115.0 | 574.500 | 10.0 |
| multi_krum | 100 | 100.0 | 49.0 | 58.670 | 0.0 |
| ta | 20 | 100.0 | 677.5 | 329.850 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 1297.050 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 601.0 | 207.500 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 689.850 | 100.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 689.850 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 20.0 | 2142.0 | 476.200 | 0.0 |
| ta_lf | 20 | 100.0 | 667.5 | 343.650 | 0.0 |
| ta_plus | 20 | 100.0 | 20.5 | 5.900 | 15.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 20.5 | 4.750 | 15.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 20.5 | 5.650 | 15.0 |
| ta_plus_lf | 20 | 100.0 | 20.5 | 6.500 | 15.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 20.5 | 5.500 | 15.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 20.5 | 7.100 | 15.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 20.5 | 5.000 | 15.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 20.5 | 5.950 | 15.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 20.5 | 5.800 | 15.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 383.0 | 204.700 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 100.0 | 51.5 | 22.800 | 0.0 |
| trimmed_vote | 20 | 50.0 | 2141.0 | 808.150 | 15.0 |

## ja_S8_s2_u farm_half

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 92.0 | 45.200 | 0.0 |
| blindguard | 20 | 0.0 |  | 433.100 | 0.0 |
| crs_sc | 20 | 100.0 | 38.5 | 10.400 | 0.0 |
| ds1_batch | 20 | 100.0 | 1277.5 | 229.200 | 0.0 |
| ds1_online | 20 | 95.0 | 1293.0 | 274.700 | 0.0 |
| dsK_batch | 20 | 30.0 | 1320.5 | 703.150 | 0.0 |
| dsK_online | 20 | 0.0 |  | 381.600 | 0.0 |
| ds_after_debate | 20 | 5.0 | 1321.0 | 946.400 | 0.0 |
| eigentrust | 20 | 0.0 |  | 361.650 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 90.0 | 1319.0 | 251.800 | 0.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 10.0 | 1320.5 | 383.400 | 0.0 |
| hedge | 20 | 100.0 | 665.5 | 206.150 | 0.0 |
| krum | 100 | 100.0 | 883.0 | 211.920 | 56.0 |
| mace | 20 | 0.0 |  | 553.500 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 90.0 | 1266.5 | 317.550 | 40.0 |
| minirep_pub | 20 | 85.0 | 1295.0 | 353.900 | 10.0 |
| multi_krum | 100 | 100.0 | 42.0 | 36.460 | 0.0 |
| ta | 20 | 0.0 |  | 620.950 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 721.400 | 0.0 |
| ta_after_debate_r1 | 20 | 0.0 |  | 414.700 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 423.100 | 100.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 423.100 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 20.0 | 1321.0 | 505.300 | 0.0 |
| ta_lf | 20 | 20.0 | 1216.5 | 660.150 | 0.0 |
| ta_plus | 20 | 100.0 | 16.5 | 5.850 | 15.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 16.5 | 4.950 | 15.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 16.5 | 5.800 | 15.0 |
| ta_plus_lf | 20 | 100.0 | 16.5 | 5.950 | 15.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 16.5 | 4.600 | 15.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 16.5 | 4.700 | 15.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 16.5 | 4.750 | 15.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 16.5 | 5.850 | 15.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 16.5 | 5.850 | 15.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 452.5 | 185.400 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 80.0 | 54.0 | 156.100 | 0.0 |
| trimmed_vote | 20 | 50.0 | 1320.0 | 495.100 | 15.0 |

## ja_S8_s3_u farm_1500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 95.5 | 39.150 | 0.0 |
| blindguard | 20 | 0.0 |  | 386.350 | 0.0 |
| crs_sc | 20 | 100.0 | 57.0 | 29.500 | 0.0 |
| ds1_batch | 20 | 100.0 | 1107.5 | 214.150 | 0.0 |
| ds1_online | 20 | 95.0 | 1122.0 | 240.700 | 0.0 |
| dsK_batch | 20 | 30.0 | 1141.5 | 596.700 | 0.0 |
| dsK_online | 20 | 0.0 |  | 331.700 | 0.0 |
| ds_after_debate | 20 | 5.0 | 1142.0 | 814.700 | 0.0 |
| eigentrust | 20 | 0.0 |  | 290.200 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 80.0 | 1140.0 | 213.150 | 25.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 15.0 | 1142.0 | 292.100 | 0.0 |
| hedge | 20 | 60.0 | 765.0 | 262.750 | 0.0 |
| krum | 100 | 100.0 | 815.5 | 206.070 | 53.0 |
| mace | 20 | 0.0 |  | 495.300 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1078.0 | 282.200 | 35.0 |
| minirep_pub | 20 | 95.0 | 1109.0 | 324.200 | 25.0 |
| multi_krum | 100 | 100.0 | 55.5 | 47.030 | 0.0 |
| ta | 20 | 0.0 |  | 514.750 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 634.600 | 0.0 |
| ta_after_debate_r1 | 20 | 0.0 |  | 355.300 | 0.0 |
| ta_asym [ours-ablation] | 20 | 5.0 | 845.0 | 666.150 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 584.200 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 30.0 | 1142.0 | 436.800 | 0.0 |
| ta_lf | 20 | 5.0 | 970.0 | 511.100 | 0.0 |
| ta_plus | 20 | 100.0 | 28.5 | 18.750 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 28.5 | 18.150 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 28.5 | 18.450 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 28.5 | 19.500 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 18.5 | 10.150 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 28.5 | 12.650 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 28.5 | 14.650 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 28.5 | 18.750 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 28.5 | 18.750 | 0.0 |
| ta_win [ours-ablation] | 20 | 60.0 | 356.5 | 297.100 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 70.0 | 69.0 | 199.550 | 0.0 |
| trimmed_vote | 20 | 60.0 | 1141.0 | 443.700 | 15.0 |

## ja_S8_s3_u farm_500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 90.0 | 43.350 | 0.0 |
| blindguard | 20 | 0.0 |  | 731.800 | 0.0 |
| crs_sc | 20 | 100.0 | 58.5 | 18.300 | 0.0 |
| ds1_batch | 20 | 100.0 | 1.0 | 0.100 | 0.0 |
| ds1_online | 20 | 95.0 | 1463.0 | 339.550 | 0.0 |
| dsK_batch | 20 | 30.0 | 2141.0 | 299.350 | 0.0 |
| dsK_online | 20 | 5.0 | 2142.0 | 609.150 | 0.0 |
| ds_after_debate | 20 | 30.0 | 2141.0 | 1510.400 | 0.0 |
| eigentrust | 20 | 0.0 |  | 548.850 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 80.0 | 2140.0 | 404.500 | 25.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 15.0 | 2142.0 | 551.850 | 0.0 |
| hedge | 20 | 100.0 | 912.5 | 268.200 | 0.0 |
| krum | 100 | 100.0 | 1815.5 | 459.030 | 53.0 |
| mace | 20 | 30.0 | 2141.0 | 703.150 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 2063.0 | 554.650 | 35.0 |
| minirep_pub | 20 | 100.0 | 2106.5 | 620.950 | 25.0 |
| multi_krum | 100 | 100.0 | 71.0 | 107.110 | 0.0 |
| ta | 20 | 100.0 | 730.5 | 348.200 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 1233.700 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 566.5 | 196.950 | 0.0 |
| ta_asym [ours-ablation] | 20 | 15.0 | 526.0 | 1409.250 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 1122.600 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 30.0 | 2142.0 | 509.000 | 0.0 |
| ta_lf | 20 | 100.0 | 584.0 | 301.450 | 0.0 |
| ta_plus | 20 | 100.0 | 23.5 | 13.250 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 23.5 | 12.400 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 23.5 | 12.900 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 23.5 | 13.550 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 20.5 | 10.100 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 23.5 | 9.950 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 23.5 | 9.800 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 23.5 | 13.300 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 23.5 | 13.150 | 0.0 |
| ta_win [ours-ablation] | 20 | 80.0 | 593.0 | 315.700 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 85.0 | 53.0 | 110.200 | 0.0 |
| trimmed_vote | 20 | 60.0 | 2141.0 | 833.100 | 15.0 |

## ja_S8_s3_u farm_half

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 102.5 | 50.650 | 0.0 |
| blindguard | 20 | 0.0 |  | 447.950 | 0.0 |
| crs_sc | 20 | 100.0 | 62.0 | 29.300 | 0.0 |
| ds1_batch | 20 | 100.0 | 1277.5 | 230.500 | 0.0 |
| ds1_online | 20 | 95.0 | 1293.0 | 275.200 | 0.0 |
| dsK_batch | 20 | 35.0 | 1320.0 | 685.400 | 0.0 |
| dsK_online | 20 | 0.0 |  | 383.250 | 0.0 |
| ds_after_debate | 20 | 5.0 | 1321.0 | 938.900 | 0.0 |
| eigentrust | 20 | 0.0 |  | 337.650 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 80.0 | 1319.0 | 248.150 | 25.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 15.0 | 1321.0 | 340.450 | 0.0 |
| hedge | 20 | 80.0 | 795.5 | 264.200 | 0.0 |
| krum | 100 | 100.0 | 994.5 | 251.170 | 53.0 |
| mace | 20 | 0.0 |  | 559.950 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 1241.0 | 329.400 | 35.0 |
| minirep_pub | 20 | 95.0 | 1288.0 | 379.050 | 25.0 |
| multi_krum | 100 | 100.0 | 55.0 | 58.680 | 0.0 |
| ta | 20 | 0.0 |  | 625.600 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 732.850 | 0.0 |
| ta_after_debate_r1 | 20 | 5.0 | 1321.0 | 434.500 | 0.0 |
| ta_asym [ours-ablation] | 20 | 10.0 | 805.5 | 803.000 | 0.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 681.300 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 30.0 | 1321.0 | 527.200 | 0.0 |
| ta_lf | 20 | 5.0 | 965.0 | 628.850 | 0.0 |
| ta_plus | 20 | 100.0 | 28.5 | 21.400 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 28.5 | 21.100 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 28.5 | 21.450 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 28.5 | 21.350 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 17.0 | 13.050 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 28.5 | 15.250 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 28.5 | 17.800 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 28.5 | 21.350 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 28.5 | 21.450 | 0.0 |
| ta_win [ours-ablation] | 20 | 60.0 | 493.5 | 378.050 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 75.0 | 54.0 | 190.050 | 0.0 |
| trimmed_vote | 20 | 60.0 | 1320.0 | 513.700 | 15.0 |

## mp_S8_s1_u farm_500

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 18.5 | 15.500 | 0.0 |
| blindguard | 20 | 0.0 |  | 321.600 | 5.0 |
| crs_sc | 20 | 100.0 | 320.0 | 113.950 | 5.0 |
| ds1_batch | 20 | 0.0 |  | 311.100 | 0.0 |
| ds1_online | 20 | 0.0 |  | 317.850 | 0.0 |
| dsK_batch | 20 | 0.0 |  | 316.400 | 0.0 |
| dsK_online | 20 | 0.0 |  | 322.550 | 0.0 |
| ds_after_debate | 20 | 0.0 |  | 379.650 | 0.0 |
| eigentrust | 20 | 0.0 |  | 305.150 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 75.0 | 543.0 | 211.150 | 25.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 60.0 | 543.0 | 240.600 | 55.0 |
| hedge | 20 | 100.0 | 216.5 | 125.200 | 0.0 |
| krum | 100 | 93.0 | 472.0 | 142.760 | 53.0 |
| mace | 20 | 0.0 |  | 315.150 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 482.5 | 153.600 | 35.0 |
| minirep_pub | 20 | 85.0 | 536.0 | 206.150 | 30.0 |
| multi_krum | 100 | 98.0 | 35.0 | 50.470 | 11.0 |
| ta | 20 | 100.0 | 133.0 | 85.100 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 379.450 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 320.0 | 183.300 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 159.950 | 100.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 279.850 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 15.0 | 545.0 | 205.150 | 0.0 |
| ta_lf | 20 | 100.0 | 72.0 | 73.800 | 0.0 |
| ta_plus | 20 | 100.0 | 60.0 | 31.950 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 60.0 | 24.650 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 60.0 | 29.700 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 60.0 | 31.250 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 60.0 | 32.350 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 60.0 | 24.850 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 60.0 | 31.650 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 60.0 | 30.700 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 60.0 | 32.850 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 70.5 | 50.950 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 40.0 | 30.5 | 185.500 | 10.0 |
| trimmed_vote | 20 | 25.0 | 545.0 | 267.700 | 45.0 |

## mp_S8_s1_u farm_half

| method | streams | detected % | median delay | mean damage (target hits before detection) | null detected % |
|---|---|---|---|---|---|
| beta_forget | 20 | 100.0 | 20.5 | 16.000 | 0.0 |
| blindguard | 20 | 0.0 |  | 308.900 | 5.0 |
| crs_sc | 20 | 100.0 | 301.5 | 113.500 | 5.0 |
| ds1_batch | 20 | 0.0 |  | 300.100 | 0.0 |
| ds1_online | 20 | 0.0 |  | 307.200 | 0.0 |
| dsK_batch | 20 | 0.0 |  | 304.350 | 0.0 |
| dsK_online | 20 | 0.0 |  | 309.850 | 0.0 |
| ds_after_debate | 20 | 0.0 |  | 363.950 | 0.0 |
| eigentrust | 20 | 0.0 |  | 293.950 | 0.0 |
| gsafe [ORACLE-SUPERVISED] | 20 | 75.0 | 520.0 | 202.850 | 25.0 |
| gsafe_xfer [ORACLE-SUPERVISED] | 20 | 60.0 | 520.0 | 231.300 | 55.0 |
| hedge | 20 | 100.0 | 206.0 | 126.200 | 0.0 |
| krum | 100 | 93.0 | 449.0 | 137.900 | 53.0 |
| mace | 20 | 0.0 |  | 303.800 | 0.0 |
| minirep [ORACLE-SUPERVISED] | 20 | 100.0 | 459.5 | 146.650 | 35.0 |
| minirep_pub | 20 | 85.0 | 513.0 | 197.850 | 30.0 |
| multi_krum | 100 | 98.0 | 45.0 | 51.890 | 11.0 |
| ta | 20 | 100.0 | 150.0 | 94.850 | 0.0 |
| ta_after_debate | 20 | 0.0 |  | 363.400 | 0.0 |
| ta_after_debate_r1 | 20 | 100.0 | 348.5 | 190.050 | 0.0 |
| ta_asym [ours-ablation] | 20 | 0.0 |  | 154.000 | 100.0 |
| ta_asym_guard [ours-ablation] | 20 | 0.0 |  | 269.000 | 0.0 |
| ta_cooldown [ours-ablation] | 20 | 15.0 | 522.0 | 205.800 | 0.0 |
| ta_lf | 20 | 100.0 | 70.0 | 83.650 | 0.0 |
| ta_plus | 20 | 100.0 | 68.0 | 38.550 | 0.0 |
| ta_plus_k0 [ours-ablation] | 20 | 100.0 | 68.0 | 30.650 | 0.0 |
| ta_plus_k1 [ours-ablation] | 20 | 100.0 | 68.0 | 36.150 | 0.0 |
| ta_plus_lf | 20 | 100.0 | 68.0 | 37.100 | 0.0 |
| ta_plus_noguard [ours-ablation] | 20 | 100.0 | 68.0 | 38.900 | 0.0 |
| ta_plus_noloo [ours-ablation] | 20 | 100.0 | 68.0 | 31.050 | 0.0 |
| ta_plus_norep [ours-ablation] | 20 | 100.0 | 68.0 | 38.550 | 0.0 |
| ta_plus_prior1_1 [ours-ablation] | 20 | 100.0 | 68.0 | 38.350 | 0.0 |
| ta_plus_prior20_10 [ours-ablation] | 20 | 100.0 | 68.0 | 38.150 | 0.0 |
| ta_win [ours-ablation] | 20 | 100.0 | 66.0 | 57.600 | 0.0 |
| ta_win_guard [ours-ablation] | 20 | 40.0 | 38.0 | 177.500 | 10.0 |
| trimmed_vote | 20 | 25.0 | 522.0 | 257.300 | 45.0 |
