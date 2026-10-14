# Handoff

State on 2026-10-14. Phases 1-3 are done. Bipin approved PLAN.md, and it is frozen as tag `prereg`. Local only, no GitHub remote yet.

Order agreed with Bipin: finish the AIME run and file the inspect_evals issue first, then Phase 4.

- Features: `uv run python features.py && uv run python check_features.py` (about 25 s, CPU). 70 insiders, 64 in test months.
- Checks: `test_metrics.py`, `check_determinism.py` pass. Run everything with `CUDA_VISIBLE_DEVICES=`; the whole study fits on CPU (about 25 min for 5 models x 5 seeds).
- Never score months 2010-07 onward until PLAN.md is frozen (`git tag prereg`). Smoke runs use `--months 2010-05,2010-06` and write to `results/r4.2/scores/partial/`.

## Next steps

1. Phase 4: full r4.2 run, 5 seeds, plus `--clean-train` and the seed-0 grid sensitivity run (PLAN.md, Statistics). Write `report.py` so every paper number comes from `results/`.
2. Phase 5: download CERT r5.2 (11.1 GB, tell Bipin first), add it to `common.DATASETS`, rerun with no retuning.
3. Create the public GitHub repo only when Bipin says so.
