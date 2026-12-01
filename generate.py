"""arithchain dataset generator — standalone release copy.

Reproduces data/search.jsonl and data/test_v2.jsonl byte-for-byte.
Extracted from MASQ's scripts/build_datasets.py (arithchain section, v1.1).

Splits are drawn from disjoint fixed seeds, so the dataset is fully
deterministic: rerunning this script regenerates the shipped files
exactly. Use --check to verify without writing.
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"

SEARCH_SEED, SEARCH_N = 11_000, 200
TEST_V2_SEED, TEST_V2_N = 31_000, 100


def make_row(rng: random.Random, idx: int, tag: str, length: int) -> dict:
    """A length-L arithmetic chain: start with x, apply L operations."""
    value = rng.randint(2, 30)
    steps = [f"Start with the number {value}."]
    for step in range(length):
        op = rng.choice(["add", "sub", "mul"])
        operand = rng.randint(2, 19) if op != "mul" else rng.randint(2, 9)
        if op == "add":
            steps.append(f"Step {step + 1}: add {operand}.")
            value += operand
        elif op == "sub":
            steps.append(f"Step {step + 1}: subtract {operand}.")
            value -= operand
        else:
            steps.append(f"Step {step + 1}: multiply by {operand}.")
            value *= operand
    steps.append("What is the final number?")
    return {
        "id": f"arithchain-{tag}-{idx}",
        "prompt": "\n".join(steps),
        "answer": str(value),
        "nature": "long-chain",
    }


def build(seed: int, n: int, tag: str) -> list[dict]:
    rng = random.Random(seed)
    return [make_row(rng, i, tag, length=8 + i % 7) for i in range(n)]


def serialize(rows: list[dict]) -> str:
    return "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--check",
        action="store_true",
        help="verify shipped files regenerate byte-for-byte (no writes)",
    )
    args = ap.parse_args()

    targets = {
        "search.jsonl": build(SEARCH_SEED, SEARCH_N, "search"),
        "test_v2.jsonl": build(TEST_V2_SEED, TEST_V2_N, "test_v2"),
    }
    ok = True
    for name, rows in targets.items():
        content = serialize(rows)
        path = DATA / name
        if args.check:
            actual = path.read_text() if path.exists() else ""
            match = actual == content
            ok &= match
            print(f"{'OK  ' if match else 'FAIL'} {name} ({len(rows)} rows)")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
            print(f"wrote {len(rows):4d} rows -> {path}")
    if args.check and not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
