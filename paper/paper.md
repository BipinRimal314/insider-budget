# Budget-aware evaluation of unsupervised insider-threat detectors on CERT

Bipin Rimal

Final technical report, 2026-12-24 (main runs 2026-10-17; post-hoc controls 2026-11-12).

## Abstract

A security team can review only a fixed number of alerts each day. AUC-ROC does not measure what such a team gets from a detector. We ask a narrower question: if the team reviews the top k user-days per day, how many insiders does it catch? We froze a preregistration before the main test runs. We compare five unsupervised detectors on the synthetic CMU-CERT r4.2 data set and replicate on r5.2 with the same code and no retuning on r5.2. Every detector scores the same unit, the user-day, under walk-forward training. The primary metric is insider recall at 10 alerts per day, with a bootstrap over insiders. The preregistered hypothesis H1 holds on both data sets: an LSTM autoencoder catches more insiders than Isolation Forest (difference 0.3281, 95% interval [0.2188, 0.4345] on r4.2; 0.2489 [0.1660, 0.3340] on r5.2). But H1 does not support the claim that temporal modelling helps. A dense autoencoder that sees one day at a time has the highest point estimate on r4.2 (0.738 against 0.694; the intervals overlap). On r5.2 a per-user z-score rule ties the LSTM. AUC-ROC ranks Isolation Forest second on both data sets, while the budget metric ranks it fourth. Point estimates of precision at 10 alerts per day are at most 3.2%. We list 18 deviations from the plan, including one protocol breach (two test months seen in a smoke run), one post-hoc bug fix that changed a tuning choice, and three post-hoc exploratory controls added after the results were known (Section 5.6), and we show results before and after the fix.

## 1. Motivation

Insider-threat detection papers on CERT often report AUC-ROC (for example Yuan et al. 2018; Le and Zincir-Heywood 2021 report it next to budget results). A security operations team does not work that way. It has a fixed review capacity, for example ten alerts a day, and it looks at the top of the ranked list. A detector is useful to that team if an insider appears near the top of the list on at least one day of the attack. A detector can have a high AUC-ROC and still put no insider in the daily top ten. AUC-ROC averages over the whole ranking, and most of the ranking is never reviewed.

This study measures detectors at a fixed daily budget. The unit that the team reviews is a user-day: one user on one calendar day. Each day, a detector flags its k highest-scoring user-days. An insider counts as caught when at least one of the insider's malicious days is in the daily top k on some day.

The study also has a methods motivation. The author's own earlier paper on this question (PLAN.md calls it "the 2026 insider-detection paper") cannot be reproduced, because its data code was never committed. A review of it found four problems. It compared day-level recall for one model with window-level recall for another. It had about 20 test insiders under a single train/test split. It chose the sequence window length on the test data. It reported a one-sided p value that its code did not compute. We preregistered this study to remove those problems. We froze the plan (git tag `prereg`, commit 5507d9e) before the main test runs. Section 7 reports one breach of that rule.

The contributions are small and concrete:

1. A preregistered comparison of five unsupervised detectors on one scoring unit, under a per-day alert budget, with a bootstrap over insiders.
2. A replication on a second CERT release with no retuning.
3. A direct comparison of the model order under AUC-ROC and under the budget metric.
4. An honest account of what the result does not show: the sequence model wins its preregistered test, but a same-family model with no time information is not separable from it, and a per-user trailing-history rule ties it on r5.2.

### 1.1 Related work

CERT is a family of synthetic insider-threat data sets from the CMU Software Engineering Institute. Glasser and Lindauer (2013) describe how it was generated and discuss what "realism" means for synthetic insider data. Tuor et al. (2017) train deep and recurrent (LSTM) models on unlabelled CERT v6.2 user-days and compare them with PCA, SVM and Isolation Forest baselines. They already rank user-days for analysts under a daily budget and report cumulative recall over budgets. Our budget metric is close to theirs; the differences are the per-insider unit, the walk-forward protocol and the preregistration. Le and Zincir-Heywood (2021) compare four unsupervised detectors, including an autoencoder and Isolation Forest, on CERT r4.2 and r6.2. They report AUC and detection rates at small investigation budgets, at the instance and the user level. Yuan et al. (2018) use an LSTM-CNN on CERT v4.2 and report AUC = 0.9449. We do not compare our numbers with these papers, because the data releases, scoring units and splits differ.

## 2. Data

### 2.1 Data sets

We use two releases of the CMU-CERT insider-threat data. CERT is synthetic. A simulator generates the users, their normal activity and the insider scenarios. Every claim in this paper is a claim about CERT. We do not claim that the numbers transfer to a real organisation.

- **r4.2 (primary).** 1,000 users and 70 insiders. Events run from January 2010 to May 2011. The last test month is 2011-05.
- **r5.2 (replication).** 2,000 users and 99 insiders (scenario 1: 29, scenario 2: 30, scenario 3: 10, scenario 4: 30). The feature table has 973,248 user-day rows. The logon, device and file data end on 2011-06-02, so the last test month is 2011-06, which holds 2 days.

We ran r5.2 only after the r4.2 result was final. r5.2 uses the r4.2 code and the r4.2 tuning choices. We did not tune on r5.2. The r5.2 adaptations (DEVIATIONS items 2 to 10) were written after the r5.2 features were built and checked, and before any r5.2 test month was scored. After both reports existed, the bug fix (Section 6.4) led to new r4.2 runs and a new r4.2 tuning, made while the r5.2 test results were known. The retune used only r4.2 validation months.

### 2.2 Labels

The CERT answer files list the malicious event ids for each insider. A user-day has label 1 when it holds at least one malicious event. The insider is the user named in the answer file name. In r4.2, scenario-3 answer files also hold 50 lines for a second user (the victim account). We do not label that user, so the r4.2 insider count stays at 70. In r5.2, 2 lines out of 10,328 name a user other than the file's insider, and the same rule applies. In r5.2 every other answer event matches the source data by id, user and date, and the label days equal the 1,307 distinct (user, day) pairs in the answers.

