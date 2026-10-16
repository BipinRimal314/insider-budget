# r5.2 results

Test insiders: 94. Normal users: 1842. Excluded early insiders: 4. Bootstrap resamples: 10000. Each model has 5 seeds. A cell shows the seed-averaged statistic with its 95% bootstrap interval. Each resample draws insiders and normal users once, and the statistic is averaged over the 5 seeds inside the resample.

Counts: 99 insiders in total, 5 started before 2010-07, 1 of those have no test-month rows, 4 are excluded from the metrics, 94 are tested.

## H1: lstm_ae vs iforest, insider recall@10

Metric: mean insider caught@10, paired bootstrap over 94 insiders, 10000 resamples.

- Difference (lstm_ae minus iforest): 0.2489, 95% interval [0.1660, 0.3340].
- bootstrap p < 2/B (0 of B resamples on the other side of zero; B = 10000, 2/B = 0.0002).

## H2: model order by AUC-ROC vs by insider recall@10 (descriptive)

No test was preregistered for H2. The table and the sentences below describe the data and do not test a hypothesis.

| Rank | By AUC-ROC (seed-averaged) | By insider recall@10 (seed-averaged) |
|---|---|---|
| 1 | dense_ae (0.893) | rule (0.383) |
| 2 | iforest (0.876) | lstm_ae (0.379) |
| 3 | lstm_ae (0.814) | dense_ae (0.323) |
| 4 | pca (0.801) | iforest (0.130) |
| 5 | rule (0.648) | pca (0.043) |

The two orders are different.
Swapped pairs whose 95% intervals do not overlap on both metrics: iforest is above lstm_ae by AUC-ROC and below lstm_ae by recall@10; iforest is above rule by AUC-ROC and below rule by recall@10; pca is above rule by AUC-ROC and below rule by recall@10.

## Main run: metrics per model

| Model | insider recall@5 | insider recall@10 | recall@10 seed range (min-max of 5) | insider recall@25 | insider recall@50 | day recall@10 | precision@10 | pooled median delay (days) @10, caught insider-seed pairs | AUC-ROC | AP |
|---|---|---|---|---|---|---|---|---|---|---|
| iforest | 0.040 [0.009, 0.081] | 0.130 [0.077, 0.189] | 0.106-0.170 | 0.321 [0.234, 0.413] | 0.489 [0.398, 0.583] | 0.028 [0.008, 0.054] | 0.010 [0.003, 0.020] | 0.000 [0.000, 1.000] | 0.876 [0.863, 0.889] | 0.008 [0.006, 0.010] |
| pca | 0.011 [0.000, 0.032] | 0.043 [0.011, 0.085] | 0.043-0.043 | 0.213 [0.138, 0.298] | 0.340 [0.245, 0.436] | 0.007 [0.001, 0.016] | 0.002 [0.000, 0.006] | 3.500 [1.000, 44.000] | 0.801 [0.772, 0.826] | 0.007 [0.005, 0.009] |
| dense_ae | 0.228 [0.160, 0.300] | 0.323 [0.249, 0.400] | 0.298-0.351 | 0.526 [0.447, 0.604] | 0.672 [0.596, 0.745] | 0.050 [0.032, 0.073] | 0.018 [0.011, 0.026] | 1.000 [0.000, 5.000] | 0.893 [0.880, 0.906] | 0.014 [0.011, 0.018] |
| lstm_ae | 0.313 [0.232, 0.398] | 0.379 [0.294, 0.468] | 0.319-0.426 | 0.538 [0.451, 0.626] | 0.677 [0.589, 0.762] | 0.062 [0.041, 0.091] | 0.022 [0.015, 0.032] | 0.000 [0.000, 1.000] | 0.814 [0.796, 0.832] | 0.009 [0.007, 0.012] |
| rule | 0.223 [0.138, 0.309] | 0.383 [0.287, 0.479] | 0.383-0.383 | 0.670 [0.574, 0.766] | 0.798 [0.713, 0.872] | 0.052 [0.031, 0.078] | 0.018 [0.011, 0.028] | 0.000 [0.000, 1.000] | 0.648 [0.623, 0.673] | 0.003 [0.002, 0.003] |

