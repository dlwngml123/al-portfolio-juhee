"""Check the locally included A/B source files against their original hashes.

This command verifies provenance without downloading or modifying any code.
"""
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    lock = json.loads((ROOT / "team_sources.lock.json").read_text())
    for name, expected in lock["files"].items():
        actual = sha256((ROOT / name).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"Original team source has changed: {name}")
    print(f"Verified {len(lock['files'])} attributed team source files at {lock['commit']}")


if __name__ == "__main__":
    main()
