"""Measure edits to a finished clock. Keep the unaltered replay separate from the mask."""

import argparse
from dataclasses import dataclass
from fractions import Fraction
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile

from optics import bundle, fixed, lamps, prism, quantize
from photograph import ACCEPTED, ORIGINAL, clock, encode
from twins import PERIOD, SCORE, WIDTH

HERE = Path(__file__).resolve().parent
GOPHER = "b0ed48a385d1148fb77b982c275ddb648f63a86e"


@dataclass(frozen=True)
class Finish:
    crossing: int
    stored: str
    distance: int
    removed: int
    added: int
    upset: bool = False
    first: int = 490
    last: int = 700


def mask(rom, hundredths):
    digits = list(map(int, f"{hundredths:04d}"))
    if not digits[0]:
        digits[0] = 10  # blank tens
    return bytes(clock(rom, digits))


def edits(source, target):
    return tuple(k for k, (a, b) in enumerate(zip(source, target, strict=True)) if a != b)


def settled(directory, events, expected, finish):
    # Pass n records the picture leading into loop visit n, and RAM on arrival.
    # Only the *next* picture was drawn entirely after the crossing.
    if not finish.first < finish.crossing < finish.last:
        raise ValueError("need both running and settled pictures")
    if len(expected) != 320:
        raise ValueError("incomplete expected strip")
    rows = [line.split() for line in events.splitlines()]
    if [int(r[0]) for r in rows] != list(range(finish.first, finish.last+1)):
        raise ValueError("missing loop boundary")
    for n, stored, stopped, position, dq, countdown in rows:
        p = int(n)
        if dq != "0" or countdown != "0":
            raise ValueError(f"disqualification or countdown at {p}")
        if p < finish.crossing:
            if stopped != "0" or int(position) >= 24832:
                raise ValueError(f"expected a running car at {p}")
            continue
        if (stored, stopped, int(position)) != (finish.stored, "1", finish.distance) or int(position) < 24832:
            raise ValueError(f"unstable finish at {p}")
        if p == finish.crossing:
            continue
        frame = (directory / f"{p:03d}.bin").read_bytes()
        if len(frame) != PERIOD:
            raise ValueError(f"incomplete picture at {p}")
        # Reference output sets bit zero on visible samples. Ink is dark here.
        strip = bytes(frame[SCORE + y*WIDTH + x] for y in range(8) for x in range(40))
        if strip != bytes(1 if bit else 205 for bit in expected):
            raise ValueError(f"wrong settled picture at {p}")
        yield bytes(v >> 1 for v in strip)


