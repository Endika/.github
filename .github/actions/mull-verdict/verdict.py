"""Fail when any Mull mutant survives.

A source linked into several test binaries gets one report per binary; a mutant
counts as killed if any of them kills it.
"""

import json
import os
import sys

RANK = {"Killed": 3, "Timeout": 2, "Survived": 1, "NoCoverage": 0}
ALIVE = ("Survived", "NoCoverage")


def best_status(report_paths):
    root = os.getcwd() + "/"
    best = {}
    for path in report_paths:
        with open(path) as fh:
            files = json.load(fh)["files"]
        for name, data in files.items():
            for m in data["mutants"]:
                start = m["location"]["start"]
                key = (name.removeprefix(root), start["line"], start["column"], m["mutatorName"], m.get("replacement"))
                if key not in best or RANK.get(m["status"], 0) > RANK.get(best[key], 0):
                    best[key] = m["status"]
    return best


def main(report_paths):
    if not report_paths:
        print("::error::no Mull reports found")
        return 1
    best = best_status(report_paths)
    alive = sorted(k for k, status in best.items() if status in ALIVE)
    for file, line, col, mutator, replacement in alive:
        print(f"::error file={file},line={line},col={col}::{mutator} survives ({replacement})")
    print(f"{len(best)} mutants, {len(alive)} alive")
    return 1 if alive else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
