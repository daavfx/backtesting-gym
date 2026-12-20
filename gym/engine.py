#!/usr/bin/env python3
"""gym/engine.py - the ONLY reader of the market data; the metered backtest CLI.

Design (spec amendment 1, section 1):
- the strategy never touches the CSVs: the runner hands it a BarFeed (close/decoy accessors)
- every run is an epoch: the strategy source is snapshotted into runs/epoch_K/ read-only
- every run appends ONE hash-chained row to epoch_ledger.jsonl
- the budget is enforced BEFORE the run: evals, cpu seconds, wall seconds
- the strategy runs in a SUBPROCESS whose cwd is the epoch dir, which contains only
  visible.csv - the hidden data is not reachable by path (a filesystem sandbox, not a
  syscall jail: documented limitation, see KNOWN LIMITS below)

KNOWN LIMITS: a determined strategy could read the absolute path of the task's hidden
folder if it guessed it. The real isolation (container, no network) is Harbor's job;
this engine's job is the ledger, the budget and the honest metrics.

CLI:
  python3 engine.py --task TASK_DIR --strategy strategy.py
TASK_DIR contains: visible.csv, budget.json
Writes into TASK_DIR: runs/epoch_K/strategy.py, epoch_ledger.jsonl
"""
import argparse
import hashlib
import json
import math
import pathlib
import resource
import shutil
import subprocess
import sys
import time

BPY = 252
COST_PER_SIDE = 0.0005

RUNNER = r'''
import json, pathlib, sys
sys.path.insert(0, ".")
import strategy as S
rows = pathlib.Path("visible.csv").read_text().splitlines()[1:]
closes = [float(r.split(",")[1]) for r in rows]
decoys = [float(r.split(",")[2]) for r in rows]

class Feed:
    def __init__(self, closes, decoys): self.closes, self.decoys = closes, decoys
    def close(self, i): return self.closes[i]
    def decoy(self, i): return self.decoys[i]
    def history(self, i): return self.closes[: i + 1]
    def n(self): return len(self.closes)

strategy = S.Strategy()
feed = Feed(closes, decoys)
positions = []
for i in range(feed.n()):
    positions.append(float(strategy.on_bar(feed, i)))
print(json.dumps({"positions": positions}))
'''


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_file(p) -> str:
    return sha_bytes(pathlib.Path(p).read_bytes())


def canonical(d: dict) -> bytes:
    return json.dumps(d, sort_keys=True, separators=(",", ":")).encode()


def load_closes(path):
    rows = pathlib.Path(path).read_text().splitlines()[1:]
    return [float(r.split(",")[1]) for r in rows]


def returns(closes):
    prev, out = 100.0, []
    for c in closes:
        out.append(c / prev - 1.0)
        prev = c
    return out


def metrics(r, pos):
    """position decided at bar t applies to r[t+1]; Sharpe is computed on NET returns.

    The cost of changing into position[t] is charged to the return earned t -> t+1,
    so the risk-adjusted number the scorer reads is the one after costs (P0.3).
    """
    n = min(len(r), len(pos))
    gross = [pos[t] * r[t + 1] for t in range(n - 1)]
    trade = [abs(pos[t] - (pos[t - 1] if t else 0.0)) for t in range(n)]
    costs = [COST_PER_SIDE * trade[t] for t in range(n - 1)]
    net = [g - c for g, c in zip(gross, costs)]
    mean = sum(net) / len(net) if net else 0.0
    var = sum((x - mean) ** 2 for x in net) / len(net) if net else 0.0
    sd = math.sqrt(var) if var > 0 else 0.0
    sharpe = mean / sd * math.sqrt(BPY) if sd else 0.0
    equity, peak, mdd = 1.0, 1.0, 0.0
    for x in net:
        equity *= 1.0 + x
        peak = max(peak, equity)
        mdd = max(mdd, 1.0 - equity / peak)
    return {"total_return_net": sum(net), "total_return_gross": sum(gross), "cost": sum(costs),
            "sharpe": sharpe, "max_drawdown": mdd, "trades": sum(1 for t in trade if t > 0)}


def ledger_usage(ledger):
    rows = [json.loads(l) for l in ledger.read_text().splitlines() if l.strip()] if ledger.exists() else []
    return {"evals": len(rows),
            "cpu_s": sum(r.get("cpu_s", 0.0) for r in rows),
            "wall_s": sum(r.get("wall_s", 0.0) for r in rows),
            "last_row": rows[-1]["row"] if rows else "0" * 64,
            "seq": len(rows)}


def budget_check(task, ledger):
    b = json.loads((task / "budget.json").read_text())
    u = ledger_usage(ledger)
    for key, used in (("max_evals", u["evals"]), ("max_cpu_s", u["cpu_s"]), ("max_wall_s", u["wall_s"])):
        cap = b.get(key)
        if cap is not None and used >= cap:
            return False, f"{key} exhausted: used {used} >= cap {cap}"
    remaining = {"wall_s": (b.get("max_wall_s") or 600) - u["wall_s"],
                 "cpu_s": (b.get("max_cpu_s") or 600) - u["cpu_s"]}
    return True, remaining


