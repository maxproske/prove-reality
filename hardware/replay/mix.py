"""Check the aggregate mixer observations and the formal experiment's inputs."""

import argparse
from fractions import Fraction
from pathlib import Path
import re

SAMPLES = 61745842
BEGIN = 3659871
CROSS = 10270741
PERIODS = 6 * (CROSS - BEGIN)
SECOND = Fraction(44, 315_000_000)
RANGE = (Fraction(25_808_318, 1_000_000), Fraction(26_067_047, 1_000_000))
SUMMARY = f"mixer samples {SAMPLES} writes 256 256 both 11350417 changes 15614"


def measure(lines, proof):
    """Fail closed on changes to the two marks, half cycles or any bin."""
    for mark in (f"event 175 {BEGIN} 8d 01 00", f"event 507 {CROSS} ba 60 61", SUMMARY):
        if lines.count(mark) != 1:
            raise ValueError(f"expected exactly one {mark!r}")
    if lines.index(f"event 175 {BEGIN} 8d 01 00") >= lines.index(f"event 507 {CROSS} ba 60 61"):
        raise ValueError("backward clock marks")
    bins = {}
    for line in lines:
        if not line.startswith("mixer") or line == SUMMARY:
            continue
        match = re.fullmatch(r"mixer level ([0-9]+) intervals ([0-9]+)", line)
        if not match:
            raise ValueError("malformed meter output")
        level, count = map(int, match.groups())
        if level > 30 or level in bins or count == 0:
            raise ValueError("invalid or duplicate bin")
        bins[level] = count
    if sum(bins.values()) != PERIODS:
        raise ValueError("lost half-colour clocks")

    # Match the entire natural-number table, including its default case.
    entries = [f"  cond (eqb i {i}) {n} " for i, n in sorted(bins.items())]
    table = "bins i =\n" + "(\n".join(entries) + "0" + ")" * (len(entries) - 1) + "\n"
    if proof.count(table) != 1 or f"count (sample b start) {PERIODS} n ≡ bins n" not in proof:
        raise ValueError("different histogram in SoundFilm.antt")

    # Independent rational check of the two extremal power calculations.
    ideal = SECOND * 25 * sum(count * Fraction(n, 30 + n) for n, count in bins.items())
    minimum = ideal * Fraction(200, 201) ** 2
    if not RANGE[0] <= minimum <= ideal <= RANGE[1]:
        raise ValueError("mixer energy outside the claimed interval")
    return bins, minimum, ideal


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("events", type=Path)
    args = parser.parse_args()
    module = Path(__file__).resolve().parents[1] / "SoundFilm.antt"
    bins, low, high = measure(args.events.read_text().splitlines(), module.read_text())
    print(f"mixer: {len(bins)} levels, {PERIODS} half-colour periods, peak {max(bins)}")
    print(f"mixer: {float(low):.9f} to {float(high):.9f} mJ before outward rounding")


if __name__ == "__main__":
    main()
