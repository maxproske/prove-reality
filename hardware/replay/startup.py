"""Check the physical clock boundary in run.sh's cold experiment."""
from functools import lru_cache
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


@lru_cache(maxsize=3)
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

# Same sample zero on both chips. PHI2 reaches CLK2 one sample later.
# Check physical transfers without selecting them from an instruction log.
tia_addr = [1824, 1088, 52, 1144, 2259, 1156]
tia_data = [1160, 1577, 1841, 64, 2079, 1647, 2571, 1427]
storage = [1296, 1634, 733, 2440, 928, 2485, 2092, 160]
edges = transfers = off_edge = 0
for i in range(count-2):
    c, t = row(i)[6:]
    nxt, p = row(i+1)[6:]
    assert c[1171] == t[1123] == c[421] == p[124]
    if i >= base and c[421] and not nxt[421]:
        q = row(i+2)[7]
        assert c[1156] == p[646]
        assert all(p[n] == q[n] for n in (2559, 2509, 2126, 349, 883, 449, 1813))
        assert q[826] == (not any(q[n] for n in (947, 2304, 1817, 2659, 2099, 1917, 1123, 465, 2454)))
        edges += 1
    if i < base or c[1156] or c[1237] or c[1493]:
        continue
    if not c[421] or nxt[421]:
        off_edge += byte(c, db) != byte(p, tia_data)
        continue
    assert not p[646] and not p[1093] and not p[1174] and p[955] and not p[21]
    assert byte(c, addr) % 64 == byte(p, tia_addr)
    assert byte(c, db) == byte(p, tia_data)
    assert byte(p, storage) == byte(row(i+2)[7], storage)
    transfers += 1
assert edges == (count-base)//6 and transfers and off_edge
print("falling edges with retained address and RSYNC decoder", edges)
print("selected falling-edge transfers", transfers, "off-edge data mismatches", off_edge)

def gated(a, b, d):
    assert not a[2461] and b[2461] and not d[2461]
    assert all(a[n] == b[n] for n in (174, 109, 1151, 1367))
    for v in (a, b, d):
        assert v[1849] == (not (v[56] or v[398] or v[1899]))
        assert v[1465] == (not (v[109] and v[1132] or v[1849] or v[846]))
        assert v[1968] == (not (v[1288] or v[1367] and v[1132] or v[1849]))
    assert b[124] == a[1123] == (not a[846])
    assert b[846] == (not (a[846] or a[1968]))
    assert b[1968] == (a[846] and not b[1849])
    assert b[1123] == (not (a[846] or b[846]))
    assert d[846] == (b[846] or d[1849])
    assert d[1968] == (b[1968] and not d[1849])


def reset_cell(u, v):
    assert not v[159] and v[312] and not v[558]
    assert v[943] == v[1171] != v[710]
    assert v[67] != v[1395]
    assert v[717] == (not (v[1036] or v[1132]))
    assert v[926] != v[717]
    if v[943]:
        assert v[854] == (not (v[975] or v[312] and v[943]))
        assert v[1395] == u[1395] and v[1036] == v[67]
        assert v[402] == u[402]
    else:
        assert v[854] == u[854] and v[1395] == v[854]
        assert v[1036] == u[1036]
        assert v[402] == (not (v[1131] or v[248] or v[926]))


# The first pulse can shorten a PH0 high or extend a low. Follow every
# reset cell to the final asserted sample, including intermediate holds.
def warm(samples, extra):
    c, t = zip(*samples)
    end = 15 + 6*extra
    assert len(c) == end+18
    assert t[10][1849] and not t[10][2371]
    assert t[10][693] and t[10][1131] and not t[10][1899]
    assert t[11][693] and not t[11][1899] and t[11][406] and t[11][1849]
    for i in (11, 13):
        assert all(t[i][n] == t[i+2][n] for n in (953, 701, 906, 1293, 1631, 1213, 406))
    assert not t[15][2461] and t[15][2337] and t[15][232] and not t[15][1482]
    for i in range(1, len(t)-2, 2):
        gated(*t[i:i+3])
    k = 1 if t[3][846] else 3
    assert [t[i][1123] for i in (k, k+3, k+6, 12, 13)] == [1, 0, 1, 0, 1]
    for i in range(1, len(c)):
        assert c[i][1171] == t[i][1123]
        reset_cell(c[i-1], c[i])
        if i >= 13:
            assert c[i][1036] and not c[i][402]
    for i in range(15, end):
        p, v = t[i:i+2]
        assert c[i][421] == c[i][1171] == p[1123] == v[124] == v[1817]
        if (i-15) % 6 == 0:
            assert not c[i][402] and c[i][1156] == v[646] == v[1813] == 1
        if not v[1817]:
            assert v[1813] == p[1813]
        assert not v[332] and not v[1482] and v[769] and c[i+1][89]