### 2.3 Test insiders and exclusions

The first test month is 2010-07. An insider whose first label-1 day is before 2010-07 is an "early insider". Early insiders are used only for validation. They leave the test metrics entirely, as neither insiders nor normal users, but they still take rank slots in the daily budget.

| | r4.2 | r5.2 |
|---|---|---|
| Insiders in total | 70 | 99 |
| Early insiders (start before 2010-07) | 6 | 5 |
| Early insiders with no test-month rows | 2 | 1 |
| Early insiders excluded from the metrics | 4 | 4 |
| Test insiders | 64 | 94 |
| Normal users in the metrics | 900 | 1842 |

"Normal users" are the non-insider users that have at least one row in the test months. The counts come from the two reports, and `report.py` asserts that they add up.

## 3. Features

Features are generic daily counts. We did not build word lists or rules from the known scenarios. For each user-day, `features.py` computes 12 counts (PLAN section 7):

| Source | Features |
|---|---|
| logon.csv | logons; logons after hours; distinct PCs |
| device.csv | USB connects; USB connects after hours |
| file.csv + device.csv | file events to removable media |
| email.csv | emails sent; external recipients; attachments |
| http.csv | HTTP requests; distinct domains; domains new for this user |

"After hours" means a weekend day, or a time before 08:00 or at or after 18:00. An external recipient is any address outside `@dtaa.com`. A new domain is a domain on the first day that the user visits it.

Each user has one row for every day from the user's first event to the user's last event. Days with no events have zero counts. The models see `log1p` of the 12 counts plus a weekend flag from the calendar (13 inputs). A standard scaler is fitted on each training window only. The rule baseline uses the 12 log counts and no weekend flag. The weekend flag is not in PLAN section 7. It was in the frozen code (run.py, unchanged since prereg) and was found while we wrote this paper (DEVIATIONS 15). No number changed.

**Removable-media file events.** The r4.2 file.csv has a bare file name and no drive field. The preregistered rule (PLAN §Data) counts a file event while that user has a USB device connected on that PC. The code caps each connection at the end of its connect day and counts each file once; the cap was implemented by the post-hoc fix (DEVIATIONS 11). Section 6.2 explains why this feature means different things in r4.2 and r5.2.

**r5.2 adaptations.** The r5.2 email log also holds received mail, so we count only rows with `activity = 'Send'`, for emails, external recipients and attachments. The r5.2 attachment field is a list of `name(size)` items, so we count the items. We ignore the r5.2 `to_removable_media` flag and the extra columns, so that one definition holds across data sets. We do not read `decoy_file.csv` or `psychometric.csv`.

## 4. Method

### 4.1 One scoring unit

Every model scores the user-day. A sequence model scores day d with the window that ends on day d (calendar days). Days before the user's first row are zero in scaled space. Zero is the training mean, so missing history reads as typical. Every model ranks the same rows against the same labels. `metrics.py` asserts that two compared score files cover the same (user, day) rows and the same exclusions.

### 4.2 Walk-forward training

For each test month m, a model trains on the 6 months before m and scores every user-day of m. r4.2 has 11 test months (2010-07 to 2011-05). r5.2 has 12 (2010-07 to 2011-06). This design puts every insider whose attack starts after 2010-06 into a test month. A single 70/30 split would test about 20 insiders.

Training data is used as it is, with any insider activity inside it. The detectors are unsupervised and never read labels. Each (seed, month) pair has its own random seed, so the scores of a month do not depend on the months that ran before it. `check_determinism.py` checks this property.

### 4.3 Detectors

All hyperparameters live in `models.HP`. The tuned values are the ones chosen on the validation months (Section 4.4).

| Detector | Description | Settings used |
|---|---|---|
| Isolation Forest (`iforest`) | scikit-learn; score is minus `score_samples` | 100 trees |
| PCA (`pca`) | squared reconstruction error | components for 90% of variance |
| Dense autoencoder (`dense_ae`) | 13-32-6-32-13, ReLU; mean squared reconstruction error of one day | latent 6 (after the rerun; latent 4 before, see Section 6.4) |
| LSTM autoencoder (`lstm_ae`) | LSTM encoder, linear bottleneck, LSTM decoder; mean squared error over the window | window 3 days, hidden 32, latent 8 |
| Rule (`rule`) | sum over the 12 log counts of the absolute z-score against the user's own trailing 30 days, today excluded | 30 trailing days, at least 7 days of history, standard-deviation floor 1.0 |

Both autoencoders use Adam (learning rate 1e-3, batch 512) and early stopping with patience 5 on the last 10% of the training rows in time order. The dense autoencoder trains for at most 100 epochs and the LSTM for at most 50. The rule fits nothing. A user with fewer than 7 prior days gets a rule score of 0.

The dense autoencoder is the key control. It has the same reconstruction objective as the LSTM, but it sees one day and has no time information. The LSTM score is the mean squared error over a 3-day window, so part of what it adds may be smoothing. A 3-day moving average of dense_ae error is the matched non-temporal control. It was not preregistered. We ran it after the results were known (Section 5.6, DEVIATIONS 16).

### 4.4 Tuning on validation months only

We chose hyperparameters on validation months 2010-04 to 2010-06 only, with seed 0, on r4.2 only. Each validation month trained on all available prior months, at most 6. The selection metric was day-level recall at 10: the number of label-1 user-days in the daily top 10, summed over the three months. Insider counts in those months are too small for an insider-level metric. Ties went to the smaller model. The grids were fixed before the freeze:

| Detector | Grid | Validation hits at 10 (of 39 label days) | Chosen |
|---|---|---|---|
| dense_ae | latent 4, 6 | 3, 4 | latent 6 |
| lstm_ae | window 3, 7, 14 x latent 4, 8 | w3: 4, 9; w7: 0, 3; w14: 0, 1 | window 3, latent 8 |
| iforest | 100, 300 trees | 3, 3 | 100 (tie, smaller) |
| pca | 90%, 95% variance | 2, 0 | 90% |

