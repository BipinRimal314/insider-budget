#!/bin/bash
# Repeat every run after the features.py fix. DRY=1 only prints the replay commands. Log: results/rerun.log
cd "$(dirname "$0")"
export CUDA_VISIBLE_DEVICES= PY="$HOME/.local/bin/uv run python"
cmds() {  # $1 = dataset, $2 = dir with the old sidecars; prints one run.py command per old full run (exact args from the sidecar)
  python3 - "$1" "$2" <<'P'
import glob, json, shlex, sys
ds, d = sys.argv[1:]
for f in sorted(glob.glob(f"{d}/*.json")):
    a = json.load(open(f))["args"]
    c = ["run.py", "--dataset", a["dataset"], "--model", a["model"], "--seed", str(a["seed"]), "--hp", a["hp"]]
    if a["clean_train"]: c.append("--clean-train")
    if a["months"]: c += ["--months", a["months"]]
    print(" ".join(map(shlex.quote, c)))
P
}
if [ -n "$DRY" ]; then for ds in r4.2 r5.2; do cmds $ds results/$ds/scores; done; exit 0; fi
exec > >(tee -a results/rerun.log) 2>&1
fail() { echo "RERUN FAILED"; tail -20 results/rerun.log; exit 1; }
trap fail ERR; set -eE -o pipefail
[ "$(git status --porcelain | grep -v '^??' | wc -l)" = 0 ] || { echo "uncommitted changes: runs would record 'uncommitted'"; false; }
C=$(git rev-parse --short HEAD)
for ds in r4.2 r5.2; do   # scores/ includes partial/ (tuning files); tune.py and run.py recreate what they need
  compgen -G "results/$ds/scores_old_*" >/dev/null && { echo "scores_old_* exists for $ds, refusing"; false; }
  mv results/$ds/scores results/$ds/scores_old_$C
done
cp results/r4.2/tuning.json results/r4.2/tuning_old_$C.json
OMP_NUM_THREADS=4 $PY tune.py   # validation months only
python3 - "$C" <<'P'
import json, sys
ch = lambda p: {m: v["chosen"] for m, v in json.load(open(p))["models"].items()}
old, new = ch(f"results/r4.2/tuning_old_{sys.argv[1]}.json"), ch("results/r4.2/tuning.json")
for m in new: print(m, "same" if old[m] == new[m] else f"CHANGED {old[m]} -> {new[m]}")
if old != new:
    print("TUNING CHOICES CHANGED: stopping. New choices are the protocol defaults; edit models.HP, then rerun the replay.")
    sys.exit(3)
P
for ds in r4.2 r5.2; do
  cmds $ds results/$ds/scores_old_$C > results/$ds.cmds
  echo "$ds: $(wc -l < results/$ds.cmds) runs"
  < results/$ds.cmds xargs -d '\n' -P 3 -I{} sh -c "OMP_NUM_THREADS=4 $PY {}"
  [ "$(ls results/$ds/scores/*.json | wc -l)" = "$(wc -l < results/$ds.cmds)" ]
done
for ds in r4.2 r5.2; do OMP_NUM_THREADS=1 $PY report.py --dataset $ds; done
echo "RERUN DONE"