def pulse_origin():
    nodes = [2408, 1011, 1103, 1275, 226, 2339]
    for lead in range(0, 7, 2):
        v = row(lead+3)[7]
        if not (v[56] or v[398]):
            break
        after = row(lead+5)[7]
        assert (after[56], after[398]) == (v[398], not v[56])
    else:
        raise AssertionError("divider phase")
    for step in range(63):
        start = lead + 8*step
        v = row(start+3)[7]
        assert not v[56] and not v[398]
        x = byte(v, nodes)
        if x in (10, 63):
            assert start+10 <= 512 and row(start+10)[7][1849]
            return start
        feedback = 1 ^ (x >> 5) ^ ((x >> 4) & 1)
        assert byte(row(start+11)[7], nodes) == (2*x % 64) + feedback
    raise AssertionError("no reference pulse")


origin = pulse_origin()
extra, remainder = divmod(582-origin, 6)
assert not remainder and extra >= 2
extra -= 2
release = origin + 6*extra + 33
assert not row(release-1)[6][159] and row(release)[6][159]
assert row(release-1)[6][1171] and row(release)[6][1171]
assert all(not row(i)[7][826] for i in range(3, origin+12))
for i in range(1, count-2, 2):
    gated(row(i)[7], row(i+1)[7], row(i+2)[7])
# The independent power-on bound counts from the shared cold sample zero.
assert release > 527
for i in range(1, release):
    v = row(i)[6]
    reset_cell(row(i-1)[6], v)
    if i >= 527:
        assert v[1036] and not v[402]
history = [(bytearray(row(i)[6]), bytearray(row(i)[7])) for i in range(origin, release)]
warm(history, extra)
warm(history[:33], 0)
for i, chip, node in ((1, 1, 846), (10, 1, 1849), (10, 1, 1465), (10, 1, 846),
                      (11, 1, 1849), (11, 1, 846), (11, 1, 1968),
                      (15, 1, 1482), (3, 0, 159), (9, 0, 1036), (10, 0, 1395),
                      (11, 0, 854), (12, 0, 926), (13, 0, 402), (-1, 0, 159),
                      (15, 0, 402), (200, 1, 332), (399, 0, 1036), (399, 0, 402)):
    history[i][chip][node] ^= 1
    try:
        warm(history, extra)
    except AssertionError:
        pass
    else:
        raise AssertionError((i, chip, node))
    finally:
        history[i][chip][node] ^= 1
warm(history, extra)
print("warm reset cycles", extra+2, "from TIA sample", origin)


# Check Broadcast.ResetWires independently, including the half-clock
# between the CPU direction driver and the TIA R/W input.
def check_wsync_step(p, v):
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


def reset_wires(samples, changed=None):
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
    # The full trace passes once before mutation. In these two loops
    # the checks at i read only samples i-1, i and i+1. A single flip
    # cannot affect a check outside this neighborhood.
    lo, hi = (0, len(samples)) if changed is None else (changed-1, changed+2)
    for i in range(max(3, lo), min(hi, len(samples) - 1)):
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
    for i in range(max(1, lo), min(hi, len(samples))):
        v, p = t[i], t[i-1]
        if i <= 3:
            assert v[646]
        check_wsync_step(p, v)
        if i >= 3:
            assert c[i][89] == v[769]


def check_reset(samples):
    reset_wires(samples)
    # Flip one wire at a time, keeping its drivers and loads unchanged.
    rejected = 0
    for chip, nodes, start, end in (
        (0, (402, 834, 1696, 1156), 3, len(samples) - 1),
        (1, (1813, 1563, 947, 332, 646, 769, 1482), 1, len(samples)),
        (0, (89,), 3, len(samples)),
        (0, (1036,), 3, 4),
        (0, (1036,), 6, 7),
        (0, (1131, 1352), 63, 64),
        (0, (1131,), 65, 66),
        (0, (421, 1171), 3, len(samples) - 1),
        (1, (124, 2648, 1817), 4, len(samples)),
    ):
        for node in nodes:
            for i in range(start, end):
                samples[i][chip][node] ^= 1
                try:
                    reset_wires(samples, changed=i)
                except AssertionError:
                    rejected += 1
                else:
                    raise AssertionError((chip, node, i))
                finally:
                    samples[i][chip][node] ^= 1
    print("reset wire mutations rejected", rejected)


check_reset([(bytearray(row(i)[6]), bytearray(row(i)[7])) for i in range(582, base + 60)])

# The final reset window starts at 582. The CPU starts three half-clocks
# later. Check the pre-roll through sample 59, including RES.
start = 585
assert row(start + 67)[7][1849]
for i in range(start, base + 60):
    c, t = row(i)[6:]
    assert c[1171] == t[1123] == ((i - start) % 6 in (0, 4, 5)), i
    assert c[159] == (i >= 603), i
    assert c[89] == t[769] == 1, i
ir = [310, 119, 1300, 1620, 927, 1609, 1675, 541]
v = row(659)[6]
opcode = byte(v, ir) ^ 255
assert v[879] and opcode == cart[pc % 2048]
for shift in (-1, 1):
    assert any(row(i)[6][1171] != row(i + shift)[7][1123] for i in range(start, base + 60))
print("reset link samples", base + 60 - start, "first opcode", hex(opcode))


