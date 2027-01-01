"""Writes the memory viewer that is loaded before the video player (69 bytes at RAM $84).

  uv run --no-project python tools/kernel.py rom|ram|bands FRAMES OUT.bin [COLOUR]

It runs on the console with no input at all: a 262-line frame of its own, 129 rows of two scanlines,
each row drawn from two bytes of memory that is already there, moving up one row per frame, in one
colour. Nothing flashes.
  rom    the cartridge's own bytes as a mirrored playfield
  ram    the console's 128 bytes of RAM (this program included) as a mirrored playfield
  bands  cartridge bytes as the background colour of each row, with cartridge bytes over them
After FRAMES frames it puts back what the loader's loop needs and jumps into it again at $02F8, so the
joystick port can load the next program."""
import sys
from asm import assemble

VSYNC, VBLANK, WSYNC, COLUPF, COLUBK, CTRLPF, PF1, PF2 = 0x00, 0x01, 0x02, 0x08, 0x09, 0x0A, 0x0E, 0x0F
F = 0xE0   # a RAM byte the race leaves at zero: the frame number
KIND = {"rom": (0xF600, PF1, 0xF700, PF2, 0xC8), "ram": (0x0080, PF1, 0x00C0, PF2, 0x2C), "bands": (0xF600, COLUBK, 0xF700, PF2, 0x0E)}
a1, r1, a2, r2, colour = KIND[sys.argv[1]]
if len(sys.argv) > 4: colour = int(sys.argv[4], 16)
src = [
    ("frame", "lda", "imm", 2), (None, "sta", "zp", VSYNC),
    (None, "sta", "zp", WSYNC), (None, "sta", "zp", WSYNC), (None, "sta", "zp", WSYNC), (None, "sta", "zp", WSYNC),
    (None, "lsr", None, None), (None, "lsr", None, None),
    (None, "sta", "zp", VSYNC), (None, "sta", "zp", VBLANK), (None, "sta", "zp", COLUBK),
    (None, "inc", "zp", F), (None, "ldy", "zp", F), (None, "cpy", "imm", int(sys.argv[2]) + 1), (None, "beq", "rel", "exit"),
    (None, "ldx", "imm", 129), (None, "stx", "zp", CTRLPF),   # $81: mirrored playfield
    (None, "lda", "imm", colour), (None, "sta", "zp", COLUPF),
    ("row", "sta", "zp", WSYNC),
    (None, "lda", "absy", a1), (None, "sta", "zp", r1),
    (None, "lda", "absy", a2), (None, "sta", "zp", r2),
    (None, "sta", "zp", WSYNC), (None, "iny", None, None), (None, "dex", None, None), (None, "bne", "rel", "row"),
    (None, "beq", "rel", "frame"),
    # back to the loader: X, Y, the port's direction register and the carry as its loop expects
    ("exit", "ldx", "imm", 0xCC), (None, "ldy", "imm", 0x82),
    (None, "lda", "imm", 0), (None, "sta", "abs", 0x0281), (None, "sec", None, None), (None, "jmp", "abs", 0x02F8),
]
code, _ = assemble(src, 0x0084)
assert len(code) <= 72
open(sys.argv[3], "wb").write(code)
print(len(code), "bytes:", code.hex(" "))
