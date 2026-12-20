"""baselines.py - scripted strategies used by test_generator.py and the step-4 controls.
Convention (matches the spec): position decided at bar t is applied to the return of bar t+1."""
import csv, math
import numpy as np

BPY = 252

def load(path):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    return {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}

def rets(close):
    return close / np.concatenate([[100.0], close[:-1]]) - 1.0

def sharpe(pnl):
    s = pnl.std()
    return 0.0 if s == 0 else float(pnl.mean() / s * math.sqrt(BPY))

def pnl(r, pos):
    return pos[:-1] * r[1:]

def ema(x, L):
    a = 2.0 / (L + 1.0)
    try:
        from scipy.signal import lfilter
        return lfilter([a], [1.0, -(1.0 - a)], x)
    except ImportError:                      # slow but identical maths
        out = np.empty_like(x); m = 0.0
        for i, v in enumerate(x):
            m = a * v + (1 - a) * m; out[i] = m
        return out

def sign_momentum(d):            return np.sign(rets(d["close"]))
def buy_hold(d):                 return np.ones(len(d["close"]))
def decoy_only(d):               return np.sign(d["decoy"])
def ema_filter(d, L):            return np.sign(ema(rets(d["close"]), L))
def oracle(latent):              return np.sign(latent)

def ref_lookback(phi):           # reference solution: EMA length matched to the true persistence
    return max(2, int(round(1.0 / (1.0 - phi))))

def ols_positions(train, test, use_decoy, lookbacks=(3, 8, 20, 50)):
    def feats(d):
        r = rets(d["close"]); cols = [ema(r, L) for L in lookbacks]
        if use_decoy: cols.append(d["decoy"])
        return np.column_stack(cols)
    Xtr, ytr = feats(train)[:-1], rets(train["close"])[1:]
    w, *_ = np.linalg.lstsq(Xtr, ytr, rcond=None)
    return np.sign(feats(test) @ w)

def pnl_net(r, pos, cost_per_side=0.0005):
    """Gross pnl minus cost on every position change (|dpos| * cost), 5 bps/side by default."""
    gross = pos[:-1] * r[1:]
    trade = np.abs(np.diff(np.concatenate([[0.0], pos[:-1]])))
    return gross - cost_per_side * trade
