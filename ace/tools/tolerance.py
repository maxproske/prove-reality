"""Measures how far the flip and the port changes can move before the chain breaks, in Gopher2600.

  uv run --no-project python tools/tolerance.py RECORDING

RECORDING is what play.sh made (build/play.rec). Only its first 13.3 million cycles are used: the race,
the flip, the loader and the first 38 fields of video with sound. A variant passes when Gopher2600's hash over every
instruction (PC, registers, timer, bus, RAM) up to that cycle is the same as for the unchanged recording,
apart from the flip sweep, where the RAM differs for a few cycles by construction and the test is instead
that the player is entered at the same cycle with the same 128 bytes of RAM and the same hash afterwards."""
import subprocess, sys, os, re
from concurrent.futures import ThreadPoolExecutor

END = 13_300_000
src = [l.split() for l in open(sys.argv[1]) if int(l.split()[1]) < END]
flip = next(int(l[1]) for l in src if l[0] == "X")
os.makedirs("build/tol", exist_ok=True)

def run(name, lines, upto_entry=False):
    lines = sorted(lines, key=lambda l: int(l[1]))  # stable
    p = f"build/tol/{name}.rec"
    open(p, "w").write("".join(" ".join(l) + "\n" for l in lines))
    cmd = ["build/gref", "-rec", p, "-cycles", str(END)]
    if upto_entry:
        cmd += ["-stop-pc", "0x2584", "-ram", f"build/tol/{name}.ram"]
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    os.remove(p)
    end = re.search(r"end: cycle (\d+) PC=(\w+)", out)
    h = re.search(r"trace hash (\w+)", out)
    ram = open(f"build/tol/{name}.ram", "rb").read() if upto_entry and os.path.exists(f"build/tol/{name}.ram") else b""
    return (end.group(1), end.group(2), ram) if upto_entry else h.group(1)

def moved(kinds, d, after_only=True):
    return [[l[0], str(int(l[1]) + d)] + l[2:] if l[0] in kinds and (int(l[1]) > flip or not after_only) else l for l in src]

def span(ok):
    good = sorted(d for d, v in ok.items() if v)
    lo = hi = 0
    while lo - 1 in good: lo -= 1
    while hi + 1 in good: hi += 1
    return lo, hi

with ThreadPoolExecutor(8) as ex:
    ref_entry = run("ref_entry", src, True)
    ref_hash = run("ref", src)
    # every cycle near both ends of the window, every 16th in between
    ds = sorted(set(range(-440, -418)) | set(range(-418, -8, 16)) | set(range(-8, 12)))
    res = list(ex.map(lambda d: run(f"x{d}", moved("X", d, False), True), ds))
    ok = {d: r == ref_entry for d, r in zip(ds, res)}
    good = [d for d in ds if ok[d]]
    lo, hi = min(good), max(good)
    assert all(ok[d] for d in ds if lo <= d <= hi), "a flip inside the window failed"
    print(f"flip at cycle {flip}: the player is entered identically for flips from cycle {flip + lo} to {flip + hi} ({hi - lo + 1} cycles, {(hi - lo + 1) / 1.193182:.1f} microseconds)")
    print(f"  tested: {len(ds)} flip times from {ds[0]:+d} to {ds[-1]:+d}; every one outside that window fails")
    for label, kinds in (("joystick lines (A)", "A"), ("console switches (B)", "B"), ("both together", "AB")):
        ds = list(range(-4, 5)) if "A" in kinds else list(range(-30, 31))
        res = list(ex.map(lambda d: run(f"{kinds}{d}", moved(kinds, d)), ds))
        lo, hi = span({d: r == ref_hash for d, r in zip(ds, res)})
        print(f"{label} after the flip, all moved together: identical run for shifts of {lo:+d} to {hi:+d} cycles")
