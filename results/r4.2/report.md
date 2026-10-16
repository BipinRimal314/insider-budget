# r4.2 results

Test insiders: 64. Normal users: 900. Excluded early insiders: 4. Bootstrap resamples: 10000. Each model has 5 seeds. A cell shows the seed-averaged statistic with its 95% bootstrap interval. Each resample draws insiders and normal users once, and the statistic is averaged over the 5 seeds inside the resample.

Counts: 70 insiders in total, 6 started before 2010-07, 2 of those have no test-month rows, 4 are excluded from the metrics, 64 are tested.

## H1: lstm_ae vs iforest, insider recall@10

Metric: mean insider caught@10, paired bootstrap over 64 insiders, 10000 resamples.

- Difference (lstm_ae minus iforest): 0.3281, 95% interval [0.2188, 0.4345].
- bootstrap p < 2/B (0 of B resamples on the other side of zero; B = 10000, 2/B = 0.0002).

## H2: model order by AUC-ROC vs by insider recall@10 (descriptive)

No test was preregistered for H2. The table and the sentences below describe the data and do not test a hypothesis.

| Rank | By AUC-ROC (seed-averaged) | By insider recall@10 (seed-averaged) |
|---|---|---|
| 1 | dense_ae (0.900) | dense_ae (0.738) |
| 2 | iforest (0.844) | lstm_ae (0.694) |
| 3 | lstm_ae (0.825) | rule (0.609) |
| 4 | pca (0.775) | iforest (0.366) |
| 5 | rule (0.645) | pca (0.141) |

The two orders are different.
Swapped pairs whose 95% intervals do not overlap on both metrics: iforest is above rule by AUC-ROC and below rule by recall@10; pca is above rule by AUC-ROC and below rule by recall@10.

## Main run: metrics per model

| Model | insider recall@5 | insider recall@10 | recall@10 seed range (min-max of 5) | insider recall@25 | insider recall@50 | day recall@10 | precision@10 | pooled median delay (days) @10, caught insider-seed pairs | AUC-ROC | AP |
|---|---|---|---|---|---|---|---|---|---|---|
| iforest | 0.216 [0.128, 0.312] | 0.366 [0.259, 0.475] | 0.344-0.406 | 0.656 [0.550, 0.756] | 0.887 [0.812, 0.950] | 0.073 [0.027, 0.152] | 0.019 [0.007, 0.043] | 0.000 [0.000, 0.000] | 0.844 [0.819, 0.870] | 0.013 [0.009, 0.026] |
| pca | 0.031 [0.000, 0.078] | 0.141 [0.062, 0.234] | 0.141-0.141 | 0.469 [0.344, 0.594] | 0.734 [0.625, 0.844] | 0.018 [0.007, 0.031] | 0.005 [0.002, 0.009] | 8.000 [4.000, 12.000] | 0.775 [0.746, 0.804] | 0.008 [0.006, 0.011] |
| dense_ae | 0.581 [0.503, 0.659] | 0.738 [0.653, 0.819] | 0.719-0.766 | 0.859 [0.791, 0.919] | 0.938 [0.887, 0.978] | 0.113 [0.089, 0.144] | 0.030 [0.023, 0.038] | 0.000 [0.000, 1.012] | 0.900 [0.888, 0.912] | 0.024 [0.019, 0.030] |
| lstm_ae | 0.566 [0.459, 0.672] | 0.694 [0.600, 0.787] | 0.641-0.734 | 0.866 [0.784, 0.938] | 0.919 [0.853, 0.972] | 0.115 [0.084, 0.158] | 0.030 [0.023, 0.040] | 0.000 [0.000, 1.000] | 0.825 [0.805, 0.847] | 0.017 [0.013, 0.024] |
| rule | 0.516 [0.391, 0.641] | 0.609 [0.484, 0.734] | 0.609-0.609 | 0.781 [0.672, 0.875] | 0.891 [0.812, 0.953] | 0.121 [0.079, 0.176] | 0.032 [0.019, 0.050] | 0.000 [0.000, 2.000] | 0.645 [0.613, 0.678] | 0.004 [0.003, 0.005] |

