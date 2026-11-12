"""POST-HOC, EXPLORATORY controls (DEVIATIONS 16-18). Not preregistered; chosen after the results were known.
Reads the existing main-run score files only. Writes results/<ds>/posthoc.{md,json} and results/<ds>/scores/posthoc/*.parquet.
Usage: posthoc.py --dataset r4.2|r5.2"""
import argparse, json, os
import numpy as np, pandas as pd
import metrics, models
from common import DATASETS
from metrics import BOOT, SEED, ptext
from report import fmt, table

SEEDS, W = range(5), 3
CONTROLS = ("dense_ae_ma3", "dense_ae_max3")  # trailing mean and trailing max of the dense_ae score
MODELS = list(models.HP) + list(CONTROLS)

def trail(d, how):
    """`how` ("mean" or "max") of a user's score over the 3 calendar days ending on each day (today included). Rows are calendar days (asserted).
    Boundary: days before the first scored row of a user (2010-07-01, or the user's first day) are absent, so the window shrinks to the rows there are."""
    d = d.sort_values(["user", "day"], ignore_index=True)
    assert (pd.to_datetime(d["day"]).groupby(d["user"]).diff().dropna() == pd.Timedelta(days=1)).all(), "rows are not consecutive calendar days"
    return d.assign(score=d.groupby("user")["score"].transform(lambda s: s.rolling(W, min_periods=1).agg(how)))
ma3, max3 = (lambda d: trail(d, "mean")), (lambda d: trail(d, "max"))

def files(ds, m):
    if m not in CONTROLS: return [f"results/{ds}/scores/{ds}_{m}_s{s}.parquet" for s in SEEDS]
    return [f"results/{ds}/scores/posthoc/{ds}_{m}_s{s}.parquet" for s in SEEDS]

def summarize(diff, d):
    """Point difference, 95% percentile interval and conservative two-sided p (as metrics.compare) of the bootstrap differences d."""
    return dict(diff=float(diff), ci95=[float(x) for x in np.percentile(d, [2.5, 97.5])],
                p_two_sided=float(min(1.0, 2 * min((d <= 0).mean(), (d >= 0).mean()))), boot=len(d))

def paired(ha, hb, idx):
    return summarize(ha.mean() - hb.mean(), ha[idx].mean(1) - hb[idx].mean(1))

