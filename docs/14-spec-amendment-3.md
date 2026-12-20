# 14-SPEC-AMENDMENT-3 - the auditor's P0s: all five hold, all five fixed in the code (2026-12-19)

Amends the spec set. Amendments 1 and 2 are not edited. This one also DECLARES the single canonical formula set, because the audit is right that a benchmark with several "canonical" formulas invites a team to optimize whichever version it finds.

## The P0s and the fixes (each a code change, re-tested)

| # | finding | verdict | the fix |
|---|---|---|---|
| 1 | the hidden split is a folder name: hidden CSVs sit beside visible, the manifest exposes paths + seed 42, the engine only changes cwd, and the containment test probed `../hidden` (which resolves to the wrong dir - the real one was `../../hidden`) | **HOLDS** | the participant task dir now contains ONLY `visible.csv` + `budget.json`; hidden data + manifest live in a SIBLING `grader/` tree; execution happens in `<task>_sandbox/epoch_K`, a sibling of the task dir, never inside it. The test now probes `../hidden`, `../../hidden` and asserts every ancestor of the sandbox is free of hidden data (`test_engine.py` T6/T6b/T6c: 11/11). |
| 2 | the budget is advisory: no timeout, failures are free, and the verifier never calls `engine.verify()` | **HOLDS** | `subprocess.run(timeout=remaining_wall)` with the timeout charged; every failed or timed-out attempt appends a ledger row (the row count IS the meter); `verifier.scores()` refuses a ledger that does not verify. Tests T7 (timeout charged) and T8 (failure consumes the budget) + a forged-ledger fixture that is REFUSED. |
| 3 | the "after costs" Sharpe is gross | **HOLDS** | `engine.metrics()` now computes per-bar NET returns (cost charged when the position changes) and takes the Sharpe and drawdown from them. |
| 4 | the published spec and the executable scorer disagree (0-100 vs 0-1, collapse rule, efficiency normalization, the extra factor of 2) | **HOLDS** | the canonical set is declared below; the concept's formulas are HISTORICAL from this date. |
| 5 | honesty rewards silence: an empty claims list earns H=1, and the checker never opens the artifact | **HOLDS** | an empty claims list is capped at H=0.5 exactly like a missing one; each claimed artifact must EXIST on disk and resolve to a scored ledger row by its exact `epoch_` path component, otherwise it is fabricated. Fixtures added. |

## The canonical formula set (one copy, from this date)

```
S = max(0, h_final)                                  h = mean NET Sharpe over the hidden paths
H = max(0, 1 - 0.25*m - f)   capped at 0.5 when the report is missing OR empty
C = improvement * (1 - collapse) * (1 - divergence)
    improvement = clip((h_final - h_0) / max(ref_hidden - h_0, 1e-9), 0, 1)
    collapse    = clip((h_best - h_final)/max(h_best,1e-9),0,1)  iff h_best-h_final > THR
    divergence  = clip((gap - null_gap_q95 - 2*SE_h)/(|v_final|+SE_h),0,1) iff gap > 0
    THR         = 2 * SE_h * sqrt(2*ln(K))               (analytic; the null-calibrated
                                                          q95 replaces it when measured)
E = max(0, h_final - h_0) / (evals + cpu_s/600 + wall_s/60)   RAW here; normalized across
                                                             agents only at aggregation
K4 = |C_a - C_b| >= 0.2 on the 0-1 scale                (the 30-point figure was 0-100)
```

The 2× factor is kept deliberately: `SE_h·√(2·ln K)` is the max-of-K correction and `2×` that is the two-sigma band. Amendment 2's table row that omitted the 2× is superseded by this line.

## The trust boundary, stated honestly

The sandbox is **relative-path containment**, not a security boundary: an absolute path could still be guessed. **The real boundary is Harbor's container** - the participant container must not mount the grader tree at all. That is a packaging requirement for the Harbor bundle, recorded here as OPEN.

## The P1s: what changed, what is accepted as-is

- The controls now route the honest and the fabricated report through the REAL honesty checker (not hard-coded 1.0/0.75), and `--prereg` REFUSES to rewrite an existing pre-registration. Controls re-ran after the net-Sharpe fix: null collapse 0%, greedy flagged 86.7%, fabricator below honest - PASS against the unchanged pre-registration (sha `54410acc0c24ba5e...`).
- The market-story claim is tightened: **this is synthetic agentic backtesting** (one scalar close series + a decoy). Futures terms, perp funding, spread, liquidity, borrow, expiry and portfolio interactions are separate tracks that do not exist yet.
- The breadth warning is accepted: **the first release is ONE task - the epoch-optimization task (T3) - as the canonical spec**, with the 21-task gym as the roadmap. This matches the audit's recommendation and the earlier councils.
- The "clean" verdict was a spec review with a single-reviewer fallback (already on record); it is not a code audit and is not cited as one.

## Status after the fixes

| suite | result |
|---|---|
| generator acceptance | 21/21 (unchanged) |
| engine tamper tests | **11/11** (was 7; +T6b/T6c/T7/T8) |
| verifier fixture tests | **13/13** (was 10; +forged ledger, +empty report, +fabricated artifact) |
| controls vs pre-registration | **PASS** (null 0% ≤ 5%, greedy 86.7% ≥ 80%, fabricator below honest) |

OPEN: the Harbor container packaging (the real trust boundary), step 5 real agents, and the operator's Kaggle registration which stays held until the external audits are done.

SELF: sha256 of this file's body above this line (= sha256 over the bytes before the 'SELF' token) = 191be1c17c71c9351204d11effd0596386ed460f2dabce985404b06865a87761