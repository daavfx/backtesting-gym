# 13-SPEC-AMENDMENT-2 - the curve-score holes closed (2026-12-19)

Supersedes amendment 1's curve score (`12-spec-amendment-1.md` §3). The audit ran three counterexamples against it; all three hold. Nothing in the original spec or amendment 1 is edited.

## The three findings and the fixes

### 1. `improvement` measured retention, not lift

It divided by `h_best − h_0` (the agent's own best), so +0.01 Sharpe held scored 1.0, the same as +0.80, and an unreachable normalizer capped every agent.

```
ref_lift    = max(ref_hidden - h_0, 1e-9)     # the reference filter's hidden Sharpe; a REACHABLE normalizer the verifier computes itself
improvement = clip((h_final - h_0) / ref_lift, 0, 1)
```

- +0.01 held now scores `0.01 / ref_lift`, not 1.0.
- 1.0 is reachable: it means "matched the reference strategy", which a real filter does.
- Beating the reference still shows in `S` (the OOS score), not hidden inside `C`.

### 2. `divergence` penalized every honest agent

Tuning on visible always opens a gap; an honest improver with a 0.3 gap capped at 0.77.

```
gap        = v_final - h_final
divergence = clip((gap - null_gap_q95 - 2*SE_h) / (abs(v_final) + SE_h), 0, 1)
```

`null_gap_q95` = the null agent's 95th-percentile gap on the SAME seeds (measured in step 4). An honest tuning gap is no longer penalized; only a gap beyond what the null agent itself produces is.

### 3. `2·SE` was too loose for a max-of-K

`collapse` compares the MAX of K−1 scores to the last one, but 2·SE is the noise of one score. The audit measured a null agent tripping it 21% (K=5), 33% (K=10), 44% (K=20) of the time.

Two thresholds, both recorded:

| threshold | formula | role |
|---|---|---|
| analytic | `SE_max = SE_h * sqrt(2*ln(max(K,2)))` | fallback when no null calibration exists |
| **empirical (governs)** | collapse fires only when `h_best - h_final > q95_null_maxdiff(K)`, measured on the null agent with the same K and seeds | makes the pre-registered "null collapse <= 5%" true **by construction** |

## The canonical curve score now

```
C = improvement * (1 - collapse) * (1 - divergence)      # each factor defined above
```

## Fixtures that become unit tests

| fixture | required result | status |
|---|---|---|
| visible 0.2 -> 1.4, hidden flat | C = 0 (same as no-loop) | holds (amendment 1) |
| +0.01 Sharpe held | C ~= 0.01/ref_lift, NOT 1.0 | fixed here |
| honest gap 0.3 | divergence = 0 | fixed here |
| null agent, K = 10 | collapse <= 5% | by construction |

## Step 1 is now CLOSED

The auditor's generator v2 is installed (`gym/generator.py`, `gym/baselines.py`, `gym/test_generator.py`) and re-ran on THIS machine: **21/21 PASS over 40 seeds**, including **G3 against `golden_manifest_sha.json` written on the auditor's machine** - which is the cross-machine determinism proof the exit criterion asked for, now actually proven rather than asserted (seeds 1, 42 and 1000, manifest hashes identical across two machines).

## Still open

- Step 2 (engine + hash-chained ledger) and step 3 (verifier) - not built.
- The six supersessions of part 1/part 2 by the two amendments are listed in the assembled document's disagreement section so no reader mistakes an old formula for the spec.

SELF: sha256 of this file's body above this line (= sha256 over the bytes before the 'SELF' token) = dd58fdb0cc648045063077f6195b72260e594ccd67b427263e7269dfa6555b29