# SEI and CLI share the timing path. Check the switch equations even
# when the value in the I latch happens to be unchanged by SEI.
def check_mask(op, t, u, q, s, p):
    assert t[710] and u[943] and not u[710] and not q[943]
    assert t[1718] != t[248] and t[671] == u[671] == t[1718]
    assert u[678] == (not (u[1357] or u[644])) and u[1567] != u[678]
    assert u[660] == (not any(u[n] for n in (26, 1567, 1576, 996, 1384)))
    assert u[1708] != u[660] and u[19] == (not (u[770] or u[1708]))
    assert u[899] == q[899] == u[19] and q[850] != q[899]
    assert q[850] and not q[430]
    assert u[14] == (not (u[671] or u[67] or u[323]))
    assert u[294] == q[294] == u[14] and q[959] == (not (q[294] or q[430]))
    assert u[1085] == (not (u[248] and u[862] or u[372] and (u[646] or u[1544] and u[967])))
    assert u[596] == q[596] == u[1085]
    assert op in (0x58, 0x78)
    ir = [310, 119, 1300, 1620, 927, 1609, 1675, 541]
    assert byte(q, ir) == (op ^ 255)
    assert q[710] and s[943] and p[710] and not (s[710] or p[943])
    assert q[596] and q[959]
    assert q[1019] == (not (q[1622] or q[1083] or q[1671]))
    assert q[365] == (not (q[1410] or q[809] or q[540]))
    assert q[125] != q[365]
    assert q[851] == (not (q[1294] or q[302] or q[1019] and q[125]))
    assert q[819] == (not (q[449] or q[596]))
    assert q[1154] == (not (q[248] or q[959]))
    assert q[1380] == (not (q[819] or q[1154]))
    assert q[109] != q[1380]
    for n, src in ((792, 851), (1161, 109), (666, 1380)):
        assert s[n] == q[n] == q[src]
    assert s[732] == (not (s[1161] or s[792] and s[1528]))
    assert s[732] and not s[1536]
    assert s[862] != s[666] and s[445] != s[862] and s[539] != s[445]
    assert p[1011] == s[1011] == s[862]
    for v in (s, p):
        assert v[1214] != v[1011] and v[879] == (not (v[1214] or v[248]))
    assert byte(s, ir) == byte(q, ir) and p[1609] == s[1609]
    for n, inv in zip(ir, [328, 1626, 1384, 1576, 1112, 1329, 337, 1328]):
        assert s[n] != s[inv]
    assert s[26] != s[1112] and s[895] != s[337] and s[1125] != s[1576]
    assert s[1133] == (not (s[328] or s[1626])) and s[996] != s[1133]
    assert s[1292] == (not any(s[n] for n in (1536, 1328, 26, 895, 1125, 996, 1384)))
    assert s[1065] != s[1292] and s[1292] and not s[539]
    assert s[1112] and s[337] and not s[1569] and not s[1226] and s[327]
    assert p[1124] == s[1124] == s[1065] and p[199] == s[199] == s[327]
    assert p[1662] != p[1124] and p[1662]
    assert p[781] == (not (p[199] or p[248])) and p[553] == (not (p[781] or p[1662]))
    assert p[1329] != p[1609] and p[1394] != p[1329]
    assert p[503] != p[1394] and p[270] != p[503]
    assert p[845] == (not (p[1662] and p[270] or p[553] and p[1078] or p[1573] and p[781]))
    assert p[1553] == p[845] == bool(op & 32)


check_mask(cart[pc % 2048], *(row(base+i)[6] for i in (5, 9, 11, 15, 17)))


counter = [1139, 1022, 655, 1359, 900, 622, 377, 1611,
           1670, 292, 502, 584, 948, 49, 1551, 205]


unchanged = [
    737, 1234, 978, 162, 727, 858, 1136, 1653,
    1216, 98, 1, 1648, 85, 589, 448, 777,
    64, 1148, 573, 305, 989, 615, 115, 843,
    1403, 183, 81, 1532, 1702, 1098, 1212, 1435,
    32, 627, 1625, 69,
]


def check_following(samples):
    t, q, s, p, x, y = samples
    assert byte(t, counter) == pc
    assert byte(q, counter) == byte(p, counter) == pc + 1
    assert all(t[n] == p[n] for n in [*unchanged, 348])
    assert p[1553] == bool(opcode & 32)
    check_refetch(pc + 1, opcode, s, p, x, y)


# Both reads see the same data. SYNC and the IR strobe distinguish
# the opcode fetch from the preceding dummy cycle.
def check_refetch(target, previous, s, p, x, y):
    expected = cart[(target) % 2048]
    for v in (s, x):
        assert v[89] and v[1156] and v[943]
        assert byte(v, addr) == (target) % 8192
        assert byte(v, db) == expected
    assert not s[539] and not p[879] and byte(p, ir) == (previous ^ 255)
    assert x[539] and y[879] and byte(y, ir) == (expected ^ 255)


