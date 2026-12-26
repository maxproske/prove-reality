"""Find both clocks by shape and colour before looking at RAM or the emulator."""
from pathlib import Path
import re
import sys

if not __debug__:
    raise SystemExit("enable assertions")
rom = Path(sys.argv[1]).read_bytes()
font = {rom[0x700+8*d:0x708+8*d][::-1]: c
        for d, c in enumerate("0123456789_??G") if c != "?"}
data = Path("dual.bin").read_bytes()
assert len(data) == 3 * (10290865 - 3550000 + 1)
bg = b"\x66"
dot = bg*3 + b"\0\0" + bg*3


def clocks():
    # Locate the first row of the 2 by 3 ball in the middle cell.
    for m in re.finditer(b"(?=" + dot + b")", data):
        start = m.start() - 5*228 - 16
        if start < 0 or data[m.start()+228:m.start()+236] != dot:
            continue
        rows = [data[k:k+40] for k in range(start, start+8*228, 228)]
        if any(len(r) != 40 or set(r) != {0, 102} or
               r[16:24] != (dot if y >= 5 else bg*8) for y, r in enumerate(rows)):
            continue

        def glyph(x):
            bits = bytes(sum((r[x+i] == 0) << (7-i) for i in range(8)) for r in rows)
            return font.get(bits, "?")

        text = glyph(0) + glyph(8) + "." + glyph(24) + glyph(32)
        if "?" not in text:
            yield start, text


hits = list(clocks())
assert len(hits) == 666
# Measure the phase against the TIA blanking output on every row.
# In this capture the first glyph starts 83 clocks from the leading edge.
for start, _ in hits:
    for y in range(8):
        i = start + 228*y
        assert data[i-84] < 128 and data[i-83:i-15] == b"\x80"*68 and data[i-15] < 128
states = [r for r in map(str.split, Path("events").read_text().splitlines()) if r[0] == "frame"]
assert [int(r[1]) for r in states] == list(range(176, 509))
total = 0
for n, row in enumerate(states):
    p = int(row[1])
    ref = Path(f"frames/{p}.bin").read_bytes()
    assert len(ref) == 228*262
    (first, a), (second, b) = hits[2*n:2*n+2]
    assert first == hits[0][0] + n*228*262 and second == first + 97*228
    # Gopher's left digit starts at visible column 15 on line 110.
    base = first - 15

    def matches(x, y):
        return data[base + (y-110)*228 + x] & 127 == ref[228*y+68+x] >> 1

    for y, text, stored in [(110, a, row[5]), (207, b, row[13])]:
        prefix = "G" if stored[:2] == "00" else "_"
        assert text == prefix + stored[1] + "." + stored[2:4], (p, text, stored)
        for j in range(y, y+8):
            for i in range(15, 55):
                assert matches(i, j) and ref[228*j+68+i] & 1, (p, i, j)
    bad = sum(not matches(i, j) for j in range(34, 226) for i in range(160))
    total += bad
    off, dist, dq = map(int, row[7:12:2])
    assert not dq and (off != 0) == (dist >= 0x6100) == (p == 508)
    if p < 178 or p >= 504:
        print(p, a, b, "distance", dist, "outside differences", bad)
print(len(hits)*320, "clock samples matched,", total, "differences elsewhere")
