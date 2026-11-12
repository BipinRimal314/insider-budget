# r5.2 post-hoc controls (exploratory)

These three analyses were NOT preregistered. They were chosen after the results were known (DEVIATIONS 16 to 18). No number in report.md changes. They use the existing main-run score files, 5 seeds per model, 94 test insiders and 10000 bootstrap resamples. Written by `posthoc.py`.

## 1. Matched non-temporal controls: dense_ae_ma3 and dense_ae_max3

`dense_ae_ma3` is, per user-day, the mean of that user's dense_ae score over the 3 calendar days ending on that day (the day itself included). `dense_ae_max3` is the maximum over the same 3 days. Every user has one row per calendar day, so rows and days are the same thing. Scores exist only from 2010-07-01, so on a user's first 2 scored days the window holds 1 and 2 days (the mean or max of the days there are). A window that crosses a month boundary mixes scores of two monthly models. The LSTM instead zero-pads a missing day (the training mean). Both controls smooth the final score only. The LSTM reconstructs the 3 days jointly from the features. Interval and seed averaging follow metrics.py.

| Model | insider recall@5 | @10 | @25 | @50 | day recall@10 | precision@10 | AUC-ROC |
|---|---|---|---|---|---|---|---|
| iforest | 0.040 [0.009, 0.081] | 0.130 [0.077, 0.189] | 0.321 [0.234, 0.413] | 0.489 [0.398, 0.583] | 0.028 [0.008, 0.054] | 0.010 [0.003, 0.020] | 0.876 [0.863, 0.889] |
| pca | 0.011 [0.000, 0.032] | 0.043 [0.011, 0.085] | 0.213 [0.138, 0.298] | 0.340 [0.245, 0.436] | 0.007 [0.001, 0.016] | 0.002 [0.000, 0.006] | 0.801 [0.772, 0.826] |
| dense_ae | 0.228 [0.160, 0.300] | 0.323 [0.249, 0.400] | 0.526 [0.447, 0.604] | 0.672 [0.596, 0.745] | 0.050 [0.032, 0.073] | 0.018 [0.011, 0.026] | 0.893 [0.880, 0.906] |
| lstm_ae | 0.313 [0.232, 0.398] | 0.379 [0.294, 0.468] | 0.538 [0.451, 0.626] | 0.677 [0.589, 0.762] | 0.062 [0.041, 0.091] | 0.022 [0.015, 0.032] | 0.814 [0.796, 0.832] |
| rule | 0.223 [0.138, 0.309] | 0.383 [0.287, 0.479] | 0.670 [0.574, 0.766] | 0.798 [0.713, 0.872] | 0.052 [0.031, 0.078] | 0.018 [0.011, 0.028] | 0.648 [0.623, 0.673] |
| dense_ae_ma3 | 0.149 [0.091, 0.213] | 0.200 [0.136, 0.270] | 0.343 [0.264, 0.426] | 0.485 [0.402, 0.570] | 0.042 [0.022, 0.066] | 0.015 [0.008, 0.024] | 0.853 [0.829, 0.874] |
| dense_ae_max3 | 0.157 [0.100, 0.221] | 0.223 [0.160, 0.291] | 0.372 [0.294, 0.453] | 0.504 [0.423, 0.583] | 0.041 [0.023, 0.065] | 0.015 [0.008, 0.023] | 0.846 [0.824, 0.867] |

Paired bootstrap, insider recall@10 (94 insiders), difference with 95% interval:

- lstm_ae minus dense_ae_ma3: 0.1787 [0.0915, 0.2681], bootstrap p < 2/B (0 of B resamples on the other side of zero; B = 10000, 2/B = 0.0002).
- dense_ae_ma3 minus dense_ae: -0.1234 [-0.1660, -0.0830], bootstrap p < 2/B (0 of B resamples on the other side of zero; B = 10000, 2/B = 0.0002).
- lstm_ae minus dense_ae_max3: 0.1553 [0.0723, 0.2383], bootstrap p < 2/B (0 of B resamples on the other side of zero; B = 10000, 2/B = 0.0002).
- dense_ae_max3 minus dense_ae: -0.1000 [-0.1426, -0.0596], bootstrap p < 2/B (0 of B resamples on the other side of zero; B = 10000, 2/B = 0.0002).

## 2. Per-scenario breakdown

Insiders in one scenario are near-replicates, so the pooled intervals are too narrow. With 3 or 4 scenarios a true cluster bootstrap over scenarios is not meaningful. The per-scenario table is the honest substitute. Cells are seed-averaged insider recall@10. n is the number of test insiders in the scenario.

| Model | scenario 1 (n=29) | scenario 2 (n=27) | scenario 3 (n=9) | scenario 4 (n=29) | all (n=94) |
|---|---|---|---|---|---|
| iforest | 0.131 | 0.170 | 0.267 | 0.048 | 0.130 |
| pca | 0.000 | 0.148 | 0.000 | 0.000 | 0.043 |
| dense_ae | 0.428 | 0.415 | 0.444 | 0.097 | 0.323 |
| lstm_ae | 0.628 | 0.326 | 0.933 | 0.007 | 0.379 |
| rule | 0.552 | 0.481 | 0.444 | 0.103 | 0.383 |
| dense_ae_ma3 | 0.269 | 0.311 | 0.133 | 0.048 | 0.200 |
| dense_ae_max3 | 0.359 | 0.267 | 0.200 | 0.055 | 0.223 |

H1 difference (lstm_ae minus iforest, insider recall@10) per scenario: scenario 1 (n=29) 0.497; scenario 2 (n=27) 0.156; scenario 3 (n=9) 0.667; scenario 4 (n=29) -0.041.

H1 difference, pooled: 0.2489 [0.1660, 0.3340], bootstrap p < 2/B (0 of B resamples on the other side of zero; B = 10000, 2/B = 0.0002) (paired bootstrap over insiders, as in report.md).
H1 difference, bootstrap stratified by scenario (insiders resampled within each scenario): 0.2489 [0.1766, 0.3170], bootstrap p < 2/B (0 of B resamples on the other side of zero; B = 10000, 2/B = 0.0002). The stratified bootstrap still treats insiders within a scenario as independent draws.

## 3. Matched budget

k = 10 is about 1% of users per day on r4.2 (about 1,000 users) and 0.5% on r5.2 (about 2,000 users). k = 20 is about 1% on r5.2. Cells are seed-averaged insider recall with 95% interval.

| Model | recall@10 | recall@20 |
|---|---|---|
| iforest | 0.130 [0.077, 0.187] | 0.272 [0.194, 0.355] |
| pca | 0.043 [0.011, 0.085] | 0.138 [0.074, 0.213] |
| dense_ae | 0.323 [0.249, 0.398] | 0.466 [0.387, 0.545] |
| lstm_ae | 0.379 [0.291, 0.464] | 0.494 [0.404, 0.581] |
| rule | 0.383 [0.287, 0.479] | 0.596 [0.500, 0.691] |
| dense_ae_ma3 | 0.200 [0.132, 0.270] | 0.296 [0.217, 0.372] |
| dense_ae_max3 | 0.223 [0.160, 0.291] | 0.326 [0.251, 0.400] |

H1 difference (lstm_ae minus iforest) at k = 10: 0.2489 [0.1660, 0.3340], bootstrap p < 2/B (0 of B resamples on the other side of zero; B = 10000, 2/B = 0.0002).
H1 difference (lstm_ae minus iforest) at k = 20: 0.2213 [0.1404, 0.3043], bootstrap p < 2/B (0 of B resamples on the other side of zero; B = 10000, 2/B = 0.0002).
