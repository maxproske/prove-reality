"""Independent CPU and TIA switch replay of a held-control result.

Use a new directory for each drive. The emulator and the two-chip
simulation each boot the cartridge. They never consume each other's
RAM, TIA stores or television signal.
"""

import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys

from coast import CHECKS, PAIR, SHORT
from photograph import ORIGINAL
from settled import GOPHER, HERE, Finish, mask, settled
from twins import FIRST_FRAME, PERIOD, SCORE, WIDTH

DRIVES = {**CHECKS, "control": PAIR, "line": SHORT}
CPU = "09fc542877a84318291aa42dab143a3e2c3db974"
TIA = "af3bc453e253172503967ffb826377517b95a62a"

# Instruction counts in src/drives.rt, checked against real SYNC
# pulses from the switch run. Never used to drive either simulation.
LENGTHS = {
    "055110": (1516343, 1038467, 4999, 602398),
    "146626": (1516343, 3773864, 5003, 602876),
    "065130": (1516521, 1333992, 5006, 602390),
    "255176": (1516113, 7022457, 5001, 602878),
    "555108": (1515908, 15995643, 5009, 602872),
    "755174": (1515908, 21979315, 5003, 602876),
}

# The C trace puts BL_lowCtrl in bit 7. Gopher2600 sends ZeroBlack
# (0xff) during horizontal blanking. Visible colour codes have been
# shifted down by one in the C trace. reference.go sets bit zero.
COLOUR = bytes(2*x+1 for x in range(128)) + b"\xff" + bytes(127)
EXTENDED = (105, 123, 202, 220)


def check_revision(source, revision):
    def git(*cmd):
        return subprocess.check_output(["git", *cmd], cwd=source, text=True).strip()
    if git("rev-parse", "HEAD") != revision or git("status", "--porcelain", "--untracked-files=no"):
        raise ValueError(f"expected clean checkout at {revision}")


def switch_clock(data, p):
    start = FIRST_FRAME + (p-176)*PERIOD + SCORE
    rows = []
    for y in range(8):
        i = start + WIDTH*y
        if (i < 84 or i+40 > len(data) or data[i-84] >= 128 or data[i-15] >= 128
                or data[i-83:i-15] != b"\x80"*68):
            raise ValueError(f"missing horizontal blanking at {p} row {y}")
        rows.append(data[i:i+40])
    return b"".join(rows)


def visible(data, p, picture):
    """Compare the entire 160 by 192 crop, including all 32 blank positions."""
    origin = FIRST_FRAME + (p-176)*PERIOD
    if len(picture) != PERIOD or origin < 0 or origin + 226*WIDTH > len(data):
        raise ValueError("incomplete visible picture")
    for y in range(34, 226):
        k = y*WIDTH+68
        row = data[origin+k:origin+k+160]
        ref = picture[k:k+160]
        n = 8 if y in EXTENDED else 0
        if row[:n] != b"\x80"*n or max(row[n:]) >= 128:
            raise ValueError(f"unexpected blanking in picture {p}, row {y}")
        if row.translate(COLOUR) != ref:
            raise ValueError(f"visible picture mismatch at {p}, row {y}")


def counts(events, drive):
    top = [s.split() for s in events.splitlines() if s.startswith("top ")]
    start = drive.crossing
    if [int(row[1]) for row in top] != [295, *range(start-10, start+121)]:
        raise ValueError("missing or duplicate loop visit")
    if any(len(r) != 11 or r[7] != "ins" or r[9] != "tick" for r in top):
        raise ValueError("bad counter record")
    markers = [s.split() for s in events.splitlines() if s.startswith("line ")]
    if drive == SHORT:
        if top[0][2:7] != ["020374", "0", "2208", "0", "0"]:
            raise ValueError("wrong car before the distance change")
        if markers != [["line", "295", "tick", top[0][10], "distance", "18592"]]:
            raise ValueError("wrong intervention")
        if top[10][2:7] != ["054776", "0", "24772", "0", "0"]:
            raise ValueError("expected a running car exactly 60 units short")
    elif markers:
        raise ValueError("unexpected intervention")
    # The board in the theorem and the transistor simulator count
    # executed instructions. Neither counts the TIA wait cycles here.
    steps = [int(r[8]) for r in top]
    ticks = [int(r[10]) for r in top]
    if any(b <= a for seq in (steps, ticks) for a, b in zip(seq, seq[1:])):
        raise ValueError("counter went backwards")
    # A prefix benchmark can reach the right time on the clock. Require
    # the normal end of the run as well as a complete set of loop visits.
    end = events.splitlines()[-1].split()
    if (len(end) != 16 or end[:3] != ["total", str(ticks[-1]), "active"]
            or end[4] != "waits" or int(end[3]) + int(end[5]) != ticks[-1]
            or end[6:] != ["ins", str(steps[-1]), "frames", str(start+120),
                           "time", drive.stored, "distance", str(drive.distance), "dq", "0"]):
        raise ValueError("missing or inconsistent end of switch run")
    lengths = (steps[0], steps[10] - steps[0], steps[11] - steps[10], steps[-1] - steps[11])
    rows = [" ".join(r[1:7]) for r in top[1:]]
    return rows, lengths


