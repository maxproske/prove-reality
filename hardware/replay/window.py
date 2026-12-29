"""Check the full interval of single events against the stopped clock.

The optional Gopher2600 pass reconstructs every count from reset and
also reads the next 120 pictures in every run. No trace supplies a
conclusion to Rattle. Its executable runs the machine again.
"""

import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile

from coast import PAIR, SHORT
from photograph import ORIGINAL, encode
from settled import GOPHER, HERE, Finish, mask, settled

VISITS = range(175, 503)
TABLE = HERE / "window.txt"


def rows(text):
    proposed = [tuple(map(int, row.split())) for row in text.splitlines()]
    if len(proposed) != len(VISITS):
        raise ValueError("expected 328 hints")
    for p, row in zip(VISITS, proposed, strict=True):
        if len(row) != 4 or row[0] != p or min(row[1:]) < 0:
            raise ValueError(f"missing or invalid hint at {p}")
        if row[1] + row[2] > 2_600_000 or row[3] > 6000:
            raise ValueError(f"too many instructions at {p}")
    return proposed


def packet(rom, proposed):
    counts = b"".join(n.to_bytes(3, "little") for row in proposed for n in row[1:])
    return rom + PAIR.controls() + counts


def measured(event, log):
    points = {}
    for line in log.splitlines():
        label, p, n = line.split()
        if label != "boundary" or int(p) in points:
            raise ValueError(f"unexpected counter at {event}")
        points[int(p)] = int(n)
    if list(points) != sorted({event, 502, 503, 623}) or points[623] - points[503] != 602398:
        raise ValueError(f"missing boundary or wrong stopped interval at {event}")
    return event, points[event], points[502] - points[event], points[503] - points[502]


def verify(rom_path, gopher, proposed):
    if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=gopher, text=True).strip() != GOPHER:
        raise ValueError("wrong Gopher2600 revision")
    expected = mask(rom_path.read_bytes(), 551)
    finish = Finish(503, SHORT.stored, SHORT.distance, 0, 0, upset=True, first=493, last=623)
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder).resolve()
        subprocess.run(["go", "build", "-o", tmp / "reference", HERE / "reference.go"],
                       cwd=gopher, env=dict(os.environ, CGO_ENABLED="0"), check=True)
        keys = tmp / "keys"
        keys.write_text("".join(f"{v}\n" for v in PAIR.controls()))
        checked = 0
        for row in proposed:
            p = row[0]
            # An absent frame must never be supplied by the previous run.
            with tempfile.TemporaryDirectory(dir=tmp) as out:
                cmd = [tmp / "reference", rom_path.resolve(), keys, out, "--settled", "--coast",
                       "--line", f"--event={p}"]
                run = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True, check=True)
                if measured(p, run.stderr) != row:
                    raise ValueError(f"counter mismatch at {p}")
                if "502 054776 0 24772 0 0" not in run.stdout.splitlines():
                    raise ValueError(f"wrong approach at {p}")
                seen = sum(1 for _ in settled(Path(out), run.stdout, expected, finish))
                if seen != 120:
                    raise ValueError(f"missing stopped picture at {p}")
                checked += seen
            if (p-174) % 32 == 0 or p == 502:
                print(f"Verified through visit {p}, {checked:,} stopped clocks.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, required=True)
    parser.add_argument("--gopher", type=Path, help="independently remeasure the counts and pictures")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    cmd = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not cmd and not args.gopher:
        parser.error("supply the dragster command after -- or specify --gopher")
    rom = args.rom.read_bytes()
    if hashlib.sha256(rom).hexdigest() != ORIGINAL:
        parser.error("expected the original NTSC cartridge")
    proposed = rows(TABLE.read_text())
    if args.gopher:
        verify(args.rom, args.gopher, proposed)
    if cmd:
        out = subprocess.check_output([*cmd, "window"], input=encode(packet(rom, proposed)), text=True)
        if out.splitlines() != ["window: proved"]:
            raise ValueError(f"window failed: {out.strip()}")
        print("All 328 starts reached the exact line. Each held for 602,398 instructions.")


if __name__ == "__main__":
    main()
