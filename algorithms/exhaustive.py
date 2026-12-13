"""Offline exact benchmark: simulate all M**N assignments in tick mode.

Minimize average wait, then maximum wait, then the lexicographic assignment.
The runner applies feasibility limits; this function never prunes candidates.
Enumeration bookkeeping uses O(N) additional space, excluding simulator state.
"""
from __future__ import annotations

from itertools import product
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import algorithms  # Resolve the explicitly attributed external simulator.
from simulator import Simulator, simulate


def exhaustive(config, elevators, requests) -> list[int]:
    Simulator(config, elevators, requests, step="tick")
    best_key = None
    best_assignment = None
    for assignment in product(range(len(elevators)), repeat=len(requests)):
        result = simulate(config, elevators, requests, list(assignment), step="tick")
        key = (result["avg_wait"], result["max_wait"], assignment)
        if best_key is None or key < best_key:
            best_key, best_assignment = key, assignment
    return list(best_assignment)


algorithm = exhaustive


if __name__ == "__main__":
    config = {"num_floors": 20, "floor_time": 2, "stop_time": 5}
    elevators = [{"id": 0, "floor": 1}, {"id": 1, "floor": 10}, {"id": 2, "floor": 20}]
    requests = [
        {"id": 0, "time": 0, "origin": 5, "dest": 9},
        {"id": 1, "time": 3, "origin": 7, "dest": 2},
        {"id": 2, "time": 6, "origin": 15, "dest": 18},
    ]
    assignment = exhaustive(config, elevators, requests)
    print("assignment:", assignment)
    print(simulate(config, elevators, requests, assignment, step="tick"))