def replay(tmp, tape, args, rom, finish):
    keys = tmp / "keys"
    keys.write_bytes(tape)
    frames_dir = tmp / finish.stored
    frames_dir.mkdir()
    cmd = [tmp / "reference", args.rom.resolve(), keys, frames_dir, "--settled"]
    if finish.upset:
        cmd.append("--upset")
    run = subprocess.run(cmd, cwd=tmp, text=True, stdout=subprocess.PIPE, check=True)
    if finish.stored == "056112" and "508 055778 0 24824 0 0" not in run.stdout.splitlines():
        raise ValueError("expected to be eight units short at 5.57")
    source = int(finish.stored[:4])
    original, target = mask(rom, source), mask(rom, 551)
    diff = edits(original, target)
    if (sum(original[k] for k in diff), sum(target[k] for k in diff)) != (finish.removed, finish.added):
        raise ValueError("wrong removal or addition count")
    frames = list(settled(frames_dir, run.stdout, original, finish))
    if len(frames) != 700-finish.crossing or len(set(frames)) != 1:
        raise ValueError("missing or inconsistent settled clock")

    def read(strip):
        result = subprocess.run([*args.command, "photo"], input=encode([*rom, *strip]), text=True,
                                stdout=subprocess.PIPE, check=True, timeout=30)
        return result.stdout.splitlines()

    # Every strip is identical. Send one copy and its hypothetical edit to the reader.
    before = frames[0]
    label = f"{source//100}.{source%100:02}"
    if read(before) != [f"clock {label}", ACCEPTED]:
        raise ValueError("original failed the full reader")
    print(f"{label} at {finish.distance}, pictures {finish.crossing+1}–700 ({len(frames)} identical clocks).")
    if finish.upset:
        print("Injected RAM fault. The unedited display reads 5.51.")
        return
    if source == 557:
        for size in (21, 30, 31):
            glass = bundle(original, target, size)
            for gain in (Fraction(1), Fraction(101, 100)):
                light = [gain*x for x in lamps(before)]
                out = glass.route(light)
                loss = sum(light) - sum(out)
                expected = Fraction(5, 48)*sum(light[k] for k in glass.donors) if size == 21 else 0
                if loss != expected or max(out) > max(light) or len(edits(light, out)) != size:
                    raise ValueError("wrong light balance, peak or footprint")
                if size == 30 and gain > 1:
                    if fixed(out, 614_000_000) == target:
                        raise ValueError("expected the 30-site device to miss at the low threshold")
                    continue
                if any(fixed(out, t) != target for t in (614_000_000, 646_000_000)):
                    raise ValueError("bundle failed the fixed reader")
                if read(quantize(out)) != ["clock 5.51", ACCEPTED]:
                    raise ValueError("bundle failed the calibrated reader")
            print(f"{size} sites. Both readers pass at nominal brightness.")
        print("At 1% more light, 21 and 31 still pass. 30 misses at the low threshold.")
    if source == 561:
        light = lamps(before)
        routed = prism(light, digit=3)
        if sum(light) != sum(routed) or edits(light, routed) != diff:
            raise ValueError("expected a redistribution at exactly the nine different sites")
        for weight in (Fraction(251, 1000), Fraction(48, 100), Fraction(1, 2)):
            routed = prism(light, digit=3, a=weight, b=weight)
            if any(fixed(routed, t) != target for t in (614_000_000, 646_000_000)):
                raise ValueError("digit relay failed the fixed reader")
            if weight >= Fraction(48, 100) and read(quantize(routed)) != ["clock 5.51", ACCEPTED]:
                raise ValueError("digit relay failed the calibrated reader")
        print("The same three groups at the tenths digit suffice for the stopped 5.61.")
    after = bytearray(before)
    for k in diff:
        after[k] = 102 - before[k]
    if read(after) != ["clock 5.51", ACCEPTED]:
        raise ValueError("edited mask failed the full reader")
    for k in diff:
        incomplete = after.copy()
        incomplete[k] = before[k]
        verdict = read(incomplete)
        if not verdict or not verdict[0].startswith("photo refused."):
            raise ValueError(f"omitting change {k} should fail")
    print(f"Mask cost for 5.51. Remove {finish.removed}, add {finish.added}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, required=True)
    parser.add_argument("--gopher", type=Path, required=True)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.command[:1] == ["--"]:
        args.command = args.command[1:]
    if not args.command:
        parser.error("supply the dragster binary after --")
    rom = args.rom.read_bytes()
    if hashlib.sha256(rom).hexdigest() != ORIGINAL:
        parser.error("expected the original NTSC cartridge")
    target = mask(rom, 551)
    nearest = [(n, cost) for n in range(557, 10000)
               if (cost := len(edits(mask(rom, n), target))) <= 9]
    if nearest != [(561, 9), (651, 9)]:
        raise ValueError(f"unexpected neighbours {nearest}")
    print("9,443 candidate readings. Only 5.61 and 6.51 are within nine changes, both exactly nine.")
    if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=args.gopher,
                               text=True).strip() != GOPHER:
        parser.error("wrong Gopher2600 revision")
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder).resolve()
        subprocess.run(["go", "build", "-o", tmp / "reference", HERE / "reference.go"],
                       cwd=args.gopher, env=dict(os.environ, CGO_ENABLED="0"), check=True)
        export = tmp / "inputs.sh"
        export.write_text("#!/bin/sh\ntail -n 508\n")
        export.chmod(0o700)
        tape = subprocess.check_output(["bash", HERE.parents[1] / "tools/timing.sh", args.rom, export])
        replay(tmp, tape, args, rom, Finish(507, "055778", 24929, 9, 12))
        replay(tmp, tape, args, rom, Finish(503, "055110", 24936, 0, 0, upset=True))
        keys = tape.splitlines(keepends=True)
        if keys[451] != b"2\n":
            raise ValueError("expected left at 451")
        keys[451] = b"0\n"
        replay(tmp, b"".join(keys), args, rom, Finish(509, "056112", 25071, 6, 3))


if __name__ == "__main__":
    main()
