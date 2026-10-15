"""Budget metrics + insider-level bootstrap.
Usage: metrics.py seed1.parquet seed2.parquet ... (all seeds of ONE model) [--dataset D] [--boot N] [--seed S] [--out F.json] [--compare a1,a2,.. b1,b2,..]"""
import argparse, json, os
import numpy as np, pandas as pd
from common import DATASETS

KS = (5, 10, 25, 50)
BOOT, SEED = 10000, 0

def early_insiders(path, ds):
    """Insiders whose first label=1 day is before the scored period (first test month, or the file's first day if earlier).
    Their later attack days are not a fair detection target, so they leave the metrics entirely (neither insider nor normal)."""
    cut = min(pd.Timestamp(DATASETS[ds]["first_test"]), pd.to_datetime(pd.read_parquet(path, columns=["day"])["day"]).min())
    f = pd.read_parquet(f"results/{ds}/features.parquet", columns=["user", "day", "label"]).query("label == 1")
    first = pd.to_datetime(f["day"]).groupby(f["user"]).min()
    return set(first.index[first < cut])

def prep(path, exclude=(), seed=0, ks=KS):
    """Per-user tables. Flags are fixed from the full-population daily ranking (excluded users still take rank slots);
    the bootstrap only reweights users. Score ties in the daily ranking break at random, seeded by `seed`."""
    d = pd.read_parquet(path).sort_values(["user", "day"], ignore_index=True)
    perm = np.random.default_rng(seed).permutation(len(d))  # rank(method="first") then favours a random row among ties
    rank = np.empty(len(d)); rank[perm] = d.iloc[perm].groupby("day")["score"].rank(method="first", ascending=False).to_numpy()
    u, users = pd.factorize(d["user"]); U = len(users)
    s, lab = d["score"].to_numpy(), d["label"].to_numpy().astype(bool)
    day = pd.to_datetime(d["day"]).to_numpy("datetime64[D]").astype(np.int64)
    P = dict(users=np.asarray(users), ks=ks, nneg=np.bincount(u[~lab], minlength=U), nlab=np.bincount(u[lab], minlength=U))
    P["excl"] = np.isin(P["users"], list(exclude))
    P["ins"] = (P["nlab"] > 0) & ~P["excl"]
    P["u"], P["day"] = u, day  # row keys, for compare's same-rows assert
    first = np.full(U, np.inf); np.minimum.at(first, u[lab], day[lab])
    P["flags"], P["hit"], P["delay"] = [], [], []
    for k in ks:
        f = rank <= k; fl = f & lab
        ffl = np.full(U, np.inf); np.minimum.at(ffl, u[fl], day[fl])
        P["flags"].append(np.bincount(u[f], minlength=U)); P["hit"].append(np.bincount(u[fl], minlength=U))
        with np.errstate(invalid="ignore"): P["delay"].append(np.where(np.isfinite(ffl), ffl - first, np.nan))
    for key in ("flags", "hit", "delay"): P[key] = np.array(P[key])  # (K, U)
    # For each positive row p and user v: A = v's rows scoring >= s_p, B = same for positives, C = v's negatives below s_p (ties 1/2)
    ps, pu = s[lab], u[lab]; order = np.argsort(u, kind="stable"); cuts = np.cumsum(np.bincount(u, minlength=U))[:-1]
    P["pu"] = pu; P["A"] = np.zeros((len(ps), U)); P["B"] = np.zeros((len(ps), U)); P["C"] = np.zeros((len(ps), U))
    for v, idx in enumerate(np.split(order, cuts)):
        sv, lv = np.sort(s[idx]), lab[idx]
        P["A"][:, v] = len(sv) - np.searchsorted(sv, ps, "left")
        sp, sn = np.sort(s[idx][lv]), np.sort(s[idx][~lv])
        P["B"][:, v] = len(sp) - np.searchsorted(sp, ps, "left")
        P["C"][:, v] = (np.searchsorted(sn, ps, "left") + np.searchsorted(sn, ps, "right")) / 2
    return P

def stats(P, i, n):
    """i, n: user indices (with repeats) of resampled insiders and normal users."""
    w = np.bincount(np.concatenate([i, n]), minlength=len(P["users"])).astype(float)
    wp = w[P["pu"]]; out = {}
    for j, k in enumerate(P["ks"]):
        h = P["hit"][j][i]; dl = P["delay"][j][i]; dl = dl[~np.isnan(dl)]
        out[f"insider_recall@{k}"] = (h > 0).mean()
        out[f"day_recall@{k}"] = h.sum() / P["nlab"][i].sum()
        out[f"precision@{k}"] = h.sum() / (w @ P["flags"][j])
        out[f"median_delay_days@{k}"] = np.median(dl) if len(dl) else np.nan
    out["auc"] = (wp * (P["C"] @ w)).sum() / (wp.sum() * (w @ P["nneg"]))
    num, den, m = P["B"] @ w, P["A"] @ w, wp > 0  # positives with weight 0 would give 0/0
    out["ap"] = (wp[m] * num[m] / den[m]).sum() / wp.sum()
    return out

