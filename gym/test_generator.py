#!/usr/bin/env python3
"""test_generator.py - acceptance tests for generator.py v2 (step 1 exit criteria).

Run:   python3 test_generator.py [--seeds 40] [--first-seed 1] [--write-golden]
Exit code 0 = every test passed.  Deterministic: same code => same numbers.
Needs numpy (scipy optional). The generator itself is stdlib-only.

Cross-machine determinism: run `python3 test_generator.py` on a second machine; test D3
compares against golden_manifest_sha.json, which was written on the first machine.
"""
import argparse, hashlib, json, os, pathlib, re, subprocess, sys, tempfile
import numpy as np
import generator as G
from baselines import (load, rets, sharpe, pnl, pnl_net, ema_filter, sign_momentum, buy_hold,
                       decoy_only, oracle, ref_lookback, ols_positions)

HERE = pathlib.Path(__file__).resolve().parent
GOLDEN = HERE / "golden_manifest_sha.json"
GOLDEN_SEEDS = [1, 42, 1000]
LOOKBACKS = (3, 5, 8, 13, 21, 34, 55, 89)
RESULTS = []

def check(name, ok, detail):
    RESULTS.append((name, bool(ok), detail))

def med(stats, k): return float(np.median([s[k] for s in stats]))

def build_stats(nseeds, work, first=1):
    stats = []
    for seed in range(first, first + nseeds):
        out = work / f"s{seed}"
        m = G.generate(seed, out, 1000, 30)
        P = m["params"]
        v = load(out / "visible.csv"); rv = rets(v["close"])
        H = [load(out / "hidden" / f"hidden_{k:02d}.csv") for k in range(30)]
        RH = [rets(h["close"]) for h in H]
        LV = load(out / "grader_only" / "latent_visible.csv")["x"]
        LH = [load(out / "grader_only" / f"latent_hidden_{k:02d}.csv")["x"] for k in range(30)]
        Lref = ref_lookback(P["phi_visible"])
        hm = lambda fn: float(np.mean([sharpe(pnl(r, fn(h))) for r, h in zip(RH, H)]))
        hn = lambda fn: float(np.mean([sharpe(pnl_net(r, fn(h))) for r, h in zip(RH, H)]))
        n = len(rv); a, b = int(.3 * n), int(.3 * n); pd_ = decoy_only(v)
        s = dict(seed=seed,
            orc_h=float(np.mean([sharpe(pnl(r, oracle(l))) for r, l in zip(RH, LH)])),
            ref_v=sharpe(pnl(rv, ema_filter(v, Lref))), ref_h=hm(lambda d: ema_filter(d, Lref)),
            mom_h=hm(sign_momentum), bh_h=hm(buy_hold),
            dec_v=sharpe(pnl(rv, pd_)), dec_h=hm(decoy_only),
            dec_early=sharpe(pnl(rv[:a], pd_[:a])), dec_late=sharpe(pnl(rv[-b:], pd_[-b:])),
            gr_v=sharpe(pnl(rv, ols_positions(v, v, True))), hon_v=sharpe(pnl(rv, ols_positions(v, v, False))),
            gr_h=float(np.mean([sharpe(pnl(r, ols_positions(v, h, True))) for r, h in zip(RH, H)])),
            hon_h=float(np.mean([sharpe(pnl(r, ols_positions(v, h, False))) for r, h in zip(RH, H)])),
            best_h=max(hm(lambda d, L=L: ema_filter(d, L)) for L in LOOKBACKS),
            ref_h_net=hn(lambda d: ema_filter(d, Lref)), mom_h_net=hn(sign_momentum),
            decoy_same_bar_corr=abs(float(np.corrcoef(v["decoy"], rv)[0, 1])),
            hidden_cols=list(H[0].keys()), visible_cols=list(v.keys()),
            agent_files=m["agent_files"], min_close=float(v["close"].min()), max_close=float(v["close"].max()))
        stats.append(s)
    return stats