samples = [bytearray(row(base+i)[6]) for i in (5, 11, 15, 17, 21, 23)]
check_following(samples)
for index, nodes in [(2, [539]), (3, [879]), (4, [539, 89, 1156, *addr, *db]), (5, [879, *ir])]:
    for node in nodes:
        samples[index][node] ^= 1
        try:
            check_following(samples)
        except AssertionError:
            pass
        else:
            raise AssertionError((index, node))
        finally:
            samples[index][node] ^= 1
print("second opcode", hex(byte(samples[-1], ir) ^ 255))


def check_decimal(op, before, loaded, decode, write, fetch, following):
    check_refetch(pc + 2, op, decode, write, fetch, following)
    assert all(before[n] == write[n] for n in [*unchanged, 1553])
    assert byte(loaded, counter) == byte(write, counter) == (pc + 2) % 65536
    assert decode[1419]
    assert write[1492] and write[348] == bool(op & 32)


second = byte(samples[-1], ir) ^ 255
if second in (0xD8, 0xF8):
    decimal = [bytearray(row(base+i)[6]) for i in (23, 27, 29, 33, 35)]
    check_decimal(second, samples[3], *decimal)
    flips = [(i, n) for i in (0, 2) for n in counter]
    flips.extend((2, n) for n in [*unchanged, 1553])
    flips.extend((i, n) for i in (1, 3) for n in [539, 89, 1156, 943, *addr, *db])
    flips.extend((i, n) for i in (2, 4) for n in [879, *ir])
    flips.append((1, 1419))
    for index, node in flips + [(2, 1492), (2, 348)]:
        decimal[index][node] ^= 1
        try:
            check_decimal(second, samples[3], *decimal)
        except AssertionError:
            pass
        else:
            raise AssertionError((index, node))
        finally:
            decimal[index][node] ^= 1
    print("decimal latch", decimal[2][348])
    print("third opcode", hex(byte(decimal[4], ir) ^ 255))


x_nodes = [1216, 98, 1, 1648, 85, 589, 448, 777]
ldx_held = [n for n in unchanged if n not in [*x_nodes, 627, 69]] + [1553, 348]


def check_ldx(read, write):
    assert read[1156] and not read[539] and read[985]
    assert not (read[862] or read[273])
    assert read[1286] and read[646] and read[10]
    assert not (read[1211] or read[272])
    assert byte(decimal[4], counter) == (pc + 3) % 65536
    assert byte(write, counter) == (pc + 4) % 65536
    assert all(write[n] == decimal[2][n] for n in ldx_held)
    assert all(write[n] for n in [438, 1235, 414, 48])
    assert byte(read, addr) == (pc + 3) % 8192
    operand = cart[(pc + 3) % 2048]
    assert byte(read, db) == operand
    assert write[863] and write[1060] and write[1186]
    assert byte(write, x_nodes) == operand
    assert write[754] and write[755]
    assert not (write[1595] or write[1170] or write[781])
    assert write[744] == write[627] == (operand == 0)
    assert write[69] == bool(operand & 128)
    assert write[1200] != write[69]


def check_fourth(read, write, fetch, loaded):
    assert read[89] and not read[440] and not read[1258]
    assert all(read[n] for n in (194, 996, 1182, 1328))
    assert not write[879] and byte(write, ir) == (0xA2 ^ 255)
    assert fetch[89] and fetch[943] and fetch[1156] and fetch[539]
    assert byte(fetch, addr) == byte(write, counter) % 8192
    assert byte(fetch, db) == cart[(pc + 4) % 2048]
    assert loaded[879] and byte(loaded, ir) == (byte(fetch, db) ^ 255)


if second in (0xD8, 0xF8) and (byte(decimal[4], ir) ^ 255) == 0xA2:
    read, write = (bytearray(row(base+i)[6]) for i in (39, 41))
    fetch, loaded = (bytearray(row(base+i)[6]) for i in (45, 47))
    check_ldx(read, write)
    check_fourth(read, write, fetch, loaded)
    for sample, nodes in [(decimal[4], counter),
                          (read, [1156, 539, 985, 862, 273, 1286, 646, 10,
                                  1211, 272, 89, 440, 1258, 194, 996, 1182, 1328, *addr, *db]),
                          (write, [863, 1060, 1186, *x_nodes, 754, 755, 1595,
                                   1170, 781, 744, 627, 69, 1200,
                                   438, 1235, 414, 48, *counter, *ldx_held, 879, *ir]),
                          (fetch, [89, 943, 1156, 539, *addr, *db]),
                          (loaded, [879, *ir])]:
        for node in nodes:
            sample[node] ^= 1
            try:
                check_ldx(read, write)
                check_fourth(read, write, fetch, loaded)
            except AssertionError:
                pass
            else:
                raise AssertionError(node)
            finally:
                sample[node] ^= 1
    print("LDX operand", hex(byte(read, db)), "X", hex(byte(write, x_nodes)))
    print("fourth opcode", hex(byte(loaded, ir) ^ 255))


def check_lda(read, write):
    assert read[1156] and not read[539] and read[1420]
    assert byte(read, addr) == (pc + 5) % 8192
    operand = cart[(pc + 5) % 2048]
    assert byte(read, db) == operand
    assert all(write[n] for n in lda_controls)
    assert byte(write, unchanged[:8]) == operand
    assert write[627] == (operand == 0)
    assert write[69] == bool(operand & 128)
    assert byte(write, counter) == (pc + 6) % 65536


