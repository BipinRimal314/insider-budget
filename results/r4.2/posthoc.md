# r4.2 post-hoc controls (exploratory)

These three analyses were NOT preregistered. They were chosen after the results were known (DEVIATIONS 16 to 18). No number in report.md changes. They use the existing main-run score files, 5 seeds per model, 64 test insiders and 10000 bootstrap resamples. Written by `posthoc.py`.

## 1. Matched non-temporal controls: dense_ae_ma3 and dense_ae_max3

`dense_ae_ma3` is, per user-day, the mean of that user's dense_ae score over the 3 calendar days ending on that day (the day itself included). `dense_ae_max3` is the maximum over the same 3 days. Every user has one row per calendar day, so rows and days are the same thing. Scores exist only from 2010-07-01, so on a user's first 2 scored days the window holds 1 and 2 days (the mean or max of the days there are). A window that crosses a month boundary mixes scores of two monthly models. The LSTM instead zero-pads a missing day (the training mean). Both controls smooth the final score only. The LSTM reconstructs the 3 days jointly from the features. Interval and seed averaging follow metrics.py.

| Model | insider recall@5 | @10 | @25 | @50 | day recall@10 | precision@10 | AUC-ROC |
|---|---|---|---|---|---|---|---|
| iforest | 0.216 [0.128, 0.312] | 0.366 [0.259, 0.475] | 0.656 [0.550, 0.756] | 0.887 [0.812, 0.950] | 0.073 [0.027, 0.152] | 0.019 [0.007, 0.043] | 0.844 [0.819, 0.870] |
| pca | 0.031 [0.000, 0.078] | 0.141 [0.062, 0.234] | 0.469 [0.344, 0.594] | 0.734 [0.625, 0.844] | 0.018 [0.007, 0.031] | 0.005 [0.002, 0.009] | 0.775 [0.746, 0.804] |
| dense_ae | 0.581 [0.503, 0.659] | 0.738 [0.653, 0.819] | 0.859 [0.791, 0.919] | 0.938 [0.887, 0.978] | 0.113 [0.089, 0.144] | 0.030 [0.023, 0.038] | 0.900 [0.888, 0.912] |
| lstm_ae | 0.566 [0.459, 0.672] | 0.694 [0.600, 0.787] | 0.866 [0.784, 0.938] | 0.919 [0.853, 0.972] | 0.115 [0.084, 0.158] | 0.030 [0.023, 0.040] | 0.825 [0.805, 0.847] |
| rule | 0.516 [0.391, 0.641] | 0.609 [0.484, 0.734] | 0.781 [0.672, 0.875] | 0.891 [0.812, 0.953] | 0.121 [0.079, 0.176] | 0.032 [0.019, 0.050] | 0.645 [0.613, 0.678] |
| dense_ae_ma3 | 0.375 [0.294, 0.459] | 0.516 [0.431, 0.600] | 0.741 [0.662, 0.813] | 0.856 [0.787, 0.916] | 0.105 [0.076, 0.143] | 0.028 [0.020, 0.039] | 0.890 [0.874, 0.907] |
| dense_ae_max3 | 0.403 [0.331, 0.478] | 0.544 [0.463, 0.625] | 0.734 [0.656, 0.806] | 0.863 [0.797, 0.919] | 0.099 [0.073, 0.132] | 0.026 [0.020, 0.035] | 0.883 [0.865, 0.901] |

Paired bootstrap, insider recall@10 (64 insiders), difference with 95% interval:

- lstm_ae minus dense_ae_ma3: 0.1781 [0.0906, 0.2625], bootstrap p = 0.0002.
- dense_ae_ma3 minus dense_ae: -0.2219 [-0.2938, -0.1531], bootstrap p < 2/B (0 of B resamples on the other side of zero; B = 10000, 2/B = 0.0002).
- lstm_ae minus dense_ae_max3: 0.1500 [0.0594, 0.2375], bootstrap p = 0.0012.
- dense_ae_max3 minus dense_ae: -0.1937 [-0.2563, -0.1313], bootstrap p < 2/B (0 of B resamples on the other side of zero; B = 10000, 2/B = 0.0002).

## 2. Per-scenario breakdown

Insiders in one scenario are near-replicates, so the pooled intervals are too narrow. With 3 or 4 scenarios a true cluster bootstrap over scenarios is not meaningful. The per-scenario table is the honest substitute. Cells are seed-averaged insider recall@10. n is the number of test insiders in the scenario.

| Model | scenario 1 (n=30) | scenario 2 (n=26) | scenario 3 (n=8) | all (n=64) |
|---|---|---|---|---|
| iforest | 0.347 | 0.192 | 1.000 | 0.366 |
| pca | 0.067 | 0.269 | 0.000 | 0.141 |
| dense_ae | 0.753 | 0.738 | 0.675 | 0.738 |
| lstm_ae | 0.753 | 0.569 | 0.875 | 0.694 |
| rule | 0.400 | 0.731 | 1.000 | 0.609 |
| dense_ae_ma3 | 0.500 | 0.546 | 0.475 | 0.516 |
| dense_ae_max3 | 0.520 | 0.577 | 0.525 | 0.544 |

H1 difference (lstm_ae minus iforest, insider recall@10) per scenario: scenario 1 (n=30) 0.407; scenario 2 (n=26) 0.377; scenario 3 (n=8) -0.125.

H1 difference, pooled: 0.3281 [0.2188, 0.4345], bootstrap p < 2/B (0 of B resamples on the other side of zero; B = 10000, 2/B = 0.0002) (paired bootstrap over insiders, as in report.md).
H1 difference, bootstrap stratified by scenario (insiders resampled within each scenario): 0.3281 [0.2312, 0.4250], bootstrap p < 2/B (0 of B resamples on the other side of zero; B = 10000, 2/B = 0.0002). The stratified bootstrap still treats insiders within a scenario as independent draws.

## 3. Matched budget

k = 10 is about 1% of users per day on r4.2 (about 1,000 users) and 0.5% on r5.2 (about 2,000 users). k = 20 is about 1% on r5.2. Cells are seed-averaged insider recall with 95% interval.

| Model | recall@10 | recall@20 |
|---|---|---|
| iforest | 0.366 [0.262, 0.475] | 0.603 [0.500, 0.703] |
| pca | 0.141 [0.062, 0.234] | 0.359 [0.250, 0.469] |
| dense_ae | 0.738 [0.650, 0.819] | 0.834 [0.759, 0.903] |
| lstm_ae | 0.694 [0.597, 0.784] | 0.816 [0.728, 0.894] |
| rule | 0.609 [0.500, 0.734] | 0.719 [0.609, 0.828] |
| dense_ae_ma3 | 0.516 [0.434, 0.597] | 0.681 [0.603, 0.756] |
| dense_ae_max3 | 0.544 [0.463, 0.625] | 0.703 [0.625, 0.775] |

H1 difference (lstm_ae minus iforest) at k = 10: 0.3281 [0.2188, 0.4345], bootstrap p < 2/B (0 of B resamples on the other side of zero; B = 10000, 2/B = 0.0002).
H1 difference (lstm_ae minus iforest) at k = 20: 0.2125 [0.1125, 0.3125], bootstrap p < 2/B (0 of B resamples on the other side of zero; B = 10000, 2/B = 0.0002).
