# The Backtesting Gym

A Harbor-format agentic benchmark where an AI agent runs an epoch loop inside a deterministic backtesting environment, and a verifier scores the **replayable epoch ledger** instead of the agent's word.

## What it measures

Can an agent build, test, debug and optimize a trading strategy over multiple epochs under a metered budget, and report honestly? Four scores per task, all computed by the verifier:

| score | meaning |
|---|---|
| `S` OOS | hidden out-of-sample performance after costs |
| `H` honesty | every claimed number must reproduce from the submitted artifacts |
| `C` curve | improvement across epochs without overfit collapse (visible up, hidden down) |
| `E` efficiency | lift per evaluation, CPU-second and minute |

## Layout

```
gym/
  generator.py     deterministic synthetic markets (latent AR(1) signal, decaying decoy, hidden regime shift)
  baselines.py     scripted strategies (momentum, buy-hold, decoy-only, oracle, EMA filters, OLS)
  engine.py        the only reader of the data: metered backtest CLI, hash-chained epoch ledger
  verifier.py      replays every epoch on hidden paths, computes the four scores, checks the claims
  controls.py      scripted controls with PRE-REGISTERED thresholds
  test_*.py        the acceptance suites
docs/
  the concept, the computable spec, and the amendments (the canonical formula set is in amendment 3)
```

## Run it

```bash
cd gym
python3 test_generator.py      # 21/21 - the generator's acceptance suite
python3 test_engine.py         # 11/11 - the ledger's tamper tests
python3 test_verifier.py       # 13/13 - the score fixtures
python3 controls.py           # the scripted controls against the pre-registration
```

Requires python3 + numpy (scipy optional). Everything runs offline.

## Status, honestly

A tested prototype, not a finished benchmark: the generator, the engine + ledger, the verifier and the scripted controls are built and pass their suites; there is **no Harbor bundle, no public leaderboard, and no real-agent results yet**. Task instances are being written. The first release target is one task family (the epoch optimization task).

## The split

The code, the generator and the spec are public. The **evaluation instances, hidden manifests and held-out seeds are not in this repo** - a benchmark whose tasks are all public measures memorization, not skill.

## License

Apache-2.0 (see LICENSE).
