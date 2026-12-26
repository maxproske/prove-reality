"""Check the physical clock boundary in run.sh's cold experiment."""
from pathlib import Path
import mmap
import struct
import sys

if not __debug__:
    raise SystemExit("enable assertions")
cart = Path(sys.argv[1]).read_bytes()
assert len(cart) == 2048
with Path(sys.argv[2]).open('rb') as f:
    data = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)

record = struct.Struct('=6i1725s2660s')
assert len(data) % record.size == 0
count = len(data) // record.size


def row(i):
    fields = record.unpack_from(data, i * record.size)
    assert fields[0] == i
    return fields


def byte(v, nodes):
    return sum(v[n] << j for j, n in enumerate(nodes))


addr = [268, 451, 1340, 211, 435, 736, 887, 1493, 230, 148, 1443, 399, 1237]
db = [1005, 82, 945, 650, 1393, 175, 1591, 1349]
pc = int.from_bytes(cart[2044:2046], 'little')
for j, expected in enumerate([0x1ffc, 0x1ffd, pc % 8192]):
    v = row(645 + 6*j)[6]
    assert v[1156] and byte(v, addr) == expected
    assert byte(v, db) == cart[expected % 2048]
    assert v[539] == (j == 2)
base = 648
old = row(base-9)[6]
sync = []
bad = 0
for i in range(base-8, count):
    _, tick, _, _, _, _, c, t = row(i)
    assert c[421] == c[1171] == t[1123]
    assert t[124] == old[421] and c[89] == t[769]
    bad += t[124] != c[421]
    old = c
    if i >= base+3:
        assert t[1123] == ((i-base) % 6 in [1, 2, 3])
    if t[826] and not row(i-1)[7][826]:
        write = row(i-2)[6]
        assert not write[1156] and i == base + 6*tick + 5
        sync.append((tick, byte(write, addr)))
assert count > 30648 and sync == [(87, 3), (859, 67)]
assert bad > 9000
print("vector", hex(pc), "RSYNC writes", sync, "zero-delay errors", bad)

# Check Broadcast.ResetWires independently, including the half-clock
# between the CPU direction driver and the TIA R/W input.
def reset_wires(samples):
    c, t = zip(*samples)
    assert not t[0][1482] and t[0][1813] and not c[3][402]
    # CPU sample zero follows three TIA samples. The first low phase
    # retains the initial reset latch. Each final high holds node 402
    # from the low sample used in the generated reset proof.
    raw = c[3:]
    assert raw[0][1036] and raw[3][1036] == raw[0][1036]
    lows = (3, 9, 15, 21, 27, 33, 39, 45, 51, 56, 62)
    for cycle, low in enumerate(lows, 1):
        v = raw[low]
        assert v[710] and v[402] == raw[6*cycle][402]
        if cycle < 11:
            assert v[926] != v[717] and not v[717]
        else:
            p = raw[60]
            assert p[943] and v[1131] == p[1131] == p[1352]
            assert p[1352] == (not any(p[n] for n in (440, 352, 1258, 932, 335, 1642)))
    for i in range(3, 75):
        v = c[i]
        assert t[i+1][124] == v[421] == v[1171] == t[i][1123]
        assert t[i+1][2648] != t[i+1][124]
        assert t[i+1][1817] != t[i+1][2648]
        if i > 3:
            if v[710]:
                assert v[926] or v[1131]
                assert v[402] == (not (v[1131] or v[248] or v[926]))
            else:
                assert v[402] == c[i-1][402]
        assert v[834] != v[402] and v[1696] != v[834] and v[1156] != v[1696]
        assert t[i+1][646] == v[1156]
    for i in range(1, 76):
        v, p = t[i], t[i-1]
        if i <= 3:
            assert v[646]
        if not v[1817]:
            assert v[1813] == p[1813]
        assert v[801] != v[1817] and v[400] != v[646]
        assert v[1813] == (not ((v[801] and v[1563]) or
                                (v[1817] and v[2219] and v[400])))
        assert v[1563] != v[1813] and v[947] != v[1563]
        assert v[332] == (not any(v[n] for n in
                                (232, 465, 2099, 2454, 30, 947, 2304, 1817, 2659)))
        latch = (p[1482] or v[332]) and not (v[2337] and v[232])
        assert v[1482] == latch and v[769] != latch
        if i >= 3:
            assert c[i][89] == v[769]


def check_reset(samples):
    reset_wires(samples)
    # Flip one wire at a time, keeping its drivers and loads unchanged.
    rejected = 0
    for chip, nodes, start, end in (
        (0, (402, 834, 1696, 1156), 3, 75),
        (1, (1813, 1563, 947, 332, 646, 769, 1482), 1, 76),
        (0, (89,), 3, 76),
        (0, (1036,), 3, 4),
        (0, (1036,), 6, 7),
        (0, (1131, 1352), 63, 64),
        (0, (1131,), 65, 66),
        (0, (421, 1171), 3, 75),
        (1, (124, 2648, 1817), 4, 76),
    ):
        for node in nodes:
            for i in range(start, end):
                samples[i][chip][node] ^= 1
                try:
                    reset_wires(samples)
                except AssertionError:
                    rejected += 1
                else:
                    raise AssertionError((chip, node, i))
                finally:
                    samples[i][chip][node] ^= 1
    print("reset wire mutations rejected", rejected)


check_reset([(bytearray(row(i)[6]), bytearray(row(i)[7])) for i in range(582, 658)])

# Broadcast's source origin is 582. The CPU starts three half-clocks
# later. Check the pre-roll through the first IR load, including RES.
start = 585
assert row(start + 67)[7][1849]
for i in range(start, 660):
    c, t = row(i)[6:]
    assert c[1171] == t[1123] == ((i - start) % 6 in (0, 4, 5)), i
    assert c[159] == (i >= 603), i
    assert c[89] == t[769] == 1, i
ir = [310, 119, 1300, 1620, 927, 1609, 1675, 541]
v = row(659)[6]
opcode = byte(v, ir) ^ 255
assert v[879] and opcode == cart[pc % 2048]
for shift in (-1, 1):
    assert any(row(i)[6][1171] != row(i + shift)[7][1123] for i in range(start, 660))
print("reset link samples", 660 - start, "first opcode", hex(opcode))