## Day recall and precision at every budget

| Model | day recall@5 | day recall@10 | day recall@25 | day recall@50 | precision@5 | precision@10 | precision@25 | precision@50 |
|---|---|---|---|---|---|---|---|---|
| iforest | 0.047 [0.012, 0.114] | 0.073 [0.027, 0.152] | 0.128 [0.070, 0.216] | 0.248 [0.181, 0.340] | 0.025 [0.006, 0.066] | 0.019 [0.007, 0.043] | 0.014 [0.007, 0.024] | 0.013 [0.009, 0.019] |
| pca | 0.002 [0.000, 0.006] | 0.018 [0.007, 0.031] | 0.092 [0.065, 0.121] | 0.196 [0.152, 0.245] | 0.001 [0.000, 0.004] | 0.005 [0.002, 0.009] | 0.010 [0.006, 0.014] | 0.010 [0.007, 0.014] |
| dense_ae | 0.069 [0.052, 0.092] | 0.113 [0.089, 0.144] | 0.209 [0.168, 0.261] | 0.340 [0.285, 0.404] | 0.037 [0.028, 0.047] | 0.030 [0.023, 0.038] | 0.022 [0.017, 0.029] | 0.018 [0.014, 0.023] |
| lstm_ae | 0.077 [0.053, 0.111] | 0.115 [0.084, 0.158] | 0.198 [0.154, 0.256] | 0.288 [0.233, 0.355] | 0.041 [0.030, 0.055] | 0.030 [0.023, 0.040] | 0.021 [0.016, 0.027] | 0.015 [0.012, 0.020] |
| rule | 0.075 [0.046, 0.116] | 0.121 [0.079, 0.176] | 0.245 [0.181, 0.319] | 0.348 [0.281, 0.423] | 0.040 [0.022, 0.067] | 0.032 [0.019, 0.050] | 0.026 [0.017, 0.037] | 0.019 [0.013, 0.025] |

## Ablation: clean training (label=1 rows removed as training targets)

| Model | recall@10 main | recall@10 clean | AUC main | AUC clean | AP main | AP clean |
|---|---|---|---|---|---|---|
| iforest | 0.366 [0.259, 0.475] | 0.366 [0.256, 0.475] | 0.844 [0.819, 0.870] | 0.845 [0.820, 0.870] | 0.013 [0.009, 0.026] | 0.013 [0.009, 0.024] |
| pca | 0.141 [0.062, 0.234] | 0.156 [0.078, 0.250] | 0.775 [0.746, 0.804] | 0.776 [0.747, 0.806] | 0.008 [0.006, 0.011] | 0.009 [0.006, 0.011] |
| dense_ae | 0.738 [0.653, 0.819] | 0.691 [0.609, 0.769] | 0.900 [0.888, 0.912] | 0.895 [0.883, 0.908] | 0.024 [0.019, 0.030] | 0.023 [0.019, 0.029] |
| lstm_ae | 0.694 [0.600, 0.787] | 0.734 [0.637, 0.828] | 0.825 [0.805, 0.847] | 0.830 [0.811, 0.852] | 0.017 [0.013, 0.024] | 0.018 [0.014, 0.026] |
| rule | 0.609 [0.484, 0.734] | 0.609 [0.484, 0.734] | 0.645 [0.613, 0.678] | 0.645 [0.613, 0.678] | 0.004 [0.003, 0.005] | 0.004 [0.003, 0.005] |

Full clean-train table:

