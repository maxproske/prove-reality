"""Audit every ROR zp,X in the pinned packed recording."""
import argparse
from collections import Counter
from contextlib import ExitStack
import hashlib
from pathlib import Path
import re

from islands import Packed, channels, compile_queries, lanes, scan
from photograph import ORIGINAL

if not __debug__:
    raise SystemExit("enable assertions")

ROOT = Path(__file__).resolve().parents[2]
ADDRESS = (268, 451, 1340, 211, 435, 736, 887, 1493, 230, 148, 1443, 399, 1237)
DATA = (1005, 82, 945, 650, 1393, 175, 1591, 1349)
IR = (310, 119, 1300, 1620, 927, 1609, 1675, 541)
X = (1216, 98, 1, 1648, 85, 589, 448, 777)
FREE = (140, 247, 283, 325, 437, 801, 863, 874, 984, 1042, 1068, 1186, 1263, 1331, 1698, 1700)
TOP = lanes()[-1]
START = 609 + 103


def fetches(source, opcode):
    # Select by external signals. Do not consult an island or its result.
    for base, width, col in source.blocks(source.count):
        bits = col(539) & col(89) & col(1156) & col(421) & ((1 << width) - 1)
        for j, n in enumerate(DATA):
            bits &= col(n) if opcode >> j & 1 else ~col(n)
        while bits:
            f = base + (bits & -bits).bit_length() - 1
            bits &= bits - 1
            if START <= f < source.count - 1 and not source.at(f + 1, 421):
                yield f


def controls(at):
    """Check RotateMemory.Controls relative to the opcode fetch."""
    assert at(0, 943)
    for i in range(1, 19):
        if not at(i, 943):
            assert at(i - 1, 89) and at(i, 710)
            assert not any(at(i, n) for n in (507, 954, 253))
    assert at(18, 943) and at(18, 89)
    assert not any(at(i, 943) for i in (19, 20, 21))
    assert at(21, 710) and at(21, 1008) and not at(21, 1511) and at(21, 73)
    assert all(at(i, 943) for i in (22, 23, 24))
    assert not any(at(24, n) for n in (549, 859, 1666, 921, 59, 574, 119, 1675, 1609))
    assert at(24, 362) and at(24, 541) and at(24, 1258)
    for i in (24, 25, 26, 27):
        assert not any(at(i, n) for n in FREE)
    for i in (25, 26, 27):
        assert not at(i - 1, 1156)
        assert not at(i, 943) and at(i, 549) and at(i, 1060) and at(i, 859)
    assert at(27, 710)
    assert all(at(i, 943) for i in (28, 29, 30)) and not at(30, 1156)


