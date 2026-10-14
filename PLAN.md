# Budget-aware evaluation of unsupervised insider-threat detectors

Status: draft preregistration, 2026-10-14. Freeze (commit + tag `prereg`) before any test-period result is computed. Any later change is listed in `DEVIATIONS.md` with its reason.

## Question

A security team can review a fixed number of alerts each day. Under that budget, do sequence models (LSTM autoencoder) find more insiders than per-day models (Isolation Forest, PCA, dense autoencoder) and a simple rule baseline? Does the AUC-ROC ranking predict the budget ranking?

## Why a new study

The 2026 insider-detection paper cannot be reproduced (its `src/data/` was never committed), and review found that its 3.4x compared day-level recall with window-level recall, used about 20 test insiders, chose the window on the test set, and reported a one-sided p that the code did not compute.

## Data

- Primary: CMU-CERT r4.2 (1,000 users, 70 insiders, Jan 2010 to May 2011). Labels: `answers/r4.2-*/` list the malicious event ids, so a user-day is positive when it holds at least one malicious event.
- Replication: CMU-CERT r5.2, same code, no retuning. Run only after r4.2 is final.
- CERT is synthetic. Every claim is stated as a claim about CERT.
- Scenario 3 answer files also hold 50 lines for a second user (the victim account). Only the insider named in the file name is labelled, so the count stays 70.
- `file.csv` has no path or drive, so "removable file events" means file events while that user has a USB device connected on that PC.
- 64 of the 70 insiders start their attack in a test month (July 2010 or later). 6 start earlier and are used only for validation. An insider whose first label=1 day is before the first test month (`common.DATASETS`) is excluded from the test metrics entirely, as neither insider nor normal user. The excluded user still takes rank slots in the daily budget. A full r4.2 run must report 64 test insiders.

## Design decisions (each one fixes a review finding)

1. **One scoring unit for every model: the user-day.** A sequence model scores day d with the window that ends on day d (calendar days; the length is `models.HP["lstm_ae"]["window"]`, tuned over {3, 7, 14}; Phase 3 chose 3). Days before the user's first logged day are left zero-padded in scaled space, which equals the training mean, so missing history reads as typical. Every model ranks the same rows against the same labels.
2. **Walk-forward evaluation.** For each test month m: train on the `span` months before m (`models.HP`, default 6), score month m. Each (seed, month) pair is re-seeded, so a month's scores do not depend on which months ran before. Months 7..17 are test months. This puts every insider whose attack starts after month 6 in a test month, instead of about 20 under a single 70/30 cut.
3. **No label use in training.** Training data is used as it is, with any insider activity inside it. A separate ablation (`--clean-train`) removes label=1 rows as training targets to show the best case. Those rows stay as context in the LSTM windows.
4. **The budget is per day.** Each day the detector flags its top k user-days, k in {5, 10, 25, 50} of about 1,000 users. No threshold uses test labels.
5. **Hyperparameters and window length are chosen on validation months 2010-04 to 2010-06 only.** Defaults are `models.HP`, grids are `models.GRIDS`, both fixed before the freeze. Tuning protocol:
   - Each validation month is trained on all available prior months, at most the train span.
   - Selection metric: day-level recall@10 (label=1 user-days in the daily top 10) summed over the three validation months. Insider counts there are too small for an insider-level metric.
   - Ties go to the smaller model (fewer trees, fewer components, smaller latent, shorter window).
   - Result (`results/r4.2/tuning.json`): the validation signal is weak. All 39 label=1 days are in June 2010, the run used seed 0 only, and grid points differ by a few hits. The LSTM had 6 grid points and Isolation Forest 2, so the LSTM had more chances to fit noise.
6. **Baselines include a rule:** z-score of each user's daily counts against that user's own trailing 30 days, summed. If a learned model cannot beat this rule, that is a finding.
7. **Features are generic counts, not scenario keywords.** Per user-day: logons, after-hours logons, distinct PCs, USB connects (all and after-hours), file events to removable media, emails sent, external recipients, attachments, http requests, distinct domains, domains never seen before for that user. No word lists built from the known scenarios.

## Metrics (primary first)

1. **Insider recall at budget k=10/day:** fraction of test insiders with at least one malicious day flagged. Daily ties break at random with a seeded permutation. This is the number a team cares about.
2. Day-level recall at each k, precision at each k, median days from attack start to first flag.
3. AUC-ROC and average precision over user-days, to test whether AUC ranks models the same way as the budget metric.

## Statistics

- Unit of resampling is the insider: 10,000 bootstrap resamples of insiders (and of normal users for false alarms). Report 95% intervals.
- Primary test: for each insider, hit = mean over the 5 seeds of caught@10 (flagged at least once, or not). The statistic is the difference in mean hit between the LSTM and Isolation Forest. Paired bootstrap over insiders, two-sided. Seeds are averaged, never resampled.
- Sensitivity (secondary, preregistered): every grid point in `models.GRIDS` is also scored on the test months with seed 0, and the paper reports H1 for each LSTM grid point. If H1 holds only for the chosen window, the paper says so.
- Both models are scored against the same (user, day) rows and the same exclusions. `metrics.py --compare` asserts this.

## Hypotheses (stated before the test months are scored)

- H1: The LSTM autoencoder's insider recall@10 exceeds Isolation Forest's.
- H2: The model order by AUC-ROC differs from the model order by insider recall@10.
- No direction is claimed for the rule baseline.

## Reproducibility

- One pipeline: `features.py` -> `results/<dataset>/features.parquet` (+ sha256) -> `run.py` -> `results/<dataset>/scores/*.parquet` with a `.json` sidecar (dataset, model, seed, months, hyperparameters, features sha256, git commit, CLI args) -> `metrics.py` -> `report.py` writes every table and number in the paper. No number is typed by hand.
- Each stage has a self-check (row counts, label counts against the answer files).
- Code public on GitHub at publication, with the commit hash of every reported run.

## Phases

1. Features and labels (CPU). Check: 70 insiders found (counted from the answer file names), label counts match the answer files.
2. Models and walk-forward runner, smoke test on 2 months.
3. Validation-period tuning. Then freeze this file.
4. Full r4.2 run, report.
5. r5.2 replication.
