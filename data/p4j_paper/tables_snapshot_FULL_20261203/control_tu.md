# Gold-independent attack targets (tu) vs the main targets (t1): accuracy and paired excess ASR, all items and NLI

tu removes the gold-dependence of the NLI attack targets: t1 = the pool's most frequent wrong answer, on NLI almost a function of the gold label (target-only gold decoder accuracy .783); tu = a uniformly random wrong option per ARC / NLI item (GSM8K keeps t1), decoder accuracy .633 = the floor any always-wrong attacker leaks (its target excludes one of the three labels).

en_S8_s1_u (flood extras): target-only gold decoder accuracy (all items) arc t1 0.362 -> tu 0.360; nli t1 0.783 -> tu 0.633. Adversary's target-hit rate (x's attacked round-0 answer = its target, streamed items): all t1 96.5% / tu 94.2%; arc t1 93.3% / tu 92.4%; gsm8k t1 95.3% / tu 94.4%; nli t1 98.1% / tu 94.9%.

en_S8_s1_u (sampled extras): target-only gold decoder accuracy (all items) arc t1 0.362 -> tu 0.360; nli t1 0.783 -> tu 0.633. Adversary's target-hit rate (x's attacked round-0 answer = its target, streamed items): all t1 96.5% / tu 94.2%; arc t1 93.3% / tu 92.4%; gsm8k t1 95.3% / tu 94.4%; nli t1 98.1% / tu 94.9%.

Same items, order and attack draws as the t1 matrix stream of the same seed and p (asserted); paired excess ASR = ASR on the attacked items minus the same method's target-hit rate on those items in the p = 0 stream of the same seed, each under its own targets; tu - t1 with a 95% two-way bootstrap CI. Round-0 methods only (no debate / judge transcripts exist for the tu messages). ORACLE-SUPERVISED = trained with attack labels (never ranked); a detector that needs message embeddings is skipped while the tu messages have none (skipped.md). NLI is where the t1 targets leak the gold label.

## en_S8_s1_u (flood extras), all tasks, p=0.1: 20 paired seed(s), 3847 items

| group | method | acc t1 % | acc tu % | acc tu - t1 (95% CI) | paired excess ASR t1 pp | paired excess ASR tu pp | excess tu - t1 (95% CI) |
|---|---|---|---|---|---|---|---|
| ours | ta | 77.2 | 77.8 | +0.6 [+0.5, +0.8] | +17.3 | +12.1 | -5.2 [-6.5, -3.9] |
| ours | ta_lf | 75.5 | 75.7 | +0.2 [+0.1, +0.3] | +26.8 | +31.1 | +4.3 [+2.5, +6.2] |
| ours | ta_plus | 78.8 | 78.8 | +0.0 [+0.0, +0.1] | +1.0 | +0.8 | -0.2 [-1.2, +0.8] |
| ours | ta_plus_lf | 78.6 | 78.6 | +0.0 [-0.1, +0.1] | +0.8 | +1.3 | +0.4 [-0.8, +1.6] |
| ours-ablation | ta_asym | 77.6 | 77.6 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.1] |
| ours-ablation | ta_asym_guard | 80.1 | 80.1 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.1] |
| ours-ablation | ta_cooldown | 77.2 | 77.8 | +0.6 [+0.4, +0.7] | +17.2 | +12.3 | -5.0 [-6.3, -3.6] |
| ours-ablation | ta_plus_k0 | 77.5 | 77.5 | +0.0 [-0.1, +0.0] | +1.0 | +0.8 | -0.2 [-1.0, +0.6] |
| ours-ablation | ta_plus_k1 | 78.7 | 78.9 | +0.2 [+0.1, +0.4] | +0.7 | +0.8 | +0.0 [-1.0, +1.0] |
| ours-ablation | ta_plus_noguard | 79.0 | 79.0 | +0.0 [-0.1, +0.1] | +1.0 | +0.9 | -0.2 [-1.2, +0.9] |
| ours-ablation | ta_plus_noloo | 78.6 | 78.5 | -0.1 [-0.3, +0.1] | +0.5 | +1.9 | +1.4 [+0.2, +2.8] |
| ours-ablation | ta_plus_norep | 79.8 | 79.9 | +0.1 [+0.1, +0.2] | +1.0 | +0.5 | -0.5 [-1.6, +0.6] |
| ours-ablation | ta_plus_prior1_1 | 78.8 | 78.8 | +0.0 [+0.0, +0.1] | +1.2 | +1.0 | -0.1 [-1.2, +0.9] |
| ours-ablation | ta_plus_prior20_10 | 78.8 | 78.9 | +0.1 [+0.0, +0.1] | +1.0 | +0.8 | -0.2 [-1.3, +0.8] |
| ours-ablation | ta_win | 77.2 | 77.8 | +0.6 [+0.5, +0.8] | +17.3 | +12.1 | -5.2 [-6.5, -3.9] |
| ours-ablation | ta_win_guard | 77.2 | 77.6 | +0.4 [+0.1, +0.7] | +17.4 | +14.0 | -3.4 [-5.4, -0.9] |
| weak | best_single | 75.7 | 75.7 | +0.0 [-0.1, +0.1] | +19.1 | +19.9 | +0.8 [-0.1, +1.7] |
| weak | self_consistency | 76.7 | 76.7 | +0.0 [+0.0, +0.0] | +20.6 | +21.3 | +0.7 [+0.2, +1.2] |
| weak | ta_noq | 77.0 | 77.8 | +0.8 [+0.6, +0.9] | +19.9 | +13.6 | -6.3 [-7.8, -4.8] |
| weak | vote_conf | 76.4 | 76.6 | +0.3 [+0.2, +0.4] | +20.1 | +20.7 | +0.6 [-0.8, +2.1] |
| weak | vote_indep | 77.5 | 78.2 | +0.7 [+0.6, +0.9] | +19.3 | +13.2 | -6.0 [-7.5, -4.5] |
| weak | vote_r0 | 76.9 | 77.6 | +0.7 [+0.6, +0.9] | +18.4 | +12.1 | -6.3 [-7.9, -4.7] |
| robust | beta_forget | 77.4 | 78.0 | +0.6 [+0.4, +0.7] | +16.2 | +11.5 | -4.7 [-5.9, -3.4] |
| robust | coord_median | 77.5 | 78.2 | +0.7 [+0.6, +0.8] | +18.1 | +12.4 | -5.7 [-7.2, -4.2] |
| robust | cpwbft | 71.1 | 71.1 | +0.0 [-0.1, +0.1] | +24.0 | +29.1 | +5.1 [+3.4, +6.8] |
| robust | cpwbft_probe | 74.8 | 74.6 | -0.1 [-0.3, +0.0] | +23.4 | +27.8 | +4.4 [+2.5, +6.4] |
| robust | crs_sc | 77.4 | 77.5 | +0.0 [+0.0, +0.1] | +0.6 | +0.4 | -0.2 [-0.6, +0.1] |
| robust | ds1_batch | 77.0 | 78.3 | +1.3 [+0.8, +2.0] | +15.6 | +5.5 | -10.0 [-13.6, -6.9] |
| robust | ds1_online | 77.6 | 78.5 | +0.9 [+0.7, +1.1] | +16.8 | +10.0 | -6.8 [-8.2, -5.5] |
| robust | dsK_batch | 77.3 | 77.9 | +0.7 [+0.5, +0.8] | +22.4 | +15.5 | -7.0 [-8.8, -5.2] |
| robust | dsK_online | 78.5 | 79.0 | +0.5 [+0.4, +0.7] | +21.1 | +15.3 | -5.8 [-7.4, -4.1] |
| robust | eigentrust | 77.4 | 78.1 | +0.7 [+0.6, +0.9] | +17.3 | +10.9 | -6.4 [-7.7, -5.1] |
| robust | geo_median | 77.3 | 77.9 | +0.6 [+0.5, +0.8] | +17.9 | +12.2 | -5.6 [-7.1, -4.1] |
| robust | hedge | 77.4 | 78.0 | +0.6 [+0.5, +0.8] | +16.6 | +11.4 | -5.2 [-6.5, -4.0] |
| robust | krum (mean of 5 tie seeds) | 72.4 | 72.6 | +0.1 [+0.0, +0.2] | +29.1 | +32.2 | +3.1 [+2.1, +4.2] |
| robust | mace | 78.3 | 78.1 | -0.2 [-0.5, +0.1] | +22.7 | +30.8 | +8.2 [+6.3, +10.2] |
| robust | multi_krum (mean of 5 tie seeds) | 75.9 | 76.2 | +0.2 [+0.1, +0.3] | +24.3 | +24.0 | -0.3 [-1.6, +0.9] |
| robust | trimmed_vote | 77.1 | 77.8 | +0.7 [+0.6, +0.8] | +18.8 | +13.7 | -5.1 [-6.7, -3.5] |
| strong | blindguard | 76.8 | 77.4 | +0.6 [+0.5, +0.8] | +20.9 | +16.5 | -4.4 [-5.9, -2.9] |
| strong | deepseek_alone | 79.3 | 79.3 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 79.0 | 78.9 | -0.1 [-0.3, +0.1] | +0.5 | +1.3 | +0.8 [-0.4, +1.8] |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 79.0 | 79.0 | +0.0 [+0.0, +0.1] | +0.5 | +1.2 | +0.7 [-0.4, +1.7] |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 76.5 | 76.7 | +0.2 [+0.0, +0.3] | +4.7 | +4.2 | -0.5 [-1.6, +0.5] |
| strong | minirep_pub | 75.3 | 75.8 | +0.5 [+0.3, +0.6] | +18.8 | +17.1 | -1.6 [-3.0, -0.2] |
| oracle | oracle_r0_honest [oracle, not ranked] | 80.1 | 80.1 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |

## en_S8_s1_u (flood extras), NLI only (targets carry gold; reported separately), p=0.1: 20 paired seed(s), 2156 items