def check(at, rom, opcode, starts):
    def byte(i, pins):
        return sum(at(i, n) << j for j, n in enumerate(pins))

    pc = byte(0, ADDRESS)
    assert 0x1000 <= pc < 0x17FF
    assert starts[pc % 2048 // 32] >> (pc % 32) & 1
    assert rom[pc % 2048] == opcode == byte(0, DATA)
    assert opcode == byte(2, IR) ^ 255 == byte(24, IR) ^ 255
    assert byte(6, ADDRESS) == pc + 1 and byte(6, DATA) == rom[pc % 2048 + 1]
    location = (byte(6, DATA) + byte(2, X)) % 256
    assert 128 <= location < 256
    assert all(byte(i, ADDRESS) == location for i in (18, 24, 30))
    assert all(at(i, 421) and not at(i + 1, 421) for i in (6, 12, 18, 24, 30))
    assert at(6, 1156) and at(12, 1156) and at(18, 1156)
    controls(at)
    carry = at(0, 32)
    assert at(18, 32) == carry == at(18, 1321) == at(21, 1447)
    assert at(24, 1333) != carry and at(24, 1123)
    for i in (25, 26, 27):
        assert at(i, 129) and at(i, 214) != carry
        assert at(i, 1123) and all(at(i, n) == carry for n in TOP)
        if carry:
            assert at(i - 1, 493) and at(i - 1, 1001)
            # The leaky fixture uses this old voltage to choose its mode.
            assert at(i - 1, TOP[0])
    assert all(at(i, 158) != carry for i in (27, 28, 29, 30))
    assert at(30, 63) == carry == at(30, 1349)
    old = byte(18, DATA)
    assert byte(24, DATA) == old
    assert byte(30, DATA) == (old >> 1) | (carry << 7)
    assert at(30, 32) == old % 2
    return pc, carry


def gear_change(at, rom, pc, starts, asl, sec):
    """Check the left shift, set carry and rotate sequence on the gear byte."""
    def byte(i, pins):
        return sum(at(i, n) << j for j, n in enumerate(pins))

    for offset, address, code in ((-48, pc - 3, asl), (-12, pc - 1, sec)):
        assert at(offset, 539) and at(offset, 89) and at(offset, 1156)
        assert at(offset, 421) and not at(offset + 1, 421)
        assert byte(offset, ADDRESS) == address and address >= 0x1000
        assert starts[address % 2048 // 32] >> (address % 32) & 1
        assert byte(offset, DATA) == rom[address % 2048] == code == byte(offset + 2, IR) ^ 255
    assert byte(-42, DATA) == rom[pc % 2048 - 2]
    assert (byte(-42, DATA) + byte(-46, X)) % 256 == byte(30, ADDRESS)
    assert all(byte(i, ADDRESS) == byte(30, ADDRESS) for i in (-30, -24, -18))
    assert all(at(i, 421) and not at(i + 1, 421) for i in (-30, -24, -18))
    assert at(-30, 1156) and not at(-24, 1156) and not at(-18, 1156)
    gear = byte(-30, DATA)
    assert gear < 5 and byte(-24, DATA) == gear
    assert byte(-18, DATA) == 2 * gear == byte(18, DATA)
    # ClutchFlag.Phase at the final high sample of SEC's second cycle.
    assert byte(-6, IR) ^ 255 == sec and not at(-6, 1536) and at(-6, 943)
    assert not any(at(i, 879) for i in range(-6, -2))
    assert all(at(i, 89) for i in range(-6, -3))
    assert not any(at(i, 943) for i in (-5, -4, -3))
    assert at(-3, 710) and not at(-3, 507) and not at(-3, 954)
    assert all(at(i, 943) for i in (-2, -1, 0))
    assert at(-6, 1114) and not at(-6, 1104) and at(-3, 253)
    assert not at(-6, 32) and at(-3, 32) and at(0, 32)
    assert byte(30, DATA) == 128 + gear
    return gear


def perturb(test, at, sites):
    for t, n in sites:
        try:
            test(lambda i, j: at(i, j) ^ ((i, j) == (t, n)))
        except AssertionError:
            continue
        raise ValueError(f"missed change to node {n} at relative sample {t}")
    return len(sites)


def audit(source, rom, queries):
    decode = (ROOT / "cpu/specs/Decode.antt").read_text()
    code, = re.findall(r"\((0x[0-9A-F]+), ModifyMem Ror ZpX\)", decode)
    opcode = int(code, 16)
    shift, = re.findall(r"\((0x[0-9A-F]+), ModifyMem Asl ZpX\)", decode)
    set_flag, = re.findall(r"\((0x[0-9A-F]+), OneByte Sec\)", decode)
    asl, sec = int(shift, 16), int(set_flag, 16)
    bound = (ROOT / "specs/Bound.antt").read_text().split("starts_word k =")[1].split("]")[0]
    starts = [int(w, 16) for w in re.findall(r"0x[0-9A-F]+", bound)]
    assert len(starts) == 64
    counts, gears = Counter(), Counter()
    tried, rejected = set(), 0
    bitmap = bytearray((source.count + 7) // 8)
    for f in fetches(source, opcode):
        if f + 31 >= source.count:
            raise ValueError("truncated final rotate")
        def at(i, n):
            return source.at(f + i, n)

        try:
            pc, carry = check(at, rom, opcode, starts)
            if carry not in tried:
                rejected += perturb(lambda read: check(read, rom, opcode, starts), at, [
                    (0, 32), (18, 1321), (21, 1447), (24, 1333), (24, 362),
                    (25, 129), (25, 214), (26, 1060), (27, 493), (28, 158),
                    (29, 943), (30, 1349), (30, 1493), (31, 421),
                ])
                if carry:
                    rejected += perturb(lambda read: check(read, rom, opcode, starts), at, [(24, TOP[0])])
                tried.add(carry)
            location = sum(at(30, n) << j for j, n in enumerate(ADDRESS))
            if location in (0xCC, 0xCD):
                assert f >= 48
                gear = gear_change(at, rom, pc, starts, asl, sec)
                if not gears:
                    rejected += perturb(lambda read: gear_change(read, rom, pc, starts, asl, sec), at, [
                        (-30, 1005), (-12, 539), (-6, 1536), (-6, 1114),
                        (-4, 879), (-3, 253), (0, 32), (30, 1349),
                    ])
                gears[location, gear] += 1
        except AssertionError as err:
            raise ValueError(f"failed rotate check at fetch {f}") from err
        counts[pc, carry] += 1
        if carry:
            for t in (f + 25, f + 26, f + 27):
                bitmap[t // 8] |= 1 << (t % 8)
    top = [q for q in queries if q.name.startswith("ACB")]
    assert len(top) == 8 and top[-1].name == "ACB7"
    reports = scan(source, top, START, source.count, 18424)
    assert all(not r.hits for r in reports[:-1])
    assert not reports[-1].errors
    assert reports[-1].digest() == hashlib.sha256(bitmap).hexdigest()
    assert reports[-1].hits == 3 * sum(n for (_, bit), n in counts.items() if bit)
    assert {bit for _, bit in counts} == {0, 1}
    assert gears
    for (pc, carry), n in sorted(counts.items()):
        print(f"fetch=0x{pc:04X} carry={carry} rotations={n}")
    print(f"rotations={sum(counts.values())} four-node samples={reports[-1].hits} unmatched=0")
    for (location, gear), n in sorted(gears.items()):
        print(f"player={location - 0xCC + 1} gear={gear} clutch writes={n}")
    print(f"rejected {rejected} altered observations")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("visual", type=Path)
    parser.add_argument("film", type=Path)
    parser.add_argument("rom", type=Path)
    args = parser.parse_args()
    rom = args.rom.read_bytes()
    if hashlib.sha256(rom).hexdigest() != ORIGINAL:
        parser.error("expected the original NTSC cartridge")
    queries = list(compile_queries(lanes(), channels(args.visual)))
    with ExitStack() as stack:
        source = Packed.open(stack, args.film, True)
        audit(source, rom, queries)


if __name__ == "__main__":
    main()