| Model | insider recall@5 | insider recall@10 | recall@10 seed range (min-max of 5) | insider recall@25 | insider recall@50 | day recall@10 | precision@10 | pooled median delay (days) @10, caught insider-seed pairs | AUC-ROC | AP |
|---|---|---|---|---|---|---|---|---|---|---|
| iforest | 0.228 [0.141, 0.325] | 0.366 [0.256, 0.475] | 0.344-0.406 | 0.681 [0.581, 0.775] | 0.878 [0.806, 0.941] | 0.072 [0.027, 0.151] | 0.019 [0.007, 0.043] | 0.000 [0.000, 0.000] | 0.845 [0.820, 0.870] | 0.013 [0.009, 0.024] |
| pca | 0.031 [0.000, 0.078] | 0.156 [0.078, 0.250] | 0.156-0.156 | 0.453 [0.328, 0.578] | 0.734 [0.625, 0.844] | 0.018 [0.008, 0.030] | 0.005 [0.002, 0.009] | 7.000 [4.000, 12.000] | 0.776 [0.747, 0.806] | 0.009 [0.006, 0.011] |
| dense_ae | 0.541 [0.456, 0.625] | 0.691 [0.609, 0.769] | 0.656-0.734 | 0.866 [0.797, 0.928] | 0.950 [0.909, 0.981] | 0.104 [0.081, 0.135] | 0.028 [0.021, 0.036] | 0.000 [0.000, 2.000] | 0.895 [0.883, 0.908] | 0.023 [0.019, 0.029] |
| lstm_ae | 0.597 [0.494, 0.700] | 0.734 [0.637, 0.828] | 0.688-0.781 | 0.863 [0.791, 0.925] | 0.941 [0.891, 0.981] | 0.118 [0.088, 0.160] | 0.031 [0.024, 0.041] | 0.000 [0.000, 1.000] | 0.830 [0.811, 0.852] | 0.018 [0.014, 0.026] |
| rule | 0.516 [0.391, 0.641] | 0.609 [0.484, 0.734] | 0.609-0.609 | 0.781 [0.672, 0.875] | 0.891 [0.812, 0.953] | 0.121 [0.079, 0.176] | 0.032 [0.019, 0.050] | 0.000 [0.000, 2.000] | 0.645 [0.613, 0.678] | 0.004 [0.003, 0.005] |

## Sensitivity: every grid point in models.GRIDS (seed 0)

Recall@10 is for the single seed 0 file of that grid point, with its 95% bootstrap interval. LSTM rows also show the H1 difference against the iforest default (seed 0, one file each), paired bootstrap. "p < 2/B" means 0 of B resamples were on the other side of zero (B = 10000, 2/B = 0.0002).

Seed 0 is the seed used for the grid. Its insider recall@10 against the seed mean: lstm_ae 0.734 against 0.694 (above the 5-seed mean); iforest 0.344 against 0.366 (below the 5-seed mean).

| Model | Grid point | Recall@10 (seed 0) | H1 difference (lstm_ae only) |
|---|---|---|---|
| dense_ae | latent=4 | 0.688 [0.578, 0.797] | n/a |
| dense_ae | latent=6 (default) | 0.750 [0.641, 0.844] | n/a |
| lstm_ae | window=3, latent=4 | 0.609 [0.484, 0.734] | 0.2656 [0.1094, 0.4062], p = 0.0012 |
| lstm_ae | window=3, latent=8 (default) | 0.734 [0.625, 0.844] | 0.3906 [0.2656, 0.5156], p < 2/B |
| lstm_ae | window=7, latent=4 | 0.625 [0.500, 0.750] | 0.2812 [0.1250, 0.4375], p = 0.0012 |
| lstm_ae | window=7, latent=8 | 0.641 [0.516, 0.750] | 0.2969 [0.1406, 0.4379], p = 0.0002 |
| lstm_ae | window=14, latent=4 | 0.438 [0.312, 0.562] | 0.0938 [-0.0625, 0.2500], p = 0.2598 |
| lstm_ae | window=14, latent=8 | 0.609 [0.484, 0.719] | 0.2656 [0.1094, 0.4219], p = 0.0012 |
| iforest | n_estimators=100 (default) | 0.344 [0.234, 0.469] | n/a |
| iforest | n_estimators=300 | 0.344 [0.234, 0.469] | n/a |
| pca | var=0.9 (default) | 0.141 [0.062, 0.234] | n/a |
| pca | var=0.95 | 0.156 [0.078, 0.250] | n/a |

## Provenance

- Git commits in score sidecars: c01c53a854836f10d517f73567a391647ef04299
- Features sha256 in score sidecars: fea0e2a765a41969551976b0aa06df9a40b4fe17e83c66be9f136e30f5a6c3b9
- Score files: 58. Bootstrap resamples: 10000.
