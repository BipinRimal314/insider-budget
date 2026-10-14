"""Phase 3: grid search on validation months 2010-04..06 only (PLAN.md decision 5). Seed 0. Writes results/r4.2/tuning.json."""
import itertools, json, subprocess, sys, time
import models
from metrics import KS, prep

MONTHS, DATASET, SEED = "2010-04,2010-05,2010-06", "r4.2", 0
SIZE_ORDER = ["n_estimators", "var", "latent", "window"]  # tie rule: fewer trees, fewer components, smaller latent, shorter window

def score(model, hp):
    cmd = [sys.executable, "run.py", "--model", model, "--seed", str(SEED), "--months", MONTHS, "--hp", json.dumps(hp)]
    out = subprocess.run(cmd, check=True, capture_output=True, text=True).stdout
    path = out.strip().splitlines()[-1].split()[1] + ".parquet"
    P = prep(path)  # no exclusions: every label=1 user-day in the validation months counts
    j = KS.index(10)
    return int(P["hit"][j].sum()), int(P["nlab"].sum())

table = {}
for model, grid in models.GRIDS.items():
    rows = []
    for vals in itertools.product(*grid.values()):
        hp, t0 = dict(zip(grid, vals)), time.time()
        hits, total = score(model, hp)
        rows.append(dict(hp=hp, hits_at_10=hits, label_days=total, seconds=round(time.time() - t0)))
        print(model, hp, f"{hits}/{total}", f"{rows[-1]['seconds']}s", flush=True)
    best = min(rows, key=lambda r: (-r["hits_at_10"], [r["hp"].get(k, 0) for k in SIZE_ORDER]))
    table[model] = dict(rows=rows, chosen=best["hp"])
    print(f"== {model}: chosen {best['hp']}\n", flush=True)
json.dump(dict(months=MONTHS, seed=SEED, metric="sum of label=1 user-days in daily top 10", models=table), open(f"results/{DATASET}/tuning.json", "w"), indent=1)
