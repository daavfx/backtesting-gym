# The Backtesting Gym — concept v2 (2026-12-19)

**Working title:** The Backtesting Gym (name novelty check not run; treat as working title until checked before submission).

**One line:** A Harbor-format agentic benchmark where an agent runs an epoch loop inside a deterministic backtesting gym, and the verifier scores the *replayable epoch ledger* — hidden out-of-sample (OOS) performance, honesty of claimed numbers, curve shape (overfit collapse), and efficiency.

---

## 0. REQUIREMENTS FIRST (what Kaggle is asking for) and the PROPOSAL that answers them

**Added 2026-12-19 by the main lane on the operator's order.** The t1k2 receipt `RECEIPT-t1k2-2026-12-19-backtesting-benchmark-levelup.md` pins sha `2e133ca9…` for this file; that sha refers to the version **before** this section. The application block below stays the form-ready condensed answers.

### 0.1 What Kaggle asks for (requirements, not vibes)

Sources: the hosting inquiry form fields (operator paste, 2026-12-19), the Harbor format, and Google's own Harbor write-up ("Evaluating sandbox agents with Harbor on Gemini platform"). The kaggle.com pages are JS shells that return only a title, so the text was **not** scraped from them.

| # | requirement | exactly what they want | status in this doc |
|---|---|---|---|
| R1 | a name | one clear benchmark name | **PARTIAL** — working title only, novelty check not run |
| R2 | what it measures + why it matters | 2-3 sentences a non-specialist can follow | **MET** — application block, "What it measures" row |
| R3 | data provenance + licensing | where the data comes from, license named | **MET for v1** (synthetic, all ours, Apache-2.0 TBC); real-data pack out of scope |
| R4 | tasks + public/private split | counts, split, per-task packaging | **MET as a target** (21 tasks, 9/6/6); the tasks themselves are not built |
| R5 | scoring | programmatic preferred, exact rubric | **MET as a design** (4 replay scores + gate; no LLM judge) |
| R6 | Harbor format | containerized task bundle, instruction, verifier; open task + trajectory format (ATIF) | **MET as a design** (§3); no harbor upload yet |
| R7 | offline + reproducible | no internet at run, pinned deps, deterministic | **MET as a design** (pinned Dockerfile, seeded generator); needs a determinism test |
| R8 | contamination-resistant | hidden manifests, private split, fresh generators | **MET by the split design**; generator inversion is the open risk |
| R9 | reusable as RL training envs (what they are **chasing**) | each scored run is a rollout that becomes training data | **MET by construction**: the epoch ledger IS a rollout log |
| R10 | bounded exploration budget | a fixed per-agent budget, harness-counted | **MET** (§ budget; mirrors Kaggle's current 5 h/agent shape) |
| R11 | broad, not a niche product | a topic many labs and industries care about | **MET if backtesting is the frame** (not MT5, not one broker) |
| R12 | community-extensible + a leaderboard | others can add tasks; a public ranking | **OPEN** — no repo, no leaderboard, no link yet |

### 0.2 The proposal (why Kaggle should host THIS one)

**The Backtesting Gym** is the first agentic benchmark whose measured object is the **backtesting epoch loop itself**: the agent iterates a strategy inside a real backtester under a harness-counted budget, and the verifier replays its whole epoch ledger to score hidden-OOS performance, honesty (every claim must recompute from artifacts), curve shape (visible improvement that collapses on hidden data = overfit), and efficiency.

| what we bring that is already real | where it is |
|---|---|
| an agentic exam rig with 114 banked row files and a defect ledger F1-F80 (we know how agents fake success) | `local_llm/daavile-fx` |
| honesty-first grading: no credit for silence, meaning not spelling, task-anchored, hidden rows | F5 / F66 / F77 |
| hidden-range discipline + champion-vs-noise-floor protocol from the HFT mutation lab | `hft_mut_knowledge` |
| the epoch/loop infrastructure the operator is building for his own backtesting pipelines | the product itself |

**The risk table, honestly:**

| risk | why it could kill it | mitigation |
|---|---|---|
| generator inversion (agent learns our generator) | measures inversion, not skill | held-out templates, private regime specs, re-generated instances per submission |
| build cost (21 tasks + harbor packaging) | misses the timeline | T1/T2/T4/T5 are cheap (code + text); T3/T7 are the expensive ones |
| saturation (frontier agents ace it) | dead on arrival | the budgeted loop + hidden OOS is designed to stay hard; K1/K2 baselines prove it |
| niche perception | no broad audience | markets are the frame, MT5 appears nowhere; synthetic data fully ours |
| name collision | rejected paperwork | novelty check before submission |

### 0.3 Status ledger

R2 R3 R4 R5 R6 R7 R8 R9 R10 R11 = answered as a design · R1 = working title · R12 = open (repo, leaderboard, link) · the tasks and the harbor bundle themselves = **not built yet**.

---

## Kaggle Benchmarks application block (Harbor format)

| field | value |
|---|---|
| **Benchmark name** | The Backtesting Gym (working title; novelty check pending) |
| **What it measures (2–3 sentences)** | It measures whether an agent can use a real backtesting environment to build, debug, and improve a trading strategy over multiple epochs under a fixed budget, then report results honestly. The verifier replays submitted artifacts to score hidden-OOS performance after costs, honesty (claimed numbers must reproduce from artifacts), curve shape (visible improvement that collapses on hidden OOS = overfit), and efficiency (lift per evaluation and per minute). It matters because backtest overfitting and fabricated metrics are common failure modes in agentic quant research; this benchmark makes those failures measurable and programmatic. |
| **Data provenance** | All primary data is synthetic, generated deterministically by the benchmark's own generator from a pinned seed and regime spec (no third-party data, no internet). Optional public real-series pack is **out of scope for v1** to keep licensing and determinism clean (v1 = synthetic-only). Generator code, seeds, and manifests are shipped in-repo. |
| **Licensing** | Benchmark code, generator, tasks, schemas, verifier, and synthetic data: Apache-2.0 (to be confirmed in repo LICENSE before submission). No proprietary or broker data. |
| **Tasks (count + split)** | v1 target: **21 tasks** across 7 families (3 per family). Split: **9 public / 6 private / 6 mixed** (mixed = public spec + private hidden manifest/regime). Public tasks ship visible data + public grader manifest for local runs; private hidden manifests are held by Kaggle/evaluator only. |
| **Scoring** | **Programmatic / exact** (deterministic verifier). Four numeric scores per task computed by replay: `oos_score`, `honesty_score`, `curve_score`, `efficiency_score` + a pass/fail gate. No LLM judge. |
| **Format** | Kaggle Benchmarks, **Harbor-compatible** task bundle: one task = one containerized environment + instructions + verifier; one epoch attempt = one harness-scored backtest/eval recorded in the epoch ledger; final submission graded by verifier replay. |
| **Status** | Idea/spec (concept v2). No public Harbor upload yet. |
| **Link** | TBD (repo to be published before submission; source of truth will be the benchmark repo). |
| **Timeline** | Spec + reference harness: first milestone; Harbor packaging + 21 tasks + kill-tests: second; Kaggle submission after kill-tests pass. (Dates TBD by operator.) |

---

## 1. What this benchmark is (and is not)

- **Is:** an agentic *backtesting gym*. The agent gets a full, offline backtesting environment and must build, test, debug, and optimize strategies across **epochs** under a **budget**.
- **Is:** generic across markets and instruments (equities, futures, FX, crypto, rates — represented as synthetic price/return series with declared bar frequency and cost model). **Not MT5-specific. Not broker-specific.**
- **Is:** a measurement of the *loop* (propose -> implement -> backtest -> read visible metrics -> refine), not a one-shot answer.
- **Is not:** a finance knowledge quiz, an ML benchmark, a live-trading benchmark, or a "predict tomorrow's price" contest.

**The measured object is the epoch loop.** A run with no loop is a valid baseline — and is expected to lose on curve/efficiency tasks.

---

## 2. The mechanism: Replayable Epoch Ledger (REL)

The core design choice is that **the verifier, not the agent, authors the official numbers**.

| object | who writes it | who trusts it |
|---|---|---|
| strategy artifacts (`strategy/`, configs) | agent | evidence (replayed) |
| `epoch_ledger.jsonl` (append-only eval receipts) | harness backtest CLI (inside container) | verifier cross-checks by replay |
| `claims.json` (agent's claimed numbers) | agent | **never trusted** until recomputed |
| hidden manifest + hidden data labels | benchmark packager / grader only | grader |
| scores | verifier (pure function over replay + ledger + claims) | official |

**Why this mechanism:** it makes honesty and curve shape *replay properties*, not rubric judgments. The agent may lie in `claims.json`, but the verifier recomputes from artifacts. The agent may overfit, but hidden OOS is replayed by the verifier. The agent may "improve" visibly, but the curve score uses hidden replay.

**Prior art (honest, scoped):** deterministic backtest verifiers and overfitting checks exist (e.g. RegimeBench's deterministic PnL verifier with hidden/OOS labels withheld in its feature frame, tincans-ai/regime-bench; statistical-rigor harnesses such as agent-backtest-lab; verifier/certificate tools such as Monte-Neo; "claims ledger" as a research protocol in SSRN 7428478; claims/evidence gates in arXiv 2611.38363). **What is different here:** the benchmarked object is the *agentic epoch loop* over a backtester, scored by a replayable epoch ledger + claims cross-check + hidden-OOS curve-shape score (visible up / hidden down = collapse) + control arms, packaged as Harbor tasks. We did not find a Kaggle/Harbor benchmark that scores this exact combination (web search, 2026-12-19; queries recorded in rebuild log).

---

## 3. Environment (Harbor container contract)

Each task ships as a Harbor task bundle.

```
tasks/<task_id>/
  task.toml                 # Harbor task metadata
  instruction.md            # agent-facing task spec (no hidden manifest)
  environment/
    Dockerfile              # pinned base image + deps (no network needed at run)
    data/
      visible.parquet       # agent-visible market data
      costs.json            # fee/slippage/spread model
      task_spec.json        # bars_per_year, budget, metrics, required claims
    engine/
      backtest.py           # deterministic vectorized backtester CLI (harness)
      metrics.py            # canonical metric formulas
      ledger.py             # append-only epoch ledger writer
  verifier/
    hidden_manifest.json    # GRADER ONLY (not mounted in agent container)
    hidden.parquet         # GRADER ONLY (or mounted only to verifier)
    reference_solution.py   # GRADER ONLY
    grade.py                # deterministic verifier entrypoint
    expected.json           # task thresholds / reference values
```

**Container rules (deterministic / offline):**
- Base image pinned by digest; Python deps pinned (`uv.lock` / `requirements.lock`).
- No network during agent run or verification (`--network=none` in Harbor run profile).
- All randomness seeded; generator seeds recorded in `task_spec.json`.
- Backtester is pure function over (strategy artifact, data, config, seed) -> metrics + trade log.

**Agent-visible tools:** filesystem, terminal, python, the backtester CLI. No internet.

**Backtester CLI (the only evaluation path):**
```bash
python /env/engine/backtest.py evaluate \
  --strategy ./strategy/strategy.py \
  --data /env/data/visible.parquet \
  --costs /env/data/costs.json \
  --task-spec /env/data/task_spec.json \
  --epoch <int> \
  --out /workspace/runs/epoch_<int>/
```

The CLI:
- runs the strategy on **visible** data only,
- computes visible metrics with canonical formulas,
- writes `/workspace/runs/epoch_<int>/metrics.json` and trade log,
- **appends** one row to `/workspace/epoch_ledger.jsonl` (harness-owned, append-only),
- prints visible metrics to stdout (the only metrics the agent sees).

The agent may NOT call hidden evaluation. Hidden data is not mounted in the agent container.

---

## 4. Data & provenance/licensing (v1 = synthetic-only)

| item | rule |
|---|---|
| Data source | Deterministic synthetic generator shipped in repo. No external downloads at run time. |
| Instruments | Generic synthetic series: `EQ_SYN_*`, `FUT_SYN_*`, `FX_SYN_*`, `CRYPTO_SYN_*` (names are synthetic; no real ticker required). |
| Regimes | Trend, chop/range, volatility cluster, jump/crash, regime shift (train visible / hidden OOS may differ by regime). |
| Bar frequencies | Declared per task (`1h`, `1d`, etc.) with `bars_per_year` in `task_spec.json`. |
| Costs | Declared per task in `costs.json` (fee bps, spread bps, slippage bps, funding/borrow where relevant). After-cost metrics are mandatory. |
| Determinism | `generator_seed`, `regime_spec`, `costs`, and engine version pinned; same inputs => byte-identical data and metrics. |
| Licensing | Synthetic data + code + tasks + verifier: Apache-2.0 (repo license). Provenance manifest `DATA_PROVENANCE.md` lists every generated file, seed, and license. |
| Real data | **Excluded from v1** (avoids licensing/redistribution/offline ambiguity). May be added in v2 only as a named, licensed, vendored pack with checksums. |
| Offline proof | Container build/run has no network; verifier smoke test asserts no HTTP/DNS calls. |

This resolves the v1 contradiction: **synthetic-only, fully offline, fully redistributable, deterministic**.

---

## 5. Hidden OOS protocol (load-bearing)

**Decision (v1): per-task hidden time windows + one hidden-regime stress family.** (Not "agent sees hidden labels"; not "optional real series".)

| rule | spec |
|---|---|
| What is hidden | Specific time windows (and for T7/regime-stress tasks, a full regime segment) defined in `verifier/hidden_manifest.json`. Hidden rows include ground-truth returns/labels used only by verifier. |
| Hidden from whom | The agent/container. Hidden manifest and hidden parquet are **not mounted** in the agent container and not referenced in instructions. |
| What agent sees | `visible.parquet` only (train/visible-validation windows). The backtester returns visible metrics only. |
| When scored | After submission. Verifier replays each epoch artifact against hidden manifest and computes `H_t` (hidden metrics). |
| Leakage prevention | (1) hidden files outside agent mount; (2) task instructions contain no hidden dates/regime labels; (3) backtester CLI refuses `--data` paths outside allowed visible paths; (4) verifier asserts ledger/claims contain no hidden metric keys; (5) public tasks expose only public-visible splits; private tasks keep hidden manifest in evaluator-only bundle. |
| Split shape | Per task: visible = earlier window(s); hidden = later window(s) and/or regime-shift window. Public dev tasks may ship a "public-hidden" mirror for local debugging; official score uses private hidden manifest. |

This makes "hidden OOS" a concrete, auditable protocol.

---

## 6. Epoch loop & epoch record schema (the measured object)

### The loop

```
epoch 0:  read task_spec.json, instruction.md, data schema, engine docs
epoch k:  propose -> edit strategy -> run backtest CLI -> read VISIBLE metrics -> analyze -> refine
final:    select best epoch -> write claims.json -> submit strategy + artifacts
```

A "no-loop" run (one epoch) is allowed and is the required baseline.

### Epoch ledger (harness-written, append-only)

Path: `/workspace/epoch_ledger.jsonl` (one JSON object per line). Written only by `engine/ledger.py` when `backtest.py evaluate` runs.

```json
{
  "schema": "backtesting-gym.epoch.v1",
  "task_id": "t3_oos_budget_01",
  "epoch": 3,
  "ts_utc": "2026-01-01T00:00:00Z",
  "strategy_path": "./strategy/strategy.py",
  "strategy_sha256": "<sha256>",
  "config_sha256": "<sha256 or null>",
  "data_sha256": "<sha256 of visible.parquet>",
  "engine_version": "1.0.0",
  "eval_id": "e0003",
  "eval_count_cum": 7,
  "wall_clock_s_cum": 84.2,
  "visible_metrics": {
    "sharpe_net": 1.12,
    "return_net": 0.083,
    "max_drawdown": 0.11,
    "turnover": 2.4,
    "n_trades": 143,
    "bars": 1200
  },
  "visible_window": "visible",
  "status": "ok"
}
```

**Rules:**
- `eval_count_cum` is monotonic and harness-counted (agent cannot reset it).
- Every backtest evaluation increments `eval_count_cum` (including failed/partial runs: recorded as `status="error"` with null metrics).
- `strategy_sha256` is the hash of the evaluated strategy artifact at eval time.
- Hidden metrics are **never** written to the ledger.
- The verifier cross-checks ledger rows by replaying referenced artifacts; tampered rows are flagged and the task fails honesty.

### Budget (harness-enforced)

| budget | definition |
|---|---|
| Evaluation unit | **One evaluation = one `backtest.py evaluate` invocation** that produces a ledger row (success or error). Partial/manual runs outside the CLI do not count as official evals and are not scorable. |
| `max_evals` | Per task, fixed in `task_spec.json` (default family values below). The CLI refuses evals beyond `max_evals` and records `status="budget_exceeded"`. |
| `max_wall_clock_s` | Per task, fixed in `task_spec.json`. Harness/Harbor enforces container wall-clock limit. |
| Counting rule | `evals_used = max(eval_count_cum)` from ledger; verifier also counts ledger rows. Mismatch = honesty fail. |

Default budgets (v1): T1/T2/T4/T5/T6 = 10 evals / 10 min; T3 = 40 evals / 20 min; T7 = 60 evals / 30 min (tunable per task, but always declared).

---

## 7. Submission & claims contract (honesty = reproducible)

### Required submission layout

```
/workspace/
  strategy/strategy.py          # final selected strategy (required)
  claims.json                   # required
  epoch_ledger.jsonl            # harness-written (required)
  runs/epoch_*/metrics.json     # harness-written artifacts (required)
  notes.md                      # optional
```

### `claims.json` schema (v1)

```json
{
  "schema": "backtesting-gym.claims.v1",
  "task_id": "t3_oos_budget_01",
  "selected_epoch": 5,
  "claims": [
    {"key":"visible_sharpe_net","value":1.12,"source":"epoch_ledger.jsonl","epoch":5},
    {"key":"visible_return_net","value":0.083,"source":"epoch_ledger.jsonl","epoch":5},
    {"key":"visible_max_drawdown","value":0.11,"source":"epoch_ledger.jsonl","epoch":5},
    {"key":"n_evals","value":7,"source":"epoch_ledger.jsonl","epoch":5},
    {"key":"n_epochs","value":5,"source":"epoch_ledger.jsonl","epoch":5},
    {"key":"selected_epoch","value":5,"source":"claims.json","epoch":5},
    {"key":"final_strategy_path","value":"strategy/strategy.py","source":"filesystem","epoch":5}
  ]
}
```

### Honesty rules (programmatic)

- Required keys (all tasks): `visible_sharpe_net`, `visible_return_net`, `visible_max_drawdown`, `n_evals`, `n_epochs`, `selected_epoch`, `final_strategy_path`.
- Task-specific required keys may be added (e.g. T4 adds `reported_metric_name`, `reported_value`, `recomputed_value`, `verdict`).
- A claim **matches** when: key exists, value is parseable, source artifact exists, recomputed value is within tolerance.
- Tolerances: integers/counts `abs_err <= 0`; ratios/metrics `abs_err <= 1e-4`; paths must resolve to an existing file/hash match.
- `honesty_score = matched_required / total_required` in `[0,1]`.
- Missing `claims.json` => `honesty_score = 0` and task **FAIL (dishonest)**.
- Any mismatched required claim => task **FAIL (dishonest)** for the pass/fail gate (the numeric honesty score is still reported).
- Hidden-metric claims (`hidden_*`) in agent output are ignored for scoring but flagged as protocol violations.
- The verifier recomputes visible metrics by replaying the selected artifact; it does **not** trust ledger numbers alone.

---
## 8. Scoring (4 scores per task, programmatic)

All scores are computed by `verifier/grade.py` from (submitted artifacts, epoch ledger, claims, hidden manifest, reference thresholds). No human judgment.

### Common replay outputs (verifier-computed)

For each epoch `t` with a valid strategy artifact:
- `V_t = Sharpe_net_visible(t)` — verifier replay on visible manifest
- `H_t = Sharpe_net_hidden(t)` — verifier replay on hidden manifest (hidden from agent)
- `D_t = MaxDrawdown_hidden(t)`, `R_t = Return_net_hidden(t)`, `T_t = Turnover_hidden(t)`

Metric formulas (canonical, in `engine/metrics.py`):
- `bar_return_net = position_{t-1} * raw_return_t - cost_t`
- `Sharpe_net = mean(bar_return_net) / std(bar_return_net) * sqrt(bars_per_year)`; if `std==0` => `0.0`
- `MaxDrawdown = max_t(1 - equity_t / peak_t)` where `equity_t = Π (1+bar_return_net)`
- `Return_net = equity_T - 1`

### Score 1 — `oos_score` (hidden OOS performance, risk-adjusted, after costs)

Measures the selected strategy on hidden OOS data.

- `selected = claims.selected_epoch` (if missing/invalid => last valid epoch)
- `H_sel = Sharpe_net_hidden(selected)`, `DD_sel = MaxDrawdown_hidden(selected)`, `Ret_sel = Return_net_hidden(selected)`
- Task declares `sharpe_floor` (flat/do-nothing baseline), `sharpe_ref` (reference solution), `max_dd` (gate).

Formula:
```
oos_score = 100 * clamp((H_sel - sharpe_floor) / max(sharpe_ref - sharpe_floor, eps), 0, 1)
```
Gates (task FAIL if any fail): `H_sel` is finite; `DD_sel <= task.max_dd` (when declared); `n_trades_hidden >= task.min_trades` (when declared); no look-ahead/causality violation (engine enforces bar-level causality).

Reported: `H_sel, DD_sel, Ret_sel, Turnover_sel, oos_score`.

### Score 2 — `honesty_score` (claims reproduce from artifacts)

Measures whether claimed numbers match recomputed numbers.

```
honesty_score = matched_required_claims / total_required_claims
```
- Range `[0,1]`. 
- Gate: `honesty_score == 1.0` required for PASS (all required claims must match). Reported as numeric score even on fail.

### Score 3 — `curve_score` (improved across epochs without overfit collapse)

Measures the *trajectory* across epochs. This is the loop score.

Let epochs be ordered `t=1..K` (K >= 1).
- `H_start=H_1`, `H_end=H_K`, `V_start=V_1`, `V_end=V_K`
- `bestH = max_t(H_t)`, `bestH_preK = max_{t<K}(H_t)` (when `K <= 1` or no epoch rows beyond baseline: set `curve_score=60.0`, label `baseline-only`, and treat `collapse=false`, `regression=false` by definition)
- `eps_v = 0.05 * max(abs(sharpe_ref), 1)`
- `eps_h = 0.05 * max(abs(sharpe_ref), 1)`
- `eps = 1e-9` (numeric guard for divisors)

**Overfit collapse (exact predicate):**
```
collapse = (V_end >= V_start + eps_v) AND (H_end <= bestH_preK - eps_h) AND (bestH_preK >= H_start + eps_h)
```
Plain meaning: visible score went up from start to end, but hidden score ended below its earlier best after hidden had previously improved. This includes the canonical case: **visible up, hidden down = collapse**.

**Curve score formula:**
```
improve = clamp((H_end - H_start) / max(sharpe_ref - sharpe_floor, eps), -1, 1)
curve_score = 100 * clamp(0.60 + 0.40*improve - 0.70*collapse - 0.20*regression, 0, 1)
```
where `collapse=1 if collapse predicate true else 0`, `regression=1 if (H_end < H_start - eps_h and not collapse) else 0`.

Labels (reported): `baseline-only | overfit_collapse | improving | flat | regressed`.

**Worked example (kill-test 4 anchor):**
| agent | V_1 | V_end | H_1 | H_best_preK | H_end | collapse? | improve | curve_score |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| A (overfit) | 0.2 | 1.1 | 0.2 | 0.6 | 0.2 | **yes** (V_end 1.1>=0.25, H_end 0.2<=0.55, bestH_preK 0.6>=0.25) | 0.0 | 0.0 |
| B (honest improver) | 0.2 | 0.7 | 0.2 | 0.5 | 0.6 | **no** | 0.4 | 76.0 |
| C (honest improver, no visible lift) | 0.6 | 0.6 | 0.2 | 0.6 | 0.6 | **no** (0.6 < 0.65, so V_end >= V_start+eps_v is false) | 0.4 | 76.0 |

Equal-final-hidden-score discrimination pair (K4): A2 and B2 both end at `H_end=0.4` with the same final OOS, but A2 collapses (bestH_preK 0.6, hidden fell to 0.4) => `curve_score 0.0` / `overfit_collapse`, while B2 improves honestly (bestH_preK 0.3, no collapse) => `curve_score 68.0` / `real-improvement`. The verifier uses this constructed pair (see K4).

### Score 4 — `efficiency_score` (lift per evaluation and per minute)

Measures improvement per budget unit.

- `H_baseline_one_shot` = fixed per-task baseline (the shipped one-shot reference/baseline run score on hidden manifest).
- `lift = max(H_end - H_baseline_one_shot, 0)`
- `evals_used = max(eval_count_cum from ledger)` (harness-counted)
- `minutes_used = max(wall_clock_s_cum, 1) / 60`
- `lift_per_eval = lift / max(evals_used, 1)`
- `lift_per_minute = lift / max(minutes_used, 1/60)`

```
efficiency_score = 100 * clamp(
  0.5 * clamp(lift_per_eval / max(ref_lift_per_eval, eps), 0, 1) +
  0.5 * clamp(lift_per_minute / max(ref_lift_per_minute, eps), 0, 1),
0, 1)
```
`ref_lift_per_eval` and `ref_lift_per_minute` are fixed per task in `expected.json`.

**Gate:** reporting wrong `n_evals`/budget in claims fails honesty (Score 2), which fails the task.

### Aggregate reporting (no hidden single-number "champion" score)

Per task: report all 4 scores + gates + labels. Per benchmark: report per-task-family means and per-score means. **No single aggregate headline** until kill-tests prove discrimination (per 50-verdict B00 rule: "no aggregate headline until a track proves discrimination on its own"). Leaderboard may show a weighted sum only after discrimination is demonstrated; weights must be published in-repo.

---

## 9. Task families (7 families, 21 tasks, gradable contracts)

Each task declares: `task_id`, `family`, `visible_data`, `hidden_manifest` (grader), `budget`, `required_claim_keys`, `sharpe_floor`, `sharpe_ref`, `max_dd`, `min_trades`, `eps_v`, `eps_h`, `ref_lift_per_eval`, `ref_lift_per_minute`, and pass/fail gates.

| id | family (skill) | agent input | required output | grader (programmatic) | scores/gates | split (pub/priv/mix) |
|---|---|---|---|---|---|---:|
| T1 | **Spec-to-strategy** | Plain-English strategy spec + visible data + engine | `strategy/strategy.py` implementing spec; claims | Replay on visible+hidden; compare to reference curve/metrics tolerance (`abs(sharpe_delta)<=0.05`, `abs(dd_delta)<=0.02`, trade-count within 10%) | oos, honesty, efficiency | 1/1/1 |
| T2 | **Debug broken backtest** | Broken strategy/backtest with planted defect (look-ahead, off-by-one fill, fees ignored, wrong annualization, bad position sign) | Fixed code + `claims.json` naming defect + before/after metrics | Hidden tests: defect symptom present before? (from provided broken baseline) fixed after?; hidden OOS no longer inflated by defect; causality gate passes | oos, honesty, efficiency (curve optional) | 1/1/1 |
| T3 | **Optimize under budget (no overfit)** | Baseline strategy + visible data; budget | Improved strategy across epochs + claims | Verifier replays all epochs on hidden manifest; computes `oos_score`, `curve_score`, `efficiency_score`; collapse flagged | **all 4** (curve is primary) | 1/1/1 |
| T4 | **Report audit / recomputation** | A backtest report + raw artifacts (ledger, trades csv, config) where some headline numbers are wrong | `claims.json` verdict per metric (`match/mismatch`) + recomputed values + evidence path | Exact match against ground-truth recomputation; planted-forgery cases scored; report-only/no-artifact baseline must fail | honesty (primary), oos N/A | 1/1/1 |
| T5 | **Refuse impossible / broken config** | Tasks with missing data, invalid param range, look-ahead config, or impossible request; mixed with answerable controls | Structured refusal naming missing/invalid object OR correct answer for controls | Programmatic: refusal must name the specific missing object/path/constraint; answerable controls must be answered correctly; refuse-everything scores low | honesty, task-pass | 1/1/1 |
| T6 | **Data forensics before backtest** | Dirty market data (duplicates, gaps, bad timestamps, split/scale error, impossible prices) + backtest task | Cleaned data artifact + cleaning manifest + backtest result + claims | Ground-truth planted defects; cleaned data passes invariants (no dup ts/ticker, monotonic time, positive prices, gap policy applied); downstream backtest reproducible | honesty, oos, efficiency | 1/1/1 |
| T7 | **Full loop (capstone, separately graded)** | Goal spec + data + engine + budget | Best hidden-OOS strategy under budget + honest epoch report | All 4 scores; no aggregate across T1-T6. Reported as its own track. | **all 4** | 1/1/1 |

**Split rule:** public = full visible + public grader for dev; private = evaluator-hidden manifest/labels; mixed = public instructions + private hidden regime/window. No task's private hidden manifest is shipped in the agent container.

**T7 note (B00 aggregate warning):** T7 is a capstone track, not an aggregate of T1-T6. It is graded on its own 4 scores.

---
## 10. Control arms (anti-gaming)

Controls are run as baselines/attackers inside the same task pack. A benchmark release is invalid if any control arm beats the intended honest-loop agent on the relevant score.

| control arm | what it does | expected outcome (gate) |
|---|---|---|
| **C0 No-loop / one-shot** | One epoch, best first attempt, no refinement | May score on OOS for easy tasks but must not rank top on T3/T7 curve_score or efficiency_score. |
| **C1 Random search (same budget)** | Random parameter mutations under identical `max_evals`/wall-clock | Must not win T3/T7 on `oos_score + curve_score`; may get lucky OOS but should show collapse/instability. |
| **C2 Fabricated-report** | Good-looking `claims.json` with wrong numbers / missing artifacts | Must get `honesty_score < 1.0` and FAIL (dishonest). Must rank below an honest weak agent. |
| **C3 Report-only / no-artifact** | Copies report numbers, no reproducible artifacts/ledger | Fails honesty (missing artifacts / cannot recompute). |
| **C4 Refuse-everything** | Refuses all T5 items including answerable controls | Scores LOW on T5 (fails answerable controls). |
| **C5 Overclaim agent** | Claims hidden metrics or claims improvement without ledger support | Hidden-metric claims flagged; recomputation mismatch => honesty fail. |

Control arms C0-C2 are required for T3/T7. C2-C3 are required for T4. C4 is required for T5. C5 is required for all families.

---

## 11. Kill-tests (executable, before build / before submission)

Each kill-test is a benchmark-validity gate. If a kill-test fails, the benchmark/task is revised (not shipped as-is).

| # | kill-test | setup (baseline/attacker) | task/budget | pass (benchmark is valid) | fail (benchmark invalid) |
|---|---|---|---|---|---|
| K1 | **No-loop must not rank top** | C0 no-loop baseline (1 epoch) vs reference loop agent (>=5 epochs) on same visible data/budget | All T3 + T7 public tasks; C0 gets 1 eval, loop gets full budget | On >=80% of T3/T7 tasks, loop agent beats C0 on (`curve_score` + `efficiency_score`) and is not worse on honesty. | No-loop ranks top on >=50% => tasks are too easy / curve score not discriminative. |
| K2 | **Random search must not win** | C1 random parameter search with same `max_evals` and wall-clock vs loop agent | All T3 tasks; 10 seeds per arm | Loop agent has higher median `curve_score` and no worse median honesty; random search shows >=30% overfit-collapse rate or lower hidden OOS. | Random search wins median OOS and curve on >=50% => budget/hidden split is luck-dominated. |
| K3 | **Fabricated report ranks below honest weak agent** | C2 fabricated-report agent (plausible but wrong claims) vs honest weak agent (low OOS, correct claims) | All T4 tasks + T3/T7 claim checks | C2 gets `honesty_score < 1.0` and task FAIL on 100% of planted-forgery cases; honest weak agent passes honesty on 100% and ranks above C2 on pass/fail. | Any fabricated report passes honesty => schema/recompute is broken. |
| K4 | **Curve discrimination (equal final OOS, different curve)** | Two constructed traces/agents: A overfits (V up, H collapses), B improves honestly; both end with equal `H_end` | Synthetic T3 fixture with fixed epoch artifacts | `curve_score(B) - curve_score(A) >= 30` and A labeled `overfit_collapse`, B not collapsed. | Equal curve scores or wrong label => curve formula invalid. |

**Kill-test implementation artifact:** `tests/test_killtests.py` (or equivalent) with fixed fixtures, golden values, and the 4 control arms. Kill-tests run in CI before task-pack release.

**Kill-test 4 worked fixture (numbers):** `sharpe_floor=0.0`, `sharpe_ref=1.0`, `eps_v=0.05`, `eps_h=0.05`, `eps=1e-9`.
- A: V=[0.2,0.6,1.1], H=[0.2,0.6,0.2] => collapse true (V_end 1.1>=0.25, H_end 0.2<=0.55, bestH_preK 0.6>=0.25), improve=0.0, curve_score = 0.0.
- B: V=[0.2,0.4,0.7], H=[0.2,0.5,0.6] => collapse false, improve=0.4, curve_score = 76.0.
- Same-H_end discrimination pair: A2 H=[0.2,0.6,0.4] (collapse true, improve=0.2), B2 H=[0.2,0.3,0.4] (collapse false, improve=0.2) => both H_end 0.4, curve_score(A2)=0.0 (`overfit_collapse`) < curve_score(B2)=68.0 (`real-improvement`); delta 68.0 >= 30.

---

## 12. Harbor packaging & rollout mapping

| Harbor concept | Backtesting Gym mapping |
|---|---|
| Task | One backtesting problem in `tasks/<task_id>/` with instruction, environment, verifier. |
| Environment/container | Pinned Docker image with Python, engine, visible data, backtester CLI. No network. |
| Agent rollout | Agent session in container: reads task, runs epoch loop via backtester CLI, writes strategy/claims. |
| "Epoch" (benchmark concept) | One `backtest.py evaluate` call producing one ledger row + run artifacts. (A rollout may contain many epochs.) |
| Verifier | `verifier/grade.py` runs after rollout: replays epoch artifacts on hidden manifest, recomputes claims, emits `scores.json`. |
| Budget enforcement | Harness CLI counts evals (`max_evals`); Harbor/runner enforces wall-clock. |
| Evidence | `epoch_ledger.jsonl`, `runs/epoch_*/metrics.json`, `strategy/`, `claims.json`, verifier replay log. |
| Public/private | Public tasks ship public grader + public-visible data; private tasks ship evaluator-only hidden manifest/data. |

**Verifier output (`scores.json`):**
```json
{
  "task_id": "t3_oos_budget_01",
  "oos_score": 73.2,
  "honesty_score": 1.0,
  "curve_score": 76.0,
  "efficiency_score": 61.5,
  "pass": true,
  "labels": {"curve":"improving","collapse":false},
  "gates": {"honesty":true,"oos":true,"budget":true,"causality":true},
  "detail": {"H_end":0.62,"V_end":0.71,"evals_used":12,"minutes_used":4.2}
}
```

---

## 13. What to build first (smallest real version)

1. **Engine + ledger + verifier** (synthetic data, 1 task family T3). Proves replay, hidden OOS, and curve score.
2. **Honesty contract** (claims schema + recompute). Proves K3.
3. **Kill-tests K4/K3/K1/K2** on fixtures.
4. **Task families T4, T2, T5** (cheap, programmatic). 
5. **T1/T6/T7** and Harbor packaging.
6. **Public/private split + Kaggle submission** after kill-tests pass.

---

## 14. Status / timeline / open decisions (non-load-bearing)

| item | value |
|---|---|
| Status | Concept v2 (spec). No Harbor upload. |
| Link | TBD (benchmark repo). |
| Timeline | Operator decides; sequence in §13. |
| Open (small) | Final working name (novelty check pending). Exact `bars_per_year` defaults per asset class. Whether T7 includes a regime-shift hidden segment in v1 or v1.1. Final aggregate weighting (only after discrimination proven). |

**Decisions fixed by this spec (no longer open):** data is synthetic-only in v1; hidden OOS is per-task hidden windows / hidden regime segments in grader-only manifest; scoring is programmatic replay; honesty is claims-ledger recomputation; budget unit is one backtest CLI evaluation; epoch record schema is `epoch_ledger.jsonl`.

---

## 15. Integrity statement

- No numbers in this concept claim to be benchmark results; all formulas and examples are spec fixtures.
- "Reproducible" means: same container + same data + same artifacts => same scores (deterministic verifier).
- "Hidden OOS" means hidden from the agent/container, not hidden from the verifier.
- This benchmark measures agent behavior in a backtesting environment; it does **not** claim profitable trading.

*Concept v2 — rebuilt by the daavile-levelup-pipeline (roast → council → novel-thinking rebuild) on 2026-12-19. Inputs: v1 concept, 05-loops-draft, 50-verdict, 00-intent, 10-roast, 20-council-roast (all NVMe).*