These values are from the rerun tuning in `results/r4.2/tuning.json`. Before the fix, latent 4 led on validation 5 to 4; the feature fix reversed the validation choice. The validation signal is weak. All 39 label-1 days are in June 2010, the run used one seed, and grid points differ by a few hits. The LSTM had 6 grid points and Isolation Forest 2, so the LSTM had more chances to fit noise. PLAN.md recorded this weakness before the freeze and preregistered a sensitivity check over every grid point (Section 5.5).

### 4.5 Budget metrics

Each test day, a detector flags its k highest-scoring user-days, for k in {5, 10, 25, 50}. Score ties in the daily ranking break at random with a seeded permutation. No threshold uses test labels.

- **Insider recall at k (primary, k = 10):** the fraction of test insiders with at least one label-1 day flagged.
- **Day recall at k:** the fraction of label-1 user-days flagged.
- **Precision at k:** flagged label-1 user-days divided by all flags. Flags on excluded early insiders leave the denominator (DEVIATIONS 13).
- **Median delay at k:** days from an insider's first label-1 day to the first flagged label-1 day. It is the median over caught (insider, seed) pairs, pooled over the seeds.
- **AUC-ROC and average precision (AP)** over user-days, for the comparison in H2.

With 1,000 users in r4.2, k = 10 is about 1% of users per day. With 2,000 users in r5.2, the same k is about 0.5%. The budget is therefore tighter on r5.2.

### 4.6 Statistics

Each model runs with 5 seeds. The unit of resampling is the insider. We draw 10,000 bootstrap resamples of insiders, and of normal users for the statistics that need them. Inside each resample, each statistic is averaged over the 5 seeds. Seeds are averaged, never resampled. We report 95% percentile intervals. The intervals treat insiders as independent. Insiders within a scenario are near-replicates, so the intervals are too narrow. Section 5.6 adds a per-scenario table and a scenario-stratified bootstrap (post hoc). The intervals are also conditional on the fixed user population and the 5 seeds.

**H1 (preregistered):** the LSTM autoencoder's insider recall at 10 exceeds Isolation Forest's. The plan named Isolation Forest as the per-day comparator for H1. It is a common unsupervised baseline on CERT (Tuor et al. 2017; Le and Zincir-Heywood 2021). The plan gives no other reason, and H1 does not compare the LSTM with the strongest per-day model. For each insider, hit is the mean over the 5 seeds of "caught at 10". The statistic is the difference in mean hit between the LSTM and Isolation Forest. The test is a paired, two-sided bootstrap over insiders. A resample with a difference of exactly 0 counts on both sides, so the p value is conservative. When no resample falls on the other side of zero, we report p < 2/B = 0.0002. p is twice the share of bootstrap differences on the other side of zero (interval inversion), not a null-distribution test.

**H2 (preregistered, descriptive):** the model order by AUC-ROC differs from the model order by insider recall at 10. The plan did not fix a test for H2, so we report it as a description. We also list swapped pairs whose 95% intervals do not overlap on both metrics (a descriptive criterion, not a test). The two intervals are unpaired, so non-overlap is a conservative criterion.

No direction was claimed for the rule baseline.

**Sensitivity (preregistered, secondary):** every grid point is also scored on the test months with seed 0. For each LSTM grid point we report H1 against the default Isolation Forest (seed 0).

**Clean-training ablation:** the same runs with label-1 rows removed as training targets. In the LSTM those rows stay as context inside windows. This shows a best case for training-data hygiene.

## 5. Results

All numbers in this section are from `results/r4.2/report.md` and `results/r5.2/report.md` (the rerun after the bug fix, Section 6.4). Cells show the seed-averaged value with its 95% bootstrap interval.

### 5.1 H1: LSTM autoencoder against Isolation Forest

| Data set | Test insiders | lstm_ae minus iforest, insider recall@10 | 95% interval | Bootstrap p |
|---|---|---|---|---|
| r4.2 | 64 | 0.3281 | [0.2188, 0.4345] | < 0.0002 |
| r5.2 | 94 | 0.2489 | [0.1660, 0.3340] | < 0.0002 |

H1 holds on both data sets. On r4.2 the LSTM catches 0.694 of the test insiders at 10 alerts per day and Isolation Forest catches 0.366. On r5.2 the values are 0.379 and 0.130.

### 5.2 Main metrics

**r4.2** (64 test insiders, 900 normal users):

| Model | Insider recall@5 | Insider recall@10 | Insider recall@50 | Day recall@10 | Precision@10 | AUC-ROC |
|---|---|---|---|---|---|---|
| iforest | 0.216 [0.128, 0.312] | 0.366 [0.259, 0.475] | 0.887 [0.812, 0.950] | 0.073 [0.027, 0.152] | 0.019 [0.007, 0.043] | 0.844 [0.819, 0.870] |
| pca | 0.031 [0.000, 0.078] | 0.141 [0.062, 0.234] | 0.734 [0.625, 0.844] | 0.018 [0.007, 0.031] | 0.005 [0.002, 0.009] | 0.775 [0.746, 0.804] |
| dense_ae | 0.581 [0.503, 0.659] | 0.738 [0.653, 0.819] | 0.938 [0.887, 0.978] | 0.113 [0.089, 0.144] | 0.030 [0.023, 0.038] | 0.900 [0.888, 0.912] |
| lstm_ae | 0.566 [0.459, 0.672] | 0.694 [0.600, 0.787] | 0.919 [0.853, 0.972] | 0.115 [0.084, 0.158] | 0.030 [0.023, 0.040] | 0.825 [0.805, 0.847] |
| rule | 0.516 [0.391, 0.641] | 0.609 [0.484, 0.734] | 0.891 [0.812, 0.953] | 0.121 [0.079, 0.176] | 0.032 [0.019, 0.050] | 0.645 [0.613, 0.678] |