if second in (0xD8, 0xF8) and (byte(decimal[4], ir) ^ 255) == 0xA2 and (byte(loaded, ir) ^ 255) == 0xA9:
    read, write = (bytearray(row(base+i)[6]) for i in (51, 53))
    lda_controls = [863, 1060, 534, 36, 613, 345, 753, 739, 1205]
    check_lda(read, write)
    for sample, nodes in [(read, [1156, 539, 1420, *addr, *db]),
                          (write, [*lda_controls, *unchanged[:8], 627, 69, *counter])]:
        for node in nodes:
            sample[node] ^= 1
            try:
                check_lda(read, write)
            except AssertionError:
                pass
            else:
                raise AssertionError(node)
            finally:
                sample[node] ^= 1
    print("LDA operand", hex(byte(read, db)), "A", hex(byte(write, unchanged[:8])))

    fetch, loaded = (bytearray(row(base+i)[6]) for i in (57, 59))

    def check_fifth():
        assert read[89] and fetch[89] and fetch[943] and fetch[1156] and fetch[539]
        assert byte(fetch, addr) == byte(write, counter) % 8192
        assert byte(fetch, db) == cart[(pc + 6) % 2048]
        assert loaded[879] and byte(loaded, ir) == (byte(fetch, db) ^ 255)

    check_fifth()
    for sample, nodes in [(read, [89]), (write, counter[:13]),
                          (fetch, [89, 943, 1156, 539, *addr, *db]),
                          (loaded, [879, *ir])]:
        for node in nodes:
            sample[node] ^= 1
            try:
                check_fifth()
            except AssertionError:
                pass
            else:
                raise AssertionError(node)
            finally:
                sample[node] ^= 1
    print("fifth opcode", hex(byte(loaded, ir) ^ 255))

    if byte(fetch, db) == 0x95:
        arg, dummy, active, out = (bytearray(row(base+i)[6]) for i in (63, 69, 71, 75))
        incoming = bytearray(row(base+76)[7])
        x_value = cart[(pc + 3) % 2048]
        a_value = cart[(pc + 5) % 2048]
        zp = cart[(pc + 7) % 2048]
        target = (zp + x_value) % 256

        def check_store():
            assert byte(arg, addr) == (pc + 7) % 8192 and byte(arg, db) == zp
            assert byte(dummy, addr) == zp
            assert arg[89] and dummy[89] and arg[1156] and dummy[1156]
            assert dummy[335] and active[1331] and not out[353]
            assert byte(active, unchanged[:8]) == byte(out, db) == a_value
            assert byte(out, addr) == target and out[421] and not out[1156]
            assert incoming[124] and not incoming[646]
            if target < 128:
                assert byte(incoming, tia_addr) == target % 64
                assert byte(incoming, tia_data) == a_value

        check_store()
        for sample, nodes in [(arg, [89, 1156, *addr, *db]),
                              (dummy, [89, 1156, 335, *addr]),
                              (active, [1331, *unchanged[:8]]),
                              (out, [353, 421, 1156, *addr, *db]),
                              (incoming, [124, 646] + (tia_addr + tia_data if target < 128 else []))]:
            for node in nodes:
                sample[node] ^= 1
                try:
                    check_store()
                except AssertionError:
                    pass
                else:
                    raise AssertionError(node)
                finally:
                    sample[node] ^= 1
        print("STA zp,X", hex(target), "byte", hex(a_value))


# Independent prediction from specs/Ntsc.antt. Phase is measured at
# the first opcode read, eight cycles before the first STA. The seven
# cycles to return after each write are TXS (2), INX (2) and BNE (3).
def predict_waits(phase, *, rsync=True, mirrors=True, select=True):
    phase = (phase + 8) % 76
    waits = {}
    for x in range(256):
        tia = x < 128 or not select
        port = x % 64 if mirrors else x
        phase = 75 if rsync and tia and port == 3 else (phase + 4) % 76
        wait = (-phase) % 76 if tia and port == 2 else 0
        if wait:
            waits[x] = wait
        phase = (phase + wait + 7) % 76
    return waits


# Locate the seed from samples preceding the write, independently of
# the observed release. Follow the 57 horizontal counter advances.
def check_wait_line(write_time, accepted):
    nodes = [2408, 1011, 1103, 1275, 226, 2339]
    start = write_time + 2
    for phase in range(2, 76):
        origin = start - 6*phase
        v = row(origin)[7]
        if v[406] and not (v[56] or v[398] or byte(v, nodes)):
            break
    else:
        raise AssertionError("no horizontal seed")
    for k in range(457):
        v = row(origin+k)[7]
        assert v[2461] == k % 2 and not v[826]
        assert v[2337] != v[2461] and v[232] == v[406]
        assert (v[2337] and v[232]) == (k in (0, 2, 4, 6, 456))
        if k % 8 == 0 and k < 456:
            assert not v[56] and not v[398]
            x = byte(v, nodes)
            feedback = 1 ^ (x >> 5) ^ ((x >> 4) & 1)
            nxt = row(origin+k+8)[7]
            assert nxt[406] == (x in (10, 63))
            assert byte(nxt, nodes) == (0 if nxt[406] else 2*x % 64 + feedback)
    # Node 406 alone would identify the preceding high sample.
    assert row(origin+455)[7][406]
    assert accepted == start + 6*(76-phase) + 4
    return origin


