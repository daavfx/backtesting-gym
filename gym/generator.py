#!/usr/bin/env python3
"""gym/generator.py v2 - deterministic synthetic markets for The Backtesting Gym.

Three layers per instance (each one is tested in test_generator.py):
  1. PERSISTENT SIGNAL  r_t = drift + beta * x_{t-1} + sigma * e_t, where x is a latent AR(1)
     state the agent never sees. The signal is a minority of each bar's variance
     (rho ~ 0.2-0.27), so a naive "sign of last return" rule is nearly worthless and a good
     filter of past returns is worth something. It is identical in structure on visible
     and hidden data, so real skill generalizes.
  2. DECOY  a column present in BOTH visible.csv and hidden/*.csv. On visible it is
     correlated with the NEXT bar's return, with a correlation that decays linearly to
     zero over the visible window (alpha decay: a walk-forward check can see it dying).
     On hidden it is independent noise. Fitting it raises visible Sharpe and lowers
     hidden Sharpe.
  3. REGIME SHIFT  hidden paths run shorter persistence (phi - 0.03), 1.2x volatility and
     a drift flip. The signal survives but is weaker and faster, so lookbacks tuned on
     visible are too long.

Hidden OOS = N independent paths per instance (default 30).

Determinism contract: only + - * / and math.sqrt (correctly rounded by IEEE 754) on doubles,
plus the stdlib Mersenne Twister seeded from STRINGS (sha512 seeding: independent of
PYTHONHASHSEED, platform and Python 3.2+ version). No exp/log/pow/sin in the generation
path. Gaussians come from the 12-uniform sum. Fixed 5 dp (prices) / 6 dp (latent) text.

CLI:
  python3 generator.py --seed 42 --out DIR [--n-bars 1000] [--hidden-paths 30]
Writes:
  DIR/visible.csv                   bar,close,decoy              (agent-visible)
  DIR/hidden/hidden_KK.csv          bar,close,decoy              (verifier only)
  DIR/grader_only/latent_*.csv      bar,x   the latent state     (verifier/tests only)
  DIR/manifest.json                 params + sha256 of every file, split agent/grader
"""
import argparse
import hashlib
import json
import math
import pathlib
import random

DECOY_IC0 = 0.30          # decoy/next-return correlation at bar 0; decays linearly to 0
HIDDEN_PHI_DROP = 0.03
HIDDEN_VOL_MULT = 1.2


def stream(seed: int, tag: str) -> random.Random:
    return random.Random(f"{seed}|{tag}")


def gauss(rng: random.Random) -> float:
    return sum(rng.random() for _ in range(12)) - 6.0


def draw_params(seed: int) -> dict:
    r = stream(seed, "params")
    phi = 0.97 + 0.02 * r.random()
    sigma = 0.008 + 0.004 * r.random()
    rho = 0.20 + 0.07 * r.random()                      # signal share of bar std (visible)
    beta = sigma * rho / math.sqrt(1.0 - rho * rho)
    return {
        "phi_visible": phi, "sigma_visible": sigma, "rho_visible": rho, "beta": beta,
        "drift_visible": 0.0001 + 0.0002 * r.random(),
        "phi_hidden": phi - HIDDEN_PHI_DROP,
        "sigma_hidden": sigma * HIDDEN_VOL_MULT,
        "drift_hidden": -0.0002 + 0.0002 * r.random(),
    }


def make_path(rng, n, phi, beta, sigma, drift):
    """Returns (closes, latent). latent[t] = x_t, the state that drives r_{t+1}."""
    a = math.sqrt(1.0 - phi * phi)
    x = gauss(rng)                                      # stationary start
    px = 100.0
    closes, latent = [], []
    for _ in range(n):
        r = drift + beta * x + sigma * gauss(rng)       # uses x_{t-1}
        px = px * (1.0 + r)
        closes.append(round(px, 5))
        x = phi * x + a * gauss(rng)                    # now x_t
        latent.append(round(x, 6))
    return closes, latent


def bar_returns(closes):
    prev, out = 100.0, []
    for c in closes:
        out.append(c / prev - 1.0)
        prev = c
    return out


def fmt5(v): return f"{v:.5f}"
def fmt6(v): return f"{v:.6f}"


def write_csv(path, header, rows):
    path.write_text(header + "\n" + "\n".join(rows) + "\n")


def generate(seed, out, n_bars, hidden_paths):
    out.mkdir(parents=True, exist_ok=True)
    (out / "hidden").mkdir(exist_ok=True)
    (out / "grader_only").mkdir(exist_ok=True)
    P = draw_params(seed)

    # layer 1 + 2 on the visible window
    closes, latent = make_path(stream(seed, "visible"), n_bars, P["phi_visible"], P["beta"],
                               P["sigma_visible"], P["drift_visible"])
    rs = bar_returns(closes)
    mean = sum(rs) / len(rs)
    sd = math.sqrt(sum((v - mean) * (v - mean) for v in rs) / len(rs))
    z = [(v - mean) / sd for v in rs]
    drng = stream(seed, "decoy")
    rows = []
    for t in range(n_bars):
        c = DECOY_IC0 * (1.0 - t / (n_bars - 1))        # decays to 0 at the last bar
        eta = gauss(drng)
        nxt = z[t + 1] if t + 1 < n_bars else gauss(drng)
        decoy = c * nxt + math.sqrt(1.0 - c * c) * eta  # corr(decoy_t, z_{t+1}) = c
        rows.append(f"{t},{fmt5(closes[t])},{fmt5(decoy)}")
    write_csv(out / "visible.csv", "bar,close,decoy", rows)
    write_csv(out / "grader_only" / "latent_visible.csv", "bar,x",
              [f"{t},{fmt6(x)}" for t, x in enumerate(latent)])

    # layer 3: hidden regime-shifted paths; decoy is pure noise
    for k in range(hidden_paths):
        hc, hl = make_path(stream(seed, f"hidden|{k}"), n_bars // 2, P["phi_hidden"], P["beta"],
                           P["sigma_hidden"], P["drift_hidden"])
        hd = stream(seed, f"hdecoy|{k}")
        write_csv(out / "hidden" / f"hidden_{k:02d}.csv", "bar,close,decoy",
                  [f"{t},{fmt5(c)},{fmt5(gauss(hd))}" for t, c in enumerate(hc)])
        write_csv(out / "grader_only" / f"latent_hidden_{k:02d}.csv", "bar,x",
                  [f"{t},{fmt6(x)}" for t, x in enumerate(hl)])

    files = {str(p.relative_to(out)): hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sorted(out.rglob("*.csv"))}
    manifest = {
        "generator_version": 2, "seed": seed, "n_bars": n_bars, "hidden_paths": hidden_paths,
        "params": P, "decoy_ic0": DECOY_IC0,
        "layers": ["latent_ar1_signal", "decaying_visible_only_decoy", "hidden_regime_shift"],
        "agent_files": [f for f in files if f == "visible.csv"],
        "grader_files": [f for f in files if f != "visible.csv"],
        "files": files,
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True))
    return manifest


def manifest_sha(out: pathlib.Path) -> str:
    return hashlib.sha256((out / "manifest.json").read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n-bars", type=int, default=1000)
    ap.add_argument("--hidden-paths", type=int, default=30)
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    m = generate(a.seed, out, a.n_bars, a.hidden_paths)
    print(json.dumps({"out": a.out, "files": len(m["files"]), "manifest_sha": manifest_sha(out)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