**r5.2** (94 test insiders, 1842 normal users):

| Model | Insider recall@5 | Insider recall@10 | Insider recall@50 | Day recall@10 | Precision@10 | AUC-ROC |
|---|---|---|---|---|---|---|
| iforest | 0.040 [0.009, 0.081] | 0.130 [0.077, 0.189] | 0.489 [0.398, 0.583] | 0.028 [0.008, 0.054] | 0.010 [0.003, 0.020] | 0.876 [0.863, 0.889] |
| pca | 0.011 [0.000, 0.032] | 0.043 [0.011, 0.085] | 0.340 [0.245, 0.436] | 0.007 [0.001, 0.016] | 0.002 [0.000, 0.006] | 0.801 [0.772, 0.826] |
| dense_ae | 0.228 [0.160, 0.300] | 0.323 [0.249, 0.400] | 0.672 [0.596, 0.745] | 0.050 [0.032, 0.073] | 0.018 [0.011, 0.026] | 0.893 [0.880, 0.906] |
| lstm_ae | 0.313 [0.232, 0.398] | 0.379 [0.294, 0.468] | 0.677 [0.589, 0.762] | 0.062 [0.041, 0.091] | 0.022 [0.015, 0.032] | 0.814 [0.796, 0.832] |
| rule | 0.223 [0.138, 0.309] | 0.383 [0.287, 0.479] | 0.798 [0.713, 0.872] | 0.052 [0.031, 0.078] | 0.018 [0.011, 0.028] | 0.648 [0.623, 0.673] |

The full tables, with recall at 25, AP, the seed range and the median delay, are in the two reports.

Recall at 10 is lower on r5.2 than on r4.2 for every model. The budgets are not matched: k = 10 is about 1% of users per day on r4.2 and about 0.5% on r5.2 (Section 4.5), so part of this gap can come from the budget. Section 5.6 reports r5.2 at k = 20 (about 1%, post hoc). At k = 20 every model's r5.2 recall is higher than at k = 10 and still below its r4.2 value at k = 10. The two intervals overlap almost fully only for the rule and PCA. The r4.2 ranking at 10 alerts per day is dense_ae, lstm_ae, rule, iforest, pca. On r5.2 it is rule, lstm_ae, dense_ae, iforest, pca, and the top three intervals overlap widely.

On r4.2 the median delay at 10 alerts per day is 0 days for every model except PCA (8 days). On r5.2 it is 0 days for iforest, lstm_ae and rule, 1 day for dense_ae and 3.5 days for PCA. So when a model catches an insider at this budget, it usually does so on the first malicious day. The delay is computed only over caught insiders.

### 5.3 H2: AUC-ROC order against budget order

| Rank | r4.2 by AUC-ROC | r4.2 by recall@10 | r5.2 by AUC-ROC | r5.2 by recall@10 |
|---|---|---|---|---|
| 1 | dense_ae (0.900) | dense_ae (0.738) | dense_ae (0.893) | rule (0.383) |
| 2 | iforest (0.844) | lstm_ae (0.694) | iforest (0.876) | lstm_ae (0.379) |
| 3 | lstm_ae (0.825) | rule (0.609) | lstm_ae (0.814) | dense_ae (0.323) |
| 4 | pca (0.775) | iforest (0.366) | pca (0.801) | iforest (0.130) |
| 5 | rule (0.645) | pca (0.141) | rule (0.648) | pca (0.043) |

The two orders differ on both data sets. Swapped pairs whose 95% intervals do not overlap on both metrics:

- r4.2: iforest is above rule by AUC-ROC and below rule by recall at 10; pca is above rule by AUC-ROC and below rule by recall at 10.
- r5.2: the same two pairs, and also iforest is above lstm_ae by AUC-ROC and below lstm_ae by recall at 10.

The rule has the lowest AUC-ROC on both data sets (0.645 and 0.648) and the lowest AP (0.004 and 0.003). At 10 alerts per day it is third on r4.2 and first on r5.2.

### 5.4 Clean-training ablation

Removing label-1 rows from the training targets changes little:

| Model | r4.2 recall@10 main | r4.2 recall@10 clean | r5.2 recall@10 main | r5.2 recall@10 clean |
|---|---|---|---|---|
| iforest | 0.366 | 0.366 | 0.130 | 0.136 |
| pca | 0.141 | 0.156 | 0.043 | 0.043 |
| dense_ae | 0.738 | 0.691 | 0.323 | 0.323 |
| lstm_ae | 0.694 | 0.734 | 0.379 | 0.394 |
| rule | 0.609 | 0.609 | 0.383 | 0.383 |

Every clean value is inside the 95% interval of the main run. On r4.2 clean training swaps the order of the two autoencoders, which again shows that their difference is small.

### 5.5 Sensitivity over the grid (seed 0)

Each row is one score file with seed 0. The H1 column is the LSTM grid point minus the default Isolation Forest, both with seed 0.

| LSTM grid point | r4.2 recall@10 | r4.2 H1 difference | r5.2 recall@10 | r5.2 H1 difference |
|---|---|---|---|---|
| window 3, latent 4 | 0.609 | 0.2656 [0.1094, 0.4062], p = 0.0012 | 0.426 | 0.3191 [0.2234, 0.4149], p < 0.0002 |
| window 3, latent 8 (default) | 0.734 | 0.3906 [0.2656, 0.5156], p < 0.0002 | 0.351 | 0.2447 [0.1489, 0.3404], p < 0.0002 |
| window 7, latent 4 | 0.625 | 0.2812 [0.1250, 0.4375], p = 0.0012 | 0.330 | 0.2234 [0.1277, 0.3191], p < 0.0002 |
| window 7, latent 8 | 0.641 | 0.2969 [0.1406, 0.4379], p = 0.0002 | 0.277 | 0.1702 [0.0851, 0.2553], p = 0.0002 |
| window 14, latent 4 | 0.438 | 0.0938 [-0.0625, 0.2500], p = 0.2598 | 0.181 | 0.0745 [-0.0106, 0.1596], p = 0.1008 |
| window 14, latent 8 | 0.609 | 0.2656 [0.1094, 0.4219], p = 0.0012 | 0.287 | 0.1809 [0.0851, 0.2766], p = 0.0002 |

