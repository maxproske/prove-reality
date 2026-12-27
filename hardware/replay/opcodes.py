"""Check accepted fetches and load writeback in the two saved CPU windows."""
from collections import Counter
import mmap
from pathlib import Path
import re
import struct
import sys

if not __debug__:
    raise SystemExit("enable assertions")

root = Path(__file__).resolve().parents[2]
rom = Path(sys.argv[1]).read_bytes()
assert len(rom) == 2048
record = struct.Struct('=6i1725s2660s')
address = [268, 451, 1340, 211, 435, 736, 887, 1493, 230, 148, 1443, 399, 1237]
data = [1005, 82, 945, 650, 1393, 175, 1591, 1349]
ir = [310, 119, 1300, 1620, 927, 1609, 1675, 541]
loads = {
    "Lda": (534, [737, 1234, 978, 162, 727, 858, 1136, 1653]),
    "Ldx": (1186, [1216, 98, 1, 1648, 85, 589, 448, 777]),
    "Ldy": (325, [64, 1148, 573, 305, 989, 615, 115, 843]),
}


def byte(v, nodes):
    return sum(v[n] << j for j, n in enumerate(nodes))


# Use the same instruction starts as Flow. Following both edges of every
# branch includes paths that need not be feasible in a particular run.
bound = (root / "specs/Bound.antt").read_text()
mask = bound.split("starts_word k =")[1].split("]")[0]
words = [int(w, 16) for w in re.findall(r"0x[0-9A-F]+", mask)]
assert len(words) == 64
sites = {i: op for i, op in enumerate(rom) if words[i // 32] >> (i % 32) & 1}
table = (root / "cpu/specs/Decode.antt").read_text().split("table =")[1].split("]")[0]
decode = {int(k, 16): t.split() for k, t in re.findall(r"\((0x[0-9A-F]+), ([\w ]+)\)", table)}
assert len(decode) == 151 and len(sites) == 778 and set(sites.values()) <= decode.keys()
load_ops = {op for op in sites.values() if len(decode[op]) > 1 and decode[op][1] in loads}


def check_load(cpu, start, end, op):
    # Reconstruct the effective address independently of the final read.
    pc = byte(cpu(start), address)
    first = cpu(start + 6)
    assert first[1156] and byte(first, address) == pc + 1
    operand = byte(first, data)
    assert operand == rom[(pc + 1) % 2048]
    mode = decode[op][-1]
    length = 3 if mode.startswith("Abs") else 2
    assert byte(cpu(end), address) == pc + length
    if decode[op][0] == "ReadImm":
        expected = pc + 1
    else:
        x = byte(cpu(start + 2), loads["Ldx"][1])
        y = byte(cpu(start + 2), loads["Ldy"][1])
        if mode == "IndY":
            low, high = cpu(start + 12), cpu(start + 18)
            assert low[1156] and byte(low, address) == operand
            assert high[1156] and byte(high, address) == (operand + 1) % 256
            expected = byte(low, data) + 256 * byte(high, data) + y
        elif mode in ("Abs", "AbsX", "AbsY"):
            high = cpu(start + 12)
            assert high[1156] and byte(high, address) == pc + 2
            assert byte(high, data) == rom[(pc + 2) % 2048]
            expected = operand + 256 * byte(high, data) + {"Abs": 0, "AbsX": x, "AbsY": y}[mode]
        else:
            expected = (operand + {"Zp": 0, "ZpX": x}[mode]) % 256

    v, z = cpu(end - 6), cpu(end - 4)
    assert byte(v, address) == expected % 8192, (start, op, expected)

    gate, reg = loads[decode[op][1]]
    assert v[943] and v[732] and v[1156] and not v[539]
    assert byte(v, ir) ^ 255 == op
    assert z[710] and not z[943] and z[863] and z[1060] and z[gate]
    assert sum(z[g] for g, _ in loads.values()) == 1
    if gate == 534:
        assert v[725] and v[1499]
    value = byte(v, data)
    assert byte(z, reg) == value and z[627] == (value == 0) and z[69] == (value >= 128)


def window(tape):
    assert len(tape) % record.size == 0
    base = record.unpack_from(tape)[0]

    def cpu(i):
        fields = record.unpack_from(tape, i * record.size)
        assert fields[0] == base + i
        return fields[6]

    seen = Counter()
    checked = Counter()
    start, prior = None, None
    destination = None
    # The first capture includes reset. The second starts mid-instruction.
    # Never pair a fetch across the unsampled interval.
    for i in range(651 if base == 0 else (3 - base) % 6, len(tape) // record.size - 2, 6):
        v = cpu(i)
        if not (v[539] and v[89]):
            continue
        assert v[943] and v[1156] and 0x1000 <= byte(v, address) <= 0x17FD
        pc = byte(v, address)
        if destination is not None:
            assert pc == destination, (base + i, pc, destination)
            destination = None
        op = sites[pc % 2048]
        z = cpu(i + 2)
        assert byte(v, data) == op == (byte(z, ir) ^ 255), base + i
        if decode[op][0] == "Branch":
            # Bits 7:6 select N,V,C,Z. Bit 5 selects the branch polarity.
            flag = [69, 1625, 32, 627][op >> 6]
            taken = z[flag] == ((op >> 5) & 1)
            assert z[1544] == (not taken), base + i
            delta = rom[(pc + 1) % 2048]
            if delta >= 128:
                delta -= 256
            destination = (pc + 2 + (delta if taken else 0)) % 8192
        if prior in load_ops:
            check_load(cpu, start, i, prior)
            checked[prior] += 1
        seen[op] += 1
        start, prior = i, op
    assert seen
    return seen, checked


seen, checked = Counter(), Counter()
for name in ("boot.bin", "nodes.bin"):
    with open(name, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as tape:
        fetches, writes = window(tape)
    print(name, sum(fetches.values()), "fetches,", len(fetches), "distinct opcodes")
    seen.update(fetches)
    checked.update(writes)
allowed = set(sites.values())
assert checked.keys() == load_ops
print(sum(checked.values()), "loads,", len(checked), "load forms")
print(len(seen), "of", len(allowed), "opcode bytes observed. Missing",
      " ".join(f"{op:02X}" for op in sorted(allowed - seen.keys())))
