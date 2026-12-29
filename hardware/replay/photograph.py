"""Exercise the verified photo reader with a local dump and optional dual capture.

Keep the cartridge and traces outside the checkout. Only aggregate counts
are printed. Samples from the capture use raw colour classes, not light.
"""

import argparse
import hashlib
from pathlib import Path
import re
import subprocess

ORIGINAL = "fa48295f4b171323363cae75d008713d52cd9d3d296863ca1edcfceec6d54abe"
PALETTES = [(156, 84), (108, 84), (120, 96), (84, 108), (96, 120)]
BANDS = {84: (80, 89), 96: (92, 101), 108: (103, 113), 120: (115, 125), 156: (150, 161)}
ACCEPTED = "all 320 positions match the supplied font and decimal point"
SHORT = "four samples per digit. Prefix the cartridge bytes to check all 320 positions."


def encode(values):
    return " ".join(map(str, values)) + "\n"


def clock(rom, digits):
    """Reference bits from the supplied cartridge, in scan order."""
    for y in range(8):
        for d in (digits[0], digits[1], None, digits[2], digits[3]):
            for i in range(8):
                if d is None:
                    yield int(y >= 5 and i in (3, 4))
                else:
                    yield rom[0x700 + 8*d + 7-y] >> (7-i) & 1


def capture(directory):
    """Locate the score by the ball and blanking, then read the event labels."""
    data = (directory / "dual.bin").read_bytes()
    dot = b"\x66"*3 + b"\0\0" + b"\x66"*3
    starts = []
    for m in re.finditer(b"(?=" + dot + b")", data):
        t = m.start() - 5*228 - 16
        if t < 84 or t + 7*228 + 40 > len(data):
            continue
        if all(data[k-83:k-15] == b"\x80"*68 and data[k-84] < 128 and data[k-15] < 128
               and data[k+16:k+24] == (dot if y >= 5 else b"\x66"*8)
               for y in range(8) for k in [t + 228*y]):
            starts.append(t)
    events = [row for row in map(str.split, (directory / "events").read_text().splitlines())
              if row[:1] == ["frame"]]
    assert len(starts) == 2*len(events) == 666
    assert [int(row[1]) for row in events] == list(range(176, 509))
    for k, t in enumerate(starts):
        assert t == starts[0] + 228*(262*(k//2) + 97*(k%2))
        row = events[k//2]
        text = row[5 if k % 2 == 0 else 13]
        if text.startswith("00"):  # GO uses another glyph
            continue
        values = [data[t + y*228 + i] for y in range(8) for i in range(40)]
        assert set(values) == {0, 102}
        yield values, f"{int(text[:2])}.{text[2:4]}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, required=True)
    parser.add_argument("--capture", type=Path, help="directory with dual.bin and events")
    parser.add_argument("--flips", action="store_true", help="try changing each position in turn")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    opt = parser.parse_args()
    cmd = opt.command[1:] if opt.command[:1] == ["--"] else opt.command
    if not cmd:
        parser.error("supply the dragster command after --")
    rom = opt.rom.read_bytes()
    if hashlib.sha256(rom).hexdigest() != ORIGINAL:
        parser.error("expected the original NTSC cartridge")
    prefix = encode(rom)
    runs = 0

    def check(label, payload, expected=None):
        nonlocal runs
        result = subprocess.run([*cmd, "photo"], input=payload, text=True, capture_output=True,
                                check=True, timeout=30)
        runs += 1
        if expected is None:
            ok = result.stdout.startswith("photo refused.") and "clock " not in result.stdout
        else:
            ok = result.stdout.splitlines() == expected
        if not ok:
            raise AssertionError(f"{label} gave unexpected output {result.stdout[:200]!r}")

    bits = list(clock(rom, (10, 5, 5, 7)))
    for palette in PALETTES:
        for high in (0, 1):
            # Put both references at one end of their bands and all
            # other samples at the opposite end. Include a black offset.
            v = [1000 + (BANDS[palette[b]][high if k in (16, 219) else 1-high] - 52)**2
                 for k, b in enumerate(bits)]
            check(("extreme", palette, high), prefix + encode(v), ["clock 5.57", ACCEPTED])
    v = [65535*b for b in bits]
    check("no cartridge", encode(v), ["clock 5.57", SHORT])
    check("all positions", prefix + encode(v), ["clock 5.57", ACCEPTED])
    check("live", prefix + encode(clock(rom, (10, 5, 5, 1))), ["clock 5.51", ACCEPTED])
    check("tens", prefix + encode(clock(rom, (2, 5, 5, 1))), ["clock 25.51", ACCEPTED])
    bad = v.copy()
    bad[74] = 65535 - bad[74]
    check("one signature bit", encode(bad), ["clock 5.51", SHORT])
    check("one bit with font", prefix + encode(bad),
          ["photo refused. Four samples suggest 5.51 but the full image disagrees."])
    for i, sample in enumerate(["", encode(v[1:]), encode(v+[0]), encode([10]*320),
                                encode([65536]+v[1:]), "-"+encode(v), "0.0 "+encode(v[1:]),
                                "x"+encode(v), encode([256]+list(rom[1:])+v),
                                encode([0]*2049+v), "9"*80+" "+encode(v[1:])]):
        check(("bad input", i), sample)
    print(runs, "reader checks passed", flush=True)
    if opt.flips:
        for k in range(320):
            changed = v.copy()
            changed[k] = 65535 - changed[k]
            check(("single error", k), prefix + encode(changed))
        print("all 320 single-position changes refused", flush=True)
    if opt.capture:
        count = 0
        for sample, text in capture(opt.capture):
            check(("film", count), prefix + encode(sample), [f"clock {text}", ACCEPTED])
            count += 1
        assert count == 549
        print(count, "non-GO clock strips matched all positions", flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main()
