# insider-budget

Budget-aware evaluation of five unsupervised insider-threat detectors (Isolation Forest, PCA,
dense autoencoder, LSTM autoencoder, per-user z-score rule) on CMU-CERT r4.2, replicated on r5.2.
The primary metric is insider recall when a team reviews the top 10 user-days per day.

- `PLAN.md`: the preregistration, frozen at git tag `prereg`.
- `DEVIATIONS.md`: every change after the freeze, with its reason.
- `paper/paper.md`: the draft paper.
- `HANDOFF.md`: current state and next steps.

## Data

The CERT data are not in the repository. `data/` must be a directory or symlink that holds:

    data/r4.2/      logon.csv device.csv file.csv email.csv http.csv ...
    data/r5.2/      the same files for r5.2
    data/answers/   r4.2-1/ r4.2-2/ r4.2-3/ r5.2-1/ ... r5.2-4/ (CERT answer files)

## Pipeline

Everything runs on CPU. Run from the repository root, for `--dataset r4.2` or `r5.2`.

    export CUDA_VISIBLE_DEVICES=
    uv run python features.py --dataset r4.2         # user-day features + labels, sha256
    uv run python check_features.py --dataset r4.2   # labels and totals against the sources
    uv run python tune.py                            # r4.2 validation months 2010-04..06 only
    uv run python run.py --dataset r4.2 --model lstm_ae --seed 0                 # main run
    uv run python run.py --dataset r4.2 --model lstm_ae --seed 0 --clean-train   # ablation
    uv run python run.py --dataset r4.2 --model lstm_ae --seed 0 --hp '{"window": 14}'  # grid point
    uv run python report.py --dataset r4.2           # metrics + report.md

Models: `iforest pca dense_ae lstm_ae rule`, seeds 0 to 4. A full data set is 58 runs: 5 models x
5 seeds, the same with `--clean-train`, and the 8 non-default grid points in `models.GRIDS` with
seed 0. `report.py` stops with a message if a score file is missing. `rerun.sh` repeats every run
from existing score sidecars.

Checks: `uv run python test_metrics.py` and `uv run python check_determinism.py`.

Never score months 2010-07 or later for tuning. Runs with `--months` write to `scores/partial/`.

## Results

- `results/<dataset>/report.md`: every table and number in the paper.
- `results/<dataset>/metrics/*.json`: the metric files behind the report.
- `results/r4.2/tuning.json`: validation tuning.
- `results/<dataset>/features.parquet`, `scores/`: rebuilt by the pipeline (not in git).
- Pre-fix reports (DEVIATIONS 11): `git show 688a746:results/r4.2/report.md` and
  `git show 4e09441:results/r5.2/report.md`.