Other grid points, recall at 10 with seed 0:

| Model | Grid point | r4.2 | r5.2 |
|---|---|---|---|
| dense_ae | latent 4 | 0.688 | 0.383 |
| dense_ae | latent 6 (default) | 0.750 | 0.330 |
| iforest | 100 trees (default) | 0.344 | 0.106 |
| iforest | 300 trees | 0.344 | 0.106 |
| pca | 90% (default) | 0.141 | 0.043 |
| pca | 95% | 0.156 | 0.011 |

H1 holds at five of the six LSTM grid points on both data sets. It fails at window 14, latent 4 on both data sets: the interval includes zero. This grid point has the lowest LSTM recall on both data sets. On r5.2, every window-7 and window-14 point is below both window-3 points. These are single-seed results, and we did not correct the p values for the six comparisons.

Seed 0 was also the tuning seed. On r4.2, seed 0 gave the LSTM 0.734 against its 5-seed mean of 0.694, and gave Isolation Forest 0.344 against 0.366. So on r4.2 the tuning seed favoured the LSTM a little. On r5.2, seed 0 is below the 5-seed mean for both (lstm_ae 0.351 against 0.379; iforest 0.106 against 0.130).

### 5.6 Post-hoc controls (exploratory)

These three analyses were not preregistered. We chose them after the results were known, because Sections 4.3, 4.6 and 5.2 name them as missing (DEVIATIONS 16 to 18). They use the existing main-run score files. No number in Sections 5.1 to 5.5 changed. `posthoc.py` writes `results/<dataset>/posthoc.md` and `posthoc.json`. Cells show the seed-averaged statistic with its 95% bootstrap interval, as in Section 4.6.

**Matched non-temporal controls.** `dense_ae_ma3` is the mean of a user's dense_ae score over the 3 calendar days ending on each day (the day itself included). `dense_ae_max3` is the maximum over the same 3 days. Scores exist only from 2010-07-01, so on a user's first 2 scored days the window holds 1 and 2 days. A window that crosses a month boundary mixes scores of two monthly models. The LSTM instead pads a missing day with the training mean. Both controls smooth the final score only. The LSTM reconstructs the three days jointly from the features, uses one monthly model per window, and zero-pads missing history. The moving average and the max shrink the window on the first two scored days and can mix two monthly models. So neither control is an exact non-temporal twin of the LSTM.

| Model | r4.2 recall@10 | r4.2 AUC-ROC | r5.2 recall@10 | r5.2 AUC-ROC |
|---|---|---|---|---|
| dense_ae | 0.738 [0.653, 0.819] | 0.900 [0.888, 0.912] | 0.323 [0.249, 0.400] | 0.893 [0.880, 0.906] |
| lstm_ae | 0.694 [0.600, 0.787] | 0.825 [0.805, 0.847] | 0.379 [0.294, 0.468] | 0.814 [0.796, 0.832] |
| dense_ae_ma3 | 0.516 [0.431, 0.600] | 0.890 [0.874, 0.907] | 0.200 [0.136, 0.270] | 0.853 [0.829, 0.874] |
| dense_ae_max3 | 0.544 [0.463, 0.625] | 0.883 [0.865, 0.901] | 0.223 [0.160, 0.291] | 0.846 [0.824, 0.867] |

Paired bootstrap, insider recall@10. lstm_ae minus dense_ae_ma3: 0.1781 [0.0906, 0.2625] on r4.2 and 0.1787 [0.0915, 0.2681] on r5.2. dense_ae_ma3 minus dense_ae: -0.2219 [-0.2938, -0.1531] on r4.2 and -0.1234 [-0.1660, -0.0830] on r5.2. lstm_ae minus dense_ae_max3: 0.1500 [0.0594, 0.2375] on r4.2 and 0.1553 [0.0723, 0.2383] on r5.2. dense_ae_max3 minus dense_ae: -0.1937 [-0.2563, -0.1313] on r4.2 and -0.1000 [-0.1426, -0.0596] on r5.2. Smoothing the dense score over 3 days, by mean or by max, lowers recall at 10 on both data sets, and the LSTM is above both smoothed scores. So 3-day score smoothing alone does not explain the LSTM score. The dense autoencoder on single days is still not separable from the LSTM (Section 6.1), so that reading stands unchanged.

**Per scenario.** Test insiders per scenario: r4.2 has 30, 26 and 8 in scenarios 1 to 3. r5.2 has 29, 27, 9 and 29 in scenarios 1 to 4. With 3 or 4 scenarios, a cluster bootstrap over scenarios is not meaningful. The table below is the honest substitute. Cells are insider recall@10, seed-averaged, with no interval.

| Data set | Scenario (n) | lstm_ae | iforest | lstm_ae minus iforest | dense_ae | rule |
|---|---|---|---|---|---|---|
| r4.2 | 1 (30) | 0.753 | 0.347 | 0.407 | 0.753 | 0.400 |
| r4.2 | 2 (26) | 0.569 | 0.192 | 0.377 | 0.738 | 0.731 |
| r4.2 | 3 (8) | 0.875 | 1.000 | -0.125 | 0.675 | 1.000 |
| r5.2 | 1 (29) | 0.628 | 0.131 | 0.497 | 0.428 | 0.552 |
| r5.2 | 2 (27) | 0.326 | 0.170 | 0.156 | 0.415 | 0.481 |
| r5.2 | 3 (9) | 0.933 | 0.267 | 0.667 | 0.444 | 0.444 |
| r5.2 | 4 (29) | 0.007 | 0.048 | -0.041 | 0.097 | 0.103 |

