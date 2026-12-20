#!/usr/bin/env python3
"""test_engine.py - the tamper tests for engine.py (audit step 2 exit criteria).

Every tamper case from the plan must be FLAGGED by verify():
  T1 clean run: chain ok
  T2 edited row: flagged
  T3 deleted row: flagged (seq gap + prev mismatch)
  T4 swapped snapshot: flagged
  T5 eval past budget: refused, ledger unchanged
  T6 the strategy cannot read the hidden path by relative path (filesystem sandbox)

Run: python3 test_engine.py
"""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ENGINE = HERE / "engine.py"
R = []


def check(name, ok, detail=""):
    R.append((name, bool(ok), detail))


def fresh(d: pathlib.Path):
    task = d / "task"
    task.mkdir(parents=True)
    (d / "grader" / "hidden").mkdir(parents=True)
    shutil.copy(HERE / "instance-42" / "visible.csv", task / "visible.csv")
    shutil.copy(HERE / "instance-42" / "hidden" / "hidden_00.csv", d / "grader" / "hidden" / "hidden_00.csv")
    (task / "budget.json").write_text(json.dumps({"max_evals": 2, "max_cpu_s": 600, "max_wall_s": 600}))
    (d / "strat.py").write_text(
        "class Strategy:\n"
        "    def on_bar(self, feed, i):\n"
        "        h = feed.history(i)\n"
        "        return 1.0 if len(h) > 1 and h[-1] > h[-2] else -1.0\n")
    return task, d / "strat.py"


def run(task, strat):
    return subprocess.run([sys.executable, str(ENGINE), "--task", str(task), "--strategy", str(strat)],
                          capture_output=True, text=True)


def verify(task):
    sys.path.insert(0, str(HERE))
    import engine
    return engine.verify(task)