def stratified(ha, hb, scen, boot, seed):
    """Resample insiders within each scenario, so every replicate keeps the scenario sizes."""
    rng = np.random.default_rng(seed); z = ha - hb; d = np.zeros(boot)
    for s in np.unique(scen):
        zs = z[scen == s]; d += zs[rng.integers(0, len(zs), (boot, len(zs)))].sum(1)
    return summarize(z.mean(), d / len(z))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dataset", required=True, choices=DATASETS); ds = ap.parse_args().dataset
    R = f"results/{ds}"; os.makedirs(f"{R}/scores/posthoc", exist_ok=True)
    for m, fn in zip(CONTROLS, (ma3, max3)):
        for s, f in zip(SEEDS, files(ds, m)): fn(pd.read_parquet(files(ds, "dense_ae")[s])).to_parquet(f, index=False)

    Ps = {m: [metrics.prep(f, metrics.early_insiders(f, ds), SEED, (10, 20)) for f in files(ds, m)] for m in MODELS}
    metrics.check_same_rows([P for m in MODELS for P in Ps[m]])  # all models, all seeds: same rows
    P0 = Ps["rule"][0]; ins = np.flatnonzero(P0["ins"]); n = len(ins)
    sc = pd.read_parquet(files(ds, "rule")[0], columns=["user", "scenario"]).drop_duplicates("user").set_index("user")["scenario"]
    scen = sc.loc[P0["users"][ins]].to_numpy(); assert (scen > 0).all() and n == DATASETS[ds]["test_insiders"]
    idx = np.random.default_rng(SEED).integers(0, n, (BOOT, n))  # same resamples as metrics.compare
    H = {m: {k: np.mean([P["hit"][j][ins] > 0 for P in Ps[m]], axis=0) for j, k in enumerate((10, 20))} for m in MODELS}  # per insider, seed mean
    val = lambda m, k: float(np.mean([(P["hit"][(10, 20).index(k)][ins] > 0).mean() for P in Ps[m]]))  # mean of per-seed means, as metrics.evaluate

    # 1. matched non-temporal controls, full metrics and paired differences (metrics.py code)
    ctl = {m: dict(main=metrics.evaluate(files(ds, m), ds, BOOT, SEED),
                   lstm_ae_minus=metrics.compare(files(ds, "lstm_ae"), files(ds, m), ds, BOOT, SEED),
                   minus_dense_ae=metrics.compare(files(ds, m), files(ds, "dense_ae"), ds, BOOT, SEED)) for m in CONTROLS}
    old = {m: json.load(open(f"{R}/metrics/main_{m}.json")) for m in models.HP}; old.update({m: ctl[m]["main"] for m in CONTROLS})

    # 2. per scenario
    S = sorted(set(scen)); cnt = {int(s): int((scen == s).sum()) for s in S}
    rec = {m: {int(s): float(H[m][10][scen == s].mean()) for s in S} for m in MODELS}
    h1 = lambda k: paired(H["lstm_ae"][k], H["iforest"][k], idx)
    h1_scen = {int(s): float((H["lstm_ae"][10] - H["iforest"][10])[scen == s].mean()) for s in S}
    h1_strat = stratified(H["lstm_ae"][10], H["iforest"][10], scen, BOOT, SEED)

    # 3. matched budget
    bud = {}
    for k in (10, 20):
        bud[f"recall@{k}"] = {m: dict(value=val(m, k), ci95=[float(x) for x in np.percentile(H[m][k][idx].mean(1), [2.5, 97.5])]) for m in MODELS}
        bud[f"h1@{k}"] = h1(k)

    metrics.save(dict(post_hoc_exploratory=True, n_insiders=n, scenario_counts=cnt, controls=ctl,
                      scenario=dict(recall10=rec, h1_lstm_minus_iforest=h1_scen, h1_stratified=h1_strat, h1_unstratified=h1(10)), budget=bud), f"{R}/posthoc.json")

    cp = lambda c: f"{c['diff']:.4f} [{c['ci95'][0]:.4f}, {c['ci95'][1]:.4f}], {ptext(c)}"
    o = []; w = o.append
    w(f"# {ds} post-hoc controls (exploratory)\n")
    w("These three analyses were NOT preregistered. They were chosen after the results were known (DEVIATIONS 16 to 18). "
      "No number in report.md changes. They use the existing main-run score files, 5 seeds per model, "
      f"{n} test insiders and {BOOT} bootstrap resamples. Written by `posthoc.py`.\n")
    w("## 1. Matched non-temporal controls: dense_ae_ma3 and dense_ae_max3\n")
    w("`dense_ae_ma3` is, per user-day, the mean of that user's dense_ae score over the 3 calendar days ending on that day (the day itself included). "
      "`dense_ae_max3` is the maximum over the same 3 days. "
      "Every user has one row per calendar day, so rows and days are the same thing. Scores exist only from 2010-07-01, so on a user's first 2 scored days "
      "the window holds 1 and 2 days (the mean or max of the days there are). A window that crosses a month boundary mixes scores of two monthly models. "
      "The LSTM instead zero-pads a missing day (the training mean). Both controls smooth the final score only. The LSTM reconstructs the 3 days jointly from the features. "
      "Interval and seed averaging follow metrics.py.\n")
    cols = [("insider recall@5", "insider_recall@5"), ("@10", "insider_recall@10"), ("@25", "insider_recall@25"), ("@50", "insider_recall@50"),
            ("day recall@10", "day_recall@10"), ("precision@10", "precision@10"), ("AUC-ROC", "auc")]
    w(table(["Model"] + [c[0] for c in cols], [[m] + [fmt(old[m][k]) for _, k in cols] for m in MODELS])); w("")
    w(f"Paired bootstrap, insider recall@10 ({n} insiders), difference with 95% interval:\n")
    for m in CONTROLS:
        w(f"- lstm_ae minus {m}: {cp(ctl[m]['lstm_ae_minus'])}.")
        w(f"- {m} minus dense_ae: {cp(ctl[m]['minus_dense_ae'])}.")
    w("")
    w("## 2. Per-scenario breakdown\n")
    w("Insiders in one scenario are near-replicates, so the pooled intervals are too narrow. With 3 or 4 scenarios a true cluster bootstrap over scenarios is not meaningful. "
      "The per-scenario table is the honest substitute. Cells are seed-averaged insider recall@10. n is the number of test insiders in the scenario.\n")
    w(table(["Model"] + [f"scenario {s} (n={cnt[s]})" for s in cnt] + [f"all (n={n})"], [[m] + [f"{rec[m][s]:.3f}" for s in cnt] + [f"{val(m, 10):.3f}"] for m in MODELS])); w("")
    w("H1 difference (lstm_ae minus iforest, insider recall@10) per scenario: " + "; ".join(f"scenario {s} (n={cnt[s]}) {h1_scen[s]:.3f}" for s in cnt) + ".\n")
    w(f"H1 difference, pooled: {cp(h1(10))} (paired bootstrap over insiders, as in report.md).")
    w(f"H1 difference, bootstrap stratified by scenario (insiders resampled within each scenario): {cp(h1_strat)}. "
      "The stratified bootstrap still treats insiders within a scenario as independent draws.\n")
    w("## 3. Matched budget\n")
    w("k = 10 is about 1% of users per day on r4.2 (about 1,000 users) and 0.5% on r5.2 (about 2,000 users). k = 20 is about 1% on r5.2. "
      "Cells are seed-averaged insider recall with 95% interval.\n")
    w(table(["Model", "recall@10", "recall@20"], [[m, fmt(bud["recall@10"][m]), fmt(bud["recall@20"][m])] for m in MODELS])); w("")
    w(f"H1 difference (lstm_ae minus iforest) at k = 10: {cp(bud['h1@10'])}.")
    w(f"H1 difference (lstm_ae minus iforest) at k = 20: {cp(bud['h1@20'])}.\n")
    open(f"{R}/posthoc.md", "w").write("\n".join(o)); print(f"wrote {R}/posthoc.md")

if __name__ == "__main__":
    main()
