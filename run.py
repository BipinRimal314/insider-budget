"""Walk-forward runner: for each scored month m, fit on the `span` months before m, score every user-day of m."""
import argparse, hashlib, json, os, subprocess, time
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")  # CPU only unless the caller overrides
from types import SimpleNamespace
import numpy as np, pandas as pd, torch
from sklearn.preprocessing import StandardScaler
import models
from common import DATASETS

def git_commit():
    try:
        if subprocess.check_output(["git", "status", "--porcelain"], text=True).strip(): return "uncommitted"
        return subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "uncommitted"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="r4.2", choices=DATASETS)
    ap.add_argument("--model", required=True, choices=list(models.HP))
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--months", help="comma list; default = first test month to last month")
    ap.add_argument("--hp", default="{}", help='JSON overrides of models.HP[model], e.g. \'{"window": 14}\'')
    ap.add_argument("--clean-train", action="store_true", help="drop label=1 rows as training targets (ablation); they stay as LSTM context")
    a = ap.parse_args(); cfg = DATASETS[a.dataset]
    over = json.loads(a.hp); base = models.HP[a.model]
    assert set(over) <= set(base), f"unknown hp keys for {a.model}: {set(over) - set(base)}"
    p = {**base, **over}
    months = (a.months or ",".join(str(m) for m in pd.period_range(cfg["first_test"], cfg["last"], freq="M"))).split(",")

    t0 = time.time()
    fpath = f"results/{a.dataset}/features.parquet"
    df = pd.read_parquet(fpath).sort_values(["user", "day"], ignore_index=True)
    df["day"] = pd.to_datetime(df["day"])
    feats = [c for c in df.columns if c not in ("user", "day", "label", "scenario")]
    F = np.log1p(df[feats].to_numpy(np.float64))
    X_raw = np.hstack([F, (df["day"].dt.dayofweek >= 5).to_numpy(np.float64)[:, None]])  # weekend flag from the calendar
    user = pd.factorize(df["user"])[0]
    month = df["day"].dt.to_period("M")
    day = df["day"].to_numpy("datetime64[D]").astype(np.int64)
    label = df["label"].to_numpy()  # read only for --clean-train and the output file

    out = []
    for m in months:
        pm = pd.Period(m)
        ms = a.seed * 1000 + pm.ordinal  # a month's scores depend on (seed, month) only, not on the months run before
        np.random.seed(ms); torch.manual_seed(ms)
        te = np.flatnonzero(month == pm)
        tr_mask = (month >= pm - p["span"]) & (month < pm)
        if a.clean_train: tr_mask &= label == 0
        tr = np.flatnonzero(tr_mask)
        tr = tr[np.argsort(day[tr], kind="stable")]  # time order, for the early-stopping slice
        X = StandardScaler().fit(X_raw[tr]).transform(X_raw).astype(np.float32)  # scaler sees the training window only
        s = getattr(models, a.model)(SimpleNamespace(X=X, F=F, user=user), tr, te, ms, p)
        out.append(df.iloc[te][["user", "day", "label", "scenario"]].assign(score=s))
        print(f"{a.model} {m}: train {len(tr)} test {len(te)} {time.time() - t0:.0f}s", flush=True)

    nondefault = {k: v for k, v in p.items() if v != base[k]}
    h = hashlib.sha1(json.dumps(nondefault, sort_keys=True).encode()).hexdigest()[:6]
    name = f"{a.dataset}_{a.model}_s{a.seed}" + (f"_{h}" if nondefault else "") + ("_clean" if a.clean_train else "")
    d = f"results/{a.dataset}/scores" + ("/partial" if a.months else "")  # a --months run never overwrites a full run
    os.makedirs(d, exist_ok=True)
    path = f"{d}/{name}"
    pd.concat(out)[["user", "day", "score", "label", "scenario"]].to_parquet(path + ".parquet", index=False)
    json.dump(dict(dataset=a.dataset, model=a.model, seed=a.seed, months=months, hp=p,
                   features_sha256=hashlib.sha256(open(fpath, "rb").read()).hexdigest(), git_commit=git_commit(), args=vars(a)),
              open(path + ".json", "w"), indent=1)
    print("wrote", path, f"{time.time() - t0:.0f}s")

if __name__ == "__main__":
    main()
