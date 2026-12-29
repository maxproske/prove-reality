"""A separate optical stress test for BridgeReport. See ../BRIDGEVIEW.md.

Bound the effect of neighbouring spots on a stack of stopped pictures.
Optionally propagate local chip captures through a numerical Airy image
at upper transit and give the resulting decisions to the photo reader.
"""

import argparse
from fractions import Fraction
from functools import lru_cache
import hashlib
from math import exp, fsum, hypot, log, pi, sin
from pathlib import Path
import subprocess
import tempfile

from bridgeview import DIAMETER, MIDNIGHT, RANGE, YELLOW, bearing, of_date, project, site
from coast import check_photo
from held import DRIVES, compare, switch_clock, visible
from optics import lamps
from photograph import ORIGINAL
from settled import HERE, Finish, mask, settled


K = pi*DIAMETER/(YELLOW*RANGE)  # Airy argument per projected mm
WIDTH, HEIGHT = 1.2, .45
DX, DY = 100*189/35200, -100*21/1672000  # Travel during the gate in BeamWindow
GAIN = 8e-8
SCANS = 120
STRAY = 5
CUT = 14100


def energy_floor(x):
    """Lower bound on 1 - J0(x)^2 - J1(x)^2 for these small rational arguments."""
    if not 0 < x <= Fraction(235, 100):
        raise ValueError("outside series check")
    result = 1
    for n in (0, 1):
        term = partial = (x/2)**n
        for k in range(1, 10):
            term *= -x*x/(4*k*(k+n))
            partial += term
        # After k=1 the terms decrease. The last two partial sums bracket Jn.
        result -= max(partial**2, (partial-term)**2)
    return result


def budget():
    # A centred 0.6 by 0.4 mm rectangle fits around every emission.
    # All angles reach radius .2, half also reach .28 in the horizontal sectors.
    # Allow an extra 20 micrometres around the nominal moving point.
    if WIDTH/2 < .3 + hypot(DX, DY)/2 + .02 or HEIGHT/2 < .2 + abs(DY)/2 + .02:
        raise ValueError("detector clips a sector of the spot")
    if K*.2 < 1.68 or K*.28 < 2.35:
        raise ValueError("aperture is too small for the sector bounds")
    own = (energy_floor(Fraction(168, 100)) + energy_floor(Fraction(235, 100)))/2
    if own < Fraction(3, 5):
        raise ValueError("excess spill")
    # The other translated rectangles are disjoint, so together they
    # receive at most the remaining 40% of the normalized response.
    dark = SCANS*(GAIN*(.6*262e6 + .4*2764e6) + STRAY)
    bright = SCANS*GAIN*.6*2697e6
    if not dark < CUT < bright:
        raise ValueError("count intervals overlap the threshold")
    # Poisson Chernoff bounds at the least favourable means, union over sites.
    error = 320*max(exp(CUT-m + CUT*log(m/CUT)) for m in (dark, bright))
    return float(own), dark, bright, error


@lru_cache(maxsize=None)
def density(i):
    """Unit-integral Airy density at x = i/100. Integrate J1 by its angular formula."""
    if i == 0:
        return K*K/(4*pi)
    x = i/100
    n = 24 + int(x)
    sines = (sin(pi*(j+.5)/n) for j in range(n))
    j1 = fsum(s*sin(x*s) for s in sines)/n
    return K*K/pi*(j1/x)**2


def airy(radius):
    x = 100*K*radius
    i = int(x)
    return density(i) + (x-i)*(density(i+1)-density(i))


def nodes(count):
    """Composite four-point Gauss rule on [-1/2, 1/2]."""
    for k in range(count):
        for x, w in ((.8611363115940526, .3478548451374539), (.3399810435848563, .6521451548625461)):
            for sign in (-1, 1):
                yield (k + .5 + sign*x/2)/count - .5, w/(2*count)


def kernel(ray, steps=1):
    """Integrate over a detector rectangle and the moving beam, once per offset."""
    dx, dy = project(ray, DX, DY)
    rule = [(WIDTH*x - dx*t, HEIGHT*y - dy*t, WIDTH*HEIGHT*wx*wy*wt)
            for x, wx in nodes(3*steps) for y, wy in nodes(steps) for t, wt in nodes(2*steps)]
    weights = {}
    for row in range(8):
        for col in range(-39 if row else 0, 40):
            a, b = project(ray, *site(col, row))
            if (row or col) and abs(a) < WIDTH and abs(b) < HEIGHT:
                raise ValueError("overlapping detector rectangles")
            weight = fsum(w*airy(hypot(a+x, b+y)) for x, y, w in rule)
            weights[col, row] = weights[-col, -row] = weight
    if weights[0, 0] < .6 or fsum(weights.values()) > 1:
        raise ValueError("invalid point spread function")
    return weights


