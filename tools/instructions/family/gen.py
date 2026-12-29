"""Write the transistor network, boundary templates and symbolic paths."""

import sys
from pathlib import Path

D = Path(__file__).parent


def ints(f):
    return list(map(int, (D / f).read_text().split()))


f = ints("net.txt")
n, k = f[0], f[1]
pull = f[2 : 2 + n]
ch = [tuple(f[2 + n + 3 * i : 5 + n + 3 * i]) for i in range(k)]
import re

src = (D / "circuit.hpp").read_text()
S, V = (
    [int(x) for x in re.search(r"S\s*=\s*(\d+)\s*,\s*D\s*=\s*(\d+)", src).groups()]
    if re.search(r"S\s*=\s*(\d+)\s*,\s*D\s*=\s*(\d+)", src)
    else (0, 0)
)


def arr(name):
    return [
        int(x)
        for x in re.search(name + r"\s*(?:\[[^\]]*\])?\s*=?\s*\{([^}]*)\}", src)[
            1
        ].split(",")
    ]


big = set(ints("big.txt"))
ex = set(ints("exclude.txt"))
par = list(range(n))


def find(x):
    while par[x] != x:
        par[x] = par[par[x]]
        x = par[x]
    return x


for g, a, b in ch:
    if a not in (S, V) and b not in (S, V):
        par[find(a)] = find(b)
nodes = {}
for g, a, b in ch:
    for x in (a, b):
        if x not in (S, V):
            nodes.setdefault(find(x), []).append(x)
# SO and RDY are attached to external drivers. An internal pull is not an unconditional supply.
members = {v for vs in nodes.values() for v in vs}
assert {x for x in range(n) if pull[x] and x not in members and x not in (S, V)} == {
    89,
    1672,
}
assert len(nodes) == 1016
DB = arr("DB")
AB = arr("AB")
o = [n, S, V, len(nodes)]
sizes = []
for r, l in nodes.items():
    l = [S, V] + sorted(set(l))
    at = {x: i for i, x in enumerate(l)}
    sizes.append(len(l))
    o += (
        [len(l)]
        + l
        + [
            pull[x] * (x not in (S, V))
            + 2 * (x not in ex and x not in DB)
            + 4 * (x in big)
            for x in l
        ]
    )
    c = [
        (g, at[a], at[b])
        for g, a, b in ch
        if (a not in (S, V) and find(a) == r) or (b not in (S, V) and find(b) == r)
    ]
    o += [len(c)] + [y for x in c for y in x]
K = ints("keep.txt")
i = 1
ks = []
for _ in range(K[0]):
    s, b, m = K[i : i + 3]
    i += 3
    mem = [(K[i + 2 * j], K[i + 2 * j + 1]) for j in range(m)]
    i += 2 * m
    q = K[i]
    off = K[i + 1 : i + 1 + q]
    i += 1 + q
    q = K[i]
    on = K[i + 1 : i + 1 + q]
    i += 1 + q
    before = [(s, b)] + [x for x in mem if x != (s, b)]
    after = [(x, 0) for x in off] + [(x, 1) for x in on]
    ks += (
        [s, b, len(before)]
        + [y for x in before for y in x]
        + [len(after)]
        + [y for x in after for y in x]
    )
assert i == len(K)
o += [K[0]] + ks
pins = [1171, 89, 159, 103, 1297, 1672] + [
    int(re.search(r"RW\s*=\s*(\d+)", src)[1]),
    int(re.search(r"SYNC\s*=\s*(\d+)", src)[1]),
]
t = (D / "map.ind").read_bytes()
reg = ints("delta.indices")
live = {x for l in nodes.values() for x in l} | set(pins)
live -= {9}  # its only gate, node 866, has no channel, so nothing says what drives it
t = [z if i % n in live else 0 for i, z in enumerate(t)]
for l in (pins, AB, DB, reg, list(t)):
    o += [len(l)] + l
print(*o)
import subprocess

print(
    subprocess.run(
        [str(D / "dump"), *sys.argv[1:]],
        cwd=D,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
)