## Day recall and precision at every budget

| Model | day recall@5 | day recall@10 | day recall@25 | day recall@50 | precision@5 | precision@10 | precision@25 | precision@50 |
|---|---|---|---|---|---|---|---|---|
| iforest | 0.014 [0.001, 0.032] | 0.028 [0.008, 0.054] | 0.058 [0.030, 0.095] | 0.099 [0.065, 0.144] | 0.010 [0.001, 0.024] | 0.010 [0.003, 0.020] | 0.008 [0.004, 0.014] | 0.007 [0.004, 0.011] |
| pca | 0.001 [0.000, 0.003] | 0.007 [0.001, 0.016] | 0.058 [0.034, 0.083] | 0.124 [0.088, 0.161] | 0.001 [0.000, 0.002] | 0.002 [0.000, 0.006] | 0.008 [0.004, 0.013] | 0.009 [0.006, 0.013] |
| dense_ae | 0.030 [0.017, 0.046] | 0.050 [0.032, 0.073] | 0.102 [0.073, 0.137] | 0.173 [0.131, 0.221] | 0.021 [0.013, 0.033] | 0.018 [0.011, 0.026] | 0.015 [0.010, 0.020] | 0.012 [0.009, 0.016] |
| lstm_ae | 0.044 [0.028, 0.065] | 0.062 [0.041, 0.091] | 0.101 [0.072, 0.138] | 0.156 [0.119, 0.200] | 0.031 [0.020, 0.045] | 0.022 [0.015, 0.032] | 0.014 [0.010, 0.020] | 0.011 [0.008, 0.015] |
| rule | 0.028 [0.014, 0.047] | 0.052 [0.031, 0.078] | 0.111 [0.083, 0.145] | 0.195 [0.157, 0.239] | 0.020 [0.010, 0.034] | 0.018 [0.011, 0.028] | 0.016 [0.011, 0.021] | 0.014 [0.011, 0.018] |

## Ablation: clean training (label=1 rows removed as training targets)

| Model | recall@10 main | recall@10 clean | AUC main | AUC clean | AP main | AP clean |
|---|---|---|---|---|---|---|
| iforest | 0.130 [0.077, 0.189] | 0.136 [0.081, 0.198] | 0.876 [0.863, 0.889] | 0.877 [0.864, 0.889] | 0.008 [0.006, 0.010] | 0.008 [0.006, 0.010] |
| pca | 0.043 [0.011, 0.085] | 0.043 [0.011, 0.085] | 0.801 [0.772, 0.826] | 0.802 [0.773, 0.828] | 0.007 [0.005, 0.009] | 0.007 [0.005, 0.009] |
| dense_ae | 0.323 [0.249, 0.400] | 0.323 [0.249, 0.400] | 0.893 [0.880, 0.906] | 0.899 [0.886, 0.911] | 0.014 [0.011, 0.018] | 0.015 [0.012, 0.020] |
| lstm_ae | 0.379 [0.294, 0.468] | 0.394 [0.309, 0.481] | 0.814 [0.796, 0.832] | 0.817 [0.800, 0.835] | 0.009 [0.007, 0.012] | 0.009 [0.007, 0.013] |
| rule | 0.383 [0.287, 0.479] | 0.383 [0.287, 0.479] | 0.648 [0.623, 0.673] | 0.648 [0.623, 0.673] | 0.003 [0.002, 0.003] | 0.003 [0.002, 0.003] |

Full clean-train table:

