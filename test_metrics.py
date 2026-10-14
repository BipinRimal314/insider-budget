"""Hand-computed check of metrics.py: 4 users (A is the insider, label on d2 and d3), 3 days."""
import tempfile, os, numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score, average_precision_score
import metrics

def table(rows):
    return pd.DataFrame(rows, columns=["user", "day", "score", "label"]).assign(scenario=0)

d = {"d1": {"A": 1, "B": 5, "C": 3, "D": 2.5}, "d2": {"A": 9, "B": 4, "C": 6, "D": 1}, "d3": {"A": 2, "B": 8, "C": 7, "D": 3}}
rows = [(u, pd.Timestamp(f"2010-07-0{i}").date(), s, int(u == "A" and day != "d1")) for i, (day, us) in enumerate(d.items(), 1) for u, s in us.items()]
def main():
    tmp = tempfile.mkdtemp(); f = os.path.join(tmp, "s.parquet"); table(rows).to_parquet(f)

    P = metrics.prep(f, ks=(1, 2, 5)); ins = np.flatnonzero(P["ins"])
    r = metrics.stats(P, ins, np.flatnonzero(~P["ins"]))
    hand = {"insider_recall@1": 1, "day_recall@1": 1/2, "precision@1": 1/3, "median_delay_days@1": 0,
            "insider_recall@2": 1, "day_recall@2": 1/2, "precision@2": 1/6,
            "insider_recall@5": 1, "day_recall@5": 1, "precision@5": 2/12, "median_delay_days@5": 0,
            "auc": 0.6, "ap": 0.6}  # AP: positives at ranks 1 and 10 -> (1 + 2/10) / 2
    for k, v in hand.items(): assert abs(r[k] - v) < 1e-12, (k, r[k], v)

    # the weighted AUC/AP must agree with sklearn on random data with repeated scores absent
    rng = np.random.default_rng(0); n = 3000
    x = pd.DataFrame({"user": rng.integers(0, 60, n).astype(str), "day": rng.integers(0, 50, n), "score": rng.normal(size=n)})
    x = x.drop_duplicates(["user", "day"]); x["label"] = (x.user.astype(int) < 5) & (rng.random(len(x)) < 0.3); x["scenario"] = 0
    x["day"] = pd.to_datetime("2010-07-01") + pd.to_timedelta(x["day"], "D"); x["label"] = x["label"].astype(int); x.to_parquet(f)
    P = metrics.prep(f); r = metrics.stats(P, np.flatnonzero(P["ins"]), np.flatnonzero(~P["ins"]))
    assert abs(r["auc"] - roc_auc_score(x.label, x.score)) < 1e-9 and abs(r["ap"] - average_precision_score(x.label, x.score)) < 1e-9

    # an insider who started before the scored period (E, outranks everyone) takes rank slots but is neither insider nor normal
    table(rows + [("E", pd.Timestamp(f"2010-07-0{i}").date(), 100, int(i > 1)) for i in (1, 2, 3)]).to_parquet(f)
    P = metrics.prep(f, exclude={"E"}, ks=(1, 2, 5)); ins, nor = np.flatnonzero(P["ins"]), np.flatnonzero(~P["ins"] & ~P["excl"])
    r = metrics.stats(P, ins, nor)
    assert list(P["users"][ins]) == ["A"] and sorted(P["users"][nor]) == ["B", "C", "D"]
    assert r["insider_recall@1"] == 0 and r["insider_recall@2"] == 1 and abs(r["auc"] - 0.6) < 1e-12

    # ties break at random: four equal scores, k=1, different metrics seeds flag different users
    t = pd.DataFrame({"user": list("ABCD"), "day": pd.Timestamp("2010-07-01"), "score": 1.0, "label": [1, 0, 0, 0], "scenario": 0}); t.to_parquet(f)
    flagged = {tuple(metrics.prep(f, seed=sd, ks=(1,))["flags"][0]) for sd in range(20)}
    assert len(flagged) == 4, flagged
    print("test_metrics OK")


if __name__ == "__main__":
    main()
