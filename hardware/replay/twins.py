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
        delta = changes(a[k:k+PERIOD], b[k:k+PERIOD])
        path = f"frames/{p:03d}.bin"
        ref = changes((intact / path).read_bytes(), (upset / path).read_bytes())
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
            print(f"{p}: both clocks match, {len(delta)} differences elsewhere")
    if affected != list(range(296, 509)) or total != 69264:
        raise ValueError("unexpected picture changes")
    print(f"{len(affected)} changed frames, {total} different samples, {sum(relevant.values())} in scores")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("intact", type=Path)
    parser.add_argument("upset", type=Path)
    args = parser.parse_args()
    compare(args.intact, args.upset)
