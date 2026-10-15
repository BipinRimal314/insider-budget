# Handoff

State on 2026-10-15. Phases 1-4 are done (head 688a746). Plan frozen as tag `prereg`. Local only, no GitHub remote yet.

Phase 4 result (`results/r4.2/report.md`, rebuilt by `uv run python report.py`): H1 holds, LSTM minus Isolation Forest insider recall@10 = 0.32 [0.21, 0.43], bootstrap p < 0.0002. H2 (descriptive): Isolation Forest is 2nd by AUC-ROC but 4th by recall@10, below the rule. The dense autoencoder (no time information) is best on both, so the old "temporal modelling wins" story is not supported. Precision@10 is about 3%.

- Features: `uv run python features.py && uv run python check_features.py` (about 25 s, CPU). 70 insiders, 64 in test months.
- Checks: `test_metrics.py`, `check_determinism.py` pass. Run everything with `CUDA_VISIBLE_DEVICES=`; the whole study fits on CPU (about 25 min for 5 models x 5 seeds).
- Never score months 2010-07 onward until PLAN.md is frozen (`git tag prereg`). Smoke runs use `--months 2010-05,2010-06` and write to `results/r4.2/scores/partial/`.

## Next steps

1. Phase 5: download CERT r5.2 (11.1 GB, tell Bipin first), add it to `common.DATASETS`, rerun with no retuning, `report.py --dataset r5.2`.
2. Write the paper from `report.md`. Report DEVIATIONS.md item 1.
3. Create the public GitHub repo only when Bipin says so.