| Model | insider recall@5 | insider recall@10 | recall@10 seed range (min-max of 5) | insider recall@25 | insider recall@50 | day recall@10 | precision@10 | pooled median delay (days) @10, caught insider-seed pairs | AUC-ROC | AP |
|---|---|---|---|---|---|---|---|---|---|---|
| iforest | 0.043 [0.011, 0.083] | 0.136 [0.081, 0.198] | 0.117-0.160 | 0.319 [0.230, 0.413] | 0.477 [0.385, 0.570] | 0.028 [0.008, 0.055] | 0.010 [0.003, 0.021] | 0.000 [0.000, 2.500] | 0.877 [0.864, 0.889] | 0.008 [0.006, 0.010] |
| pca | 0.011 [0.000, 0.032] | 0.043 [0.011, 0.085] | 0.043-0.043 | 0.213 [0.138, 0.298] | 0.330 [0.234, 0.426] | 0.007 [0.001, 0.016] | 0.002 [0.000, 0.006] | 3.500 [1.000, 44.000] | 0.802 [0.773, 0.828] | 0.007 [0.005, 0.009] |
| dense_ae | 0.240 [0.174, 0.311] | 0.323 [0.249, 0.400] | 0.298-0.383 | 0.496 [0.415, 0.577] | 0.649 [0.570, 0.726] | 0.048 [0.031, 0.070] | 0.017 [0.011, 0.025] | 1.000 [0.000, 6.000] | 0.899 [0.886, 0.911] | 0.015 [0.012, 0.020] |
| lstm_ae | 0.326 [0.249, 0.406] | 0.394 [0.309, 0.481] | 0.351-0.447 | 0.543 [0.453, 0.632] | 0.670 [0.585, 0.755] | 0.065 [0.043, 0.092] | 0.023 [0.016, 0.032] | 0.000 [0.000, 1.000] | 0.817 [0.800, 0.835] | 0.009 [0.007, 0.013] |
| rule | 0.223 [0.138, 0.309] | 0.383 [0.287, 0.479] | 0.383-0.383 | 0.670 [0.574, 0.766] | 0.798 [0.713, 0.872] | 0.052 [0.031, 0.078] | 0.018 [0.011, 0.028] | 0.000 [0.000, 1.000] | 0.648 [0.623, 0.673] | 0.003 [0.002, 0.003] |

## Sensitivity: every grid point in models.GRIDS (seed 0)

Recall@10 is for the single seed 0 file of that grid point, with its 95% bootstrap interval. LSTM rows also show the H1 difference against the iforest default (seed 0, one file each), paired bootstrap. "p < 2/B" means 0 of B resamples were on the other side of zero (B = 10000, 2/B = 0.0002).

Seed 0 is the seed used for the grid. Its insider recall@10 against the seed mean: lstm_ae 0.351 against 0.379 (below the 5-seed mean); iforest 0.106 against 0.130 (below the 5-seed mean).

| Model | Grid point | Recall@10 (seed 0) | H1 difference (lstm_ae only) |
|---|---|---|---|
| dense_ae | latent=4 | 0.383 [0.287, 0.479] | n/a |
| dense_ae | latent=6 (default) | 0.330 [0.234, 0.426] | n/a |
| lstm_ae | window=3, latent=4 | 0.426 [0.330, 0.532] | 0.3191 [0.2234, 0.4149], p < 2/B |
| lstm_ae | window=3, latent=8 (default) | 0.351 [0.255, 0.447] | 0.2447 [0.1489, 0.3404], p < 2/B |
| lstm_ae | window=7, latent=4 | 0.330 [0.234, 0.426] | 0.2234 [0.1277, 0.3191], p < 2/B |
| lstm_ae | window=7, latent=8 | 0.277 [0.191, 0.372] | 0.1702 [0.0851, 0.2553], p = 0.0002 |
| lstm_ae | window=14, latent=4 | 0.181 [0.106, 0.266] | 0.0745 [-0.0106, 0.1596], p = 0.1008 |
| lstm_ae | window=14, latent=8 | 0.287 [0.202, 0.383] | 0.1809 [0.0851, 0.2766], p = 0.0002 |
| iforest | n_estimators=100 (default) | 0.106 [0.053, 0.170] | n/a |
| iforest | n_estimators=300 | 0.106 [0.053, 0.170] | n/a |
| pca | var=0.9 (default) | 0.043 [0.011, 0.085] | n/a |
| pca | var=0.95 | 0.011 [0.000, 0.032] | n/a |

## Provenance

- Git commits in score sidecars: c01c53a854836f10d517f73567a391647ef04299
- Features sha256 in score sidecars: 82500bb0b5a0e62f7e6f33f49118f2bf04c4116e864b7f21c0d8e5e18d4235a5
- Score files: 58. Bootstrap resamples: 10000.
