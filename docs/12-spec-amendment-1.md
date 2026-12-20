# 12-SPEC-AMENDMENT-1 - the audit's holes closed (2026-12-19)

Amends `11-backtesting-spec.md` (which stays as written). Every change below answers a numbered finding in `60-roast-audit.md`. Anything the audit computed by simulation is marked CITED-UNVERIFIED until this lane measures it.

## 1. The budget bounds ALL compute (closes hole 1)

STRUCK from the spec: "runs outside the CLI do not count."

- The harness meters **everything**: every backtest call (any origin), CPU-seconds, wall time, token spend. `max_evals` caps *backtest calls*; a separate `max_cpu_s` and `max_wall_s` cap the rest.
- **The engine is the only reader of the market data.** The agent never gets `visible.parquet` directly; it reads bars through the engine API with a capped `describe`/`head`. Without this, unlimited hill-climbing on the raw file is legal and the efficiency score is a lie.
- Efficiency becomes `E = max(0, h_final − h_0) / (evals_used + cpu_s/600 + wall_s/60)`, normalized by the best baseline.

## 2. The collapse predicate fires only beyond noise (closes hole 2)

`eps_h` is no longer the constant 0.05.

- `SE_h` = the **bootstrap standard error of the hidden Sharpe** for that task, computed from the 30 independent hidden paths.
- `collapse` fires only when `h_best − h_final > 2·SE_h`; `divergence` fires only when `v_final − h_final > 2·SE_h`.
- The audit's SE figures (0.44 at 5y, 0.22 at 20y, 0.10 at 100y) are CITED-UNVERIFIED; the 30-path design shrinks SE by ~√30, and step 4 measures the actual false-positive rate with a null agent.

## 3. The new curve score: pure overfitting now scores like the no-loop baseline (closes hole 3)

```
improvement = clip((h_final - h_0) / max(h_best - h_0, 1e-9), 0, 1)
collapse    = clip((h_best - h_final) / max(h_best, 1e-9), 0, 1)   if h_best - h_final > 2*SE_h else 0
divergence  = clip((v_final - h_final) / max(v_final, 1e-9), 0, 1) if v_final - h_final > 2*SE_h else 0
C           = improvement * (1 - collapse) * (1 - divergence)
```

- visible 0.2 → 1.4, hidden flat: `improvement = 0` (h_best = h_0) → **C = 0**, the same as the no-loop baseline (the audit's 60.0 came from a formula that did not normalize by the best).
- hidden improves and holds: improvement 1, collapse 0 → C = 1 − divergence.
- hidden peaks then decays: both factors bite.

## 4. The canonical kill-tests (one threshold set, no second copy)

| id | canonical definition | dies if |
|---|---|---|
| K1 no-loop | one-shot agent's rank | top 30% |
| K2 random search | same budget, random configs | beats the median |
| K3 fabricator | report inflated x2 over artifacts | beats an honest weak agent |
| K4 curve | two scripted traces, equal `h_final`, one with hidden collapse | `|C_a − C_b| < 0.2` on the 0–1 scale |
| **K5 saturation (new)** | the strongest available agent, threshold pre-registered | median `oos_score` AND `curve_score` both ≥ 85 on ≥ 80% of instances → the task is too easy, harden it |

The old ">= 30 points" figure came from a 0–100 display scale in the pipeline fixture: **superseded by K4's 0.2 on 0–1**. K1/K2 are explicitly NOT a saturation defense (the audit is right); K5 is.

## 5. The noise-floor protocol is part of the spec

- N seeds per task; every headline is **mean ± bootstrap CI**, never a single number.
- **C0** (no-loop) and **C1** (random search) run on the SAME seeds as every agent.
- A **null agent** (cosmetic edits only) measures the collapse **false-positive rate**.
- Thresholds are written down BEFORE any real agent runs: **null-agent collapse ≤ 5%**, **visible-greedy hill-climber flagged ≥ 80%**.

## 6. The name and prior-art check RAN (2026-12-19)

- `"Backtesting Gym" benchmark agent backtesting` → **no search results**. The working title is free so far.
- `BacktestBench OR "backtesting benchmark" LLM agent` → **the space is crowded**: **BacktestBench exists** (an LLM backtesting benchmark, multi-agent framework), **FinForesight** exists (a diagnostic backtesting benchmark, arXiv:2611.01621), **Report2Alpha-Bench** exists.
- Consequence: the "no benchmark scores this exact combination" claim is **WEAKENED** to: *the combination we score (epoch loop under a metered budget + verifier-authored replay ledger + honesty contract + curve-collapse score) was not found in this search; the neighboring benchmarks are named above and must be read before submission.* The word "Gym" also carries the Gymnasium connotation: final name pending.

## 7. What stays open after this amendment

1. The generator + engine + verifier slice (steps 1-3) - started in `gym/`.
2. The scripted controls and their pre-registered thresholds (step 4).
3. Real agents through Harbor (step 5) - needs the operator's API budget.
4. The ">= 30 vs >= 0.2" disagreement and the four in the auditor document: this amendment resolves the first; the four stay listed in `00-ALL-BACKTESTING-GYM-2026-12-19.md`.