The H1 difference is positive in 2 of 3 scenarios on r4.2 (negative in scenario 3, n = 8) and in 3 of 4 on r5.2. On r5.2 scenario 4 every model is at or below 0.103. The H1 interval with insiders resampled within scenario is 0.3281 [0.2312, 0.4250] on r4.2 (pooled: [0.2188, 0.4345]) and 0.2489 [0.1766, 0.3170] on r5.2 (pooled: [0.1660, 0.3340]). The stratified interval is not wider than the pooled one. It keeps the scenario sizes fixed and does not model the near-replicates. The stratified bootstrap still treats insiders within a scenario as independent draws, so it does not fix the narrowness named in Section 7.

**Matched budget.** k = 10 is about 1% of users per day on r4.2. k = 20 is about 1% on r5.2.

| Model | r4.2 recall@10 | r5.2 recall@10 | r5.2 recall@20 |
|---|---|---|---|
| iforest | 0.366 [0.262, 0.475] | 0.130 [0.077, 0.187] | 0.272 [0.194, 0.355] |
| pca | 0.141 [0.062, 0.234] | 0.043 [0.011, 0.085] | 0.138 [0.074, 0.213] |
| dense_ae | 0.738 [0.650, 0.819] | 0.323 [0.249, 0.398] | 0.466 [0.387, 0.545] |
| lstm_ae | 0.694 [0.597, 0.784] | 0.379 [0.291, 0.464] | 0.494 [0.404, 0.581] |
| rule | 0.609 [0.500, 0.734] | 0.383 [0.287, 0.479] | 0.596 [0.500, 0.691] |
| dense_ae_ma3 | 0.516 [0.434, 0.597] | 0.200 [0.132, 0.270] | 0.296 [0.217, 0.372] |
| dense_ae_max3 | 0.544 [0.463, 0.625] | 0.223 [0.160, 0.291] | 0.326 [0.251, 0.400] |

At k = 20 on r5.2 the H1 difference is 0.2213 [0.1404, 0.3043] (0.2489 [0.1660, 0.3340] at k = 10). At k = 20 every model's r5.2 recall is higher than at k = 10 and still below its r4.2 value at k = 10. For the rule and PCA the two intervals overlap almost fully (0.596 against 0.609; 0.138 against 0.141). For the other models a gap remains. For iforest the intervals overlap in part, and for dense_ae, lstm_ae, dense_ae_ma3 and dense_ae_max3 they do not. The r5.2 order at k = 20 is rule, lstm_ae, dense_ae, dense_ae_max3, dense_ae_ma3, iforest, pca. The intervals of the top three overlap. The point values in this table equal those of Section 5.2. The interval ends can differ in the third decimal, because this table uses its own bootstrap resample stream.

## 6. Discussion

### 6.1 What H1 shows, and what it does not

H1 holds: at 10 alerts per day, the LSTM autoencoder catches more insiders than Isolation Forest on both data sets, and the result survives five of six grid points. But H1 compares a sequence model with one specific per-day model. It does not test whether the sequence helps.

The dense autoencoder answers that question. It has the same objective and the same hidden width (32), and it sees one day with no time information. On r4.2 it has the highest point estimate of recall at 10 (0.738 [0.653, 0.819] against 0.694 [0.600, 0.787] for the LSTM; the intervals overlap) and the highest AUC-ROC. The chosen LSTM window is 3 days, so the LSTM sees very little history. On r5.2, longer windows score below window 3, and window 14 with latent 4 is the weakest LSTM setting on both data sets. Thus the data do not support the claim that temporal modelling is the reason for the LSTM's lead over Isolation Forest. A simpler reading is that the two neural autoencoders suit these count features better than Isolation Forest at the top of the ranking; PCA, a linear reconstruction model, does not, so reconstruction error alone does not explain it. We did not test this reading.

H1 also depends on the budget. At k = 50 on r4.2, the LSTM (0.919 [0.853, 0.972]) and Isolation Forest (0.887 [0.812, 0.950]) have overlapping intervals. On r5.2 at k = 50 the intervals do not overlap (0.677 [0.589, 0.762] against 0.489 [0.398, 0.583]).

PLAN.md says that a learned model that cannot beat the rule is a finding. No learned model is shown to beat the rule: on r5.2 the rule has the highest point estimate, and on r4.2 the intervals of dense_ae, lstm_ae and rule overlap.

On r5.2 the picture is flatter. The per-user z-score rule (0.383) ties the LSTM (0.379), and their intervals overlap almost completely. The rule fits no model and has three settings. A team that wants to deploy one of these detectors on CERT-like data should first ask whether the rule is enough.

On r5.2 the dense autoencoder drops to third (0.323). Before the bug fix, the dense autoencoder used latent 4 and had recall 0.479 on r5.2, the best of the five. After the fix, the rerun tuning moved its default to latent 6 (DEVIATIONS 14). On seed 0, about 0.07 of the drop comes from the feature fix (latent 4: 0.457 before, 0.383 after) and about 0.05 from the retune (latent 4 to 6: 0.383 to 0.330). The validation difference behind that choice was one label day: 3 hits for latent 4 and 4 hits for latent 6, out of 39. On the r5.2 test months with seed 0, latent 4 gives 0.383 and latent 6 gives 0.330. The protocol required us to follow the validation choice, and we did. The honest reading is that the dense autoencoder and the LSTM are not separable on these data, and that the validation set cannot choose between nearby settings.

### 6.2 AUC-ROC and the budget metric order detectors differently (descriptive)

AUC-ROC puts Isolation Forest second on both data sets, behind only the dense autoencoder. The budget metric puts it fourth on both, below the rule. The rule has the lowest AUC-ROC on both data sets but is third (r4.2) and first (r5.2) at 10 alerts per day. These swaps have non-overlapping intervals on both metrics (a descriptive criterion, not a test).

The swaps depend on k. At k = 50 on r4.2, the rule (0.891 [0.812, 0.953]) and Isolation Forest (0.887 [0.812, 0.950]) are almost equal, so the non-overlapping iforest/rule swap disappears there. On r5.2 at k = 50 the rule (0.798) is still well above Isolation Forest (0.489).

