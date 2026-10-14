"""A month's scores must not depend on the months scored before it. Usage: check_determinism.py [model ...]"""
import subprocess, sys
import numpy as np, pandas as pd

def run(model, months):
    subprocess.run([sys.executable, "run.py", "--model", model, "--seed", "0", "--months", months], check=True, capture_output=True)
    return pd.read_parquet(f"results/r4.2/scores/partial/r4.2_{model}_s0.parquet")

def main():
    for model in sys.argv[1:] or ["rule", "iforest", "pca", "dense_ae", "lstm_ae"]:
        alone = run(model, "2010-06"); both = run(model, "2010-05,2010-06")  # both last: leaves the 2-month file on disk
        both = both[pd.to_datetime(both.day) >= "2010-06-01"].reset_index(drop=True)
        assert len(both) == len(alone) > 0 and (both.user == alone.user).all()
        diff = np.abs(both.score.to_numpy() - alone.score.to_numpy()).max()
        assert diff == 0, (model, diff)
        print(model, "max abs diff", diff)

if __name__ == "__main__":
    main()