def compare(path, rom, drive, reference):
    if "max iterations" in (path / "run.log").read_text():
        raise ValueError("switch model did not settle")
    events = (path / "events").read_text()
    reported, lengths = counts(events, drive)
    if lengths != LENGTHS[drive.stored]:
        raise ValueError(f"segment counts disagree with the timed board at {drive.stored}")
    if reported != reference.splitlines():
        raise ValueError("switch and emulator disagree at a loop entry")
    start = drive.crossing
    finish = Finish(start, drive.stored, drive.distance, drive.changes, 0, drive == SHORT,
                    start-10, start+120)
    expected = mask(rom, int(drive.stored[:4]))
    frames = settled(path / "frames", reference, expected, finish)
    # The score at VSYNC p is drawn after arrival at TOP p-1. Check
    # the complete first redraw and every subsequent one through TOP p.
    states = [s.split() for s in events.splitlines() if s.startswith("frame ")]
    if [int(r[1]) for r in states] != list(range(176, start+121)):
        raise ValueError("missing VSYNC")
    data = (path / "dual.bin").read_bytes()
    for p, ref in zip(range(start+1, start+121), frames, strict=True):
        if states[p-176][5:12:2] != [drive.stored, "1", str(drive.distance), "0"]:
            raise ValueError(f"wrong stopped car at VSYNC {p}")
        if switch_clock(data, p) != ref:
            raise ValueError(f"switch and emulator disagree on clock {p}")
        visible(data, p, (path / "frames" / f"{p:03d}.bin").read_bytes())
    print(f"{drive.stored} at {drive.distance}, pictures {start+1}–{start+120}. "
          f"38,400 clock and 3,686,400 visible samples matched. Segment lengths {lengths}.", flush=True)
    return lengths


def run(path, args, drive):
    path.mkdir()
    keys = path / "keys"
    tape = (PAIR if drive == SHORT else drive).controls()
    keys.write_text("".join(f"{v}\n" for v in tape))
    kind = "--line" if drive == SHORT else "--drive"
    with keys.open() as src, (path / "events").open("w") as out, (path / "run.log").open("w") as log:
        subprocess.run([path.parent / "link", args.rom, kind, str(len(tape))], cwd=path,
                       stdin=src, stdout=out, stderr=log, check=True)
    return compare_with_gopher(path, args.rom, drive, path.parent / "reference")


def compare_with_gopher(path, rom, drive, reference):
    (path / "frames").mkdir()
    command = [reference, rom, path / "keys", path / "frames", "--coast", "--settled"]
    if drive == SHORT:
        command.append("--line")
    rows = subprocess.check_output(command, cwd=path, text=True)
    (path / "reference.txt").write_text(rows)
    return compare(path, rom.read_bytes(), drive, rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("rom", "cpu", "tia", "gopher", "out"):
        parser.add_argument("--" + name, type=lambda s: Path(s).resolve(), required=True)
    parser.add_argument("--plain", action="store_true",
                        help="rerun every switch solve without the in-memory cache")
    parser.add_argument("drives", choices=sorted(DRIVES), nargs="+")
    args = parser.parse_args()
    if len(set(args.drives)) != len(args.drives):
        parser.error("duplicate drive")
    if hashlib.sha256(args.rom.read_bytes()).hexdigest() != ORIGINAL:
        parser.error("expected the original NTSC cartridge")
    check_revision(args.cpu, CPU)
    check_revision(args.tia, TIA)
    check_revision(args.gopher, GOPHER)
    folder = args.out
    folder.mkdir(parents=True)
    subprocess.run([sys.executable, "-B", HERE / "prepare.py", args.cpu, args.tia], cwd=folder, check=True)
    solver = "solver.c" if args.plain else HERE / "memo.c"
    flags = [] if args.plain else ["-flto"]
    subprocess.run(["cc", "-O3", *flags, "-Wno-macro-redefined", "-DREPLAY_MIX=0",
                    f"-I{args.cpu}", "-I.", solver, HERE / "link.c", "-o", "link"],
                   cwd=folder, check=True)
    subprocess.run(["go", "build", "-o", folder / "reference", HERE / "reference.go"],
                   cwd=args.gopher, env=dict(os.environ, CGO_ENABLED="0"), check=True)
    for name in args.drives:
        run(folder / name, args, DRIVES[name])


if __name__ == "__main__":
    main()
