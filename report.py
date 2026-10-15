"""Phase 4 report: results/r4.2/{scores/*.json, metrics/*.json} -> results/r4.2/report.md. Every number is read from those files."""
import glob, json, os
import numpy as np
import models

R = "results/r4.2"
MODELS = list(models.HP)
KS = (5, 10, 25, 50)
load = lambda p: json.load(open(p))
side = {os.path.basename(f)[:-5]: load(f) for f in glob.glob(f"{R}/scores/*.json")}  # sidecars, full runs only (partial/ is a subdirectory)
met = lambda stem: load(f"{R}/metrics/{stem}.json")[f"{R}/scores/{stem}.parquet"]
stem = lambda m, s, clean=False: f"r4.2_{m}_s{s}" + ("_clean" if clean else "")

def agg(m, key, clean=False):
    """Mean over the 5 seed files of the point value and of each interval end. Interval = mean of the per-seed interval ends."""
    r = [met(stem(m, s, clean))[key] for s in range(5)]
    v = [x["value"] for x in r]; ci = [x["ci95"] for x in r]
    if any(x is None for x in v + ci): return None
    return float(np.mean(v)), float(np.mean([c[0] for c in ci])), float(np.mean([c[1] for c in ci]))

def fmt(t, pct=True, dec=3):
    if t is None: return "n/a"
    v, lo, hi = t
    return f"{v:.{dec}f} [{lo:.{dec}f}, {hi:.{dec}f}]"

def pfmt(c):
    return f"{c['p_two_sided']:.4f}" if c["p_two_sided"] > 0 else f"< {1 / c['boot']:.4f} (no resample crossed zero)"

def table(header, rows):
    return "\n".join(["| " + " | ".join(header) + " |", "|" + "---|" * len(header)] + ["| " + " | ".join(r) + " |" for r in rows])

out = []; w = out.append
m0 = met(stem("rule", 0))
n_ins = m0["n_insiders"]
w("# r4.2 results (Phase 4)\n")
w(f"Test insiders: {n_ins}. Normal users: {m0['n_normal_users']}. Excluded early insiders: {m0['n_excluded_insiders']}. "
  f"Bootstrap resamples: {m0['boot']}. Each model has 5 seeds; a cell shows the mean over seeds of the point value and of the two interval ends (per-seed 95% intervals).\n")

c = load(f"{R}/metrics/compare_primary.json")["compare"]
w("## H1: LSTM autoencoder vs Isolation Forest, insider recall@10\n")
w(f"Metric: {c['metric']}, paired bootstrap over {c['n_insiders']} insiders, {c['boot']} resamples.\n")
w(f"- Difference (LSTM minus Isolation Forest): {c['diff']:.4f}, 95% interval [{c['ci95'][0]:.4f}, {c['ci95'][1]:.4f}].")
w(f"- Two-sided p: {pfmt(c)}.\n")

rec = {m: agg(m, "insider_recall@10") for m in MODELS}
auc = {m: agg(m, "auc") for m in MODELS}
rank = lambda d: sorted(MODELS, key=lambda m: -d[m][0])
w("## H2: model order by AUC-ROC vs by insider recall@10\n")
w(table(["Rank", "By AUC-ROC (mean over seeds)", "By insider recall@10 (mean over seeds)"],
        [[str(i + 1), f"{a} ({auc[a][0]:.3f})", f"{b} ({rec[b][0]:.3f})"] for i, (a, b) in enumerate(zip(rank(auc), rank(rec)))]))
w(f"\nThe two orders are {'the same' if rank(auc) == rank(rec) else 'different'}.\n")

def model_table(clean):
    cols = [(f"insider recall@{k}", f"insider_recall@{k}") for k in KS] + [("day recall@10", "day_recall@10"), ("precision@10", "precision@10"),
            ("median delay (days) @10", "median_delay_days@10"), ("AUC-ROC", "auc"), ("AP", "ap")]
    return table(["Model"] + [c[0] for c in cols], [[m] + [fmt(agg(m, k, clean)) for _, k in cols] for m in MODELS])
w("## Main run: metrics per model\n"); w(model_table(False)); w("")
w("## Day recall and precision at every budget\n")
w(table(["Model"] + [f"{t}@{k}" for t in ("day recall", "precision") for k in KS],
        [[m] + [fmt(agg(m, f"{t}@{k}")) for t in ("day_recall", "precision") for k in KS] for m in MODELS])); w("")

w("## Ablation: clean training (label=1 rows removed as training targets)\n")
w(table(["Model", "recall@10 main", "recall@10 clean", "AUC main", "AUC clean", "AP main", "AP clean"],
        [[m] + [fmt(agg(m, k, cl)) for k in ("insider_recall@10", "auc", "ap") for cl in (False, True)] for m in MODELS])); w("")
w("Full clean-train table:\n"); w(model_table(True)); w("")

w("## Sensitivity: every grid point in models.GRIDS (seed 0)\n")
w("LSTM rows: H1 difference vs Isolation Forest default (seed 0, one file each), paired bootstrap. Other rows: insider recall@10 of that grid point.\n")
rows = []
import itertools
for m, g in models.GRIDS.items():
    for v in itertools.product(*g.values()):
        hp = dict(zip(g, v))
        s = next(k for k, d in side.items() if d["model"] == m and d["seed"] == 0 and not d["args"]["clean_train"]
                 and all(d["hp"][a] == b for a, b in hp.items()))
        hp_s = ", ".join(f"{a}={b}" for a, b in hp.items()); dflt = all(models.HP[m][a] == b for a, b in hp.items())
        r10 = met(s)["insider_recall@10"]
        if m == "lstm_ae":
            cc = load(f"{R}/metrics/compare_sens_{s}.json")["compare"]
            rows.append([m, hp_s + (" (default)" if dflt else ""), f"{r10['value']:.3f}", f"{cc['diff']:.4f} [{cc['ci95'][0]:.4f}, {cc['ci95'][1]:.4f}], p={pfmt(cc)}"])
        else:
            rows.append([m, hp_s + (" (default)" if dflt else ""), f"{r10['value']:.3f} [{r10['ci95'][0]:.3f}, {r10['ci95'][1]:.3f}]", "n/a"])
w(table(["Model", "Grid point", "Recall@10 (seed 0)", "H1 difference (LSTM only)"], rows)); w("")

w("## Provenance\n")
w(f"- Git commits in score sidecars: {', '.join(sorted({d['git_commit'] for d in side.values()}))}")
w(f"- Features sha256 in score sidecars: {', '.join(sorted({d['features_sha256'] for d in side.values()}))}")
w(f"- Score files: {len(side)}. Bootstrap resamples: {m0['boot']}.")
open(f"{R}/report.md", "w").write("\n".join(out) + "\n")
print(f"wrote {R}/report.md")
