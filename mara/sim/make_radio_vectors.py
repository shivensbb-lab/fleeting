#!/usr/bin/env python3
"""Shared test vectors for MaraRadioLines.h (weighted pick, breach -> trigger) against radio_lines.py."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import radio_lines as r  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "unreal", "Tests", "mara_radio_vectors.csv")


def main():
    rng = random.Random(77)
    lines = [f"B,{b},{t}" for b, t in sorted(r.BREACH_TRIGGER.items())]
    for _ in range(600):
        n = rng.randint(0, 6)
        w = [rng.choice([0.0, 0.5, 1.0, rng.uniform(0, 3)]) for _ in range(n)]
        roll = rng.choice([0.0, 0.999999, 1.0, rng.random()])
        lines.append(f"P,{roll!r},{r.pick_index(w, roll)}," + ":".join(repr(x) for x in w))
    with open(OUT, "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {len(lines)} radio vectors")


if __name__ == "__main__":
    main()
