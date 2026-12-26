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