The reason is what each metric counts. AUC-ROC counts every pair of a positive and a negative user-day, across the whole ranking. A team at 10 alerts per day sees only the top 10 of about 1,000 or 2,000 user-days. A model can order the bulk of the data well and still fill its top 10 with unusual but benign days. A per-user rule ranks each day against that user's own history, and that seems to help at the very top. We did not test this explanation. On r4.2, AUC-ROC's first choice (dense_ae) is also first at the budget; on r5.2 it is third, with intervals that overlap the first two; the disagreement is in the middle of the order, where AUC-ROC puts Isolation Forest above the rule. We did not test H2.

### 6.3 Precision is low

At 10 alerts per day, precision on r4.2 is between 0.005 (pca) and 0.032 (rule), and 0.019 to 0.032 for the four models other than PCA, so 2% to 3% of their alerts are malicious days. On r5.2 the three best models have precision between 0.018 and 0.022. About 97 of every 100 alerts are benign even for the best model. Insider recall at 10 is high on r4.2 because an attack spans several days and the team needs only one hit per insider. This is a useful property of the budget metric, but it also means that a high insider recall can coexist with a review queue that is almost all false alarms.

### 6.4 The post-hoc bug fix

After both reports were complete, a code review found that the removable-media feature double-counted file events (DEVIATIONS 11). Two Connect events without a Disconnect made overlapping intervals, so the join counted some file events twice. One r5.2 interval lasted 83 days. The fix counts distinct file ids and caps every interval at the end of its connect day, as the code comment already said. The total of `file_events_removable` changed from 447,859 to 443,719 on r4.2 and from 890,171 to 881,987 on r5.2.

We rebuilt the features, reran the tuning on the validation months only, and repeated all 58 runs per data set. The rerun tuning changed one choice: the dense autoencoder moved from latent 4 to latent 6 (DEVIATIONS 14). The other three tuned models kept their choices. The pre-fix reports stay in git history (commits 688a746 and 4e09441). The table shows the two versions side by side.

| Quantity | r4.2 before fix | r4.2 after fix | r5.2 before fix | r5.2 after fix |
|---|---|---|---|---|
| H1 difference [95% interval] | 0.3156 [0.2063, 0.4250] | 0.3281 [0.2188, 0.4345] | 0.2574 [0.1765, 0.3404] | 0.2489 [0.1660, 0.3340] |
| H1 bootstrap p | < 0.0002 | < 0.0002 | < 0.0002 | < 0.0002 |
| Recall@10, dense_ae | 0.725 (latent 4) | 0.738 (latent 6) | 0.479 (latent 4) | 0.323 (latent 6) |
| Recall@10, lstm_ae | 0.684 | 0.694 | 0.387 | 0.379 |
| Recall@10, rule | 0.609 | 0.609 | 0.383 | 0.383 |
| Recall@10, iforest | 0.369 | 0.366 | 0.130 | 0.130 |
| Recall@10, pca | 0.141 | 0.141 | 0.043 | 0.043 |
| H1 at LSTM window 14, latent 4 (seed 0) | 0.0625 [-0.0938, 0.2188], p = 0.4976 | 0.0938 [-0.0625, 0.2500], p = 0.2598 | 0.1064 [0.0213, 0.1915], p = 0.0178 | 0.0745 [-0.0106, 0.1596], p = 0.1008 |

The H1 conclusion and the H2 swapped pairs do not change; the r5.2 recall@10 order does. The H2 swapped pairs are the same before and after the fix on both data sets. Two things change. First, on r5.2 the dense autoencoder falls from first to third by recall at 10, through both the feature fix and the retune (Section 6.1). Second, before the fix, H1 held at all six LSTM grid points on r5.2. After the fix, it fails at window 14, latent 4, as it did on r4.2 both before and after.

The fix came after we had seen test results. A code review found the bug, and the fix restores the behaviour that the code comment described. But we report the fix as post hoc, and we show both versions so that a reader can judge it.

## 7. Limitations

**Synthetic data.** CERT is generated by a simulator with a fixed set of scenarios. Insider behaviour in CERT may be easier or harder to detect than in a real organisation. The results compare detectors on CERT. They do not estimate real-world detection rates.

**Two test months were seen before the freeze (DEVIATIONS 1).** The Phase 2 smoke run of the runner scored test months 2010-07 and 2010-08 with untuned settings (seed 0, 200 bootstrap resamples). We read its recall and AUC values. The cause was a smoke-test instruction that named test months instead of a validation month. These two months hold malicious days of 24 insiders, and they were seen once. 20 of the 24 are test insiders (20 of 64, 31%); the other 4 are early insiders. The tuning in Phase 3 used only months 1 to 6, the smoke scores were deleted, and the hypotheses in PLAN.md were written before the smoke run and were not changed. PLAN.md and this deviation entered git in the same commit, so git cannot confirm that the hypotheses came first. The grid-sensitivity check was added to the plan after the smoke run. Still, the person who froze the plan had seen early test numbers for two of the eleven r4.2 test months. A reader should weigh the r4.2 result with this in mind. The smoke run used r4.2 only. No r5.2 test month was scored before the r5.2 adaptations were written down.

**The removable-media feature differs between data sets (DEVIATIONS 12).** The plan said file.csv has no drive information, and this was the reason for the USB-interval rule. The r4.2 readme says that each file.csv entry is a file copy to a removable media device. So the plan's reason was wrong for r4.2. In r5.2 the same rule also counts file opens, including local opens. We kept the rule as preregistered. As a result, "file events to removable media" measures a different thing in r4.2 and in r5.2, and the replication is not a perfect copy of the primary study.