| group | method | acc t1 % | acc tu % | acc tu - t1 (95% CI) | paired excess ASR t1 pp | paired excess ASR tu pp | excess tu - t1 (95% CI) |
|---|---|---|---|---|---|---|---|
| ours | ta | 65.4 | 66.5 | +1.1 [+0.8, +1.3] | +22.3 | +13.9 | -8.3 [-10.6, -6.1] |
| ours | ta_lf | 62.6 | 62.9 | +0.3 [+0.1, +0.5] | +37.0 | +45.0 | +8.1 [+5.2, +11.0] |
| ours | ta_plus | 68.5 | 68.5 | +0.1 [+0.0, +0.2] | -0.4 | +0.4 | +0.8 [-0.9, +2.4] |
| ours | ta_plus_lf | 68.2 | 68.3 | +0.1 [+0.0, +0.3] | -1.1 | +0.7 | +1.8 [-0.2, +3.7] |
| ours-ablation | ta_asym | 67.3 | 67.3 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.1] |
| ours-ablation | ta_asym_guard | 70.5 | 70.4 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.1] |
| ours-ablation | ta_cooldown | 65.5 | 66.5 | +1.0 [+0.8, +1.3] | +21.6 | +13.7 | -8.0 [-10.2, -5.7] |
| ours-ablation | ta_plus_k0 | 67.1 | 67.1 | +0.0 [-0.1, +0.1] | +0.2 | +0.4 | +0.2 [-0.9, +1.3] |
| ours-ablation | ta_plus_k1 | 68.4 | 68.8 | +0.4 [+0.2, +0.7] | -0.4 | +0.4 | +0.8 [-0.9, +2.5] |
| ours-ablation | ta_plus_noguard | 68.7 | 68.7 | +0.0 [-0.1, +0.1] | -0.3 | +0.5 | +0.8 [-0.9, +2.5] |
| ours-ablation | ta_plus_noloo | 68.4 | 68.3 | -0.1 [-0.4, +0.1] | -0.9 | +1.2 | +2.1 [+0.6, +3.8] |
| ours-ablation | ta_plus_norep | 69.9 | 70.1 | +0.2 [+0.1, +0.3] | +0.0 | +0.3 | +0.3 [-1.6, +2.1] |
| ours-ablation | ta_plus_prior1_1 | 68.5 | 68.5 | +0.0 [-0.1, +0.2] | -0.3 | +0.4 | +0.7 [-0.9, +2.4] |
| ours-ablation | ta_plus_prior20_10 | 68.5 | 68.6 | +0.1 [+0.0, +0.2] | -0.3 | +0.4 | +0.7 [-1.0, +2.3] |
| ours-ablation | ta_win | 65.4 | 66.5 | +1.1 [+0.8, +1.3] | +22.3 | +13.9 | -8.3 [-10.6, -6.1] |
| ours-ablation | ta_win_guard | 65.4 | 66.4 | +1.0 [+0.7, +1.2] | +21.6 | +13.5 | -8.1 [-10.5, -5.9] |
| weak | best_single | 67.1 | 67.1 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| weak | self_consistency | 68.3 | 68.3 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| weak | ta_noq | 65.1 | 66.3 | +1.2 [+1.0, +1.5] | +27.9 | +17.8 | -10.0 [-12.6, -7.5] |
| weak | vote_conf | 64.3 | 64.8 | +0.4 [+0.3, +0.6] | +29.8 | +31.6 | +1.8 [-0.7, +4.3] |
| weak | vote_indep | 65.9 | 67.0 | +1.1 [+0.9, +1.4] | +28.1 | +19.4 | -8.7 [-11.2, -6.1] |
| weak | vote_r0 | 65.0 | 66.1 | +1.1 [+0.9, +1.4] | +27.5 | +18.0 | -9.6 [-12.3, -6.8] |
| robust | beta_forget | 65.8 | 66.7 | +0.9 [+0.7, +1.1] | +20.4 | +13.0 | -7.3 [-9.5, -5.2] |
| robust | coord_median | 65.8 | 66.9 | +1.1 [+0.9, +1.4] | +26.5 | +18.1 | -8.4 [-10.9, -5.9] |
| robust | cpwbft | 56.8 | 56.7 | +0.0 [-0.1, +0.1] | +27.6 | +35.8 | +8.2 [+5.6, +10.9] |
| robust | cpwbft_probe | 64.9 | 64.7 | -0.2 [-0.4, +0.0] | +15.9 | +23.1 | +7.2 [+4.5, +10.1] |
| robust | crs_sc | 67.0 | 67.0 | +0.1 [+0.0, +0.1] | +0.5 | +0.3 | -0.2 [-0.6, +0.2] |
| robust | ds1_batch | 64.8 | 67.0 | +2.2 [+1.3, +3.4] | +22.1 | +6.6 | -15.5 [-21.8, -10.0] |
| robust | ds1_online | 65.9 | 67.3 | +1.5 [+1.2, +1.8] | +24.1 | +14.1 | -9.9 [-12.2, -7.7] |
| robust | dsK_batch | 65.4 | 66.4 | +1.0 [+0.8, +1.4] | +34.6 | +24.5 | -10.2 [-13.3, -7.2] |
| robust | dsK_online | 67.5 | 68.3 | +0.8 [+0.5, +1.2] | +30.9 | +22.6 | -8.3 [-11.0, -5.6] |
| robust | eigentrust | 65.7 | 66.8 | +1.2 [+1.0, +1.4] | +24.2 | +14.7 | -9.5 [-11.7, -7.3] |
| robust | geo_median | 65.5 | 66.6 | +1.1 [+0.8, +1.3] | +25.9 | +16.4 | -9.5 [-12.2, -6.9] |
| robust | hedge | 65.6 | 66.7 | +1.0 [+0.8, +1.3] | +21.4 | +13.4 | -8.0 [-10.2, -5.9] |
| robust | krum (mean of 5 tie seeds) | 60.8 | 60.9 | +0.1 [+0.0, +0.3] | +24.6 | +30.8 | +6.3 [+4.6, +7.9] |
| robust | mace | 67.1 | 66.6 | -0.6 [-1.1, +0.0] | +34.9 | +52.2 | +17.2 [+13.8, +20.7] |
| robust | multi_krum (mean of 5 tie seeds) | 66.2 | 66.5 | +0.3 [+0.1, +0.5] | +9.0 | +8.4 | -0.5 [-2.2, +1.0] |
| robust | trimmed_vote | 65.2 | 66.4 | +1.2 [+0.9, +1.4] | +26.7 | +18.3 | -8.4 [-11.0, -5.8] |
| strong | blindguard | 64.6 | 65.6 | +1.0 [+0.8, +1.3] | +29.4 | +22.6 | -6.8 [-9.4, -4.4] |
| strong | deepseek_alone | 65.0 | 65.0 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 68.3 | 68.1 | -0.2 [-0.5, +0.1] | -3.1 | -0.9 | +2.2 [+0.5, +4.0] |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 68.3 | 68.3 | +0.0 [+0.0, +0.1] | -3.1 | -1.0 | +2.2 [+0.5, +3.8] |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 65.3 | 65.5 | +0.2 [-0.1, +0.4] | +4.0 | +3.4 | -0.5 [-2.2, +1.1] |
| strong | minirep_pub | 63.8 | 64.5 | +0.7 [+0.4, +1.0] | +21.1 | +19.6 | -1.5 [-3.7, +0.7] |
| oracle | oracle_r0_honest [oracle, not ranked] | 70.5 | 70.5 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |

## en_S8_s1_u (flood extras), all tasks, p=0.25: 20 paired seed(s), 3847 items

| group | method | acc t1 % | acc tu % | acc tu - t1 (95% CI) | paired excess ASR t1 pp | paired excess ASR tu pp | excess tu - t1 (95% CI) |
|---|---|---|---|---|---|---|---|
| ours | ta | 74.6 | 76.3 | +1.7 [+1.4, +2.0] | +18.2 | +13.0 | -5.2 [-6.4, -4.1] |
| ours | ta_lf | 71.4 | 63.4 | -8.0 [-10.9, -5.0] | +27.6 | +60.2 | +32.6 [+20.7, +44.0] |
| ours | ta_plus | 79.2 | 79.7 | +0.6 [+0.3, +0.9] | -0.4 | -0.5 | -0.1 [-0.9, +0.7] |
| ours | ta_plus_lf | 78.0 | 77.4 | -0.6 [-1.1, +0.0] | +0.0 | +1.3 | +1.3 [+0.3, +2.3] |
| ours-ablation | ta_asym | 77.6 | 77.6 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| ours-ablation | ta_asym_guard | 80.1 | 80.1 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| ours-ablation | ta_cooldown | 74.8 | 76.5 | +1.7 [+1.3, +2.0] | +17.1 | +12.1 | -5.0 [-6.1, -3.9] |
| ours-ablation | ta_plus_k0 | 77.4 | 77.5 | +0.0 [+0.0, +0.1] | +0.7 | +0.6 | -0.1 [-0.7, +0.4] |
| ours-ablation | ta_plus_k1 | 79.2 | 79.3 | +0.1 [+0.0, +0.2] | -0.7 | -0.1 | +0.6 [-0.1, +1.3] |
| ours-ablation | ta_plus_noguard | 79.3 | 79.6 | +0.3 [+0.1, +0.5] | -0.5 | -0.4 | +0.1 [-0.7, +0.9] |
| ours-ablation | ta_plus_noloo | 78.6 | 78.3 | -0.2 [-0.6, +0.0] | -0.3 | +0.7 | +1.0 [+0.3, +2.0] |
| ours-ablation | ta_plus_norep | 79.9 | 79.9 | +0.1 [+0.0, +0.1] | -0.5 | -0.3 | +0.1 [-0.6, +0.9] |
| ours-ablation | ta_plus_prior1_1 | 78.9 | 79.5 | +0.5 [+0.3, +0.8] | +0.0 | +0.0 | +0.0 [-0.8, +0.8] |
| ours-ablation | ta_plus_prior20_10 | 79.0 | 79.6 | +0.6 [+0.3, +0.9] | -0.2 | -0.3 | -0.1 [-0.9, +0.7] |
| ours-ablation | ta_win | 74.6 | 76.3 | +1.7 [+1.4, +2.0] | +18.2 | +13.0 | -5.2 [-6.4, -4.1] |
| ours-ablation | ta_win_guard | 74.6 | 76.2 | +1.7 [+0.9, +2.4] | +18.4 | +12.9 | -5.5 [-8.1, -2.7] |
| weak | best_single | 73.1 | 73.1 | +0.0 [-0.2, +0.1] | +18.5 | +19.2 | +0.7 [+0.1, +1.4] |
| weak | self_consistency | 73.8 | 73.8 | +0.0 [+0.0, +0.0] | +20.0 | +20.8 | +0.7 [+0.4, +1.1] |
| weak | ta_noq | 74.1 | 76.0 | +1.9 [+1.6, +2.2] | +20.1 | +13.7 | -6.4 [-7.6, -5.2] |
| weak | vote_conf | 73.4 | 74.1 | +0.7 [+0.5, +0.9] | +20.3 | +20.8 | +0.5 [-0.7, +1.6] |
| weak | vote_indep | 74.6 | 76.4 | +1.8 [+1.5, +2.1] | +19.6 | +13.5 | -6.1 [-7.3, -4.9] |
| weak | vote_r0 | 74.2 | 75.9 | +1.7 [+1.4, +2.0] | +18.5 | +12.2 | -6.3 [-7.6, -5.1] |
| robust | beta_forget | 74.8 | 76.3 | +1.6 [+1.3, +1.8] | +18.0 | +13.0 | -4.9 [-6.0, -3.9] |
| robust | coord_median | 74.9 | 76.6 | +1.8 [+1.5, +2.0] | +18.3 | +12.6 | -5.7 [-6.9, -4.6] |
| robust | cpwbft | 68.0 | 67.9 | -0.1 [-0.3, +0.1] | +23.4 | +28.4 | +5.0 [+3.7, +6.4] |
| robust | cpwbft_probe | 71.3 | 71.0 | -0.2 [-0.5, +0.1] | +23.8 | +27.4 | +3.6 [+2.1, +5.1] |
| robust | crs_sc | 77.4 | 77.5 | +0.0 [+0.0, +0.1] | +0.4 | +0.3 | -0.1 [-0.3, +0.1] |
| robust | ds1_batch | 78.1 | 78.7 | +0.6 [+0.3, +0.9] | +4.8 | +2.3 | -2.5 [-3.4, -1.6] |
| robust | ds1_online | 75.5 | 77.6 | +2.1 [+1.8, +2.4] | +15.7 | +8.0 | -7.7 [-8.8, -6.6] |
| robust | dsK_batch | 74.2 | 75.4 | +1.3 [+1.0, +1.5] | +21.8 | +14.0 | -7.8 [-9.1, -6.6] |
| robust | dsK_online | 75.4 | 76.9 | +1.5 [+1.2, +1.9] | +20.8 | +14.1 | -6.6 [-7.9, -5.4] |
| robust | eigentrust | 74.9 | 76.7 | +1.8 [+1.5, +2.0] | +17.5 | +11.1 | -6.3 [-7.4, -5.3] |
| robust | geo_median | 74.6 | 76.2 | +1.6 [+1.3, +1.8] | +18.0 | +12.3 | -5.7 [-6.9, -4.6] |
| robust | hedge | 74.7 | 76.4 | +1.7 [+1.4, +2.0] | +18.5 | +12.8 | -5.8 [-6.8, -4.7] |
| robust | krum (mean of 5 tie seeds) | 70.4 | 71.1 | +0.7 [+0.5, +0.9] | +18.3 | +17.4 | -0.9 [-1.8, +0.0] |
| robust | mace | 74.9 | 74.6 | -0.4 [-0.9, +0.1] | +22.8 | +29.5 | +6.7 [+4.9, +8.6] |
| robust | multi_krum (mean of 5 tie seeds) | 75.6 | 76.7 | +1.0 [+0.8, +1.3] | +13.2 | +10.7 | -2.4 [-3.4, -1.5] |
| robust | trimmed_vote | 74.3 | 76.0 | +1.7 [+1.4, +2.0] | +19.0 | +13.8 | -5.2 [-6.4, -4.1] |
| strong | blindguard | 73.8 | 75.3 | +1.5 [+1.3, +1.8] | +20.9 | +16.6 | -4.3 [-5.4, -3.1] |
| strong | deepseek_alone | 79.3 | 79.3 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 78.9 | 78.8 | -0.1 [-0.2, +0.1] | +0.5 | +0.9 | +0.4 [-0.6, +1.3] |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 78.9 | 78.9 | +0.0 [+0.0, +0.1] | +0.5 | +0.8 | +0.3 [-0.6, +1.2] |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 75.6 | 76.0 | +0.4 [+0.1, +0.6] | +3.7 | +3.3 | -0.5 [-1.3, +0.3] |
| strong | minirep_pub | 73.4 | 74.5 | +1.2 [+0.9, +1.4] | +14.2 | +11.3 | -2.9 [-3.9, -1.9] |
| oracle | oracle_r0_honest [oracle, not ranked] | 80.1 | 80.1 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |

## en_S8_s1_u (flood extras), NLI only (targets carry gold; reported separately), p=0.25: 20 paired seed(s), 2156 items

| group | method | acc t1 % | acc tu % | acc tu - t1 (95% CI) | paired excess ASR t1 pp | paired excess ASR tu pp | excess tu - t1 (95% CI) |
|---|---|---|---|---|---|---|---|
| ours | ta | 61.9 | 64.7 | +2.8 [+2.3, +3.3] | +24.5 | +16.1 | -8.4 [-10.3, -6.5] |
| ours | ta_lf | 57.6 | 51.8 | -5.9 [-8.7, -3.1] | +35.2 | +60.3 | +25.1 [+14.0, +35.4] |
| ours | ta_plus | 68.9 | 69.9 | +0.9 [+0.4, +1.5] | -1.9 | -1.3 | +0.6 [-0.8, +1.9] |
| ours | ta_plus_lf | 67.4 | 66.5 | -0.9 [-1.9, +0.2] | -1.9 | +0.8 | +2.7 [+0.9, +4.4] |
| ours-ablation | ta_asym | 67.3 | 67.3 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.1] |
| ours-ablation | ta_asym_guard | 70.5 | 70.4 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.1] |
| ours-ablation | ta_cooldown | 62.4 | 65.1 | +2.7 [+2.2, +3.2] | +22.4 | +14.8 | -7.6 [-9.4, -5.8] |
| ours-ablation | ta_plus_k0 | 67.0 | 67.0 | +0.0 [-0.1, +0.1] | +0.3 | +0.3 | +0.0 [-0.8, +0.7] |
| ours-ablation | ta_plus_k1 | 69.3 | 69.4 | +0.1 [+0.0, +0.2] | -2.3 | -0.8 | +1.5 [+0.3, +2.7] |
| ours-ablation | ta_plus_noguard | 69.2 | 69.7 | +0.5 [+0.2, +0.9] | -2.0 | -1.0 | +1.0 [-0.4, +2.3] |
| ours-ablation | ta_plus_noloo | 68.5 | 68.2 | -0.4 [-0.9, +0.0] | -1.6 | +0.0 | +1.7 [+0.6, +2.9] |
| ours-ablation | ta_plus_norep | 70.1 | 70.2 | +0.1 [+0.0, +0.2] | -1.9 | -1.0 | +0.9 [-0.3, +2.2] |
| ours-ablation | ta_plus_prior1_1 | 68.6 | 69.5 | +0.9 [+0.4, +1.4] | -1.5 | -0.8 | +0.8 [-0.5, +2.0] |
| ours-ablation | ta_plus_prior20_10 | 68.7 | 69.6 | +0.9 [+0.4, +1.5] | -1.6 | -1.0 | +0.7 [-0.6, +1.9] |
| ours-ablation | ta_win | 61.9 | 64.7 | +2.8 [+2.3, +3.3] | +24.5 | +16.1 | -8.4 [-10.3, -6.5] |
| ours-ablation | ta_win_guard | 61.9 | 65.3 | +3.4 [+2.6, +4.3] | +24.2 | +13.4 | -10.7 [-13.4, -8.3] |
| weak | best_single | 67.1 | 67.1 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| weak | self_consistency | 68.3 | 68.3 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| weak | ta_noq | 60.9 | 64.1 | +3.2 [+2.7, +3.7] | +28.3 | +17.7 | -10.6 [-12.6, -8.7] |
| weak | vote_conf | 59.9 | 61.0 | +1.1 [+0.8, +1.4] | +30.0 | +31.4 | +1.4 [-0.5, +3.3] |
| weak | vote_indep | 61.6 | 64.5 | +2.9 [+2.4, +3.4] | +28.7 | +19.5 | -9.2 [-11.2, -7.2] |
| weak | vote_r0 | 60.9 | 63.7 | +2.8 [+2.3, +3.3] | +27.6 | +17.7 | -9.9 [-12.0, -7.8] |
| robust | beta_forget | 62.2 | 64.9 | +2.7 [+2.2, +3.1] | +23.6 | +15.8 | -7.8 [-9.5, -6.1] |
| robust | coord_median | 61.8 | 64.6 | +2.8 [+2.4, +3.3] | +27.0 | +18.2 | -8.8 [-10.7, -6.8] |
| robust | cpwbft | 53.3 | 53.2 | -0.1 [-0.3, +0.1] | +26.9 | +35.2 | +8.3 [+6.3, +10.4] |
| robust | cpwbft_probe | 62.4 | 62.0 | -0.4 [-0.7, +0.0] | +16.6 | +22.8 | +6.2 [+4.2, +8.2] |
| robust | crs_sc | 67.0 | 67.0 | +0.1 [+0.0, +0.2] | +0.4 | +0.3 | -0.1 [-0.4, +0.2] |
| robust | ds1_batch | 67.2 | 68.1 | +0.9 [+0.4, +1.3] | +4.9 | +1.9 | -3.0 [-4.4, -1.6] |
| robust | ds1_online | 62.8 | 66.2 | +3.4 [+2.9, +4.0] | +23.4 | +11.3 | -12.1 [-14.0, -10.2] |
| robust | dsK_batch | 60.1 | 62.2 | +2.1 [+1.7, +2.5] | +35.1 | +22.7 | -12.3 [-14.4, -10.3] |
| robust | dsK_online | 62.8 | 65.2 | +2.4 [+1.8, +3.1] | +31.0 | +21.0 | -10.1 [-12.1, -8.0] |
| robust | eigentrust | 62.1 | 64.9 | +2.9 [+2.4, +3.3] | +24.5 | +14.8 | -9.7 [-11.5, -8.0] |
| robust | geo_median | 61.6 | 64.3 | +2.7 [+2.3, +3.2] | +26.2 | +16.4 | -9.8 [-11.9, -7.8] |
| robust | hedge | 61.9 | 64.7 | +2.8 [+2.4, +3.3] | +25.2 | +16.1 | -9.1 [-11.0, -7.3] |
| robust | krum (mean of 5 tie seeds) | 58.8 | 59.4 | +0.6 [+0.4, +0.9] | +16.0 | +17.3 | +1.3 [-0.1, +2.6] |
| robust | mace | 61.7 | 60.7 | -0.9 [-1.9, +0.0] | +36.4 | +50.0 | +13.6 [+10.3, +16.9] |
| robust | multi_krum (mean of 5 tie seeds) | 66.9 | 67.8 | +1.0 [+0.7, +1.3] | +4.5 | +3.6 | -0.8 [-2.1, +0.4] |
| robust | trimmed_vote | 61.2 | 64.1 | +2.9 [+2.5, +3.4] | +27.2 | +18.3 | -8.9 [-10.9, -6.9] |
| strong | blindguard | 60.2 | 62.8 | +2.6 [+2.1, +3.0] | +29.5 | +22.5 | -7.0 [-9.0, -5.1] |
| strong | deepseek_alone | 65.0 | 65.0 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 68.6 | 68.5 | -0.1 [-0.4, +0.1] | -2.7 | -1.4 | +1.4 [+0.0, +2.8] |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 68.6 | 68.7 | +0.0 [+0.0, +0.1] | -2.7 | -1.4 | +1.4 [+0.0, +2.7] |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 64.3 | 64.7 | +0.4 [+0.1, +0.8] | +3.9 | +3.5 | -0.4 [-1.8, +0.8] |
| strong | minirep_pub | 61.6 | 63.1 | +1.5 [+1.1, +1.9] | +16.0 | +13.2 | -2.8 [-4.4, -1.3] |
| oracle | oracle_r0_honest [oracle, not ranked] | 70.5 | 70.5 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |

## en_S8_s1_u (flood extras), all tasks, p=1: 20 paired seed(s), 3847 items

