# Handoff

State on 2026-10-16. Phases 1-5 are done (head 4e09441). Plan frozen as tag `prereg`. Local only, no GitHub remote yet.

Phase 4 result (`results/r4.2/report.md`, rebuilt by `uv run python report.py`): H1 holds, LSTM minus Isolation Forest insider recall@10 = 0.32 [0.21, 0.43], bootstrap p < 0.0002. H2 (descriptive): Isolation Forest is 2nd by AUC-ROC but 4th by recall@10, below the rule. The dense autoencoder (no time information) is best on both, so the old "temporal modelling wins" story is not supported. Precision@10 is about 3%.

Phase 5 result (`results/r5.2/report.md`, `report.py --dataset r5.2`, runs at 471b5c0, no retuning): 94 test insiders. H1 replicates: 0.26 [0.18, 0.34], p < 0.0002, and holds at all 6 LSTM grid points (weakest window 14, latent 4: 0.11 [0.02, 0.19]). Recall@10: dense_ae 0.48, lstm_ae 0.39, rule 0.38, iforest 0.13, pca 0.04. H2: same pattern, Isolation Forest 2nd by AUC, 4th by recall. Recall is lower than r4.2 for every model. Adaptations: DEVIATIONS.md items 2-10. Cosmetic: the r5.2 report heading still says "Phase 4".

- Features: `uv run python features.py && uv run python check_features.py` (about 25 s, CPU). 70 insiders, 64 in test months.
- Checks: `test_metrics.py`, `check_determinism.py` pass. Run everything with `CUDA_VISIBLE_DEVICES=`; the whole study fits on CPU (about 25 min for 5 models x 5 seeds).
- Never score months 2010-07 onward until PLAN.md is frozen (`git tag prereg`). Smoke runs use `--months 2010-05,2010-06` and write to `results/r4.2/scores/partial/`.

## Next steps

1. Optional: gate review (ponytail-review + thermo-nuclear) of the 471b5c0 feature-adaptation diff.
2. Write the paper from `report.md`. Report DEVIATIONS.md item 1.
3. Create the public GitHub repo only when Bipin says so.
