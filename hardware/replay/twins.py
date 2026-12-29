"""Compare two local switch replays and their independent emulator films."""

import argparse
from pathlib import Path

WIDTH = 228
PERIOD = 262 * WIDTH
# Fixed phase in dual.bin, established by the ball and BL in compare.py.
FIRST_FRAME = 329417
SCORE = 110 * WIDTH + 83
END = 3 * (10290865 - 3550000 + 1)


def changes(a, b):
    if len(a) != PERIOD or len(b) != PERIOD:
        raise ValueError("incomplete picture")
    return {i for i, (x, y) in enumerate(zip(a, b)) if x != y}


def read(directory):
    data = (directory / "dual.bin").read_bytes()
    if len(data) != END:
        raise ValueError("unexpected capture length")
    rows = [r.split() for r in (directory / "events").read_text().splitlines() if r.startswith("frame ")]
    if [int(r[1]) for r in rows] != list(range(176, 509)):
        raise ValueError("missing frame marker")
    return data, rows


def extended(picture, a, b, left, right):
    """How many columns does it take to tell these recordings apart?"""
    changed = []
    for x in range(72):
        for y in range(8):
            i = SCORE + y * WIDTH + x
            for data, ref in ((a, left), (b, right)):
                if not ref[i] & 1 or data[i] != ref[i] >> 1:
                    raise ValueError(f"indicator mismatch at {picture}, offset {x}, row {y}")
            if a[i] != b[i]:
                changed.append((x, y))
    if len(changed) != 39 or changed[0] != (64, 1) or sum(x == 64 for x, _ in changed) != 6:
        raise ValueError(f"unexpected first distinguishing column at {picture}")
    sample = SCORE + WIDTH + 64
    if a[sample] == 0 or b[sample] != 0:
        raise ValueError(f"wrong polarity at {picture}")
    print(f"{picture}: first 64 columns match, column 65 differs on six rows")


def compare(intact, upset):
    if (intact / "keys").read_bytes() != (upset / "keys").read_bytes():
        raise ValueError("different controls")
    a, normal = read(intact)
    b, broken = read(upset)
    bands = [{SCORE + (97*lane + y)*WIDTH + i for y in range(8) for i in range(40)}
             for lane in range(2)]
    relevant = {(506, 0): 22, (507, 0): 22, (508, 0): 21}
    affected = []
    total = 0
    for n, (old, new) in enumerate(zip(normal, broken)):
        p = 176 + n
        k = FIRST_FRAME + n * PERIOD
        first, second = a[k:k+PERIOD], b[k:k+PERIOD]
        delta = changes(first, second)
        path = f"frames/{p:03d}.bin"
        left, right = (intact / path).read_bytes(), (upset / path).read_bytes()
        ref = changes(left, right)
        if ref != delta:
            raise ValueError(f"changed locations differ across simulators at {p}")
        if delta:
            affected.append(p)
        total += len(delta)
        for player, crop in enumerate(bands):
            if len(delta & crop) != relevant.get((p, player), 0):
                raise ValueError(f"unexpected score difference at {p}, lane {player}")
        if old[12:] != new[12:]:
            raise ValueError(f"other car changed at {p}")
        if p in (504, 505):
            if len(delta) != 351:
                raise ValueError(f"unexpected difference count at {p}")
            if old[5:12:2] != ["055110", "0", "24424", "0"] or new[5:12:2] != ["055110", "1", "24936", "0"]:
                raise ValueError(f"missing running/stopped pair at {p}")
            if old[13] != ("054776" if p == 504 else "055110"):
                raise ValueError(f"wrong second clock at {p}")
            print(f"{p}: both clocks match, {len(delta)} differences elsewhere")
            extended(p, first, second, left, right)
    if affected != list(range(296, 509)) or total != 69264:
        raise ValueError("unexpected picture changes")
    print(f"{len(affected)} changed frames, {total} different samples, {sum(relevant.values())} in scores")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("intact", type=Path)
    parser.add_argument("upset", type=Path)
    args = parser.parse_args()
    compare(args.intact, args.upset)
