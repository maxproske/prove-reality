"""Check the two replay reports against the finite set in RayDates."""

import argparse
import csv
import hashlib
import re
from pathlib import Path

from strikes import TARGET, events

ROOT = Path(__file__).resolve().parents[1]
COLUMNS = ["address", "bit", "picture", "result", "end", "player", "before", "after"]
# Include every step count. Regenerate with strikes.py and the pinned tape.
DIGEST = {
    "time": "ccac68dd6b5281784b012269b99708dc8b4999a3818acab0679d4be7404e8206",
    "bits": "1e0433bae2e1149f8ffaea2a5e06dcb2a4f88077eb13ecb5b5025d4ff639277a",
}


def intervals(text):
    """Read only the supported chain of inclusive append operations."""
    data = text.split("dates =\n", 1)[1].split("\npub hits", 1)[0].strip().splitlines()
    last, previous = -1, "empty"
    slots = set()
    for i, line in enumerate(data[:-1], 1):
        match = re.fullmatch(
            rf"let w{i} = append {previous} (\d+) (\d+)(?: \(omega only tt\)){{3}} in",
            line.strip(),
        )
        if not match:
            raise ValueError(f"unrecognized interval {i}")
        a, b = map(int, match.groups())
        if not last < a <= b < 1620:
            raise ValueError("overlap or out of range")
        slots.update(range(a, b + 1))
        last, previous = b, f"w{i}"
    if data[-1].strip() != previous or len(data) != 25 or len(slots) != 345:
        raise ValueError("wrong set of tickets")
    return slots


def audit(batch, path, times):
    rows = list(csv.reader(path.read_text().splitlines()))
    if not rows or rows[0] != COLUMNS:
        raise ValueError("missing header")
    accepted = 0
    for (a, bit, f), row in zip(events(batch), rows[1:], strict=True):
        if row[:3] != [f"{a:02X}", str(bit), str(f)]:
            raise ValueError(f"unexpected coordinates at picture {f}")
        if (a, bit) != TARGET[:2] or f not in times:
            if row[3:] != ["miss", "", "", "", ""]:
                raise ValueError(f"expected a miss at {a:02X} bit {bit} picture {f}")
            continue
        if len(row) != 8 or row[3:6] != ["proved", "1610", "1"]:
            raise ValueError(f"missing proof for picture {f}")
        if (a, bit, f) == TARGET and row[6:] != ["5839841", "882141"]:
            raise ValueError("wrong witness for picture 1400")
        accepted += 1
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST[batch]:
        raise ValueError(f"changed {batch} report")
    return accepted


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bits", type=Path)
    parser.add_argument("time", type=Path)
    args = parser.parse_args()
    times = intervals((ROOT / "hardware/RayDates.antt").read_text())
    sites = audit("bits", args.bits, times)
    count = audit("time", args.time, times)
    print(f"{sites} bit at picture 1400 and {count} pictures for that bit matched the checked ranges")


if __name__ == "__main__":
    main()