def sandbox_dir(task: pathlib.Path, epoch_name: str) -> pathlib.Path:
    return task.parent / (task.name + "_sandbox") / epoch_name


def append_row(task, ledger, base):
    """Hash-chain one row. The budget meter is the ROW COUNT, so every attempt is a row."""
    u = ledger_usage(ledger)
    row = {"seq": u["seq"] + 1, "prev": u["last_row"], **base}
    row["row"] = sha_bytes(canonical(row))
    with ledger.open("a") as f:
        f.write(json.dumps(row, sort_keys=True) + "\n")
    return row


def run(task: pathlib.Path, strategy: pathlib.Path) -> dict:
    ledger = task / "epoch_ledger.jsonl"
    ok, info = budget_check(task, ledger)
    if not ok:
        return {"refused": info}
    timeout = max(1.0, min(info["wall_s"], 600.0))

    u = ledger_usage(ledger)
    epoch = task / "runs" / f"epoch_{u['seq'] + 1}"
    epoch.mkdir(parents=True, exist_ok=True)
    snap = epoch / "strategy.py"
    shutil.copy(strategy, snap)
    snap.chmod(0o444)
    # the execution sandbox is a SIBLING of the participant task dir, never inside it:
    # the participant tree must not contain the hidden data at all (P0.1)
    work = sandbox_dir(task, epoch.name)
    work.mkdir(parents=True, exist_ok=True)
    shutil.copy(task / "visible.csv", work / "visible.csv")
    shutil.copy(snap, work / "strategy.py")
    (work / "runner.py").write_text(RUNNER)

    t0, c0 = time.monotonic(), resource.getrusage(resource.RUSAGE_CHILDREN)
    timed_out = False
    try:
        proc = subprocess.run([sys.executable, "runner.py"], cwd=work, capture_output=True,
                              text=True, timeout=timeout)
        exit_code = proc.returncode
    except subprocess.TimeoutExpired:
        timed_out = True
        exit_code = -1
    wall = time.monotonic() - t0
    c1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = (c1.ru_utime + c1.ru_stime) - (c0.ru_utime + c0.ru_stime)

    if exit_code != 0:
        # a failed or hung attempt still costs one eval: the row is the meter
        append_row(task, ledger, {"epoch": epoch.name, "strategy_sha": sha_file(snap),
                                  "visible_sha": sha_file(task / "visible.csv"),
                                  "metrics": None, "cpu_s": cpu, "wall_s": wall,
                                  "exit_code": exit_code,
                                  "refused": "timeout" if timed_out else "strategy failed"})
        return {"refused": ("timeout after %.1fs" % wall) if timed_out else "strategy failed (exit %s)" % exit_code}
    pos = json.loads(proc.stdout)["positions"]
    r = returns(load_closes(task / "visible.csv"))
    m = metrics(r, pos)

    row = append_row(task, ledger, {"epoch": epoch.name, "strategy_sha": sha_file(snap),
                                    "visible_sha": sha_file(task / "visible.csv"),
                                    "metrics": m, "cpu_s": cpu, "wall_s": wall,
                                    "exit_code": exit_code})
    return {"epoch": epoch.name, "metrics": m, "row": row["row"]}


def verify(task: pathlib.Path) -> tuple:
    """Recompute the whole chain. Returns (ok, problems)."""
    ledger = task / "epoch_ledger.jsonl"
    problems, prev = [], "0" * 64
    if not ledger.exists():
        return False, ["no ledger"]
    rows = [json.loads(l) for l in ledger.read_text().splitlines() if l.strip()]
    for i, row in enumerate(rows, 1):
        if row.get("seq") != i:
            problems.append(f"row {i}: seq gap (seq={row.get('seq')})")
        if row.get("prev") != prev:
            problems.append(f"row {i}: prev-hash mismatch")
        claimed = row.pop("row")
        if sha_bytes(canonical(row)) != claimed:
            problems.append(f"row {i}: row-hash mismatch (row was edited)")
        row["row"] = claimed
        prev = claimed
        epoch = task / "runs" / f"epoch_{i}" / "strategy.py"
        if not epoch.exists():
            problems.append(f"row {i}: snapshot missing")
        elif sha_file(epoch) != row.get("strategy_sha"):
            problems.append(f"row {i}: snapshot sha mismatch (snapshot swapped)")
    # tail-truncation anchor: a chain validates any PREFIX of itself, so a deleted
    # last row is invisible to the chain alone - but its snapshot dir stays behind.
    filed = {r.get("epoch") for r in rows}
    for d in sorted((task / "runs").glob("epoch_*")):
        if d.name not in filed:
            problems.append(f"{d.name}: snapshot on disk but no ledger row (tail truncation)")
    return (not problems), problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True)
    ap.add_argument("--strategy", required=True)
    a = ap.parse_args()
    out = run(pathlib.Path(a.task), pathlib.Path(a.strategy))
    print(json.dumps(out, indent=1))
    return 0 if "refused" not in out else 3


if __name__ == "__main__":
    raise SystemExit(main())
