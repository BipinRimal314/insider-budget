# r5.2 results (Phase 4)

Test insiders: 94. Normal users: 1842. Excluded early insiders: 4. Bootstrap resamples: 10000. Each model has 5 seeds. A cell shows the seed-averaged statistic with its 95% bootstrap interval. Each resample draws insiders and normal users once, and the statistic is averaged over the 5 seeds inside the resample.

Counts: 99 insiders in total, 5 started before 2010-07, 1 of those have no test-month rows, 4 are excluded from the metrics, 94 are tested.

## H1: lstm_ae vs iforest, insider recall@10

Metric: mean insider caught@10, paired bootstrap over 94 insiders, 10000 resamples.

- Difference (lstm_ae minus iforest): 0.2574, 95% interval [0.1765, 0.3404].
- bootstrap p < 2/B (0 of B resamples on the other side of zero; B = 10000, 2/B = 0.0002).

## H2: model order by AUC-ROC vs by insider recall@10 (descriptive)

No test was preregistered for H2. The table and the sentences below describe the data and do not test a hypothesis.

| Rank | By AUC-ROC (seed-averaged) | By insider recall@10 (seed-averaged) |
|---|---|---|
| 1 | dense_ae (0.903) | dense_ae (0.479) |
| 2 | iforest (0.877) | lstm_ae (0.387) |
| 3 | lstm_ae (0.815) | rule (0.383) |
| 4 | pca (0.803) | iforest (0.130) |
| 5 | rule (0.650) | pca (0.043) |

The two orders are different.
Swapped pairs whose 95% intervals do not overlap on both metrics: iforest is above lstm_ae by AUC-ROC and below lstm_ae by recall@10; iforest is above rule by AUC-ROC and below rule by recall@10; pca is above rule by AUC-ROC and below rule by recall@10.

## Main run: metrics per model

| Model | insider recall@5 | insider recall@10 | recall@10 seed range (min-max of 5) | insider recall@25 | insider recall@50 | day recall@10 | precision@10 | pooled median delay (days) @10, caught insider-seed pairs | AUC-ROC | AP |
|---|---|---|---|---|---|---|---|---|---|---|
| iforest | 0.040 [0.009, 0.081] | 0.130 [0.077, 0.189] | 0.106-0.170 | 0.328 [0.240, 0.417] | 0.487 [0.396, 0.581] | 0.028 [0.008, 0.054] | 0.010 [0.003, 0.020] | 0.000 [0.000, 1.000] | 0.877 [0.864, 0.890] | 0.008 [0.006, 0.010] |
| pca | 0.011 [0.000, 0.032] | 0.043 [0.011, 0.085] | 0.043-0.043 | 0.223 [0.138, 0.309] | 0.340 [0.245, 0.436] | 0.007 [0.001, 0.016] | 0.002 [0.000, 0.006] | 3.500 [1.000, 44.000] | 0.803 [0.775, 0.828] | 0.007 [0.005, 0.009] |
| dense_ae | 0.379 [0.302, 0.455] | 0.479 [0.400, 0.557] | 0.436-0.553 | 0.617 [0.536, 0.696] | 0.717 [0.638, 0.794] | 0.061 [0.045, 0.080] | 0.022 [0.016, 0.029] | 1.000 [0.000, 2.000] | 0.903 [0.891, 0.914] | 0.014 [0.011, 0.018] |
| lstm_ae | 0.313 [0.234, 0.398] | 0.387 [0.302, 0.474] | 0.351-0.415 | 0.545 [0.457, 0.632] | 0.677 [0.589, 0.762] | 0.063 [0.041, 0.092] | 0.023 [0.015, 0.032] | 0.000 [0.000, 1.000] | 0.815 [0.798, 0.833] | 0.009 [0.007, 0.012] |
| rule | 0.223 [0.138, 0.309] | 0.383 [0.287, 0.479] | 0.383-0.383 | 0.670 [0.574, 0.766] | 0.809 [0.723, 0.883] | 0.052 [0.031, 0.078] | 0.018 [0.011, 0.028] | 0.000 [0.000, 1.000] | 0.650 [0.625, 0.674] | 0.003 [0.002, 0.003] |

