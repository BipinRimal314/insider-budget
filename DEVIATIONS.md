# Deviations from PLAN.md

1. **2026-10-14: test-month results were seen before the freeze.** The Phase 2 smoke run scored test months 2010-07 and 2010-08 with untuned settings (seed 0, 200 bootstrap resamples), and its recall and AUC values were read. Cause: the lead's smoke instruction named test months instead of the validation month. Effect: these two months, 24 insiders, were seen once. Mitigation: the Phase 3 tuning uses only months 1..6, the smoke scores are deleted, and the paper reports this deviation. The hypotheses in PLAN.md were written before the smoke run and are not changed.
