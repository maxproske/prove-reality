"""Writes the video player that the loader puts at RAM $84 (49 bytes).

Each scanline it takes nine bytes from the left controller port (SWCHA): the three playfield bytes of
the left half, PF0 of the right half, a register number and a value (one write per line to any TIA or
RIOT register at $0200+X), PF1 and PF2 of the right half,
and a sound sample for the volume register of the first sound channel. It has no counters and no idea where the
beam is: the device on the port keeps the 262-line frame by what it sends."""
import sys
from asm import assemble

SWCHA, WSYNC, PF0, PF1, PF2, AUDV0 = 0x0280, 0x02, 0x0D, 0x0E, 0x0F, 0x19
src = [
    ("loop", "sta", "zp", WSYNC),
    (None, "lda", "abs", SWCHA), (None, "sta", "zp", PF0),   # written by cycle 7
    (None, "lda", "abs", SWCHA), (None, "sta", "zp", PF1),   # 14
    (None, "lda", "abs", SWCHA), (None, "sta", "zp", PF2),   # 21
    (None, "lda", "abs", SWCHA),
    (None, "ldx", "abs", SWCHA),
    (None, "sta", "zp", PF0),                                # 32: right half
    (None, "lda", "abs", SWCHA),
    (None, "sta", "absx", 0x0200),                           # 41: the free write of this line
    (None, "lda", "abs", SWCHA), (None, "sta", "zp", PF1),   # 48
    (None, "lda", "abs", SWCHA), (None, "sta", "zp", PF2),   # 55
    (None, "lda", "abs", SWCHA), (None, "sta", "zp", AUDV0), # 62: one sound sample per scanline
    (None, "jmp", "abs", "loop"),
]
code, _ = assemble(src, 0x0084)
assert len(code) <= 72
open(sys.argv[1], "wb").write(code)
print(len(code), "bytes:", code.hex(" "))