## Day recall and precision at every budget

| Model | day recall@5 | day recall@10 | day recall@25 | day recall@50 | precision@5 | precision@10 | precision@25 | precision@50 |
|---|---|---|---|---|---|---|---|---|
| iforest | 0.014 [0.001, 0.032] | 0.028 [0.008, 0.054] | 0.059 [0.031, 0.095] | 0.099 [0.064, 0.143] | 0.010 [0.001, 0.024] | 0.010 [0.003, 0.020] | 0.008 [0.004, 0.014] | 0.007 [0.004, 0.010] |
| pca | 0.001 [0.000, 0.003] | 0.007 [0.001, 0.016] | 0.058 [0.035, 0.083] | 0.124 [0.088, 0.159] | 0.001 [0.000, 0.002] | 0.002 [0.000, 0.006] | 0.008 [0.004, 0.013] | 0.009 [0.006, 0.013] |
| dense_ae | 0.040 [0.029, 0.054] | 0.061 [0.045, 0.080] | 0.111 [0.084, 0.145] | 0.183 [0.141, 0.234] | 0.028 [0.021, 0.038] | 0.022 [0.016, 0.029] | 0.016 [0.012, 0.021] | 0.013 [0.010, 0.017] |
| lstm_ae | 0.043 [0.028, 0.063] | 0.063 [0.041, 0.092] | 0.102 [0.072, 0.140] | 0.156 [0.119, 0.201] | 0.031 [0.020, 0.044] | 0.023 [0.015, 0.032] | 0.015 [0.010, 0.020] | 0.011 [0.008, 0.015] |
| rule | 0.028 [0.014, 0.047] | 0.052 [0.031, 0.078] | 0.112 [0.083, 0.147] | 0.199 [0.161, 0.242] | 0.020 [0.010, 0.034] | 0.018 [0.011, 0.028] | 0.016 [0.012, 0.021] | 0.014 [0.011, 0.018] |

## Ablation: clean training (label=1 rows removed as training targets)

| Model | recall@10 main | recall@10 clean | AUC main | AUC clean | AP main | AP clean |
|---|---|---|---|---|---|---|
| iforest | 0.130 [0.077, 0.189] | 0.138 [0.081, 0.202] | 0.877 [0.864, 0.890] | 0.878 [0.865, 0.890] | 0.008 [0.006, 0.010] | 0.008 [0.006, 0.010] |
| pca | 0.043 [0.011, 0.085] | 0.043 [0.011, 0.085] | 0.803 [0.775, 0.828] | 0.804 [0.776, 0.830] | 0.007 [0.005, 0.009] | 0.007 [0.005, 0.009] |
| dense_ae | 0.479 [0.400, 0.557] | 0.485 [0.402, 0.566] | 0.903 [0.891, 0.914] | 0.901 [0.888, 0.912] | 0.014 [0.011, 0.018] | 0.014 [0.011, 0.018] |
| lstm_ae | 0.387 [0.302, 0.474] | 0.417 [0.330, 0.506] | 0.815 [0.798, 0.833] | 0.818 [0.801, 0.836] | 0.009 [0.007, 0.012] | 0.009 [0.007, 0.013] |
| rule | 0.383 [0.287, 0.479] | 0.383 [0.287, 0.479] | 0.650 [0.625, 0.674] | 0.650 [0.625, 0.674] | 0.003 [0.002, 0.003] | 0.003 [0.002, 0.003] |

Full clean-train table:

