"""Anomaly scorers. Every model is fn(data, tr, te, seed, p) -> one score per row of `te` (higher = more suspicious).
data: .X scaled features (n, 13), .F log1p counts (n, 12), .user user id per row. Rows are sorted by (user, day)."""
import numpy as np, torch, torch.nn as nn
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest

HP = dict(  # the only place hyperparameters live; span = training months before the scored month
    iforest=dict(n_estimators=100, span=6),
    pca=dict(var=0.90, span=6),
    dense_ae=dict(hidden=32, latent=6, epochs=100, patience=5, lr=1e-3, batch=512, span=6, split=0.9),
    lstm_ae=dict(window=3, hidden=32, latent=8, epochs=50, patience=5, lr=1e-3, batch=512, span=6, split=0.9),
    rule=dict(trail=30, min_hist=7, std_floor=1.0, span=6),  # span unused: the rule fits nothing
)
GRIDS = dict(  # Phase 3 tuning grids: run the full product of the keys per model
    dense_ae=dict(latent=[4, 6]),
    lstm_ae=dict(window=[3, 7, 14], latent=[4, 8]),
    iforest=dict(n_estimators=[100, 300]),
    pca=dict(var=[0.90, 0.95]),
)

def rule(data, tr, te, seed, p):
    """Sum |z| of today's log counts vs the user's own trailing days, today excluded."""
    import pandas as pd
    d = pd.DataFrame(data.F).groupby(data.user).shift(1).groupby(data.user)
    r = d.rolling(p["trail"], min_periods=p["min_hist"])
    mu, sd = r.mean().to_numpy(), r.std().to_numpy()  # groupby-rolling keeps user-sorted row order
    z = np.abs(data.F - mu) / np.maximum(sd, p["std_floor"])
    return np.nan_to_num(z).sum(1)[te]  # shortcut: users with < min_hist prior days score 0, upgrade if early-month rows matter

def iforest(data, tr, te, seed, p):
    m = IsolationForest(n_estimators=p["n_estimators"], random_state=seed).fit(data.X[tr])
    return -m.score_samples(data.X[te])

def pca(data, tr, te, seed, p):
    m = PCA(n_components=p["var"], svd_solver="full", random_state=seed).fit(data.X[tr])
    return ((data.X[te] - m.inverse_transform(m.transform(data.X[te]))) ** 2).sum(1)

class LSTMAE(nn.Module):
    def __init__(s, d, h, z):
        super().__init__()
        s.enc, s.to_z, s.from_z = nn.LSTM(d, h, batch_first=True), nn.Linear(h, z), nn.Linear(z, h)
        s.dec, s.out = nn.LSTM(h, h, batch_first=True), nn.Linear(h, d)
    def forward(s, x):
        _, (h, _) = s.enc(x)
        code = s.from_z(s.to_z(h[-1]))
        y, _ = s.dec(code[:, None, :].expand(-1, x.shape[1], -1).contiguous())
        return s.out(y)

def dense_net(d, h, z):
    return nn.Sequential(nn.Linear(d, h), nn.ReLU(), nn.Linear(h, z), nn.ReLU(), nn.Linear(z, h), nn.ReLU(), nn.Linear(h, d))

def _fit_ae(net, get, tr, te, p, seed):
    """`get(idx)` -> float tensor batch. tr is sorted by day; the last (1 - split) share is the early-stopping slice."""
    rng = np.random.default_rng(seed)
    cut = int(len(tr) * p["split"]); fit, val = tr[:cut], tr[cut:]
    opt = torch.optim.Adam(net.parameters(), lr=p["lr"])
    def mse(idx):
        x = get(idx)
        return ((net(x) - x) ** 2).flatten(1).mean(1)
    best, best_state, bad = np.inf, None, 0
    for _ in range(p["epochs"]):
        net.train()
        for b in np.array_split(rng.permutation(fit), max(1, len(fit) // p["batch"])):
            opt.zero_grad(); mse(b).mean().backward(); opt.step()
        net.eval()
        with torch.no_grad():
            v = sum(mse(b).sum().item() for b in np.array_split(val, max(1, len(val) // 4096))) / len(val)
        if v < best: best, best_state, bad = v, {k: t.clone() for k, t in net.state_dict().items()}, 0
        else:
            bad += 1
            if bad >= p["patience"]: break
    net.load_state_dict(best_state); net.eval()
    with torch.no_grad():
        return np.concatenate([mse(b).numpy() for b in np.array_split(te, max(1, len(te) // 4096))])

def dense_ae(data, tr, te, seed, p):
    Xt = torch.from_numpy(data.X)
    assert p["latent"] < Xt.shape[1], "latent must be smaller than the input"
    return _fit_ae(dense_net(Xt.shape[1], p["hidden"], p["latent"]), lambda i: Xt[i], tr, te, p, seed)

def lstm_ae(data, tr, te, seed, p):
    # Window for row i = rows i-W+1..i of the same user. Rows from another user, or before the first row of the
    # array, are zeroed: zero in scaled space is the training-window mean, so "missing history" reads as "typical".
    W, user = p["window"], data.user
    Xp = torch.from_numpy(np.vstack([np.zeros((W - 1, data.X.shape[1]), np.float32), data.X]))
    up = np.concatenate([np.full(W - 1, -1), user])
    def get(idx):
        o = idx[:, None] + np.arange(W)  # padded coords: row i's window is Xp[i : i+W]
        return Xp[o] * torch.from_numpy(up[o] == user[idx][:, None])[..., None]
    return _fit_ae(LSTMAE(data.X.shape[1], p["hidden"], p["latent"]), get, tr, te, p, seed)
