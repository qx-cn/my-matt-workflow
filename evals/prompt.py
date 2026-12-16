"""Emit one task, never its grading metadata. Run on the evaluator's side."""

import argparse
import json
from pathlib import Path


def prompt(bank: Path, case_id: str) -> str:
    cases = json.loads(bank.read_text(encoding="utf-8"))
    matches = [case["prompt"] for case in cases if case["id"] == case_id]
    if len(matches) != 1 or not isinstance(matches[0], str) or not matches[0].strip():
        raise ValueError(f"expected one nonempty prompt for {case_id!r}")
    return matches[0]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bank", type=Path)
    parser.add_argument("case_id")
    args = parser.parse_args()
    try:
        print(prompt(args.bank, args.case_id))
    except ValueError as exc:
        parser.error(str(exc))
