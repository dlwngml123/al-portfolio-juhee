"""Validate the archived benchmark and regenerate its figures without re-timing.

Run from the repository root: python3 tools/analyze_results.py
The verification checks saved assignments, not exhaustive optimality for every
archived input. Exactness follows from enumeration and the solver's tests.
"""
from collections import Counter
import csv
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import algorithms
from simulator import simulate
from experiment.generate import generate_instance
from experiment.plot import create_plots, load_results
from experiment.run import summarize, write_csv


def main():
    lock = json.loads((ROOT / "external.lock.json").read_text())
    for name, digest in lock["files"].items():
        assert sha256((ROOT / ".external/upstream" / name).read_bytes()).hexdigest() == digest, name
    folder = ROOT / "data/final_30seeds"
    rows = load_results(folder / "results.csv")
    assert len(rows) == 1920
    keys = {(r["scenario"], int(r["n"]), int(r["seed"])) for r in rows}
    assert keys == {(s, n, seed) for s in ("normal", "peak")
                    for n in (2, 4, 6, 8, 10, 20, 30, 50) for seed in range(30)}
    cases = {}
    for key in sorted(keys):
        scenario, n, seed = key
        case = json.loads((folder / "inputs" / f"{scenario}_n{n}_seed{seed}.json").read_text())
        assert case == generate_instance(n, seed, scenario), key
        cases[key] = case
    results = {}
    typed = []
    rescored = 0
    for row in rows:
        key = (row["scenario"], int(row["n"]), int(row["seed"]))
        case = cases[key]
        assert row["step"] == "tick"
        assert int(row["candidate_count"]) == 3 ** key[1]
        if row["status"] == "skipped":
            assert row["algorithm"] == "exhaustive" and key[1] > 10
            assert row["skip_reason"] == "assignment_limit"
            assert row["runtime_sec"] == row["avg_wait"] == row["optimality_gap"] == ""
        else:
            assert row["status"] == "ok"
            assignment = json.loads(row["assignment"])
            assert len(assignment) == key[1] and all(type(a) is int and 0 <= a < 3 for a in assignment)
            scored = simulate(case["config"], case["elevators"], case["requests"], assignment, step="tick")
            assert math.isclose(scored["avg_wait"], float(row["avg_wait"]), abs_tol=1e-12)
            assert scored["max_wait"] == float(row["max_wait"])
            assert float(row["runtime_sec"]) > 0
            assert float(row["evaluation_sec"]) > 0
            rescored += 1
        results.setdefault(key, {})[row["algorithm"]] = row
        item = dict(row)
        item["n"], item["num_elevators"] = int(row["n"]), int(row["num_elevators"])
        for field in ("avg_wait", "max_wait", "runtime_sec", "optimality_gap"):
            item[field] = float(row[field]) if row[field] else None
        typed.append(item)
    better = equal = 0
    for key, group in results.items():
        assert set(group) == {"nearest_car", "ewt_greedy", "local_search", "exhaustive"}
        local, ewt = float(group["local_search"]["avg_wait"]), float(group["ewt_greedy"]["avg_wait"])
        assert local <= ewt
        better += local < ewt
        equal += local == ewt
        for row in group.values():
            if key[1] <= 10:
                optimum = float(group["exhaustive"]["avg_wait"])
                gap = float(row["avg_wait"]) - optimum
                assert gap >= -1e-12
                assert math.isclose(float(row["optimal_avg_wait"]), optimum, abs_tol=1e-12)
                assert math.isclose(float(row["absolute_gap"]), gap, abs_tol=1e-12)
                if optimum > 0:
                    assert math.isclose(float(row["optimality_gap"]), gap / optimum, abs_tol=1e-12)
                elif gap == 0:
                    assert float(row["optimality_gap"]) == 0
                else:
                    assert row["optimality_gap"] == "" and row["gap_status"] == "zero_optimum"
            else:
                assert row["optimal_avg_wait"] == row["absolute_gap"] == row["optimality_gap"] == ""
    assert rescored == 1740
    rebuilt = summarize(typed)
    archived = list(csv.DictReader((folder / "results_summary.csv").open()))
    assert len(rebuilt) == len(archived) == 64
    for a, b in zip(rebuilt, archived):
        for name, value in a.items():
            if value is None:
                assert b[name] == ""
            elif isinstance(value, (float, int)):
                assert math.isclose(value, float(b[name]), abs_tol=1e-12, rel_tol=1e-12), name
            else:
                assert value == b[name]
    output = ROOT / "analysis"
    output.mkdir(exist_ok=True)
    write_csv(output / "summary.csv", rebuilt, list(rebuilt[0]))
    figures = create_plots(folder / "results.csv", ROOT / "assets")
    report = {"verification_kind": "Re-scoring and data audit; no runtime remeasurement",
              "dependency_commit": lock["commit"], "inputs_regenerated": len(cases),
              "rows_checked": len(rows), "saved_assignments_rescored": rescored,
              "statuses": dict(Counter(r["status"] for r in rows)),
              "summary_groups_checked": len(rebuilt), "plots_generated": len(figures),
              "local_search_vs_ewt_avg_wait": {"better": better, "equal": equal, "worse": 0}}
    (output / "verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