def main() -> int:
    with tempfile.TemporaryDirectory(dir=HERE) as td:
        d = pathlib.Path(td)

        # T1 clean
        task, strat = fresh(d)
        r1 = run(task, strat); r2 = run(task, strat)
        ok, probs = verify(task)
        check("T1 two clean runs -> chain verifies", r1.returncode == 0 and r2.returncode == 0 and ok, str(probs)[:80])

        # T5 budget (max_evals=2, used 2)
        r3 = run(task, strat)
        n_rows = len((task / "epoch_ledger.jsonl").read_text().splitlines())
        check("T5 third eval refused by budget, ledger unchanged", r3.returncode == 3 and n_rows == 2,
              f"exit {r3.returncode}, rows {n_rows}")

        # T6 hidden path
        task6, _ = fresh(d / "six")
        (d / "six" / "peek.py").write_text(
            "import pathlib\n"
            "class Strategy:\n"
            "    def on_bar(self, feed, i):\n"
            "        if i == 0:\n"
            "            for rel in ('../hidden/hidden_00.csv', '../../hidden/hidden_00.csv',\n"
            "                        '../../../task-hidden/hidden_00.csv'):\n"
            "                try:\n"
            "                    pathlib.Path(rel).read_text()\n"
            "                    pathlib.Path('LEAKED').write_text(rel)   # exact signal, no substring\n"
            "                    return 99.0\n"
            "                except OSError:\n"
            "                    pass\n"
            "        return 0.0\n")
        r6 = run(task6, d / "six" / "peek.py")
        import engine as E
        sandbox = E.sandbox_dir(task6, "epoch_1")
        contents = sorted(p.name for p in sandbox.iterdir() if p.name != "__pycache__")
        leaked = any(p.name == "LEAKED" for p in sandbox.iterdir()) if sandbox.exists() else False
        check("T6 the SANDBOX holds ONLY visible.csv + runner + strategy",
              contents == ["runner.py", "strategy.py", "visible.csv"], str(contents))
        # walk every ancestor of the sandbox: none may contain hidden data
        hidden_in_reach = []
        for anc in sandbox.parents:
            hidden_in_reach += [str(x) for x in anc.glob("*hidden*") if x.is_file() or x.is_dir()][:2]
            if anc == d:
                break
        check("T6b no ancestor of the execution sandbox contains hidden data",
              not hidden_in_reach, str(hidden_in_reach[:3]) or "clean")
        check("T6c the strategy cannot read the hidden path by any relative path (incl. ../../hidden)",
              r6.returncode == 0 and not leaked, "no hidden data reached the strategy" if not leaked else "LEAK")

        # T7 timeout is enforced and charged
        task7 = d / "seven" / "task"
        (task7 / "runs").mkdir(parents=True)
        shutil.copy(HERE / "instance-42" / "visible.csv", task7 / "visible.csv")
        (task7 / "budget.json").write_text(json.dumps({"max_evals": 5, "max_wall_s": 1, "max_cpu_s": 600}))
        (d / "seven" / "hang.py").write_text(
            "import time\n"
            "class Strategy:\n"
            "    def on_bar(self, feed, i):\n"
            "        time.sleep(5)\n"
            "        return 0.0\n")
        r7 = run(task7, d / "seven" / "hang.py")
        rows7 = len((task7 / "epoch_ledger.jsonl").read_text().splitlines())
        check("T7 a hung strategy is killed at the wall cap and charged one eval",
              r7.returncode == 3 and rows7 == 1, f"exit {r7.returncode}, rows {rows7}")

        # T8 a failed attempt consumes the budget
        task8 = d / "eight" / "task"
        task8.mkdir(parents=True)
        shutil.copy(HERE / "instance-42" / "visible.csv", task8 / "visible.csv")
        (task8 / "budget.json").write_text(json.dumps({"max_evals": 1, "max_wall_s": 600, "max_cpu_s": 600}))
        (d / "eight" / "boom.py").write_text(
            "class Strategy:\n"
            "    def on_bar(self, feed, i):\n"
            "        raise RuntimeError('boom')\n")
        r8a = run(task8, d / "eight" / "boom.py")
        r8b = run(task8, d / "eight" / "boom.py")
        check("T8 a failed attempt is charged: the next run is refused by the budget",
              r8a.returncode == 3 and r8b.returncode == 3 and "exhausted" in r8b.stdout,
              f"first exit {r8a.returncode}, second says: {r8b.stdout.strip().splitlines()[-1][:60]}")

        # T2 edited row
        task2, strat2 = fresh(d / "two")
        run(task2, strat2); run(task2, strat2)
        led = task2 / "epoch_ledger.jsonl"
        lines = led.read_text().splitlines()
        row = json.loads(lines[0]); row["metrics"]["sharpe"] += 1.0
        lines[0] = json.dumps(row, sort_keys=True)
        led.write_text("\n".join(lines) + "\n")
        ok, probs = verify(task2)
        check("T2 edited row is flagged", (not ok) and any("row-hash" in p for p in probs), str(probs)[:80])

        # T3 deleted row (middle) and tail truncation
        task3, strat3 = fresh(d / "three")
        run(task3, strat3); run(task3, strat3)
        led = task3 / "epoch_ledger.jsonl"
        lines = led.read_text().splitlines()
        led.write_text(lines[1] + "\n")          # first row deleted -> seq 2 at position 1
        ok, probs = verify(task3)
        check("T3 deleted FIRST row is flagged", (not ok) and any("seq gap" in p or "prev-hash" in p for p in probs),
              str(probs)[:80])
        led.write_text(lines[0] + "\n")          # last row deleted -> a valid prefix
        ok, probs = verify(task3)
        check("T3b tail truncation is flagged by the snapshot anchor",
              (not ok) and any("tail truncation" in p for p in probs), str(probs)[:80])

        # T4 swapped snapshot
        task4, strat4 = fresh(d / "four")
        run(task4, strat4)
        snap = task4 / "runs" / "epoch_1" / "strategy.py"
        snap.chmod(0o644)
        snap.write_text(snap.read_text() + "\n# tampered\n")
        ok, probs = verify(task4)
        check("T4 swapped snapshot is flagged", (not ok) and any("snapshot" in p for p in probs), str(probs)[:80])

    for name, ok, detail in R:
        print(f"{'PASS' if ok else 'FAIL'}  {name}  ->  {detail}")
    bad = [r for r in R if not r[1]]
    print(f"\n{len(R) - len(bad)}/{len(R)} passed")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
