"""Replay held controls on the timed board and Gopher2600 before measuring light."""

from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
import argparse
import hashlib
import os
import subprocess
import tempfile

from optics import fixed, glare, guide, lamps, prism, quantize, split
from photograph import ACCEPTED, ORIGINAL, encode
from settled import GOPHER, HERE, Finish, edits, mask, settled


@dataclass(frozen=True)
class Drive:
    turns: int
    stored: str
    distance: int
    changes: int
    # Each pair gives the first pass of a held level and its mask.
    edges: tuple

    @property
    def crossing(self):
        return 173 + 2*self.turns

    def controls(self):
        changes = dict(((8, 1), (17, 0), (40, 2), *self.edges))
        last = self.crossing + 120
        keys, level = [], 0
        for p in range(last+1):
            level = changes.get(p, level)
            keys.append(level)
        return bytes(keys)


PAIR = Drive(439, "146626", 24888, 0, ((179, 4), (195, 6), (205, 4), (253, 6), (255, 2), (1063, 0)))
SHORT = Drive(165, "055110", 24832, 0, PAIR.edges)
FAST = Drive(195, "065130", 25026, 9, (
    (189, 4), (209, 6), (215, 4), (239, 6), (245, 4), (289, 6), (295, 4), (489, 6), (491, 2), (575, 0),
))
LONG = (
    Drive(764, "255176", 24852, 25, ((215, 4), (225, 6), (231, 4), (257, 6), (259, 2), (1712, 0))),
    Drive(1662, "555108", 24836, 27, ((381, 4), (405, 6), (407, 2), (3508, 0))),
    Drive(2261, "755174", 24840, 20, ((547, 4), (563, 6), (565, 2), (4706, 0))),
)
DRIVES = (PAIR, SHORT, FAST, *LONG)
CHECKS = {"line": PAIR, "six": FAST, "twenty-five": LONG[0], "fifty-five": LONG[1],
          "seventy-five": LONG[2]}


def timed(cmd, rom):
    for name in ("glyphs", "prices", *CHECKS):
        payload = rom + (CHECKS[name].controls() if name in CHECKS else b"")
        out = subprocess.check_output([*cmd, name], input=encode(payload), text=True)
        if out.splitlines() != [f"{name}: proved"]:
            raise ValueError(f"{name} failed: {out.strip()}")
        print(out.strip(), flush=True)


def check_photo(args, rom, counts, label):
    text = encode([*rom, *counts])
    result = subprocess.run([*args.command, "photo"], input=text, text=True, check=True,
                            stdout=subprocess.PIPE, timeout=60)
    if result.stdout.splitlines() != [f"clock {label}", ACCEPTED]:
        raise ValueError(f"reader did not confirm {label}: {result.stdout.strip()}")


def capture(tmp, args, rom, drive):
    tape = PAIR.controls() if drive == SHORT else drive.controls()
    keys = tmp / "keys"
    keys.write_text("".join(f"{v}\n" for v in tape))
    directory = tmp / drive.stored
    directory.mkdir()
    cmd = [tmp / "reference", args.rom.resolve(), keys, directory, "--coast", "--settled"]
    if drive == SHORT:
        cmd.append("--line")
    events = subprocess.check_output(cmd, cwd=tmp, text=True)
    start = drive.crossing
    finish = Finish(start, drive.stored, drive.distance, drive.changes, 0,
                    upset=drive == SHORT, first=start-10, last=start+120)
    if int(drive.stored) != 334*drive.turns:
        raise ValueError("wrong hidden clock digits")
    if drive == SHORT and "502 054776 0 24772 0 0" not in events.splitlines():
        raise ValueError("expected to be 60 short and running before the crossing")
    source = int(drive.stored[:4])
    image = mask(rom, source)
    frames = list(settled(directory, events, image, finish))
    if len(frames) != 120 or len(set(frames)) != 1:
        raise ValueError("need 120 identical stopped redraws")
    label = f"{source//100}.{source%100:02}"
    # Equal inputs on every accepted redraw give equal light in this stationary fixture.
    light = lamps(frames[0])
    check_photo(args, rom, quantize(light), label)
    print(f"{label} stored {drive.stored}, position {drive.distance}, frames {start+1}–{start+120}.")
    if drive in LONG:
        target = mask(rom, 551)
        costs = edits(image, target)
        if len(costs) != drive.changes or any(target[k] for k in costs):
            raise ValueError("expected only erased ink")
        for sign in (-1, 0, 1):
            shift = Fraction(sign, 10)
            for peak in (21_000_000_000, 22_000_000_000):
                reflected = list(glare(light, peak, shift, -shift))
                for limit in (614_000_000, 646_000_000):
                    if fixed(reflected, limit) != target:
                        raise ValueError("reflection failed the fixed detector")
                check_photo(args, rom, quantize(reflected), "5.51")
        print(f"  One light. {len(costs)} changed decisions. Both readers confirm 5.51.")
        low, high = (38, 74) if drive.turns == 2261 else (45, 85)
        for percent in (low, high, 100):
            mixed = guide(light, Fraction(percent, 100))
            if any(fixed(mixed, t) != target for t in (614_000_000, 646_000_000)):
                raise ValueError("mixed leading cell failed")
            if percent >= high:
                check_photo(args, rom, quantize(mixed), "5.51")
            if percent == 100 and sum(mixed) != sum(light):
                raise ValueError("lost light at full throughput")
        print(f"  Unpatterned mixer. Fixed reader passes at {low}%, camera at {high}%.")
        if drive.turns == 2261:
            for weight in (Fraction(1, 4), Fraction(1, 2)):
                mixed = list(split(light, weight, weight))
                if fixed(mixed, 646_000_000) != target:
                    raise ValueError("quadrant relay failed")
            check_photo(args, rom, quantize(mixed), "5.51")
            print("  Passive relay. Fixed threshold passes at half throughput, both pass at full.")
    elif drive == FAST:
        converted = prism(light)
        if sum(converted) != sum(light) or len(edits(light, converted)) != drive.changes:
            raise ValueError("expected nine changed positions and conserved total")
        for weight in (Fraction(251, 1000), Fraction(48, 100), Fraction(1, 2)):
            routed = prism(light, a=weight, b=weight)
            for limit in (614_000_000, 646_000_000):
                if fixed(routed, limit) != mask(rom, 551):
                    raise ValueError("three-way relay failed")
            if weight >= Fraction(48, 100):
                check_photo(args, rom, quantize(routed), "5.51")
        print("  Three groups of three. No added light. Both readers confirm 5.51.")
    elif drive == SHORT:
        print("  Injected distance upset. Both screen and stored clock finish at 5.51.")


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
    if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=args.gopher, text=True).strip() != GOPHER:
        parser.error("wrong Gopher2600 revision")
    timed(args.command, rom)
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder).resolve()
        subprocess.run(["go", "build", "-o", tmp / "reference", HERE / "reference.go"],
                       cwd=args.gopher, env=dict(os.environ, CGO_ENABLED="0"), check=True)
        for drive in DRIVES:
            capture(tmp, args, rom, drive)


if __name__ == "__main__":
    main()
