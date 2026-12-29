"""Targeted one-field controls over the exact text consumed by wiredcheck."""

from array import array
from collections import defaultdict
from pathlib import Path
import hashlib, re, sys, json

if not __debug__:
    raise SystemExit("Assertions required")
path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("cards.txt")
out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("controls/cards")
out.mkdir(parents=True, exist_ok=True)
source = path.read_bytes()
x = array("I", map(int, source.split()))
idx = 0


def take(n=1):
    global idx
    i = idx
    idx += n
    assert idx <= len(x)
    return i


def read():
    return x[take()]


def lst():
    n = read()
    return take(n), n


tests = defaultdict(list)


def mark(name, reason, at, index=110, mask=1):
    tests[at].append((name, reason, index, mask))


assert read() == 1725
mark("ground", "die", take())
mark("supply", "die", take())
n = read()
assert n == 1016
for j in range(n):
    pos, nodes = lst()
    flags = take(nodes)
    m = read()
    channels = take(m * 3)
    if j == 0:
        assert nodes > 2 and m > 0
        mark("gate", "die", channels)
        mark("channel", "die", channels + 1)
        mark("pull", "die", flags + 2)
        mark("storage", "die", flags + 2, mask=2)
        mark("bus", "die", flags + 2, mask=4)
n = read()
assert n == 1522
for j in range(n):
    take(2)
    l = read()
    b = take(2 * l)
    h = read()
    a = take(2 * h)
    if j == 0:
        assert l > 0 and h > 0
        mark("before", "die", b)
        mark("after", "die", a + 1)
for n in (8, 16, 8):
    assert lst()[1] == n
reg, nr = lst()
templates, nt = lst()
assert nt == 256 * 1725 and nr > 0
mark("template", "anchor", templates + 208 * 1725, 153)
mark("register", "register/read", templates + 154 * 1725 + x[reg])
assert read() == 190
for j in range(190):
    byte = read()
    variant = read()
    nr = read()
    raw = take(nr * 3)
    q = take()
    care = take()
    take(54)
    cyc = read()
    entries = take(25 * cyc)
    addr = take(16)
    operand = take(16)
    after = take(54)
    data = take(8)
    assert read() == 151
    guards = take(302)
    if j == 0:
        assert byte == 0 and cyc > 1 and x[entries + 25 + 16] == 1
        mark("write", "observed", entries + 25 + 17, j)
        mark("firstguard", "guard", guards + 1, j)
        mark("firstcut", "switch", operand, j)
        mark("firstregister", "observed", after, j)
        mark("firstoperand", "register/read", entries + 17, j)
        mark("firstrow", "map", raw, j)
    if j == 110:
        assert byte == 154
        mark("raw", "map", raw)
        mark("state", "observed", after)
        mark("literal", "register/read", entries + 17)
        mark("guard", "guard", guards + 1)
        mark("cut", "switch", operand)
    if j in (153, 154, 155):
        assert byte == 208
    if j == 153:
        mark("fetch", "guard", data, j)
    if j == 154:
        assert cyc > 1 and x[entries + 25 + 16] == 0
        mark("selector", "observed", q, j)
        mark("read", "register/read", entries + 25 + 17, j)
    if j == 155:
        mark("address", "observed", addr, j)
        mark("care", "guard", care, j)
assert read() == 6060
common = take(6060 * 3)
mark("node", "nodes", common + 3)
assert read() == 190
for j in range(190):
    ids, size = lst()
    if j in (0, 110):
        assert size > 1
        mark("zero" if j else "firstzero", "map", ids, j)
        if j:
            mark("pruned", "observed", ids + 1)
for j in range(190):
    row = take(202)
    if j == 0:
        mark("firstview", "view", row, j)
    if j == 110:
        mark("viewcare", "view", row + 2)
    if j == 155:
        mark("viewbyte", "view", row, j)
assert idx == len(x)


def sha(s):
    return hashlib.sha256(s).hexdigest()


def save(p, s):
    if p.is_file():
        assert p.read_bytes() == s, p
    else:
        p.write_bytes(s)


record = []
for i, m in enumerate(re.finditer(rb"\d+", source)):
    if i not in tests:
        continue
    assert x[i] == int(m.group())
    for name, reason, index, mask in tests[i]:
        value = x[i] ^ mask
        s = source[: m.start()] + str(value).encode() + source[m.end() :]
        save(out / (name + ".txt"), s)
        record.append(
            dict(
                name=name,
                reason=reason,
                index=index,
                token=i,
                old=x[i],
                new=value,
                sha256=sha(s),
            )
        )
assert i + 1 == len(x) and len(record) == 34 and len({r["name"] for r in record}) == 34
save(
    out / "manifest.json",
    (json.dumps(dict(input=sha(source), controls=record), indent=2) + "\n").encode(),
)
save(
    out / "index",
    "".join(f"{r['name']} {r['index']} {r['reason']}\n" for r in record).encode(),
)
assert path.read_bytes() == source
print(len(record), "independent one-token mutations, unchanged source", sha(source))
