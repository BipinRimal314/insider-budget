# Handoff

## CLOSED (2026-12-24)

- Paper finalized (`paper/paper.md`): Section 5.6 kept, Conclusion updated with post-hoc smoothing and per-scenario summary, punctuation typo and public repository URL fixed.
- Repository made public at `https://github.com/BipinRimal314/insider-budget`.
- Verdict: clean methodological negative result (AUC-ROC vs. alert-budget rank flip; temporal modelling not supported over single-day `dense_ae` or trailing per-user z-score `rule`; precision@10 <= 3.2%). No further experiments planned.

---

State on 2026-11-12, branch `posthoc-controls` (local only, not pushed, `prereg` tag and PLAN.md untouched). Three post-hoc, exploratory analyses were added (DEVIATIONS 16-18, paper Section 5.6): the 3-day moving-average and moving-max controls (`dense_ae_ma3`, `dense_ae_max3`), a per-scenario breakdown with a scenario-stratified bootstrap, and r5.2 at k = 20. `uv run python posthoc.py --dataset r4.2` (and `r5.2`) writes `results/<dataset>/posthoc.{md,json}` in about 1 minute each. No number in report.md changed.

Result in one line each. The control scores below dense_ae and below the LSTM on both data sets, so smoothing alone does not explain the LSTM. The H1 sign is negative in r4.2 scenario 3 (n = 8) and r5.2 scenario 4. At k = 20 on r5.2 only the rule reaches its r4.2 recall.

Next steps:
1. Bipin reads paper Section 5.6 and decides whether to keep it in the paper.
2. Decide whether the conclusion should mention the control (it was left unchanged).
3. Merge `posthoc-controls` into master when approved. Nothing is pushed.
4. Add the public repository URL at publication.
5. Old open nits: check_determinism.py writes into scores/partial/; tune.py and check_determinism.py are r4.2 only.

---

State on 2026-10-17. Phases 1-5 are done, then everything was re-run after a review fix (head cdd12ee). Plan frozen as tag `prereg`. Local only, no GitHub remote yet.

Pre-fix numbers (superseded by the 2026-10-17 rerun below). Phase 4 result (`results/r4.2/report.md` at 688a746, rebuilt by `uv run python report.py`): H1 holds, LSTM minus Isolation Forest insider recall@10 = 0.32 [0.21, 0.43], bootstrap p < 0.0002. H2 (descriptive): Isolation Forest is 2nd by AUC-ROC but 4th by recall@10, below the rule. The dense autoencoder (no time information) is best on both, so the old "temporal modelling wins" story is not supported. Precision@10 is about 3%.

Pre-fix. Phase 5 result (`results/r5.2/report.md` at 4e09441, `report.py --dataset r5.2`, runs at 471b5c0, no retuning): 94 test insiders. H1 replicates: 0.26 [0.18, 0.34], p < 0.0002, and holds at all 6 LSTM grid points (weakest window 14, latent 4: 0.11 [0.02, 0.19]). Recall@10: dense_ae 0.48, lstm_ae 0.39, rule 0.38, iforest 0.13, pca 0.04. H2: same pattern, Isolation Forest 2nd by AUC, 4th by recall. Recall is lower than r4.2 for every model. Adaptations: DEVIATIONS.md items 2-10. Cosmetic: the r5.2 report heading still says "Phase 4".

- Features: `uv run python features.py && uv run python check_features.py` (about 25 s, CPU). 70 insiders, 64 in test months.
- Checks: `test_metrics.py`, `check_determinism.py` pass. Run everything with `CUDA_VISIBLE_DEVICES=`; the whole study fits on CPU (about 25 min for 5 models x 5 seeds).
- Never score months 2010-07 onward until PLAN.md is frozen (`git tag prereg`). Smoke runs use `--months 2010-05,2010-06` and write to `results/r4.2/scores/partial/`.

## Next steps

1. Paper `paper/paper.md`: drafted (3324f85), hostile review applied (3861257), 4 web-verified citations. Open: the repo URL at publication; Bipin reads and approves it.
2. Create the public GitHub repo only when Bipin says so.

## 2026-10-17 rerun

Two fresh reviewers found double-counted USB file events (DEVIATIONS 11). Fixed in fc283e1. Re-tuning moved dense_ae to latent 6 (DEVIATIONS 14, c01c53a). All 116 runs repeated at c01c53a; old scores in `results/<ds>/scores_old_fc283e1/`. New: r4.2 H1 0.33 [0.22, 0.43]; recall@10 dense 0.74, lstm 0.69, rule 0.61, iforest 0.37, pca 0.14. r5.2 H1 0.25 [0.17, 0.33]; rule 0.38, lstm 0.38, dense 0.32, iforest 0.13, pca 0.04. H1 fails only at LSTM window 14, latent 4 on both datasets. Open nits from review (no number changes): check_determinism.py writes into scores/partial/; tune.py and check_determinism.py are r4.2 only; early-insider logic lives in three places.