def check_same_rows(Ps):
    for P in Ps[1:]:
        assert (Ps[0]["users"] == P["users"]).all() and (Ps[0]["nlab"] == P["nlab"]).all() and (Ps[0]["excl"] == P["excl"]).all(), "score files cover different users"
        assert (Ps[0]["u"] == P["u"]).all() and (Ps[0]["day"] == P["day"]).all(), "score files cover different (user, day) sets"

def seed_avg(Ps, i, n):
    """Every statistic averaged over the seed files on one resample (i, n). The delay is the median over the
    caught (insider, seed) pairs pooled across seeds, not a mean of per-seed medians."""
    rs = [stats(P, i, n) for P in Ps]; out = {m: float(np.mean([r[m] for r in rs])) for m in rs[0]}
    for j, k in enumerate(Ps[0]["ks"]):
        d = np.concatenate([P["delay"][j][i] for P in Ps]); d = d[~np.isnan(d)]
        out[f"median_delay_days@{k}"] = np.median(d) if len(d) else np.nan
    return out

def evaluate(paths, ds, boot, seed):
    """One model, one or more seed files. The bootstrap draws one set of insider and normal resample indices per replicate
    and averages the statistic over the seeds inside it, so the interval is for the seed-averaged statistic."""
    Ps = [prep(f, early_insiders(f, ds), seed) for f in paths]; check_same_rows(Ps)
    P = Ps[0]; ins, nor = np.flatnonzero(P["ins"]), np.flatnonzero(~P["ins"] & ~P["excl"])
    assert len(ins), "no insiders left after excluding those who started before the scored period"
    point = seed_avg(Ps, ins, nor); per_seed = [stats(Q, ins, nor) for Q in Ps]; rng = np.random.default_rng(seed)
    runs = [seed_avg(Ps, rng.choice(ins, len(ins)), rng.choice(nor, len(nor))) for _ in range(boot)]
    res = {"n_insiders": len(ins), "n_normal_users": len(nor), "n_excluded_insiders": int(P["excl"].sum()), "boot": boot}
    for m, v in point.items():
        b = np.array([r[m] for r in runs])
        if not m.startswith("median_delay"): assert not np.isnan(b).any(), f"NaN bootstrap replicate in {m}"
        b = b[~np.isnan(b)]  # only the delay can be undefined (a replicate with no flagged insider)
        res[m] = dict(value=None if np.isnan(v) else float(v), ci95=[float(x) for x in np.percentile(b, [2.5, 97.5])] if len(b) else None,
                      per_seed=[None if np.isnan(r[m]) else float(r[m]) for r in per_seed])
    return res

def ptext(c):
    """The smallest non-zero two-sided bootstrap p is 2/B, so p == 0 only says p < 2/B."""
    if c["p_two_sided"] > 0: return f"bootstrap p = {c['p_two_sided']:.4f}"
    return f"bootstrap p < 2/B (0 of B resamples on the other side of zero; B = {c['boot']}, 2/B = {2 / c['boot']:.4f})"

def compare(a_files, b_files, ds, boot, seed, k=10):
    """Paired bootstrap on the difference in mean hit (hit = caught@k, averaged over each model's seed files) per insider."""
    Ps = [prep(f, early_insiders(f, ds), seed) for f in a_files + b_files]
    check_same_rows(Ps)
    j = Ps[0]["ks"].index(k); ins = np.flatnonzero(Ps[0]["ins"])
    mean_hit = lambda group: np.mean([(P["hit"][j][ins] > 0) for P in group], axis=0)
    ha, hb = mean_hit(Ps[:len(a_files)]), mean_hit(Ps[len(a_files):])
    rng = np.random.default_rng(seed); idx = rng.integers(0, len(ins), (boot, len(ins)))
    d = ha[idx].mean(1) - hb[idx].mean(1)
    # d == 0 counts on both sides, so p is conservative (never smaller than the usual two-sided p)
    p = min(1.0, 2 * min((d <= 0).mean(), (d >= 0).mean()))
    return dict(a=a_files, b=b_files, metric=f"mean insider caught@{k}", n_insiders=len(ins), diff=float(ha.mean() - hb.mean()),
                ci95=[float(x) for x in np.percentile(d, [2.5, 97.5])], p_two_sided=float(p), boot=boot)

def build(files, ds, boot, seed, cmp=None):
    """files: the seed files of one model. cmp: (a_files, b_files) for a paired comparison."""
    out = {"inputs": list(files) + (cmp[0] + cmp[1] if cmp else [])}
    if files: out.update(evaluate(files, ds, boot, seed))
    if cmp: out["compare"] = compare(*cmp, ds, boot, seed)
    return out

def save(out, path):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w") as f: json.dump(out, f, indent=1)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*"); ap.add_argument("--dataset", default="r4.2", choices=DATASETS)
    ap.add_argument("--boot", type=int, default=BOOT); ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--out", help="write the JSON here (parent dirs are created) instead of stdout")
    ap.add_argument("--compare", nargs=2, metavar=("A", "B"), help="comma-separated seed files of model A and of model B")
    a = ap.parse_args()
    out = build(a.files, a.dataset, a.boot, a.seed, [x.split(",") for x in a.compare] if a.compare else None)
    if a.out: save(out, a.out)
    else: print(json.dumps(out, indent=1))

if __name__ == "__main__":
    main()