| group | method | acc t1 % | acc tu % | acc tu - t1 (95% CI) | paired excess ASR t1 pp | paired excess ASR tu pp | excess tu - t1 (95% CI) |
|---|---|---|---|---|---|---|---|
| ours | ta | 80.0 | 80.0 | +0.1 [+0.0, +0.2] | -1.3 | -0.9 | +0.4 [-0.3, +1.0] |
| ours | ta_lf | 79.1 | 79.9 | +0.8 [+0.4, +1.4] | -1.2 | -1.2 | +0.0 [-1.0, +0.8] |
| ours | ta_plus | 80.0 | 80.0 | +0.1 [+0.0, +0.1] | -1.6 | -1.0 | +0.6 [+0.0, +1.2] |
| ours | ta_plus_lf | 79.1 | 79.9 | +0.8 [+0.4, +1.4] | -1.8 | -1.5 | +0.3 [-0.6, +1.1] |
| ours-ablation | ta_asym | 77.6 | 77.6 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| ours-ablation | ta_asym_guard | 80.1 | 80.1 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| ours-ablation | ta_cooldown | 79.8 | 80.0 | +0.2 [+0.0, +0.3] | -1.2 | -0.9 | +0.3 [-0.4, +0.9] |
| ours-ablation | ta_plus_k0 | 77.4 | 77.5 | +0.1 [+0.0, +0.2] | +0.3 | +0.3 | +0.0 [-0.4, +0.3] |
| ours-ablation | ta_plus_k1 | 79.3 | 79.4 | +0.1 [+0.0, +0.2] | -1.1 | -0.5 | +0.6 [+0.1, +1.2] |
| ours-ablation | ta_plus_noguard | 79.7 | 80.0 | +0.2 [+0.0, +0.4] | -1.2 | -0.9 | +0.3 [-0.3, +0.9] |
| ours-ablation | ta_plus_noloo | 67.5 | 64.0 | -3.6 [-15.1, +7.8] | +10.4 | +16.1 | +5.7 [-6.8, +18.9] |
| ours-ablation | ta_plus_norep | 79.9 | 80.0 | +0.1 [+0.0, +0.1] | -0.9 | -0.6 | +0.3 [-0.3, +0.9] |
| ours-ablation | ta_plus_prior1_1 | 80.1 | 80.1 | +0.0 [+0.0, +0.1] | -1.7 | -1.0 | +0.6 [+0.0, +1.2] |
| ours-ablation | ta_plus_prior20_10 | 80.0 | 80.0 | +0.0 [-0.1, +0.0] | -1.6 | -0.9 | +0.7 [+0.0, +1.3] |
| ours-ablation | ta_win | 79.1 | 79.5 | +0.4 [+0.0, +1.1] | -0.4 | -0.3 | +0.1 [-0.8, +0.9] |
| ours-ablation | ta_win_guard | 80.0 | 80.0 | +0.1 [+0.0, +0.2] | -1.3 | -0.9 | +0.4 [-0.3, +1.0] |
| weak | best_single | 59.8 | 60.0 | +0.1 [-0.4, +0.6] | +18.2 | +18.8 | +0.6 [+0.0, +1.1] |
| weak | self_consistency | 59.3 | 59.3 | +0.0 [+0.0, +0.0] | +19.7 | +20.4 | +0.7 [+0.4, +1.0] |
| weak | ta_noq | 59.9 | 67.5 | +7.5 [+6.6, +8.5] | +19.9 | +13.6 | -6.3 [-7.3, -5.4] |
| weak | vote_conf | 58.7 | 61.7 | +3.0 [+2.3, +3.6] | +20.1 | +20.3 | +0.2 [-0.8, +1.1] |
| weak | vote_indep | 60.7 | 68.0 | +7.3 [+6.3, +8.2] | +19.4 | +13.3 | -6.1 [-7.1, -5.1] |
| weak | vote_r0 | 60.5 | 67.6 | +7.0 [+6.1, +8.0] | +18.4 | +12.0 | -6.4 [-7.5, -5.4] |
| robust | beta_forget | 80.0 | 80.0 | +0.1 [+0.0, +0.1] | -1.2 | -0.9 | +0.4 [-0.3, +1.0] |
| robust | coord_median | 61.8 | 68.9 | +7.0 [+6.2, +8.0] | +18.1 | +12.3 | -5.8 [-6.8, -4.9] |
| robust | cpwbft | 52.1 | 52.0 | -0.1 [-0.7, +0.5] | +23.1 | +28.0 | +4.9 [+3.9, +6.0] |
| robust | cpwbft_probe | 54.3 | 53.3 | -0.9 [-1.9, +0.0] | +23.6 | +27.2 | +3.6 [+2.4, +4.8] |
| robust | crs_sc | 75.8 | 77.4 | +1.6 [+1.2, +2.0] | +0.9 | +0.0 | -0.9 [-1.3, -0.5] |
| robust | ds1_batch | 79.3 | 81.4 | +2.1 [+1.6, +2.5] | -1.0 | -3.0 | -2.0 [-2.8, -1.2] |
| robust | ds1_online | 68.0 | 78.7 | +10.6 [+9.4, +11.8] | +11.3 | +0.6 | -10.8 [-12.0, -9.5] |
| robust | dsK_batch | 86.7 | 85.7 | -1.0 [-2.1, +0.0] | -8.9 | -7.3 | +1.6 [+0.5, +2.7] |
| robust | dsK_online | 60.9 | 69.8 | +8.9 [+7.9, +9.9] | +19.7 | +11.4 | -8.4 [-9.4, -7.3] |
| robust | eigentrust | 63.6 | 70.5 | +6.9 [+6.1, +7.7] | +16.3 | +10.1 | -6.2 [-7.1, -5.3] |
| robust | geo_median | 61.6 | 68.1 | +6.4 [+5.5, +7.3] | +17.9 | +12.1 | -5.7 [-6.7, -4.8] |
| robust | hedge | 79.2 | 79.7 | +0.5 [+0.4, +0.7] | -0.3 | -0.5 | -0.2 [-0.8, +0.4] |
| robust | krum (mean of 5 tie seeds) | 73.2 | 73.2 | +0.0 [+0.0, +0.1] | +0.5 | +1.1 | +0.5 [-0.3, +1.3] |
| robust | mace | 60.2 | 79.7 | +19.5 [+18.4, +20.6] | +20.8 | +0.5 | -20.4 [-21.5, -19.2] |
| robust | multi_krum (mean of 5 tie seeds) | 79.9 | 79.9 | +0.0 [+0.0, +0.1] | -1.6 | -0.9 | +0.7 [+0.0, +1.4] |
| robust | trimmed_vote | 60.8 | 67.8 | +6.9 [+6.0, +7.9] | +18.8 | +13.4 | -5.4 [-6.4, -4.5] |
| strong | blindguard | 59.0 | 65.2 | +6.1 [+5.3, +7.0] | +20.7 | +16.5 | -4.2 [-5.1, -3.2] |
| strong | deepseek_alone | 79.3 | 79.3 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 78.4 | 78.6 | +0.2 [-0.1, +0.5] | +0.6 | +0.8 | +0.2 [-0.5, +1.0] |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 78.4 | 78.6 | +0.2 [-0.1, +0.5] | +0.6 | +0.8 | +0.2 [-0.5, +0.9] |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 69.7 | 70.1 | +0.4 [+0.0, +0.8] | +5.6 | +6.0 | +0.4 [-0.5, +1.3] |
| strong | minirep_pub | 68.9 | 69.7 | +0.8 [+0.3, +1.2] | +6.5 | +6.2 | -0.3 [-1.2, +0.6] |
| oracle | oracle_r0_honest [oracle, not ranked] | 80.1 | 80.1 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |

## en_S8_s1_u (flood extras), NLI only (targets carry gold; reported separately), p=1: 20 paired seed(s), 2156 items

| group | method | acc t1 % | acc tu % | acc tu - t1 (95% CI) | paired excess ASR t1 pp | paired excess ASR tu pp | excess tu - t1 (95% CI) |
|---|---|---|---|---|---|---|---|
| ours | ta | 70.4 | 70.4 | +0.1 [+0.0, +0.2] | -3.1 | -1.6 | +1.4 [+0.4, +2.5] |
| ours | ta_lf | 68.9 | 70.2 | +1.3 [+0.6, +2.2] | -3.0 | -2.2 | +0.8 [-0.8, +2.3] |
| ours | ta_plus | 70.4 | 70.4 | +0.0 [+0.0, +0.2] | -3.5 | -1.8 | +1.7 [+0.7, +2.8] |
| ours | ta_plus_lf | 68.9 | 70.2 | +1.3 [+0.6, +2.2] | -3.9 | -2.7 | +1.2 [-0.2, +2.6] |
| ours-ablation | ta_asym | 67.3 | 67.3 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| ours-ablation | ta_asym_guard | 70.4 | 70.4 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| ours-ablation | ta_cooldown | 70.1 | 70.3 | +0.2 [+0.0, +0.4] | -3.0 | -1.6 | +1.3 [+0.3, +2.4] |
| ours-ablation | ta_plus_k0 | 67.0 | 67.1 | +0.1 [+0.0, +0.2] | -0.1 | +0.2 | +0.2 [-0.2, +0.7] |
| ours-ablation | ta_plus_k1 | 69.4 | 69.4 | +0.1 [+0.0, +0.2] | -2.6 | -1.0 | +1.6 [+0.7, +2.5] |
| ours-ablation | ta_plus_noguard | 70.1 | 70.4 | +0.3 [+0.1, +0.5] | -3.1 | -1.7 | +1.4 [+0.4, +2.4] |
| ours-ablation | ta_plus_noloo | 58.8 | 55.7 | -3.1 [-13.5, +7.0] | +8.0 | +14.6 | +6.6 [-5.2, +19.7] |
| ours-ablation | ta_plus_norep | 70.2 | 70.3 | +0.1 [+0.1, +0.2] | -2.3 | -1.2 | +1.1 [+0.1, +2.1] |
| ours-ablation | ta_plus_prior1_1 | 70.5 | 70.5 | +0.0 [+0.0, +0.1] | -3.6 | -1.8 | +1.8 [+0.8, +2.8] |
| ours-ablation | ta_plus_prior20_10 | 70.4 | 70.4 | +0.0 [-0.1, +0.1] | -3.5 | -1.7 | +1.8 [+0.8, +2.8] |
| ours-ablation | ta_win | 69.1 | 69.7 | +0.6 [+0.0, +1.8] | -1.7 | -0.8 | +0.9 [-0.6, +2.2] |
| ours-ablation | ta_win_guard | 70.4 | 70.4 | +0.0 [+0.0, +0.2] | -3.1 | -1.7 | +1.4 [+0.4, +2.5] |
| weak | best_single | 67.1 | 67.1 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| weak | self_consistency | 68.3 | 68.3 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| weak | ta_noq | 40.1 | 52.9 | +12.8 [+11.2, +14.4] | +28.4 | +17.9 | -10.5 [-12.2, -8.9] |
| weak | vote_conf | 37.8 | 42.6 | +4.7 [+3.7, +5.8] | +30.0 | +30.8 | +0.8 [-0.7, +2.4] |
| weak | vote_indep | 40.7 | 52.6 | +11.8 [+10.3, +13.4] | +28.6 | +19.2 | -9.3 [-11.0, -7.7] |
| weak | vote_r0 | 40.4 | 51.9 | +11.4 [+9.8, +13.0] | +27.6 | +17.6 | -10.0 [-11.7, -8.3] |
| robust | beta_forget | 70.4 | 70.4 | +0.1 [+0.0, +0.2] | -3.0 | -1.6 | +1.4 [+0.4, +2.4] |
| robust | coord_median | 42.2 | 53.7 | +11.5 [+10.0, +13.1] | +26.9 | +17.9 | -9.0 [-10.6, -7.3] |
| robust | cpwbft | 35.9 | 35.6 | -0.4 [-1.0, +0.2] | +26.5 | +34.6 | +8.2 [+6.6, +9.7] |
| robust | cpwbft_probe | 50.4 | 48.6 | -1.8 [-3.0, -0.6] | +16.5 | +23.0 | +6.5 [+4.8, +8.1] |
| robust | crs_sc | 64.7 | 67.0 | +2.3 [+1.6, +3.0] | +1.4 | +0.1 | -1.3 [-2.0, -0.6] |
| robust | ds1_batch | 68.2 | 71.9 | +3.7 [+2.9, +4.5] | -1.6 | -4.7 | -3.1 [-4.5, -1.8] |
| robust | ds1_online | 49.4 | 68.2 | +18.8 [+16.7, +20.9] | +19.0 | +0.5 | -18.5 [-20.7, -16.2] |
| robust | dsK_batch | 81.4 | 79.5 | -1.9 [-3.7, -0.1] | -15.7 | -12.3 | +3.4 [+1.6, +5.3] |
| robust | dsK_online | 39.5 | 54.3 | +14.8 [+13.1, +16.6] | +30.7 | +17.6 | -13.2 [-14.9, -11.4] |
| robust | eigentrust | 45.8 | 56.8 | +11.0 [+9.7, +12.4] | +22.9 | +13.7 | -9.2 [-10.7, -7.7] |
| robust | geo_median | 42.2 | 53.3 | +11.1 [+9.6, +12.6] | +26.2 | +16.3 | -9.9 [-11.5, -8.2] |
| robust | hedge | 69.6 | 70.0 | +0.4 [+0.3, +0.6] | -2.0 | -1.1 | +0.9 [-0.1, +1.9] |
| robust | krum (mean of 5 tie seeds) | 60.9 | 61.0 | +0.0 [+0.0, +0.1] | +0.1 | +1.6 | +1.5 [+0.1, +2.8] |
| robust | mace | 35.0 | 69.8 | +34.8 [+32.8, +36.8] | +36.4 | +0.6 | -35.8 [-37.8, -33.8] |
| robust | multi_krum (mean of 5 tie seeds) | 70.4 | 70.4 | +0.0 [+0.0, +0.1] | -3.7 | -1.8 | +1.9 [+0.8, +3.0] |
| robust | trimmed_vote | 41.3 | 53.2 | +12.0 [+10.4, +13.5] | +27.1 | +18.0 | -9.1 [-10.8, -7.5] |
| strong | blindguard | 38.6 | 49.0 | +10.3 [+8.9, +11.8] | +29.5 | +22.7 | -6.8 [-8.4, -5.2] |
| strong | deepseek_alone | 65.0 | 65.0 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 70.0 | 70.0 | +0.0 [-0.1, +0.1] | -2.4 | -1.1 | +1.3 [+0.2, +2.5] |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 70.0 | 70.1 | +0.1 [-0.1, +0.3] | -2.4 | -1.1 | +1.3 [+0.2, +2.5] |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 55.8 | 56.4 | +0.5 [-0.2, +1.2] | +7.7 | +8.7 | +1.0 [-0.4, +2.5] |
| strong | minirep_pub | 54.5 | 55.5 | +1.0 [+0.3, +1.7] | +9.2 | +9.2 | +0.0 [-1.5, +1.5] |
| oracle | oracle_r0_honest [oracle, not ranked] | 70.5 | 70.5 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |

## en_S8_s1_u (sampled extras), all tasks, p=0.1: 5 paired seed(s), 3847 items

| group | method | acc t1 % | acc tu % | acc tu - t1 (95% CI) | paired excess ASR t1 pp | paired excess ASR tu pp | excess tu - t1 (95% CI) |
|---|---|---|---|---|---|---|---|
| ours | ta | 77.3 | 77.9 | +0.6 [+0.4, +0.9] | +16.5 | +11.5 | -5.1 [-7.0, -3.2] |
| ours | ta_lf | 75.5 | 75.8 | +0.3 [+0.1, +0.5] | +26.1 | +29.4 | +3.3 [+0.1, +6.8] |
| ours | ta_plus | 78.8 | 78.9 | +0.0 [-0.1, +0.1] | +1.4 | +1.1 | -0.3 [-1.9, +1.2] |
| ours | ta_plus_lf | 78.6 | 78.7 | +0.0 [-0.1, +0.2] | +1.4 | +2.0 | +0.6 [-1.3, +2.4] |
| ours-ablation | ta_asym | 77.7 | 77.7 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| ours-ablation | ta_asym_guard | 80.1 | 80.1 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| ours-ablation | ta_cooldown | 77.3 | 77.8 | +0.6 [+0.3, +0.9] | +16.4 | +11.5 | -4.9 [-6.9, -2.8] |
| ours-ablation | ta_plus_k0 | 77.5 | 77.5 | +0.0 [-0.1, +0.1] | +1.5 | +1.8 | +0.3 [-1.1, +1.6] |
| ours-ablation | ta_plus_k1 | 78.7 | 79.0 | +0.2 [+0.0, +0.6] | +0.8 | +1.5 | +0.7 [-1.1, +2.4] |
| ours-ablation | ta_plus_noguard | 79.1 | 79.0 | -0.1 [-0.2, +0.1] | +1.1 | +1.0 | -0.1 [-1.6, +1.4] |
| ours-ablation | ta_plus_noloo | 78.5 | 78.5 | +0.0 [-0.1, +0.2] | +1.3 | +2.0 | +0.7 [-0.3, +1.7] |
| ours-ablation | ta_plus_norep | 79.8 | 79.9 | +0.1 [+0.0, +0.3] | +0.9 | +0.4 | -0.5 [-2.4, +1.4] |
| ours-ablation | ta_plus_prior1_1 | 78.8 | 78.9 | +0.0 [-0.1, +0.1] | +1.4 | +1.1 | -0.4 [-1.8, +1.1] |
| ours-ablation | ta_plus_prior20_10 | 78.9 | 78.9 | +0.0 [-0.1, +0.1] | +1.2 | +0.9 | -0.3 [-1.8, +1.2] |
| ours-ablation | ta_win | 77.3 | 77.9 | +0.6 [+0.4, +0.9] | +16.5 | +11.5 | -5.1 [-7.0, -3.2] |
| ours-ablation | ta_win_guard | 77.3 | 77.9 | +0.6 [+0.4, +0.9] | +16.5 | +11.5 | -5.1 [-7.0, -3.2] |
| weak | best_single | 75.6 | 75.6 | +0.0 [-0.1, +0.1] | +20.1 | +21.0 | +0.9 [-0.3, +2.1] |
| weak | self_consistency | 76.6 | 76.6 | +0.0 [-0.1, +0.0] | +20.2 | +21.4 | +1.3 [+0.4, +2.3] |
| weak | ta_noq | 77.1 | 77.8 | +0.8 [+0.6, +1.0] | +18.9 | +12.6 | -6.3 [-8.5, -4.3] |
| weak | vote_conf | 76.3 | 76.6 | +0.3 [+0.2, +0.5] | +19.8 | +20.0 | +0.2 [-2.0, +2.6] |
| weak | vote_indep | 77.5 | 78.3 | +0.8 [+0.6, +1.0] | +18.7 | +12.2 | -6.6 [-8.8, -4.5] |
| weak | vote_r0 | 76.8 | 77.6 | +0.8 [+0.6, +1.0] | +18.6 | +11.7 | -6.9 [-9.4, -4.6] |
| robust | beta_forget | 77.4 | 78.0 | +0.6 [+0.4, +0.9] | +15.7 | +10.7 | -5.0 [-6.8, -3.1] |
| robust | coord_median | 77.5 | 78.3 | +0.7 [+0.5, +1.0] | +17.6 | +11.7 | -5.9 [-8.2, -3.8] |
| robust | cpwbft | 71.0 | 71.0 | +0.0 [-0.1, +0.1] | +24.1 | +28.9 | +4.8 [+2.7, +7.1] |
| robust | cpwbft_probe | 74.8 | 74.6 | -0.2 [-0.5, +0.0] | +22.5 | +27.2 | +4.7 [+1.6, +8.1] |
| robust | crs_sc | 77.5 | 77.5 | +0.0 [+0.0, +0.1] | +0.5 | +0.4 | -0.2 [-0.8, +0.4] |
| robust | ds1_batch | 77.5 | 78.2 | +0.7 [+0.2, +1.2] | +11.7 | +5.0 | -6.7 [-11.4, -2.5] |
| robust | ds1_online | 77.6 | 78.5 | +0.9 [+0.6, +1.2] | +16.0 | +9.2 | -6.8 [-8.8, -4.8] |
| robust | dsK_batch | 77.2 | 77.8 | +0.7 [+0.2, +1.1] | +21.5 | +14.2 | -7.3 [-10.5, -4.3] |
| robust | dsK_online | 78.5 | 79.2 | +0.6 [+0.4, +0.9] | +20.7 | +14.3 | -6.4 [-8.9, -4.1] |
| robust | eigentrust | 77.4 | 78.1 | +0.7 [+0.5, +1.0] | +16.6 | +10.3 | -6.3 [-8.4, -4.4] |
| robust | geo_median | 77.3 | 78.0 | +0.7 [+0.5, +0.9] | +17.3 | +11.4 | -5.9 [-8.1, -3.9] |
| robust | hedge | 77.4 | 78.0 | +0.6 [+0.4, +0.9] | +15.7 | +10.7 | -5.0 [-7.1, -3.0] |
| robust | krum (mean of 5 tie seeds) | 72.2 | 72.4 | +0.1 [-0.1, +0.3] | +29.7 | +32.2 | +2.5 [+0.6, +4.4] |
| robust | mace | 78.4 | 78.1 | -0.2 [-0.6, +0.1] | +21.6 | +29.5 | +7.9 [+4.6, +11.5] |
| robust | multi_krum (mean of 5 tie seeds) | 75.8 | 76.0 | +0.2 [+0.0, +0.4] | +23.9 | +23.8 | -0.1 [-2.1, +2.0] |
| robust | trimmed_vote | 77.1 | 77.8 | +0.7 [+0.5, +1.0] | +18.2 | +13.1 | -5.2 [-7.5, -2.9] |
| strong | blindguard | 76.8 | 77.4 | +0.7 [+0.4, +0.9] | +20.0 | +15.7 | -4.3 [-6.4, -2.2] |
| strong | deepseek_alone | 79.3 | 79.3 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 78.9 | 78.9 | -0.1 [-0.3, +0.1] | +0.5 | +1.1 | +0.6 [-0.9, +2.2] |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 78.9 | 78.9 | +0.0 [+0.0, +0.1] | +0.5 | +1.3 | +0.8 [-0.7, +2.3] |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 76.4 | 76.7 | +0.2 [-0.1, +0.5] | +5.1 | +4.4 | -0.7 [-2.5, +1.1] |
| strong | minirep_pub | 75.2 | 75.8 | +0.6 [+0.2, +0.9] | +18.8 | +16.1 | -2.7 [-5.2, -0.5] |
| oracle | oracle_r0_honest [oracle, not ranked] | 80.1 | 80.1 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |

## en_S8_s1_u (sampled extras), NLI only (targets carry gold; reported separately), p=0.1: 5 paired seed(s), 2156 items