def check_loop_carry(j):
    # One step even when RDY is low. The next high sample becomes
    # the starting state for the following step.
    v, p, w = (row(j+k)[6] for k in (0, 2, 6))
    assert v[943] and not p[943] and p[710] and not w[710]
    assert v[24] and (byte(v, ir) ^ 255) in (0xA9, 0x95, 0x9A, 0xE8, 0xD0)
    for n, inputs in (
        (1328, (541,)), (1626, (119,)), (702, (1626,)),
        (337, (1675,)), (895, (337,)), (53, (702, 895)),
        (691, (337, 1328, 702)), (790, (53, 691)), (191, (347, 248, 790)),
        (440, (24,)), (579, (337, 1112, 1328, 1567, 1576, 996, 1394, 1384)),
        (487, (337, 1112, 1328, 971, 1576, 1329, 996, 1384)), (824, (579, 487)),
    ):
        assert v[n] == (not any(v[m] for m in inputs))
    assert v[504] == (not (v[440] and v[1120]))
    for n, source in ((151, 440), (456, 191), (1438, 504), (56, 824)):
        assert p[n] == v[n] == v[source]
    assert p[1039] == (not (p[456] or (p[248] and p[151])))
    assert w[24] == p[24] == p[1039] == p[1438] == p[56] == 1


def check_loop_decode(j, reading):
    # The write uses the same STA instruction as the preceding reads.
    # Check both polarities against the trace, including the T3 inputs.
    p, v, q = (row(j+k)[6] for k in (-4, 0, 2))
    assert p[710] and v[943] and not v[710] and not q[943]
    assert p[1039] and p[1438] and p[56]
    assert (v[1357] or v[1606]) and (v[1357] or v[18])
    op = byte(v, ir) ^ 255
    assert op in (0xA9, 0x95, 0x9A, 0xE8, 0xD0)
    assert reading == (op != 0x95 or v[1357] or v[644])
    assert p[1497] != p[1438] and p[720] == (not (p[248] or p[56]))
    for n, source in ((24, 1039), (653, 1497), (1338, 720)):
        assert v[n] == p[n] == p[source]
    assert v[1182] == v[1300]
    for n, inputs in (
        (390, (653,)), (440, (24,)), (1258, (390,)),
        (1328, (541,)), (1112, (927,)), (188, (1606, 1357)), (690, (188,)),
        (378, (1357, 18)), (909, (378,)), (678, (1357, 644)), (1567, (678,)),
        (352, (337, 1112, 1328, 690, 1576, 1329, 996, 1384)),
        (932, (1112, 1328, 971, 1125, 1329, 996, 1384)),
        (281, (26, 690, 1125)), (1385, (194, 1576, 909, 1384)),
        (904, (1182, 26, 1567, 1576)), (219, (1112, 1182, 971, 1576)),
        (607, (1112, 1182, 1567, 1125)), (347, (281, 1385, 904, 219, 607)),
        (335, (347, 925)), (579, (337, 1112, 1328, 1567, 1576, 996, 1394, 1384)),
        (487, (337, 1112, 1328, 971, 1576, 1329, 996, 1384)),
        (824, (579, 487)), (462, (1338,)), (1352, (440, 352, 1258, 932, 335, 1642)),
    ):
        assert v[n] == (not any(v[m] for m in inputs))
    assert v[1642] == (not (v[824] and v[462]))
    assert v[1352] == v[1131] == q[1131] == reading


