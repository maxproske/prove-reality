"""Assemble the standalone proof diagnostic. No game dump or assembler needed."""

import argparse
import re
from pathlib import Path
from struct import pack

from certificate import CAPS
from display import encode

ROOT = Path(__file__).parent
ORIGIN = 0xF800
BRANCH = {"bcc": 0x90, "bcs": 0xB0, "beq": 0xF0, "bne": 0xD0, "bpl": 0x10, "bmi": 0x30}
IMPLIED = {
    "sei": 0x78, "cld": 0xD8, "clc": 0x18, "sec": 0x38, "txs": 0x9A,
    "inx": 0xE8, "iny": 0xC8, "dex": 0xCA, "dey": 0x88, "tax": 0xAA,
    "txa": 0x8A, "tay": 0xA8, "tya": 0x98, "asl": 0x0A, "lsr": 0x4A,
    "rts": 0x60, "nop": 0xEA,
}
# Immediate, zero page, zero page X, absolute, absolute X, absolute Y.
MODES = {
    "lda": (0xA9, 0xA5, 0xB5, 0xAD, 0xBD, 0xB9),
    "ldx": (0xA2, 0xA6, None, 0xAE, None, 0xBE),
    "ldy": (0xA0, 0xA4, 0xB4, 0xAC, 0xBC, None),
    "sta": (None, 0x85, 0x95, 0x8D, 0x9D, 0x99),
    "stx": (None, 0x86, None, 0x8E, None, None),
    "sty": (None, 0x84, 0x94, 0x8C, None, None),
    "inc": (None, 0xE6, 0xF6, 0xEE, 0xFE, None),
    "dec": (None, 0xC6, 0xD6, 0xCE, 0xDE, None),
    "adc": (0x69, 0x65, 0x75, 0x6D, 0x7D, 0x79),
    "sbc": (0xE9, 0xE5, 0xF5, 0xED, 0xFD, 0xF9),
    "and": (0x29, 0x25, 0x35, 0x2D, 0x3D, 0x39),
    "ora": (0x09, 0x05, 0x15, 0x0D, 0x1D, 0x19),
    "cmp": (0xC9, 0xC5, 0xD5, 0xCD, 0xDD, 0xD9),
    "cpx": (0xE0, 0xE4, None, 0xEC, None, None),
    "cpy": (0xC0, 0xC4, None, 0xCC, None, None),
    "jmp": (None, None, None, 0x4C, None, None),
    "jsr": (None, None, None, 0x20, None, None),
}


def number(text):
    return int(text[1:], 16) if text.startswith("$") else int(text)


def instruction(line, pc, names, first):
    parts = line.split()
    op = parts[0]
    if len(parts) == 1:
        return bytes([IMPLIED[op]])
    arg, = parts[1:]
    if op in BRANCH:
        delta = 0 if first else names[arg] - pc - 2
        if not -128 <= delta < 128:
            raise ValueError(f"branch out of range at {pc:04x}: {line} ({delta})")
        return pack("<Bb", BRANCH[op], delta)
    atom, index, reg = arg.partition(",")
    immediate = atom.startswith("#")
    atom = atom.removeprefix("#")
    match = re.fullmatch(r"([a-z_][a-z_0-9]*)([+-][0-9]+)?", atom)
    if match:
        name, offset = match.groups()
        value = (names.get(name, ORIGIN) if first else names[name]) + int(offset or 0)
    else:
        value = number(atom)
    if immediate and not index:
        mode = 0
    elif not index:
        mode = 1 if value < 256 and MODES[op][1] else 3
    elif reg == "x" and not immediate:
        mode = 2 if value < 256 and MODES[op][2] else 4
    elif reg == "y" and not immediate:
        mode = 5
    else:
        raise ValueError(line)
    code = MODES[op][mode]
    if code is None:
        raise ValueError(line)
    return pack("<BB" if mode < 3 else "<BH", code, value)


def assemble(source, data):
    names = {}
    for first in (True, False):
        out = bytearray()
        for raw in source.splitlines():
            line = raw.partition(";")[0].strip().lower()
            if not line:
                continue
            pc = ORIGIN + len(out)
            if line.startswith(".org "):
                out.extend(bytes(number(line.split()[1]) - pc))
            elif line.startswith(".data "):
                out.extend(data[line.split()[1]])
            elif line.endswith(":") or "=" in line:
                if line.endswith(":"):
                    name, value = line[:-1], pc
                else:
                    name, literal = line.split("=")
                    name, value = name.strip(), number(literal.strip())
                if first and name in names:
                    raise ValueError(f"duplicate name {name}")
                if not first and names[name] != value:
                    raise ValueError(f"unstable address {name}")
                names[name] = value
            else:
                out.extend(instruction(line, pc, names, first))
    if len(out) > 2042:
        raise ValueError(f"too big by {len(out) - 2042} bytes")
    return out.ljust(2042, b"\0") + pack("<HHH", *([names["reset"]] * 3)), names


def build():
    tables = {
        "caps": bytes(CAPS),
        "prev": bytes((i & ~7) | ((i - 1) & 7) for i in range(48)),
        "top3": bytes(4 * i + 2 * (i >= 20) for i in range(32)),
        "top4": bytes(8 * i + 4 * (i >= 20) for i in range(32)),
        "masks": bytes([0, 0, 1, 3, 7]),
        "pulls": bytes([10, 30, 55, 86, 95, 108, 117]),
    }
    tables.update(encode())
    source = (ROOT / "check.s").read_text()
    return assemble(source, tables)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--symbols", action="store_true")
    args = parser.parse_args()
    rom, names = build()
    if args.symbols:
        for name, value in sorted(names.items(), key=lambda item: item[1]):
            print(f"{value:04x} {name}")
    with args.output.open("xb") as out:
        out.write(rom)


if __name__ == "__main__":
    main()