def image(weights, strip, background):
    """Expected counts in one scan, before shot noise."""
    points = [(i % 40, i//40, float(v)) for i, v in enumerate(lamps(strip))]
    return [GAIN*fsum(n*weights[x-u, y-v] for u, v, n in points) + background
            for x, y, _ in points]


def stopped(path, rom, drive):
    compare(path, rom, drive, (path / "reference.txt").read_text())
    data = (path / "dual.bin").read_bytes()
    first = drive.crossing + 1
    frames = {switch_clock(data, p) for p in range(first, first+SCANS)}
    if len(frames) != 1:
        raise ValueError("the clock moved during the exposure")
    return frames.pop()


def classic(folder, rom):
    """Run the 508 original inputs, release both controls and keep recording."""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        export = path / "inputs.sh"
        export.write_text("#!/bin/sh\ntail -n 508\n")
        export.chmod(0o700)
        tape = subprocess.check_output(["bash", HERE.parents[1] / "tools/timing.sh", rom, export])
        (path / "keys").write_bytes(tape)
        (path / "frames").mkdir()
        rows = subprocess.check_output([folder / "reference", rom, "keys", "frames", "--settled"],
                                       cwd=path, text=True)
        run = subprocess.run([folder / "link", rom, "--drive", "701"], cwd=path,
                             input=tape + b"0\n"*193, check=True, capture_output=True)
        return classic_frames(path, rom.read_bytes(), rows, run.stdout.decode(), run.stderr.decode())


def classic_frames(path, rom, rows, events, log):
    """Compare the running clocks and every complete redraw with the other machine."""
    if "max iterations" in log or not events.endswith("frames 700 time 055778 distance 24929 dq 0\n"):
        raise ValueError("incomplete switch run")
    states = [s.split() for s in events.splitlines() if s.startswith("frame ")]
    if [int(s[1]) for s in states] != list(range(176, 701)):
        raise ValueError("missing VSYNC")
    data = (path / "dual.bin").read_bytes()
    frames = path / "frames"
    finish = Finish(507, "055778", 24929, 9, 12)
    refs = list(settled(frames, rows, mask(rom, 557), finish))
    for p in range(504, 701):
        if p <= 505:
            expected = ["055110", "0", "24424", "0"]
        elif p <= 507:
            expected = ["055444", "0", "24677", "0"]
        else:
            expected = ["055778", "1", "24929", "0"]
        if states[p-176][5:12:2] != expected:
            raise ValueError(f"wrong race state at picture {p}")
        visible(data, p, (frames / f"{p}.bin").read_bytes())
        if p >= 508 and switch_clock(data, p) != refs[p-508]:
            raise ValueError(f"wrong settled strip at picture {p}")
    return [switch_clock(data, p) for p in (505, 506, 508)]


def reconstruct(args, rom, weights, strip, label):
    for background in (0, STRAY):
        means = image(weights, strip, background)
        decisions = bytes(0 if n < CUT/SCANS else 102 for n in means)
        if decisions != strip:
            raise ValueError("a reconstructed sample changed")
        check_photo(args, rom, decisions, label)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path)
    parser.add_argument("--captures", type=Path, help="output directory from held.py")
    parser.add_argument("--drive", choices=["classic", *sorted(DRIVES)], action="append",
                        help="classic runs the local link and reference binaries built by held.py")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    own, dark, bright, bound = budget()
    print(f"Own fraction floor {own:.5f} (rounded). With 60% retained, "
          f"dark ≤ {dark:.3f}, bright ≥ {bright:.3f}, stack error bound {bound:.4g} (rounded).")
    if not any((args.rom, args.captures, args.drive, args.command)):
        return
    if args.command[:1] == ["--"]:
        args.command = args.command[1:]
    if not (args.rom and args.captures and args.command):
        parser.error("supply --rom, --captures and the checker command after --")
    rom = args.rom.read_bytes()
    if hashlib.sha256(rom).hexdigest() != ORIGINAL:
        parser.error("expected the original NTSC cartridge")
    weights = kernel(bearing(0, of_date(MIDNIGHT)[1]), steps=2)
    print(f"Upper transit, moving spot. Own fraction {weights[0, 0]:.6f}.")
    for name in args.drive or ["line", "control"]:
        if name == "classic":
            strips = classic(args.captures.resolve(), args.rom.resolve())
            for label, strip in zip(("5.51", "5.54", "5.57"), strips, strict=True):
                reconstruct(args, rom, weights, strip, label)
            print("Classic at mean counts. Pictures 505 and 506 still racing at 5.51 and 5.54. "
                  "Only 5.57 qualifies. All 193 redraws (508–700) match.")
            continue
        drive = DRIVES[name]
        strip = stopped(args.captures / name, rom, drive)
        label = f"{int(drive.stored[:2])}.{drive.stored[2:4]}"
        reconstruct(args, rom, weights, strip, label)
        print(f"{name} recovered {label} on both backgrounds. All 320 positions agree.")


if __name__ == "__main__":
    main()