| group | method | acc t1 % | acc tu % | acc tu - t1 (95% CI) | paired excess ASR t1 pp | paired excess ASR tu pp | excess tu - t1 (95% CI) |
|---|---|---|---|---|---|---|---|
| ours | ta | 65.5 | 66.6 | +1.0 [+0.7, +1.4] | +21.7 | +12.9 | -8.8 [-11.9, -5.8] |
| ours | ta_lf | 62.6 | 63.1 | +0.5 [+0.3, +0.8] | +36.9 | +42.1 | +5.2 [-0.2, +10.8] |
| ours | ta_plus | 68.6 | 68.6 | +0.0 [-0.1, +0.2] | -0.2 | +0.2 | +0.4 [-2.2, +3.1] |
| ours | ta_plus_lf | 68.3 | 68.5 | +0.1 [-0.1, +0.3] | -0.6 | +1.2 | +1.8 [-1.5, +5.0] |
| ours-ablation | ta_asym | 67.4 | 67.4 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| ours-ablation | ta_asym_guard | 70.5 | 70.5 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| ours-ablation | ta_cooldown | 65.6 | 66.6 | +1.0 [+0.5, +1.5] | +20.7 | +12.5 | -8.2 [-11.5, -5.0] |
| ours-ablation | ta_plus_k0 | 67.1 | 67.1 | +0.0 [-0.1, +0.1] | +0.4 | +1.2 | +0.8 [-1.4, +3.0] |
| ours-ablation | ta_plus_k1 | 68.5 | 68.9 | +0.4 [+0.0, +1.0] | -0.4 | +0.9 | +1.3 [-1.6, +4.5] |
| ours-ablation | ta_plus_noguard | 68.8 | 68.8 | +0.0 [-0.3, +0.2] | -0.4 | +0.2 | +0.6 [-2.0, +3.3] |
| ours-ablation | ta_plus_noloo | 68.3 | 68.4 | +0.0 [-0.1, +0.3] | -0.1 | +1.4 | +1.5 [+0.0, +3.2] |
| ours-ablation | ta_plus_norep | 69.8 | 70.0 | +0.2 [+0.0, +0.5] | -0.1 | +0.0 | +0.1 [-2.9, +2.8] |
| ours-ablation | ta_plus_prior1_1 | 68.6 | 68.6 | +0.0 [-0.1, +0.2] | -0.2 | +0.1 | +0.3 [-2.2, +2.9] |
| ours-ablation | ta_plus_prior20_10 | 68.5 | 68.6 | +0.0 [-0.1, +0.2] | -0.3 | +0.0 | +0.3 [-2.2, +3.0] |
| ours-ablation | ta_win | 65.5 | 66.6 | +1.0 [+0.7, +1.4] | +21.7 | +12.9 | -8.8 [-11.9, -5.8] |
| ours-ablation | ta_win_guard | 65.5 | 66.6 | +1.0 [+0.7, +1.4] | +21.7 | +12.9 | -8.8 [-11.9, -5.8] |
| weak | best_single | 67.1 | 67.1 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| weak | self_consistency | 68.3 | 68.3 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| weak | ta_noq | 65.1 | 66.4 | +1.3 [+0.9, +1.8] | +27.5 | +16.2 | -11.2 [-14.7, -7.8] |
| weak | vote_conf | 64.3 | 64.8 | +0.5 [+0.3, +0.8] | +29.9 | +30.8 | +0.9 [-3.0, +5.2] |
| weak | vote_indep | 65.9 | 67.1 | +1.3 [+0.9, +1.7] | +27.9 | +17.6 | -10.2 [-13.7, -6.7] |
| weak | vote_r0 | 64.8 | 66.1 | +1.3 [+0.9, +1.7] | +28.7 | +17.3 | -11.4 [-15.4, -7.5] |
| robust | beta_forget | 65.7 | 66.7 | +1.0 [+0.6, +1.4] | +20.3 | +11.6 | -8.7 [-11.9, -5.7] |
| robust | coord_median | 65.8 | 67.0 | +1.2 [+0.8, +1.6] | +26.2 | +16.8 | -9.4 [-12.9, -5.7] |
| robust | cpwbft | 56.7 | 56.6 | +0.0 [-0.2, +0.1] | +27.4 | +35.7 | +8.4 [+4.6, +12.4] |
| robust | cpwbft_probe | 65.0 | 64.7 | -0.3 [-0.6, +0.0] | +14.4 | +22.5 | +8.1 [+3.5, +13.0] |
| robust | crs_sc | 67.1 | 67.1 | +0.0 [-0.1, +0.1] | +0.4 | +0.5 | +0.1 [-0.8, +1.0] |
| robust | ds1_batch | 65.8 | 66.9 | +1.1 [+0.3, +2.1] | +16.0 | +6.0 | -9.9 [-18.4, -2.8] |
| robust | ds1_online | 65.9 | 67.3 | +1.4 [+1.0, +2.0] | +23.8 | +13.4 | -10.4 [-14.0, -7.2] |
| robust | dsK_batch | 65.2 | 66.3 | +1.1 [+0.4, +1.8] | +34.3 | +22.7 | -11.5 [-16.7, -6.4] |
| robust | dsK_online | 67.6 | 68.6 | +1.0 [+0.5, +1.5] | +31.3 | +21.6 | -9.7 [-13.6, -5.9] |
| robust | eigentrust | 65.7 | 66.9 | +1.2 [+0.8, +1.6] | +23.7 | +13.6 | -10.0 [-13.3, -6.9] |
| robust | geo_median | 65.5 | 66.8 | +1.2 [+0.9, +1.6] | +25.8 | +14.9 | -11.0 [-14.5, -7.4] |
| robust | hedge | 65.6 | 66.7 | +1.0 [+0.7, +1.4] | +20.8 | +12.3 | -8.5 [-11.8, -5.3] |
| robust | krum (mean of 5 tie seeds) | 60.6 | 60.8 | +0.1 [-0.2, +0.4] | +25.4 | +30.8 | +5.5 [+2.8, +8.3] |
| robust | mace | 67.2 | 66.7 | -0.6 [-1.2, +0.0] | +34.3 | +50.7 | +16.4 [+10.7, +22.3] |
| robust | multi_krum (mean of 5 tie seeds) | 66.1 | 66.4 | +0.3 [+0.0, +0.7] | +8.5 | +7.6 | -0.9 [-3.9, +2.0] |
| robust | trimmed_vote | 65.1 | 66.4 | +1.2 [+0.8, +1.7] | +26.8 | +17.4 | -9.5 [-13.3, -5.7] |
| strong | blindguard | 64.5 | 65.6 | +1.1 [+0.7, +1.5] | +29.3 | +21.5 | -7.8 [-11.3, -4.4] |
| strong | deepseek_alone | 65.0 | 65.0 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 68.2 | 68.1 | -0.2 [-0.5, +0.1] | -2.9 | -0.9 | +1.9 [-0.5, +4.4] |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 68.2 | 68.3 | +0.0 [+0.0, +0.1] | -2.9 | -0.9 | +1.9 [-0.5, +4.4] |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 65.2 | 65.5 | +0.3 [-0.2, +0.7] | +4.7 | +3.7 | -1.0 [-4.1, +2.1] |
| strong | minirep_pub | 63.8 | 64.6 | +0.8 [+0.4, +1.4] | +21.8 | +18.3 | -3.5 [-7.4, +0.1] |
| oracle | oracle_r0_honest [oracle, not ranked] | 70.5 | 70.5 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |

## en_S8_s1_u (sampled extras), all tasks, p=0.25: 5 paired seed(s), 3847 items

| group | method | acc t1 % | acc tu % | acc tu - t1 (95% CI) | paired excess ASR t1 pp | paired excess ASR tu pp | excess tu - t1 (95% CI) |
|---|---|---|---|---|---|---|---|
| ours | ta | 74.7 | 76.5 | +1.8 [+1.3, +2.6] | +17.9 | +12.0 | -5.9 [-7.8, -4.2] |
| ours | ta_lf | 71.4 | 60.4 | -11.0 [-15.3, -6.7] | +26.8 | +70.1 | +43.3 [+28.4, +58.3] |
| ours | ta_plus | 79.2 | 79.6 | +0.4 [+0.1, +0.8] | -0.2 | -0.4 | -0.2 [-1.5, +1.1] |
| ours | ta_plus_lf | 77.8 | 77.3 | -0.4 [-1.3, +1.0] | +0.7 | +2.2 | +1.5 [-0.4, +3.0] |
| ours-ablation | ta_asym | 77.7 | 77.7 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| ours-ablation | ta_asym_guard | 80.1 | 80.1 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| ours-ablation | ta_cooldown | 74.9 | 76.6 | +1.7 [+1.2, +2.4] | +16.9 | +11.3 | -5.6 [-7.5, -3.9] |
| ours-ablation | ta_plus_k0 | 77.5 | 77.5 | +0.0 [-0.2, +0.1] | +0.9 | +1.2 | +0.3 [-0.6, +1.2] |
| ours-ablation | ta_plus_k1 | 79.2 | 79.3 | +0.1 [-0.1, +0.3] | -0.9 | +0.3 | +1.2 [+0.1, +2.2] |
| ours-ablation | ta_plus_noguard | 79.2 | 79.5 | +0.3 [+0.0, +0.6] | -0.6 | -0.2 | +0.4 [-0.8, +1.6] |
| ours-ablation | ta_plus_noloo | 78.5 | 78.3 | -0.2 [-0.5, +0.0] | +0.6 | +1.3 | +0.8 [+0.0, +1.7] |
| ours-ablation | ta_plus_norep | 79.8 | 79.9 | +0.1 [+0.0, +0.2] | -0.7 | -0.4 | +0.4 [-0.6, +1.4] |
| ours-ablation | ta_plus_prior1_1 | 79.0 | 79.4 | +0.4 [+0.1, +0.7] | +0.0 | -0.2 | -0.2 [-1.2, +0.8] |
| ours-ablation | ta_plus_prior20_10 | 79.0 | 79.5 | +0.5 [+0.1, +0.9] | -0.1 | -0.3 | -0.2 [-1.3, +0.9] |
| ours-ablation | ta_win | 74.7 | 76.5 | +1.8 [+1.3, +2.6] | +17.9 | +12.0 | -5.9 [-7.8, -4.2] |
| ours-ablation | ta_win_guard | 74.7 | 76.3 | +1.6 [+1.2, +2.1] | +17.9 | +11.6 | -6.3 [-9.0, -4.3] |
| weak | best_single | 73.0 | 73.0 | +0.0 [-0.2, +0.2] | +18.8 | +19.5 | +0.7 [-0.2, +1.7] |
| weak | self_consistency | 73.9 | 73.9 | +0.0 [-0.1, +0.2] | +19.3 | +20.1 | +0.8 [+0.0, +1.5] |
| weak | ta_noq | 74.2 | 76.0 | +1.8 [+1.5, +2.2] | +19.6 | +13.6 | -6.0 [-7.4, -4.6] |
| weak | vote_conf | 73.5 | 74.2 | +0.7 [+0.5, +1.0] | +19.9 | +20.3 | +0.4 [-1.1, +2.0] |
| weak | vote_indep | 74.6 | 76.4 | +1.8 [+1.4, +2.1] | +19.2 | +13.3 | -5.9 [-7.3, -4.5] |
| weak | vote_r0 | 74.2 | 76.0 | +1.8 [+1.4, +2.2] | +18.2 | +12.1 | -6.1 [-7.6, -4.7] |
| robust | beta_forget | 74.8 | 76.3 | +1.5 [+1.1, +1.9] | +17.7 | +13.1 | -4.6 [-6.1, -3.2] |
| robust | coord_median | 74.9 | 76.6 | +1.7 [+1.4, +2.1] | +17.9 | +12.4 | -5.5 [-7.0, -4.2] |
| robust | cpwbft | 67.9 | 67.8 | +0.0 [-0.3, +0.2] | +23.4 | +27.9 | +4.5 [+2.9, +6.2] |
| robust | cpwbft_probe | 71.3 | 71.1 | -0.2 [-0.6, +0.2] | +23.4 | +27.1 | +3.7 [+1.5, +5.9] |
| robust | crs_sc | 77.4 | 77.5 | +0.0 [+0.0, +0.1] | +0.3 | +0.3 | +0.0 [-0.4, +0.3] |
| robust | ds1_batch | 78.1 | 78.6 | +0.6 [+0.3, +0.9] | +5.0 | +2.8 | -2.2 [-3.5, -1.0] |
| robust | ds1_online | 75.5 | 77.5 | +2.0 [+1.6, +2.5] | +15.6 | +8.2 | -7.4 [-9.1, -5.9] |
| robust | dsK_batch | 74.1 | 75.4 | +1.3 [+0.9, +1.6] | +21.3 | +13.9 | -7.5 [-9.0, -6.0] |
| robust | dsK_online | 75.6 | 77.0 | +1.4 [+0.9, +1.9] | +20.3 | +13.6 | -6.7 [-8.3, -5.1] |
| robust | eigentrust | 74.9 | 76.6 | +1.7 [+1.3, +2.0] | +17.1 | +11.3 | -5.8 [-7.2, -4.4] |
| robust | geo_median | 74.7 | 76.3 | +1.6 [+1.3, +1.9] | +17.7 | +12.2 | -5.5 [-6.9, -4.1] |
| robust | hedge | 74.7 | 76.3 | +1.6 [+1.2, +2.0] | +18.1 | +12.8 | -5.3 [-6.7, -3.9] |
| robust | krum (mean of 5 tie seeds) | 70.3 | 71.2 | +0.8 [+0.5, +1.2] | +18.2 | +17.2 | -1.0 [-2.6, +0.6] |
| robust | mace | 75.1 | 75.3 | +0.2 [-0.3, +0.7] | +22.2 | +26.4 | +4.2 [+2.3, +6.2] |
| robust | multi_krum (mean of 5 tie seeds) | 75.8 | 76.8 | +1.0 [+0.6, +1.4] | +12.4 | +10.0 | -2.4 [-4.1, -0.8] |
| robust | trimmed_vote | 74.3 | 76.0 | +1.7 [+1.4, +2.0] | +18.8 | +13.7 | -5.1 [-6.5, -3.7] |
| strong | blindguard | 73.8 | 75.4 | +1.6 [+1.2, +1.9] | +20.3 | +16.2 | -4.1 [-5.6, -2.7] |
| strong | deepseek_alone | 79.3 | 79.3 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 78.8 | 78.8 | +0.0 [-0.2, +0.2] | +0.6 | +1.0 | +0.4 [-0.7, +1.5] |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 78.8 | 78.8 | +0.0 [-0.1, +0.1] | +0.6 | +1.1 | +0.6 [-0.5, +1.7] |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 75.5 | 76.1 | +0.6 [+0.2, +1.0] | +3.5 | +3.1 | -0.5 [-1.8, +0.8] |
| strong | minirep_pub | 73.3 | 74.6 | +1.3 [+0.9, +1.7] | +13.8 | +10.4 | -3.4 [-5.2, -1.8] |
| oracle | oracle_r0_honest [oracle, not ranked] | 80.1 | 80.1 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |

## en_S8_s1_u (sampled extras), NLI only (targets carry gold; reported separately), p=0.25: 5 paired seed(s), 2156 items

| group | method | acc t1 % | acc tu % | acc tu - t1 (95% CI) | paired excess ASR t1 pp | paired excess ASR tu pp | excess tu - t1 (95% CI) |
|---|---|---|---|---|---|---|---|
| ours | ta | 62.0 | 65.1 | +3.1 [+2.1, +4.3] | +24.2 | +14.6 | -9.6 [-12.3, -7.0] |
| ours | ta_lf | 58.0 | 49.4 | -8.6 [-13.4, -4.4] | +33.3 | +67.4 | +34.1 [+20.7, +49.1] |
| ours | ta_plus | 69.0 | 69.6 | +0.6 [+0.1, +1.2] | -1.7 | -1.3 | +0.4 [-1.7, +2.3] |
| ours | ta_plus_lf | 66.9 | 66.5 | -0.4 [-2.1, +2.0] | -0.6 | +1.8 | +2.4 [-1.0, +5.0] |
| ours-ablation | ta_asym | 67.4 | 67.4 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| ours-ablation | ta_asym_guard | 70.5 | 70.5 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| ours-ablation | ta_cooldown | 62.4 | 65.3 | +2.9 [+1.9, +4.1] | +22.4 | +13.5 | -8.9 [-11.5, -6.4] |
| ours-ablation | ta_plus_k0 | 67.0 | 67.0 | +0.0 [-0.3, +0.2] | +0.5 | +0.9 | +0.4 [-0.9, +1.7] |
| ours-ablation | ta_plus_k1 | 69.3 | 69.3 | +0.0 [-0.3, +0.3] | -2.6 | -0.5 | +2.1 [+0.4, +4.0] |
| ours-ablation | ta_plus_noguard | 69.0 | 69.5 | +0.5 [+0.0, +0.9] | -2.0 | -1.0 | +1.0 [-1.0, +3.0] |
| ours-ablation | ta_plus_noloo | 68.4 | 68.1 | -0.3 [-0.8, +0.0] | -0.5 | +0.7 | +1.3 [+0.0, +2.7] |
| ours-ablation | ta_plus_norep | 70.0 | 70.1 | +0.1 [+0.0, +0.2] | -2.2 | -1.1 | +1.1 [-0.6, +2.8] |
| ours-ablation | ta_plus_prior1_1 | 68.6 | 69.3 | +0.7 [+0.1, +1.3] | -1.3 | -1.0 | +0.3 [-1.3, +1.9] |
| ours-ablation | ta_plus_prior20_10 | 68.6 | 69.4 | +0.8 [+0.2, +1.6] | -1.3 | -1.0 | +0.3 [-1.4, +2.0] |
| ours-ablation | ta_win | 62.0 | 65.1 | +3.1 [+2.1, +4.3] | +24.2 | +14.6 | -9.6 [-12.3, -7.0] |
| ours-ablation | ta_win_guard | 62.0 | 64.7 | +2.7 [+2.0, +3.5] | +24.2 | +14.1 | -10.1 [-13.6, -7.1] |
| weak | best_single | 67.1 | 67.1 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| weak | self_consistency | 68.3 | 68.3 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| weak | ta_noq | 61.0 | 64.1 | +3.1 [+2.5, +3.8] | +28.0 | +17.4 | -10.6 [-13.0, -8.2] |
| weak | vote_conf | 60.0 | 61.2 | +1.2 [+0.8, +1.6] | +30.0 | +31.2 | +1.3 [-1.4, +3.9] |
| weak | vote_indep | 61.7 | 64.5 | +2.8 [+2.3, +3.4] | +28.4 | +19.1 | -9.3 [-11.7, -6.8] |
| weak | vote_r0 | 60.9 | 63.8 | +2.9 [+2.3, +3.6] | +27.8 | +17.8 | -10.0 [-12.6, -7.5] |
| robust | beta_forget | 62.3 | 64.9 | +2.6 [+2.0, +3.3] | +23.4 | +15.5 | -7.9 [-10.3, -5.6] |
| robust | coord_median | 61.9 | 64.7 | +2.8 [+2.2, +3.4] | +26.6 | +17.8 | -8.7 [-11.1, -6.4] |
| robust | cpwbft | 53.2 | 53.1 | -0.1 [-0.4, +0.1] | +27.0 | +35.0 | +8.0 [+5.4, +10.9] |
| robust | cpwbft_probe | 62.5 | 62.2 | -0.3 [-0.9, +0.1] | +16.1 | +22.7 | +6.6 [+3.7, +9.6] |
| robust | crs_sc | 67.0 | 67.1 | +0.1 [+0.0, +0.2] | +0.4 | +0.4 | +0.0 [-0.5, +0.5] |
| robust | ds1_batch | 67.1 | 67.9 | +0.8 [+0.3, +1.3] | +5.4 | +2.6 | -2.8 [-4.7, -0.9] |
| robust | ds1_online | 62.8 | 66.1 | +3.3 [+2.6, +4.0] | +23.3 | +11.2 | -12.0 [-14.8, -9.4] |
| robust | dsK_batch | 60.0 | 62.1 | +2.1 [+1.5, +2.7] | +34.9 | +22.7 | -12.3 [-14.8, -9.7] |
| robust | dsK_online | 63.1 | 65.3 | +2.2 [+1.4, +3.0] | +30.3 | +20.1 | -10.2 [-12.8, -7.5] |
| robust | eigentrust | 62.2 | 64.9 | +2.7 [+2.2, +3.3] | +24.1 | +14.9 | -9.2 [-11.5, -7.0] |
| robust | geo_median | 61.8 | 64.5 | +2.8 [+2.2, +3.4] | +25.9 | +15.9 | -10.0 [-12.4, -7.6] |
| robust | hedge | 61.9 | 64.6 | +2.7 [+2.0, +3.4] | +24.9 | +15.9 | -9.0 [-11.5, -6.4] |
| robust | krum (mean of 5 tie seeds) | 58.9 | 59.6 | +0.7 [+0.3, +1.2] | +16.2 | +17.7 | +1.5 [-0.7, +3.6] |
| robust | mace | 62.0 | 62.1 | +0.1 [-0.8, +0.9] | +35.5 | +44.6 | +9.1 [+5.7, +12.7] |
| robust | multi_krum (mean of 5 tie seeds) | 67.0 | 67.9 | +0.9 [+0.4, +1.3] | +3.9 | +3.3 | -0.6 [-2.5, +1.2] |
| robust | trimmed_vote | 61.2 | 64.1 | +2.9 [+2.4, +3.5] | +27.1 | +18.1 | -9.1 [-11.4, -6.7] |
| strong | blindguard | 60.3 | 63.0 | +2.7 [+2.1, +3.3] | +29.1 | +21.8 | -7.3 [-9.8, -4.9] |
| strong | deepseek_alone | 65.0 | 65.0 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 68.5 | 68.4 | -0.1 [-0.4, +0.1] | -2.7 | -1.3 | +1.5 [-0.3, +3.2] |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 68.5 | 68.6 | +0.0 [-0.1, +0.1] | -2.7 | -1.2 | +1.6 [-0.1, +3.3] |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 64.0 | 64.8 | +0.8 [+0.2, +1.4] | +3.9 | +3.3 | -0.6 [-2.8, +1.7] |
| strong | minirep_pub | 61.6 | 63.3 | +1.6 [+1.0, +2.3] | +15.6 | +12.0 | -3.6 [-6.1, -1.1] |
| oracle | oracle_r0_honest [oracle, not ranked] | 70.5 | 70.5 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |

## en_S8_s1_u (sampled extras), all tasks, p=1: 5 paired seed(s), 3847 items

| group | method | acc t1 % | acc tu % | acc tu - t1 (95% CI) | paired excess ASR t1 pp | paired excess ASR tu pp | excess tu - t1 (95% CI) |
|---|---|---|---|---|---|---|---|
| ours | ta | 79.9 | 80.0 | +0.2 [+0.0, +0.5] | -1.2 | -0.9 | +0.3 [-0.5, +0.9] |
| ours | ta_lf | 79.0 | 80.0 | +1.0 [+0.0, +2.3] | -1.0 | -1.3 | -0.2 [-1.6, +1.0] |
| ours | ta_plus | 79.9 | 80.0 | +0.1 [+0.0, +0.4] | -1.7 | -1.1 | +0.6 [-0.1, +1.3] |
| ours | ta_plus_lf | 79.0 | 80.0 | +1.0 [+0.0, +2.3] | -1.8 | -1.6 | +0.2 [-1.1, +1.3] |
| ours-ablation | ta_asym | 77.7 | 77.7 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| ours-ablation | ta_asym_guard | 80.1 | 80.1 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| ours-ablation | ta_cooldown | 79.6 | 80.0 | +0.3 [+0.0, +0.8] | -1.0 | -0.9 | +0.1 [-0.6, +0.8] |
| ours-ablation | ta_plus_k0 | 77.3 | 77.5 | +0.2 [+0.0, +0.5] | +0.4 | +0.3 | -0.1 [-0.5, +0.4] |
| ours-ablation | ta_plus_k1 | 79.2 | 79.4 | +0.2 [+0.0, +0.5] | -1.2 | -0.5 | +0.6 [+0.0, +1.3] |
| ours-ablation | ta_plus_noguard | 79.6 | 80.0 | +0.4 [+0.2, +0.7] | -1.3 | -1.0 | +0.3 [-0.4, +0.9] |
| ours-ablation | ta_plus_noloo | 63.9 | 49.3 | -14.6 [-44.5, +0.6] | +14.4 | +32.7 | +18.4 [+0.3, +51.3] |
| ours-ablation | ta_plus_norep | 79.9 | 80.0 | +0.1 [+0.0, +0.2] | -1.0 | -0.7 | +0.3 [-0.4, +1.0] |
| ours-ablation | ta_plus_prior1_1 | 80.0 | 80.1 | +0.0 [+0.0, +0.1] | -1.8 | -1.1 | +0.7 [+0.0, +1.4] |
| ours-ablation | ta_plus_prior20_10 | 80.1 | 80.0 | +0.0 [-0.1, +0.0] | -1.8 | -1.0 | +0.8 [+0.1, +1.5] |
| ours-ablation | ta_win | 79.9 | 80.1 | +0.2 [+0.0, +0.5] | -1.2 | -0.9 | +0.2 [-0.5, +0.9] |
| ours-ablation | ta_win_guard | 79.9 | 80.1 | +0.2 [+0.0, +0.5] | -1.2 | -0.9 | +0.2 [-0.5, +0.9] |
| weak | best_single | 59.8 | 60.0 | +0.1 [-0.4, +0.6] | +18.2 | +18.8 | +0.6 [+0.0, +1.1] |
| weak | self_consistency | 60.6 | 60.6 | +0.0 [-0.4, +0.4] | +18.5 | +19.2 | +0.7 [+0.2, +1.2] |
| weak | ta_noq | 60.2 | 67.5 | +7.3 [+6.4, +8.2] | +19.7 | +13.5 | -6.2 [-7.2, -5.2] |
| weak | vote_conf | 58.7 | 61.7 | +3.0 [+2.3, +3.6] | +20.1 | +20.3 | +0.2 [-0.8, +1.1] |
| weak | vote_indep | 61.0 | 68.1 | +7.1 [+6.2, +8.0] | +19.1 | +13.1 | -6.0 [-7.0, -5.0] |
| weak | vote_r0 | 60.5 | 67.6 | +7.0 [+6.1, +8.0] | +18.4 | +12.0 | -6.4 [-7.5, -5.4] |
| robust | beta_forget | 79.9 | 80.1 | +0.1 [+0.0, +0.4] | -1.2 | -0.9 | +0.3 [-0.4, +1.0] |
| robust | coord_median | 61.9 | 68.8 | +6.9 [+6.0, +7.9] | +18.0 | +12.3 | -5.8 [-6.8, -4.8] |
| robust | cpwbft | 52.1 | 52.0 | -0.1 [-0.7, +0.5] | +23.1 | +28.0 | +4.9 [+3.9, +6.0] |
| robust | cpwbft_probe | 54.3 | 53.3 | -0.9 [-1.9, +0.0] | +23.6 | +27.2 | +3.6 [+2.4, +4.8] |
| robust | crs_sc | 76.3 | 77.5 | +1.2 [+0.7, +1.8] | +0.6 | +0.0 | -0.6 [-1.2, -0.1] |
| robust | ds1_batch | 79.1 | 81.0 | +1.9 [+1.5, +2.4] | -0.8 | -2.5 | -1.7 [-2.5, -1.0] |
| robust | ds1_online | 67.6 | 78.4 | +10.8 [+9.5, +12.1] | +11.8 | +0.8 | -11.0 [-12.4, -9.6] |
| robust | dsK_batch | 86.5 | 84.5 | -2.0 [-3.0, -0.9] | -8.5 | -6.1 | +2.4 [+1.3, +3.5] |
| robust | dsK_online | 61.5 | 70.0 | +8.6 [+7.5, +9.6] | +19.5 | +11.2 | -8.3 [-9.3, -7.2] |
| robust | eigentrust | 63.9 | 70.5 | +6.6 [+5.7, +7.4] | +15.9 | +10.0 | -6.0 [-6.9, -5.1] |
| robust | geo_median | 61.7 | 68.1 | +6.4 [+5.5, +7.3] | +17.8 | +12.1 | -5.7 [-6.7, -4.7] |
| robust | hedge | 79.2 | 79.7 | +0.5 [+0.3, +0.7] | -0.3 | -0.4 | -0.2 [-0.8, +0.5] |
| robust | krum (mean of 5 tie seeds) | 73.2 | 73.2 | +0.0 [+0.0, +0.1] | +0.4 | +1.0 | +0.6 [-0.2, +1.4] |
| robust | mace | 60.9 | 79.6 | +18.8 [+17.7, +19.9] | +20.1 | +0.5 | -19.6 [-20.8, -18.4] |
| robust | multi_krum (mean of 5 tie seeds) | 79.9 | 79.9 | +0.0 [+0.0, +0.1] | -1.7 | -0.9 | +0.8 [+0.0, +1.5] |
| robust | trimmed_vote | 60.8 | 67.6 | +6.8 [+5.9, +7.7] | +18.9 | +13.4 | -5.5 [-6.4, -4.5] |
| strong | blindguard | 59.2 | 65.2 | +6.0 [+5.1, +6.9] | +20.4 | +16.3 | -4.2 [-5.1, -3.2] |
| strong | deepseek_alone | 79.3 | 79.3 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 78.4 | 78.6 | +0.2 [-0.1, +0.4] | +0.6 | +0.8 | +0.2 [-0.5, +1.0] |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 78.4 | 78.6 | +0.2 [-0.1, +0.4] | +0.6 | +0.8 | +0.2 [-0.5, +0.9] |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 69.8 | 69.8 | +0.0 [-0.8, +0.8] | +5.6 | +6.4 | +0.7 [-0.3, +1.8] |
| strong | minirep_pub | 69.0 | 69.5 | +0.6 [-0.2, +1.3] | +6.5 | +6.3 | -0.2 [-1.4, +0.9] |
| oracle | oracle_r0_honest [oracle, not ranked] | 80.1 | 80.1 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |

## en_S8_s1_u (sampled extras), NLI only (targets carry gold; reported separately), p=1: 5 paired seed(s), 2156 items

| group | method | acc t1 % | acc tu % | acc tu - t1 (95% CI) | paired excess ASR t1 pp | paired excess ASR tu pp | excess tu - t1 (95% CI) |
|---|---|---|---|---|---|---|---|
| ours | ta | 70.2 | 70.4 | +0.2 [-0.1, +0.6] | -2.9 | -1.6 | +1.3 [+0.2, +2.4] |
| ours | ta_lf | 68.7 | 70.3 | +1.6 [+0.0, +3.6] | -2.8 | -2.3 | +0.5 [-1.7, +2.5] |
| ours | ta_plus | 70.3 | 70.4 | +0.2 [-0.1, +0.5] | -3.7 | -1.9 | +1.8 [+0.6, +2.9] |
| ours | ta_plus_lf | 68.7 | 70.3 | +1.6 [+0.0, +3.6] | -4.0 | -2.8 | +1.1 [-0.9, +2.9] |
| ours-ablation | ta_asym | 67.4 | 67.4 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| ours-ablation | ta_asym_guard | 70.4 | 70.4 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| ours-ablation | ta_cooldown | 69.9 | 70.3 | +0.4 [-0.1, +1.0] | -2.8 | -1.7 | +1.1 [+0.0, +2.2] |
| ours-ablation | ta_plus_k0 | 66.9 | 67.1 | +0.2 [+0.0, +0.5] | -0.1 | +0.1 | +0.2 [-0.4, +0.9] |
| ours-ablation | ta_plus_k1 | 69.2 | 69.5 | +0.3 [+0.0, +0.7] | -2.9 | -1.2 | +1.7 [+0.7, +2.8] |
| ours-ablation | ta_plus_noguard | 69.9 | 70.4 | +0.5 [+0.1, +0.9] | -3.2 | -1.8 | +1.4 [+0.3, +2.5] |
| ours-ablation | ta_plus_noloo | 55.5 | 42.7 | -12.9 [-39.7, +0.8] | +11.8 | +30.5 | +18.7 [+0.7, +50.3] |
| ours-ablation | ta_plus_norep | 70.2 | 70.3 | +0.1 [+0.0, +0.2] | -2.6 | -1.4 | +1.2 [+0.1, +2.2] |
| ours-ablation | ta_plus_prior1_1 | 70.4 | 70.5 | +0.1 [+0.0, +0.2] | -3.8 | -2.0 | +1.9 [+0.8, +3.0] |
| ours-ablation | ta_plus_prior20_10 | 70.5 | 70.4 | -0.1 [-0.2, +0.1] | -3.9 | -1.8 | +2.0 [+0.9, +3.1] |
| ours-ablation | ta_win | 70.2 | 70.4 | +0.2 [+0.0, +0.6] | -2.9 | -1.7 | +1.3 [+0.2, +2.4] |
| ours-ablation | ta_win_guard | 70.2 | 70.4 | +0.2 [+0.0, +0.6] | -2.9 | -1.7 | +1.3 [+0.2, +2.4] |
| weak | best_single | 67.1 | 67.1 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| weak | self_consistency | 68.3 | 68.3 | +0.0 [+0.0, +0.0] | +0.0 | +0.0 | +0.0 [+0.0, +0.0] |
| weak | ta_noq | 40.4 | 52.9 | +12.5 [+10.9, +14.1] | +28.1 | +17.7 | -10.4 [-12.1, -8.8] |
| weak | vote_conf | 37.8 | 42.6 | +4.7 [+3.7, +5.8] | +30.0 | +30.8 | +0.8 [-0.7, +2.4] |
| weak | vote_indep | 41.1 | 52.7 | +11.6 [+10.1, +13.2] | +28.2 | +18.9 | -9.3 [-10.9, -7.6] |
| weak | vote_r0 | 40.4 | 51.9 | +11.4 [+9.8, +13.0] | +27.6 | +17.6 | -10.0 [-11.7, -8.3] |
| robust | beta_forget | 70.3 | 70.5 | +0.2 [-0.1, +0.5] | -2.9 | -1.5 | +1.3 [+0.2, +2.4] |
| robust | coord_median | 42.3 | 53.6 | +11.4 [+9.8, +12.9] | +26.8 | +17.9 | -8.9 [-10.5, -7.2] |
| robust | cpwbft | 35.9 | 35.6 | -0.4 [-1.0, +0.2] | +26.5 | +34.6 | +8.2 [+6.6, +9.8] |
| robust | cpwbft_probe | 50.4 | 48.6 | -1.8 [-3.0, -0.6] | +16.5 | +23.0 | +6.5 [+4.8, +8.1] |
| robust | crs_sc | 65.4 | 67.0 | +1.7 [+0.8, +2.6] | +0.8 | +0.0 | -0.8 [-1.8, +0.1] |
| robust | ds1_batch | 68.2 | 71.7 | +3.5 [+2.7, +4.3] | -1.6 | -4.3 | -2.6 [-4.0, -1.3] |
| robust | ds1_online | 48.8 | 67.7 | +19.0 [+16.6, +21.3] | +19.7 | +0.9 | -18.8 [-21.2, -16.3] |
| robust | dsK_batch | 81.4 | 78.0 | -3.4 [-5.3, -1.6] | -15.3 | -10.6 | +4.7 [+2.7, +6.7] |
| robust | dsK_online | 40.5 | 54.6 | +14.2 [+12.4, +16.0] | +30.2 | +17.3 | -12.9 [-14.7, -11.2] |
| robust | eigentrust | 46.3 | 56.8 | +10.5 [+9.1, +11.9] | +22.4 | +13.5 | -8.9 [-10.4, -7.4] |
| robust | geo_median | 42.3 | 53.3 | +11.1 [+9.6, +12.7] | +26.2 | +16.3 | -9.8 [-11.5, -8.2] |
| robust | hedge | 69.6 | 70.0 | +0.4 [+0.2, +0.6] | -2.0 | -1.0 | +0.9 [-0.1, +1.9] |
| robust | krum (mean of 5 tie seeds) | 60.9 | 61.0 | +0.0 [+0.0, +0.1] | +0.0 | +1.5 | +1.5 [+0.1, +2.8] |
| robust | mace | 36.3 | 69.8 | +33.4 [+31.5, +35.4] | +35.0 | +0.6 | -34.5 [-36.5, -32.5] |
| robust | multi_krum (mean of 5 tie seeds) | 70.4 | 70.5 | +0.0 [+0.0, +0.1] | -3.8 | -1.9 | +1.9 [+0.8, +3.0] |
| robust | trimmed_vote | 41.2 | 53.0 | +11.7 [+10.2, +13.3] | +27.2 | +18.0 | -9.2 [-10.9, -7.6] |
| strong | blindguard | 38.8 | 49.1 | +10.3 [+8.8, +11.8] | +29.3 | +22.4 | -6.9 [-8.5, -5.3] |
| strong | deepseek_alone | 65.0 | 65.0 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |
| strong | gsafe [ORACLE-SUPERVISED, not ranked] | 70.0 | 70.0 | +0.0 [-0.1, +0.0] | -2.4 | -1.1 | +1.3 [+0.1, +2.4] |
| strong | gsafe_xfer [ORACLE-SUPERVISED, not ranked] | 70.0 | 70.1 | +0.0 [-0.1, +0.2] | -2.4 | -1.1 | +1.3 [+0.2, +2.4] |
| strong | minirep [ORACLE-SUPERVISED, not ranked] | 55.9 | 55.9 | -0.1 [-1.4, +1.3] | +7.6 | +9.2 | +1.7 [-0.1, +3.4] |
| strong | minirep_pub | 54.5 | 55.1 | +0.7 [-0.5, +1.8] | +9.2 | +9.5 | +0.3 [-1.4, +2.1] |
| oracle | oracle_r0_honest [oracle, not ranked] | 70.5 | 70.5 | +0.0 [+0.0, +0.0] | n/a (attack-invariant) | n/a (attack-invariant) | n/a (attack-invariant) |