**Weak validation signal.** Tuning used 39 label days, all in June 2010, with one seed. Grid points differ by a few hits, and the dense autoencoder's final choice rests on one label day. On r5.2 with seed 0 (single seed), the tuning choices made on r4.2 were not the best grid points: the non-default LSTM point (window 3, latent 4) and the non-default dense point (latent 4) both beat the chosen defaults. The sensitivity table is the best guide to how much the conclusions depend on these choices.

**The post-hoc fix and rerun.** Section 6.4 describes it. The fix was made after the results were known, and it changed one tuning choice.

**Deviations from the plan.** DEVIATIONS.md lists 18 items. Item 1 is a breach; items 2-10 are r5.2 adaptations written before r5.2 test scoring; items 11-14 are the post-hoc fix, the feature-meaning error, the precision denominator and the retune; item 15 is the undocumented weekend flag; items 16-18 are the post-hoc exploratory controls of Section 5.6 (3-day moving-average control, per-scenario breakdown, matched budget), added after the results were known.

**Intervals.** The intervals are too narrow, because insiders within a scenario are near-replicates (Section 4.6). Section 5.6 adds a per-scenario table and a scenario-stratified bootstrap, both post hoc. The stratified interval is not wider, and with 3 or 4 scenarios a cluster bootstrap over scenarios is not meaningful, so the intervals stay too narrow.

**Scope of the comparison.** We compare five detectors with small grids. Larger models, other sequence architectures, or better features could change the order. The rule has fixed settings that we did not tune. The H2 analysis is descriptive. The sensitivity H1 tests are single-seed and not corrected for multiple comparisons.

**Label definition.** A user-day is positive when it holds any malicious event. A day with one malicious event among many benign events counts the same as a day of only malicious events.

## 8. Reproducibility

The whole study runs on CPU. Every number in the two reports is computed by `report.py` from the score files. No number in the reports is typed by hand.

Pipeline, per data set (`r4.2` or `r5.2`):

```sh
export CUDA_VISIBLE_DEVICES=
uv run python features.py --dataset r4.2         # -> results/r4.2/features.parquet + .sha256
uv run python check_features.py --dataset r4.2   # labels and totals against the sources
uv run python tune.py                            # r4.2 validation months 2010-04..06 only
uv run python run.py --dataset r4.2 --model lstm_ae --seed 0          # one walk-forward run
uv run python run.py --dataset r4.2 --model lstm_ae --seed 0 --clean-train
uv run python run.py --dataset r4.2 --model lstm_ae --seed 0 --hp '{"window": 14, "latent": 4}'
uv run python report.py --dataset r4.2           # metrics JSONs + results/r4.2/report.md
uv run python test_metrics.py                    # hand-computed metric check
uv run python check_determinism.py               # month scores do not depend on earlier months
```

Each data set has 58 score files: 5 models x 5 seeds for the main run, the same for the clean-training ablation, and 8 non-default grid points with seed 0. `rerun.sh` repeats every run from the old score sidecars and stops if the tuning choices change.

Each score file has a JSON sidecar with the data set, model, seed, months, hyperparameters, features sha256, git commit and command-line arguments.

| Item | Value |
|---|---|
| Preregistration | tag `prereg`, commit 5507d9ef34ac335bbf9a8d4916250c09853b0ed5 |
| Runs reported here (both data sets) | commit c01c53a854836f10d517f73567a391647ef04299 |
| r4.2 features sha256 | fea0e2a765a41969551976b0aa06df9a40b4fe17e83c66be9f136e30f5a6c3b9 |
| r5.2 features sha256 | 82500bb0b5a0e62f7e6f33f49118f2bf04c4116e864b7f21c0d8e5e18d4235a5 |
| Pre-fix r4.2 runs | commit 08978b1cfff8859cd21c0ee251cfb3ff0af37d2b, features 94da3e62dc845958c2d2c0948d130d8a56065375c0b81d3de5d8505d5701c32d, report at 688a746 |
| Pre-fix r5.2 runs | commit 471b5c0f8e2f5307a861969840f22e8c9879980e, features 3b181499dff07c760a2e296051dfb32ef3d3db3d25c8409e28c80864e8e68e13, report at 4e09441 |
| Bootstrap | 10,000 resamples, seed 0 |

This repository does not include the CERT data. The code expects them under `data/` (see README.md). The code and reports are published at https://github.com/BipinRimal314/insider-budget.

## 9. Conclusion

At a budget of 10 alerts per day on CERT, an LSTM autoencoder catches more insiders than Isolation Forest, as preregistered, on two releases. The result does not show that modelling time helps: a dense autoencoder with no time information is not separable from the LSTM on either data set, and a per-user z-score rule ties the LSTM on r5.2. AUC-ROC would have ranked Isolation Forest second of five; at the budget it is fourth. Point estimates of precision at 10 alerts per day are at most 3.2%. Post-hoc controls show that 3-day score smoothing alone does not explain the LSTM (both moving-average and moving-max controls score lower), and that detection varies sharply across scenarios (all detectors score at or below 10.3% on r5.2 scenario 4). Evaluations of insider-threat detectors should report recall at a stated daily budget, include a simple per-user baseline and a non-temporal model of the same family, and fix the protocol before they look at test data.

## References

Glasser, J., and Lindauer, B. 2013. Bridging the gap: A pragmatic approach to generating insider threat data. In *2013 IEEE Security and Privacy Workshops*, 98-104.

Le, D. C., and Zincir-Heywood, N. 2021. Anomaly detection for insider threats using unsupervised ensembles. *IEEE Transactions on Network and Service Management* 18(2): 1152-1164.

Tuor, A., Kaplan, S., Hutchinson, B., Nichols, N., and Robinson, S. 2017. Deep learning for unsupervised insider threat detection in structured cybersecurity data streams. In *AAAI Workshop on Artificial Intelligence for Cyber Security*, 224-231. arXiv:1710.00811.

Yuan, F., Cao, Y., Shang, Y., Liu, Y., Tan, J., and Fang, B. 2018. Insider threat detection with deep neural network. In *Computational Science - ICCS 2018*, LNCS. doi:10.1007/978-3-319-93698-7_4.