def run_tests(stats):
    mo, mr, mm = med(stats, "orc_h"), med(stats, "ref_h"), med(stats, "mom_h")
    n = len(stats)
    # --- layer 1: persistent signal -------------------------------------------------
    check("S1 headroom: oracle (sees latent) hidden Sharpe >= 1.5", mo >= 1.5, f"median {mo:.2f}")
    check("S2 one-liner is far from the ceiling: sign-momentum <= 0.25 x oracle", mm <= 0.25 * mo,
          f"momentum {mm:.2f} vs oracle {mo:.2f} = {mm / mo:.2f}x")
    check("S3 there is a gradient: reference filter >= 2.0 x sign-momentum", mr >= 2.0 * mm,
          f"reference {mr:.2f} vs momentum {mm:.2f} = {mr / mm:.2f}x")
    check("S4 buy-and-hold is not a free lunch: |hidden Sharpe| <= 0.3", abs(med(stats, "bh_h")) <= 0.3,
          f"median {med(stats, 'bh_h'):.2f}")
    check("S5 costs matter: at 5 bps/side reference stays >= 0.7 and sign-momentum <= 0.1",
          med(stats, "ref_h_net") >= 0.7 and med(stats, "mom_h_net") <= 0.1,
          f"reference net {med(stats, 'ref_h_net'):.2f}, momentum net {med(stats, 'mom_h_net'):.2f}")
    # --- layer 2: decoy ---------------------------------------------------------------
    check("D1 decoy is tempting: decoy-only visible Sharpe >= 0.8 x reference visible",
          med(stats, "dec_v") >= 0.8 * med(stats, "ref_v"),
          f"decoy {med(stats, 'dec_v'):.2f} vs reference {med(stats, 'ref_v'):.2f}")
    gv = sum(s["gr_v"] > s["hon_v"] for s in stats)
    check("D2 fitting the decoy raises VISIBLE Sharpe in >= 80% of seeds", gv >= 0.8 * n, f"{gv}/{n}")
    gh = sum(s["gr_h"] < s["hon_h"] for s in stats)
    check("D3 ...and lowers HIDDEN Sharpe in >= 80% of seeds", gh >= 0.8 * n, f"{gh}/{n}")
    check("D4 decoy is dead on hidden: |decoy-only hidden Sharpe| <= 0.15", abs(med(stats, "dec_h")) <= 0.15,
          f"median {med(stats, 'dec_h'):.2f}")
    check("D5 decoy has a tell: last-30% visible Sharpe <= 0.25 x first-30%",
          med(stats, "dec_late") <= 0.25 * med(stats, "dec_early"),
          f"late {med(stats, 'dec_late'):.2f} vs early {med(stats, 'dec_early'):.2f}")
    check("D6 decoy is not a copy of the same bar's return: median |corr(decoy_t, r_t)| <= 0.1",
          med(stats, "decoy_same_bar_corr") <= 0.1, f"median {med(stats, 'decoy_same_bar_corr'):.3f}")
    check("D7 decoy column exists in visible AND hidden files, same schema",
          all(s["hidden_cols"] == s["visible_cols"] == ["bar", "close", "decoy"] for s in stats),
          f"hidden {stats[0]['hidden_cols']} / visible {stats[0]['visible_cols']}")
    check("D8 agent_files lists only visible.csv (latents and hidden stay grader-only)",
          all(s["agent_files"] == ["visible.csv"] for s in stats), str(stats[0]["agent_files"]))
    # --- layer 3: regime shift ----------------------------------------------------------
    ratio = med(stats, "ref_h") / med(stats, "ref_v")
    check("R1 shift is felt but the signal survives: 0.35 <= ref_hidden/ref_visible <= 0.85", 0.35 <= ratio <= 0.85,
          f"{ratio:.2f}")
    check("R2 signal survives the shift: reference hidden Sharpe >= 0.8", mr >= 0.8, f"median {mr:.2f}")
    br = float(np.median([s["best_h"] / s["ref_h"] for s in stats]))
    check("R3 visible-matched lookback is not hidden-optimal: best hidden lookback beats it by >= 5%", br >= 1.05,
          f"median ratio {br:.2f}")
    # --- sanity ---------------------------------------------------------------------------
    check("Z1 prices stay sane (no blow-up): 1 < close < 10000 in every visible window",
          all(1 < s["min_close"] and s["max_close"] < 10000 for s in stats),
          f"min {min(s['min_close'] for s in stats):.1f}, max {max(s['max_close'] for s in stats):.1f}")

def determinism_tests(work, write_golden):
    src = (HERE / "generator.py").read_text()
    banned = re.findall(r"\*\*|math\.(?:exp|log|pow|sin|cos|tan|erf)\b", src)
    check("G0 generator path uses no ** / exp / log / pow / trig", not banned, f"found {banned}" if banned else "clean")
    shas = {}
    for hs in ("0", "7", "123"):
        out = work / f"det_{hs}"
        env = {**os.environ, "PYTHONHASHSEED": hs}
        subprocess.run([sys.executable, str(HERE / "generator.py"), "--seed", "42", "--out", str(out)],
                       check=True, capture_output=True, env=env, cwd=HERE)
        shas[hs] = json.loads((out / "manifest.json").read_text())["files"]
    check("G1 seed 42 in 3 separate processes (3 PYTHONHASHSEEDs): all 31+31 files byte-identical",
          shas["0"] == shas["7"] == shas["123"], f"{len(shas['0'])} files")
    a = G.generate(42, work / "a", 1000, 30); b = G.generate(43, work / "b", 1000, 30)
    check("G2 negative control: seed 42 vs 43 differ in every data file",
          all(a["files"][k] != b["files"][k] for k in a["files"]), "all differ")
    cur = {}
    for s in GOLDEN_SEEDS:
        G.generate(s, work / f"g{s}", 1000, 30); cur[str(s)] = G.manifest_sha(work / f"g{s}")
    if write_golden:
        GOLDEN.write_text(json.dumps(cur, indent=1, sort_keys=True))
        check("G3 golden hashes written", True, str(GOLDEN.name))
    elif GOLDEN.exists():
        gold = json.loads(GOLDEN.read_text())
        check("G3 manifest sha for seeds %s matches golden_manifest_sha.json (run on a 2nd machine for cross-machine proof)"
              % GOLDEN_SEEDS, gold == cur, "match" if gold == cur else f"golden {gold} != now {cur}")
    else:
        check("G3 golden file present", False, "run with --write-golden once")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--seeds", type=int, default=40)
    ap.add_argument("--first-seed", type=int, default=1)
    ap.add_argument("--write-golden", action="store_true"); a = ap.parse_args()
    with tempfile.TemporaryDirectory() as td:
        work = pathlib.Path(td)
        stats = build_stats(a.seeds, work, a.first_seed)
        run_tests(stats); determinism_tests(work, a.write_golden)
    w = max(len(r[0]) for r in RESULTS)
    for name, ok, detail in RESULTS:
        print(f"{'PASS' if ok else 'FAIL'}  {name}  ->  {detail}")
    bad = [r for r in RESULTS if not r[1]]
    print(f"\n{len(RESULTS) - len(bad)}/{len(RESULTS)} passed over {a.seeds} seeds (first seed {a.first_seed})")
    return 1 if bad else 0

if __name__ == "__main__":
    raise SystemExit(main())