| Model | insider recall@5 | insider recall@10 | recall@10 seed range (min-max of 5) | insider recall@25 | insider recall@50 | day recall@10 | precision@10 | pooled median delay (days) @10, caught insider-seed pairs | AUC-ROC | AP |
|---|---|---|---|---|---|---|---|---|---|---|
| iforest | 0.045 [0.013, 0.085] | 0.138 [0.081, 0.202] | 0.117-0.160 | 0.326 [0.238, 0.417] | 0.477 [0.385, 0.570] | 0.028 [0.008, 0.055] | 0.010 [0.003, 0.021] | 0.000 [0.000, 1.000] | 0.878 [0.865, 0.890] | 0.008 [0.006, 0.010] |
| pca | 0.011 [0.000, 0.032] | 0.043 [0.011, 0.085] | 0.043-0.043 | 0.223 [0.138, 0.309] | 0.319 [0.223, 0.415] | 0.007 [0.001, 0.016] | 0.002 [0.000, 0.006] | 3.500 [1.000, 44.000] | 0.804 [0.776, 0.830] | 0.007 [0.005, 0.009] |
| dense_ae | 0.381 [0.311, 0.453] | 0.485 [0.402, 0.566] | 0.415-0.543 | 0.591 [0.506, 0.674] | 0.704 [0.623, 0.781] | 0.060 [0.046, 0.078] | 0.022 [0.016, 0.028] | 1.000 [0.000, 1.000] | 0.901 [0.888, 0.912] | 0.014 [0.011, 0.018] |
| lstm_ae | 0.334 [0.253, 0.419] | 0.417 [0.330, 0.506] | 0.372-0.468 | 0.560 [0.470, 0.649] | 0.668 [0.583, 0.753] | 0.068 [0.046, 0.096] | 0.024 [0.017, 0.033] | 0.000 [0.000, 1.000] | 0.818 [0.801, 0.836] | 0.009 [0.007, 0.013] |
| rule | 0.223 [0.138, 0.309] | 0.383 [0.287, 0.479] | 0.383-0.383 | 0.670 [0.574, 0.766] | 0.809 [0.723, 0.883] | 0.052 [0.031, 0.078] | 0.018 [0.011, 0.028] | 0.000 [0.000, 1.000] | 0.650 [0.625, 0.674] | 0.003 [0.002, 0.003] |

## Sensitivity: every grid point in models.GRIDS (seed 0)

Recall@10 is for the single seed 0 file of that grid point, with its 95% bootstrap interval. LSTM rows also show the H1 difference against the iforest default (seed 0, one file each), paired bootstrap. "p < 2/B" means 0 of B resamples were on the other side of zero (B = 10000, 2/B = 0.0002).

Seed 0 is the seed used for the grid. Its insider recall@10 against the seed mean: lstm_ae 0.383 against 0.387 (below the 5-seed mean); iforest 0.106 against 0.130 (below the 5-seed mean).

| Model | Grid point | Recall@10 (seed 0) | H1 difference (lstm_ae only) |
|---|---|---|---|
| dense_ae | latent=4 (default) | 0.457 [0.362, 0.553] | n/a |
| dense_ae | latent=6 | 0.362 [0.266, 0.457] | n/a |
| lstm_ae | window=3, latent=4 | 0.457 [0.362, 0.564] | 0.3511 [0.2553, 0.4468], p < 2/B |
| lstm_ae | window=3, latent=8 (default) | 0.383 [0.287, 0.479] | 0.2766 [0.1809, 0.3723], p < 2/B |
| lstm_ae | window=7, latent=4 | 0.330 [0.234, 0.426] | 0.2234 [0.1277, 0.3191], p < 2/B |
| lstm_ae | window=7, latent=8 | 0.309 [0.223, 0.404] | 0.2021 [0.1170, 0.2979], p < 2/B |
| lstm_ae | window=14, latent=4 | 0.213 [0.138, 0.298] | 0.1064 [0.0213, 0.1915], p = 0.0178 |
| lstm_ae | window=14, latent=8 | 0.266 [0.181, 0.351] | 0.1596 [0.0638, 0.2553], p = 0.0012 |
| iforest | n_estimators=100 (default) | 0.106 [0.053, 0.170] | n/a |
| iforest | n_estimators=300 | 0.106 [0.053, 0.170] | n/a |
| pca | var=0.9 (default) | 0.043 [0.011, 0.085] | n/a |
| pca | var=0.95 | 0.011 [0.000, 0.032] | n/a |

## Provenance

- Git commits in score sidecars: 471b5c0f8e2f5307a861969840f22e8c9879980e
- Features sha256 in score sidecars: 3b181499dff07c760a2e296051dfb32ef3d3db3d25c8409e28c80864e8e68e13
- Score files: 58. Bootstrap resamples: 10000.
