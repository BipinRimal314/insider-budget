"""Report: results/<dataset>/{scores/*.json, metrics/*.json} -> results/<dataset>/report.md.
Every number is read from those files. A metrics JSON that is missing or older than its score files or metrics.py is computed here and saved."""
import argparse, glob, itertools, json, os
import numpy as np, pandas as pd
import metrics, models
from common import DATASETS
from metrics import BOOT, KS, SEED, ptext

load = lambda p: json.load(open(p))

def fmt(r, dec=3):
    if r["value"] is None or r["ci95"] is None: return "n/a"
    return f"{r['value']:.{dec}f} [{r['ci95'][0]:.{dec}f}, {r['ci95'][1]:.{dec}f}]"

def table(header, rows):
    return "\n".join(["| " + " | ".join(header) + " |", "|" + "---|" * len(header)] + ["| " + " | ".join(r) + " |" for r in rows])

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dataset", default="r4.2", choices=DATASETS); ds = ap.parse_args().dataset
    R, cfg = f"results/{ds}", DATASETS[ds]
    side = {os.path.basename(f)[:-5]: load(f) for f in glob.glob(f"{R}/scores/*.json")}  # full runs only (partial/ is a subdirectory)
    nondef = lambda m, hp: tuple(sorted((k, v) for k, v in hp.items() if v != models.HP[m][k]))
    idx = {}  # (model, seed, clean_train, non-default hp) -> sidecar stem
    for stem, d in side.items():
        key = (d["model"], d["seed"], d["args"]["clean_train"], nondef(d["model"], d["hp"]))
        assert key not in idx, f"two score files for {key}: {idx[key]}, {stem}"
        idx[key] = stem
    def find(m, s, clean=False, **hp):
        key = (m, s, clean, nondef(m, {**models.HP[m], **hp}))
        assert key in idx, f"missing score file: model={m} seed={s} clean_train={clean} hp={hp}"
        return idx[key]
    seeds = lambda m, clean=False: sorted(s for (mm, s, c, h) in idx if mm == m and c == clean and not h)
    path = lambda stem: f"{R}/scores/{stem}.parquet"
    model_of = lambda files: ({side[os.path.basename(f)[:-8]]["model"] for f in files}).pop()  # one model per file list

    def get(name, files, cmp=None):
        out = f"{R}/metrics/{name}.json"; inputs = list(files) + (cmp[0] + cmp[1] if cmp else [])
        if os.path.exists(out) and os.path.getmtime(out) >= max(map(os.path.getmtime, inputs + ["metrics.py"])):
            r = load(out)
            if r["inputs"] == inputs: return r
        print("computing", out, flush=True)
        r = metrics.build(files, ds, BOOT, SEED, cmp); metrics.save(r, out)
        return r

    MODELS = list(models.HP)
    n_seeds = {len(seeds(m)) for m in MODELS} | {len(seeds(m, True)) for m in MODELS}
    assert len(n_seeds) == 1 and 0 not in n_seeds, f"models differ in seed count: {n_seeds}"
    n_seeds = n_seeds.pop()
    main_m = {(m, c): get(f"{'clean' if c else 'main'}_{m}", [path(find(m, s, c)) for s in seeds(m, c)]) for m in MODELS for c in (False, True)}
    m0 = main_m["rule", False]; n_ins = m0["n_insiders"]
    out = []; w = out.append
    w(f"# {ds} results\n")
    w(f"Test insiders: {n_ins}. Normal users: {m0['n_normal_users']}. Excluded early insiders: {m0['n_excluded_insiders']}. Bootstrap resamples: {m0['boot']}. "
      f"Each model has {n_seeds} seeds. A cell shows the seed-averaged statistic with its 95% bootstrap interval. "
      f"Each resample draws insiders and normal users once, and the statistic is averaged over the {n_seeds} seeds inside the resample.\n")

    f = pd.read_parquet(f"{R}/features.parquet", columns=["user", "day", "label"]).query("label == 1")
    first = pd.to_datetime(f["day"]).groupby(f["user"]).min()
    early = set(first.index[first < pd.Timestamp(cfg["first_test"])])
    scored = set(pd.read_parquet(path(find("rule", 0)), columns=["user"])["user"])
    no_rows = early - scored
    assert len(first) == cfg["insiders"] and n_ins == cfg["test_insiders"], (len(first), n_ins, cfg)
    assert m0["n_excluded_insiders"] == len(early) - len(no_rows) and len(first) == n_ins + len(early), "insider counts do not add up"
    w(f"Counts: {len(first)} insiders in total, {len(early)} started before {cfg['first_test']}, {len(no_rows)} of those have no test-month rows, "
      f"{m0['n_excluded_insiders']} are excluded from the metrics, {n_ins} are tested.\n")

    la, ib = "lstm_ae", "iforest"
    cmp = ([path(find(la, s)) for s in seeds(la)], [path(find(ib, s)) for s in seeds(ib)])
    c = get("compare_primary", [], cmp)["compare"]; na, nb = model_of(c["a"]), model_of(c["b"])
    w(f"## H1: {na} vs {nb}, insider recall@10\n")
    w(f"Metric: {c['metric']}, paired bootstrap over {c['n_insiders']} insiders, {c['boot']} resamples.\n")
    w(f"- Difference ({na} minus {nb}): {c['diff']:.4f}, 95% interval [{c['ci95'][0]:.4f}, {c['ci95'][1]:.4f}].")
    w(f"- {ptext(c)}.\n")

    cell = lambda m, key, clean=False: main_m[m, clean][key]
    rec, auc = ({m: cell(m, k) for m in MODELS} for k in ("insider_recall@10", "auc"))
    rank = lambda d: sorted(MODELS, key=lambda m: -d[m]["value"])
    w("## H2: model order by AUC-ROC vs by insider recall@10 (descriptive)\n")
    w("No test was preregistered for H2. The table and the sentences below describe the data and do not test a hypothesis.\n")
    w(table(["Rank", "By AUC-ROC (seed-averaged)", "By insider recall@10 (seed-averaged)"],
            [[str(i + 1), f"{a} ({auc[a]['value']:.3f})", f"{b} ({rec[b]['value']:.3f})"] for i, (a, b) in enumerate(zip(rank(auc), rank(rec)))]))
    w(f"\nThe two orders are {'the same' if rank(auc) == rank(rec) else 'different'}.")
    apart = lambda d, a, b: d[a]["ci95"][1] < d[b]["ci95"][0] or d[b]["ci95"][1] < d[a]["ci95"][0]  # 95% intervals do not overlap
    ra, rr = rank(auc), rank(rec)
    swaps = [(a, b) for a, b in itertools.combinations(ra, 2) if rr.index(a) > rr.index(b) and apart(auc, a, b) and apart(rec, a, b)]  # a above b by AUC, below by recall
    w("Swapped pairs whose 95% intervals do not overlap on both metrics: " + (
        "; ".join(f"{a} is above {b} by AUC-ROC and below {b} by recall@10" for a, b in swaps) if swaps else "none") + ".\n")

    COLS = [(f"insider recall@{k}", f"insider_recall@{k}") for k in KS] + [("day recall@10", "day_recall@10"), ("precision@10", "precision@10"),
            ("pooled median delay (days) @10, caught insider-seed pairs", "median_delay_days@10"), ("AUC-ROC", "auc"), ("AP", "ap")]
    def model_table(clean):
        rows = [[m] + [fmt(cell(m, k, clean)) for _, k in COLS] for m in MODELS]
        rng = lambda m: "{:.3f}-{:.3f}".format(min(cell(m, "insider_recall@10", clean)["per_seed"]), max(cell(m, "insider_recall@10", clean)["per_seed"]))
        for r, m in zip(rows, MODELS): r.insert(3, rng(m))
        head = ["Model"] + [c[0] for c in COLS]; head.insert(3, f"recall@10 seed range (min-max of {n_seeds})")
        return table(head, rows)
    w("## Main run: metrics per model\n"); w(model_table(False)); w("")
    w("## Day recall and precision at every budget\n")
    w(table(["Model"] + [f"{t}@{k}" for t in ("day recall", "precision") for k in KS],
            [[m] + [fmt(cell(m, f"{t}@{k}")) for t in ("day_recall", "precision") for k in KS] for m in MODELS])); w("")

    w("## Ablation: clean training (label=1 rows removed as training targets)\n")
    w(table(["Model", "recall@10 main", "recall@10 clean", "AUC main", "AUC clean", "AP main", "AP clean"],
            [[m] + [fmt(cell(m, k, cl)) for k in ("insider_recall@10", "auc", "ap") for cl in (False, True)] for m in MODELS])); w("")
    w("Full clean-train table:\n"); w(model_table(True)); w("")

    w("## Sensitivity: every grid point in models.GRIDS (seed 0)\n")
    w("Recall@10 is for the single seed 0 file of that grid point, with its 95% bootstrap interval. LSTM rows also show the H1 difference "
      f"against the {ib} default (seed 0, one file each), paired bootstrap. \"p < 2/B\" means 0 of B resamples were on the other side of zero (B = {BOOT}, 2/B = {2 / BOOT:.4f}).\n")
    assert seeds(la)[0] == 0 == seeds(ib)[0], "the sensitivity run uses seed 0"
    w("Seed 0 is the seed used for the grid. Its insider recall@10 against the seed mean: " + "; ".join(
        f"{m} {cell(m, 'insider_recall@10')['per_seed'][0]:.3f} against {cell(m, 'insider_recall@10')['value']:.3f} "
        f"({'above' if cell(m, 'insider_recall@10')['per_seed'][0] > cell(m, 'insider_recall@10')['value'] else 'below'} the {n_seeds}-seed mean)" for m in (la, ib)) + ".\n")
    rows = []
    for m, g in models.GRIDS.items():
        for v in itertools.product(*g.values()):
            hp = dict(zip(g, v)); s = find(m, 0, **hp)
            hp_s = ", ".join(f"{a}={b}" for a, b in hp.items()); dflt = all(models.HP[m][a] == b for a, b in hp.items())
            r10 = get(f"sens_{s}", [path(s)])["insider_recall@10"]; h1 = "n/a"
            if m == la:
                cc = get(f"compare_sens_{s}", [], ([path(s)], [path(find(ib, 0))]))["compare"]
                h1 = f"{cc['diff']:.4f} [{cc['ci95'][0]:.4f}, {cc['ci95'][1]:.4f}], " + ("p < 2/B" if cc["p_two_sided"] == 0 else f"p = {cc['p_two_sided']:.4f}")
            rows.append([m, hp_s + (" (default)" if dflt else ""), fmt(r10), h1])
    w(table(["Model", "Grid point", "Recall@10 (seed 0)", f"H1 difference ({la} only)"], rows)); w("")

    w("## Provenance\n")
    w(f"- Git commits in score sidecars: {', '.join(sorted({d['git_commit'] for d in side.values()}))}")
    w(f"- Features sha256 in score sidecars: {', '.join(sorted({d['features_sha256'] for d in side.values()}))}")
    w(f"- Score files: {len(side)}. Bootstrap resamples: {m0['boot']}.")
    with open(f"{R}/report.md", "w") as fh: fh.write("\n".join(out) + "\n")
    print(f"wrote {R}/report.md")

if __name__ == "__main__":
    main()