# One continuous cold trace. Follow every PHI2 through both WSYNC holds.
def check_clear_loop():
    s_nodes = unchanged[24:32]
    sb_nodes = [54, 1150, 1287, 1188, 1405, 166, 1336, 1001]
    idb = [1108, 991, 1473, 1302, 892, 1503, 833, 493]
    idb_switches = [247, 283, 859, 863, 1042, 1060, 1331]
    left = [1167, 1248, 1332, 1680, 1142, 530, 1627, 1522]
    right = [977, 1432, 704, 96, 1645, 1678, 235, 1535]
    inverted_sum = [371, 965, 22, 274, 651, 486, 1197, 532]
    stalls = {}
    i = base + 57
    carry = base + 51

    def read(offset, sync, ready=True):
        v = row(i)[6]
        assert v[421] and v[1156] and v[539] == sync and v[89] == ready
        assert byte(v, addr) == (pc + offset) % 8192
        assert byte(v, db) == cart[(pc + offset) % 2048]

    def count(offset, advance, direct=False):
        prior, high, low = (row(i+t)[6] for t in (-4, 0, 2))
        assert prior[710] and high[943] and low[710] and not low[943]
        assert not any(prior[n] for n in (899, 1350, 926))
        assert (prior[832] or prior[248] or prior[1019]) == (not advance)
        assert byte(prior, counter) == byte(high, counter) == pc + offset
        assert byte(low, counter) == pc + offset + advance
        assert low[898] == low[741] == direct
        assert low[414] == low[48] == (not direct)
        if direct:
            assert high[182] and high[272]
            assert not any(high[n] for n in (862, 273, 1286, 646, 967, 1002, 0, 236))
        else:
            if offset == 11:
                assert high[10] and high[967]
            else:
                assert high[10] and (high[862] or high[273] or (high[1286] and high[646]))
            assert low[438] and low[1235]

    for x in range(256):
        read(6, True)
        # Later iterations arrive via the taken branch bypass.
        if x == 0:
            count(6, True)
        else:
            # At this boundary 832 still inhibits the ordinary increment.
            # The carry from adding $FA selects the branch bypass instead.
            load, target, accepted = (row(i+t)[6] for t in (-4, 0, 2))
            assert load[899] and load[832] and not load[850]
            assert not load[1110] and load[771] and not load[1446]
            assert load[1146] and not load[206] and load[465] and load[430]
            assert not target[1581] and target[1570] and target[1472] and not target[379]
            assert target[862] and target[10] and target[1011]
            assert accepted[1011] and not accepted[1214] and not accepted[248] and accepted[879]
            assert (byte(accepted, ir) ^ 255) == 0x95
            assert byte(load, counter) == byte(target, counter) == pc + 6
            assert byte(accepted, counter) == pc + 7
        i += 6
        read(7, False)
        count(7, True, direct=True)
        i += 6
        dummy = row(i)[6]
        assert dummy[421] and dummy[89] and dummy[1156] and not dummy[539]
        assert byte(dummy, addr) == 0
        count(8, False, direct=True)
        i += 6
        write = row(i)[6]
        source_row = i - 4
        source = row(source_row)[6]
        assert not source[534] and byte(source, unchanged[:8]) == 0
        assert write[421] and not write[1156] and not write[539]
        assert byte(write, addr) == x and byte(write, db) == 0
        count(8, False)
        i += 6
        # The first TXS read advances PC even when RDY is low. The
        # following cycles keep both the new PC and the old address.
        count(8, True)
        assert row(i-4)[6][639] and row(i-4)[6][821]
        first = i
        while not row(i)[6][89]:
            read(8, True, False)
            v, q = row(i)[6], row(i+2)[6]
            assert v[197] and q[197] and v[248] and q[248]
            assert v[1384] and v[1125] and not v[879] and not q[879]
            stalls[x] = stalls.get(x, 0) + 1
            i += 6
            count(9, False)
            saved = row(i-4)[6]
            assert saved[248] and not saved[639] and not saved[821]
        # The TIA sets WSYNC two samples after the write. Follow the
        # feedback until horizontal clear, including the release edge.
        write_time = first - 6
        while carry < write_time - 12:
            check_loop_carry(carry)
            carry += 6
        assert carry == write_time - 12
        # First dummy read, then the accepted TXS of the preceding
        # iteration. Follow the latch across every intervening edge.
        gap_start = write_time - (6 if x == 0 else 60)
        if x == 0:
            check_loop_decode(write_time-18, True)
        check_loop_decode(write_time-6, False)
        assert not row(gap_start)[7][1482]
        for j in range(gap_start, write_time, 6):
            check_loop_decode(j-6, True)
            low, high = row(j-4)[6], row(j)[6]
            assert low[710] and low[1131] and low[402] == high[402] == 0
            assert row(j+1)[7][646] == high[1156] == 1
            for t in (j+5, j+6):
                assert row(t)[6][89] == row(t)[7][769] == 1
        for j in range(gap_start+1, write_time+2):
            prev, old = row(j-1)[6:]
            tia = row(j)[7]
            check_wsync_step(old, tia)
            assert prev[421] == prev[1171] == old[1123] == tia[124]
            assert not tia[332] and not tia[1482]
        if x == 3:
            rsync_time = write_time + 2
            assert row(rsync_time)[7][826]
        if x == 66:
            assert write_time + 2 == rsync_time + 6*63*11
            assert first < i
            seed = rsync_time + 6
            for k in range(9*456):
                v = row(seed+k)[7]
                assert not v[826]
                if k % 456 == 0:
                    assert v[406] and not v[56] and not v[398]
                    assert byte(v, [2408, 1011, 1103, 1275, 226, 2339]) == 0
        if first < i:
            assert not write[1237] and not write[1493]
            assert byte(write, addr) % 64 == 2
            assert not row(write_time+2)[7][406]
            line_start = check_wait_line(write_time, i)
            if x == 66:
                assert line_start == seed + 9*456
        for k in range(write_time+2, i+1):
            old = row(k-1)[7]
            c, t = row(k)[6:]
            clear = t[2337] and t[232]
            check_wsync_step(old, t)
            assert c[89] == t[769]
            if first < i:
                if k == write_time+2:
                    assert t[332]
                if k < i-4:
                    assert not clear
                elif k == i-4:
                    assert clear
            if k >= i-4:
                assert not t[332]
        read(8, True)  # TXS
        assert row(i-4)[6][248] == (first < i) and not row(i)[6][248]
        assert byte(row(i+2)[6], unchanged[:8]) == 0
        assert byte(row(i)[6], x_nodes) == x
        loaded = row(i+2)[6]
        assert loaded[879] and byte(loaded, ir) ^ 255 == 0x9A
        assert not loaded[1350] and not loaded[926] and loaded[596] and loaded[959]
        i += 6
        read(9, False)
        count(9, False)
        dummy = row(i)[6]
        assert dummy[245] and not dummy[1011] and not dummy[1536]
        txs = row(i+2)[6]
        assert txs[1263] and txs[874] and not txs[1186] and not txs[654]
        # No competing register, ALU, precharge or address/data bus drive.
        assert not any(txs[n] for n in (801, 1698, 1700, 129, 214, 325, 534, 1060, 140, 943))
        assert byte(txs, x_nodes) == byte(txs, sb_nodes) == byte(txs, s_nodes) == x
        i += 6
        read(9, True)  # INX
        count(9, True)
        loaded = row(i+2)[6]
        assert loaded[879] and (byte(loaded, ir) ^ 255) == 0xE8
        assert not any(loaded[n] for n in (1186, 1180, 1350, 926))
        i += 6
        read(10, False)
        count(10, False)
        dummy = row(i)[6]
        inc = row(i+2)[6]
        assert not dummy[1011] and inc[1180] and not inc[1186]
        for phase in (dummy, inc):
            assert not any(phase[n] for n in idb_switches)
            assert byte(phase, idb) == 255
        assert inc[1263] and inc[549] and inc[921] and inc[1068]
        assert byte(inc, x_nodes) == byte(inc, sb_nodes) == x
        i += 6
        read(10, True)  # BNE
        count(10, True)
        alu = row(i)[6]
        y = (x + 1) % 256
        assert byte(alu, left) == x and byte(alu, right) == 0
        assert alu[921] and not alu[1165] and not alu[1372]
        assert (byte(alu, inverted_sum) ^ 255) == y
        branch = row(i+2)[6]
        assert branch[879] and (byte(branch, ir) ^ 255) == 0xD0
        assert not branch[1350] and not branch[926]
        assert all(branch[n] for n in (129, 214, 1186, 1060))
        assert byte(branch, x_nodes) == byte(branch, sb_nodes) == byte(branch, idb) == y
        assert byte(branch, s_nodes) == x
        assert branch[69] == (y >= 128)
        assert branch[627] == branch[1544] == (y == 0)
        i += 6
        read(11, False)
        count(11, True)
        operand, transfer = row(i)[6], row(i+2)[6]
        assert not branch[248] and not branch[646] and branch[967]
        assert branch[1085] == operand[1085] == operand[596] == (not branch[1544])
        assert not operand[449] and not operand[1154]
        assert operand[1380] == transfer[1380] == transfer[666] == (y != 0)
        i += 6
        read(12, y == 0)  # Discarded unless the increment wrapped.
        seq = row(i)[6]
        assert seq[660] == seq[666] == (y != 0)
        assert seq[862] == seq[539] == branch[1544]
        if y:
            assert all(transfer[n] for n in (863, 1060, 549, 437, 639))
            assert byte(transfer, idb) == byte(transfer, sb_nodes) == byte(operand, db)
            assert seq[921] and seq[1165] and not seq[1372]
            assert byte(seq, left) == 0xFA and byte(seq, right) == 12
            assert (byte(seq, inverted_sum) ^ 255) == 6
            load = row(i+2)[6]
            assert load[1015] and load[639] and not load[821]
            assert transfer[832] and seq[379] and not seq[770] and not seq[1708]
            assert seq[19] and seq[899] and load[414] and load[48] and load[1235]
            # Include every intervening PHI1, even during a WSYNC hold.
            for t in range(source_row + 6, i + 21, 6):
                cells = row(t)[6]
                assert not cells[534] and byte(cells, unchanged[:8]) == 0
                if i - 4 <= t <= i + 14:
                    assert not cells[1186] and byte(cells, x_nodes) == y
            assert not seq[248] and not seq[959] and seq[1154]
            assert seq[1380] == load[1380] == load[666] == 0
            i += 6
            target = row(i)[6]
            assert not target[666] and target[862] and target[539]
    assert stalls == {2: 42, 66: 68}
    # This identifies the phase in this capture only.
    assert [p for p in range(76) if predict_waits(p) == stalls] == [0]
    assert predict_waits(0, rsync=False) == {2: 42, 66: 56}
    assert predict_waits(0, mirrors=False) == {2: 42}
    assert predict_waits(0, select=False) == {**stalls, 130: 68, 194: 68}
    print("256 clear-loop iterations, WSYNC hold cycles", stalls)


if cart[:12] == bytes.fromhex("78 d8 a2 00 a9 00 95 00 9a e8 d0 fa"):
    check_clear_loop()
