"""Generate the startup CPU switch tables and closed-path certificates.

Run after generating Ready and ResetVector into the output directory.
Optional --audit checks the selected storage and keeper rules against
an independent netlist directory and reports unmatched single-channel
storage sites and new 1373 enable rules. No trace, cartridge or CPU evaluator is required.
Optional --bne takes the engine template for opcode 208 and the switch
union additions as JSON and emits the proofs for the first branch.
"""

import argparse
import re
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import cpu_read
import cpu_store
import cpu_cursor
import cpu_first
import cpu_entry
import cpu_loop
import cpu_vector
import cpu_reset
import cpu_inputs
import cpu_vectors
from visual_channels import index

if not __debug__:
    raise SystemExit("enable assertions")

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("source", type=Path)
parser.add_argument("--audit", type=Path)
parser.add_argument("--bne", type=Path, nargs=2, metavar=("ROW", "DELTA"))
parser.add_argument("--output", type=Path, required=True)
parser.add_argument("--network", type=Path, help="numeric channel input for the checked instruction paths")
options = parser.parse_args()


def read(stem, digest):
    raw = (options.source / f"{stem}.js").read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError("wrong Visual6502 input: " + stem)
    return raw.decode()


ts = read("transdefs", "d49b4a9b3c4969048ca6a82d5c2338d3699fb96cee25b34e85630854cd8443d2")
ss = read("segdefs", "52bec71bdee12e8bca8bffb15753a9472b17c3e69878f1bb1fc8881ca7356e2e")
ns = read("nodenames", "82d676dabc3e190a50c1ac41b44c0e30c5d0a4675d30827333427ae67eefdf37")
N, G, V = 1725, 558, 657
edges = [
    tuple(map(int, e))
    for e in re.findall(r"'t(\d+)', *(\d+), *(\d+), *(\d+)", ts)
]
assert [e[0] for e in edges] == list(range(3510))
pulls = {}
for n, sign in re.findall(r"\[ *(\d+),'([+-])'", ss):
    assert pulls.setdefault(int(n), sign == "+") == (sign == "+")
names = {
    key: int(value)
    for key, value in re.findall(r'^"?([^" :]+)"?: *(\d+),', ns, re.MULTILINE)
}
assert names["vss"] == G and names["vcc"] == V

# Complete incidence. Parallel identical switches have the same Boolean
# effect. Self loops cannot add a destination. A VSS-gated device is off.
# Rail rows are empty because a path may end but never continue at a rail.
_, raw = index(edges)
adj = {
    n: [] if n in (G, V) else sorted(set(
        (g, m) for g, m in raw.get(n, []) if g != G and m != n
    ))
    for n in range(N)
}
channels = {(g, min(a, b), max(a, b)) for _, g, a, b in edges if g != G and a != b}
assert len(channels) == 3220
if options.network:
    with options.network.open("w") as output:
        print(N, len(channels), file=output)
        print(*(int(pulls.get(i, False)) for i in range(N)), file=output)
        for channel in sorted(channels):
            print(*channel, file=output)
assert all(
    (g, a) in adj[b] for a in adj for g, b in adj[a] if b not in (G, V)
)
live = [n for n in adj if adj[n]]
pull = {n: n == V or (bool(adj[n]) and pulls[n]) for n in adj}
IR = [310, 119, 1300, 1620, 927, 1609, 1675, 541]
DB = [1005, 82, 945, 650, 1393, 175, 1591, 1349]
A = [737, 1234, 978, 162, 727, 858, 1136, 1653]
X = [1216, 98, 1, 1648, 85, 589, 448, 777]
Y = [64, 1148, 573, 305, 989, 615, 115, 843]
S = [1403, 183, 81, 1532, 1702, 1098, 1212, 1435]
AB = [153, 107, 707, 825, 364, 1513, 1307, 28, 1062, 907, 768, 92, 668]
ALU = [977, 1432, 704, 96, 1645, 1678, 235, 1535]
ks = defaultdict(list)
store = set(A + X + Y + S + [
    24, 52, 92, 95, 101, 226, 315, 407, 530, 590, 599, 653, 668, 698,
    768, 907, 1062, 1142, 1160, 1167, 1248, 1332, 1338, 1450,
    1522, 1529, 1627, 1651, 1674, 1680,
])
store.update(cpu_cursor.isolates)
store.update(cpu_first.isolates | cpu_entry.isolates)
store.update(cpu_vector.isolates)
store.update(cpu_reset.isolates)
assert all(adj[n] and not pull[n] and n not in DB for n in store)


def only(seq):
    item, = seq
    return item


def side(n, g):
    return only(m for gate, m in adj[n] if gate == g)


def gate(n, m):
    return only(g for g, end in adj[n] if end == m)


def keeper(n, bit, old, off):
    ks[n].append((bit, sorted(old), sorted(off)))


# Clocked pass latches. The first guard spans the remaining low samples.
# The second covers the falling edge only on an accepted CPU clock.
for n in live:
    if len(adj[n]) == 1 and adj[n][0][0] == 943 and n not in (633, 940, 1059, 1585):
        assert not pull[n]
        for bit in (0, 1):
            keeper(n, bit, [(943, 0)], [943])
            keeper(n, bit, [(89, 1)], [943])

# Recover both inverters and every competing read/write channel.
registers = {}
for n in A + X + Y:
    back = side(n, 943)
    inv = gate(back, G)
    assert adj[inv] == [(n, G)] and pull[inv] and pull[back]
    wr = only(g for g, m in adj[n] if g != 943)
    outputs = [g for g, m in adj[back] if m not in (n, G)]
    registers[n] = inv, back, wr, outputs
    for bit in (0, 1):
        keeper(n, bit, [(inv, 1 - bit), (back, bit)], [wr] + (outputs if bit else []))

# The address feedback driver uses complementary pass/pull-down gates.
for n in AB:
    back = side(n, 943)
    inv, src = gate(back, G), gate(back, V)
    assert adj[inv] == [(n, G)] and adj[src] == [(inv, G)]
    assert pull[inv] and pull[src] and not pull[back]
    sel = only(g for g, m in adj[n] if g != 943)
    assert sel in (639, 821)
    assert sorted(g for g, m in adj[side(n, sel)]) == sorted([sel, 710])
    for bit in (0, 1):
        keeper(n, bit, [(inv, 1 - bit), (back, bit), (src, bit)], [710])

# Input synchronizers whose cross-coupled feedback is interrupted
# by a clock or reset channel.
for bit in (0, 1):
    keeper(854, bit, [(975, 1 - bit)], [943])
    keeper(1132, bit, [(717, 1 - bit), (1087, bit)], [1382 if bit else 1036])

for n in ALU:
    off = [g for g, m in adj[n]]
    assert off == [437, 859, 1068] and not pull[n]
    for bit in (0, 1):
        keeper(n, bit, [(879, 0)], off)
        keeper(n, bit, [(859, 0)], off)


cpu_entry.feedback(IR, side, gate, keeper)


def audit(path):
    def numbers(name):
        return list(map(int, (path / name).read_text().split()))

    count, k, *values = numbers("net.txt")
    assert count == N and k == len(channels)
    assert values[:N] == [int(pulls.get(n, False)) for n in range(N)]
    devices = list(zip(*[iter(values[N:])] * 3, strict=True))
    assert {(g, min(a, b), max(a, b)) for g, a, b in devices} == channels
    missing = store & set(numbers("exclude.txt"))
    assert missing <= {1036} | read_sites, sorted(missing)
    extra = []
    lines = (path / "keep.txt").read_text().splitlines()
    assert len(lines) == int(lines[0]) + 1
    candidates = defaultdict(list)
    for line in lines[1:]:
        n, bit, length, *row = map(int, line.split())
        old = sorted(zip(*[iter(row[:2 * length])] * 2, strict=True))
        count, *tail = row[2 * length:]
        if tail[count:] == [0]:
            candidates[n].append((bit, old, sorted(tail[:count])))
    assert "698 0 2 1290 0 1481 1 0 1 248" in lines[1:]
    for n, rows in ks.items():
        for k in rows:
            if k in candidates[n]:
                continue
            assert n == 1373 and k[1] in ([(248, 0)], [(862, 1)]) and k[2] == [943], (n, k)
            extra.append((n, k))
    if extra:
        print("Additional keeper clauses requiring independent checks:", extra)
    print(f"Compared {kinds()} against {path}, unmatched storage sites: {sorted(missing)}")


def kinds():
    return f"{len(channels)} normalized channels, {len(store)} storage nodes, {sum(map(len, ks.values())) + 1} keepers"


def bitstr(b):
    return ("false", "true")[b]


def series(seq):
    items = ", ".join(map(str, seq))
    return "[ " + items + " ]" if items else "[]"


def levels(ls):
    return series(f"({n}, {bitstr(b)})" for n, b in ls)


def row(n):
    guarded = [(b, old, [(g, 0) for g in off]) for b, old, off in ks[n]]
    if n == 698:
        # The low feedback path through 912 is enabled when 248 is high.
        guarded.append((0, [(1290, 0), (1481, 1)], [(248, 1)]))
    keep = series(
        f"({bitstr(b)}, {levels(old)}, {levels(post)})"
        for b, old, post in guarded
    )
    return f"({series(adj[n])}, {bitstr(pull[n])}, {bitstr(n in store)}, {keep})"


def write(name, text):
    (options.output / f"{name}.antt").write_text(
        "-- Generated by tools/cpu-cells.py from the pinned Visual6502 revision D.\n" + text
    )


def silicon():
    # Keep lookup depth logarithmic without a large sequential reduction.
    parts = [f"""-- {kinds()}. External inputs remain unconstrained.
from RattleGenerated.Prelude use ℕ, true, false, [], cond, ltb, leb, ◌∷◌, ◌+◌, ◌&&◌, ◌≡◌
from Rattle.dragster.crate.proofs.Tia use Wire
from Rattle.dragster.crate.proofs.CpuConduction use Row, Net, Chip
"""]
    def branch(lo, hi, depth=0):
        pad = "  " * (depth + 1)
        if lo + 1 == hi:
            return row(lo) if lo < N else "([], false, false, [])"
        mid = (lo + hi) // 2
        sub = (depth + 1) % 5
        left, right = branch(lo, mid, sub), branch(mid, hi, sub)
        body = f"cond (ltb n {mid})\n{pad}({left})\n{pad}({right})"
        if depth:
            return body
        key = f"rows{lo}to{hi}"
        parts.append(f"abbrev {key} : ℕ → Row\n{key} n = {body}\n")
        return f"{key} n"

    name = branch(0, N + 1)
    parts.append(f"""abbrev pub switches : Net
switches n = {name}

-- The first indexed store uses the same rule on every adjacent
-- pair, including all intermediate phases, from sample 38 through
-- sample 75 of the running CPU. There is no condition on RDY.
abbrev pub Circuit : (ℕ → Wire) → Type 0
Circuit c = (t : ℕ) → (leb 38 t && ltb t 75) ≡ true →
  Chip switches (c t) (c (t + 1))

-- The running history begins nine samples after the vector origin.
-- Use the same law without gaps, including the first vector read.
abbrev pub VectorCircuit : (ℕ → Wire) → Type 0
VectorCircuit c = (t : ℕ) → (leb 5 t && ltb t 84) ≡ true →
  Chip switches (c t) (c (t + 1))

-- At the socket origin the first vector read is sample 9. Include
-- the precharge at sample 3 and every transition to running +75.
abbrev pub BootCircuit : (ℕ → Wire) → Type 0
BootCircuit c = (t : ℕ) → (leb 2 t && ltb t 87) ≡ true →
  Chip switches (c t) (c (t + 1))

-- The reset history is aligned with PH0. Start at the first
-- sampled high, and continue through both vector reads and entry.
abbrev pub ResetCircuit : (ℕ → Wire) → Type 0
ResetCircuit c = (t : ℕ) → (leb 2 t && ltb t 141) ≡ true →
  Chip switches (c t) (c (t + 1))
""")
    write("CpuSilicon", "\n".join(parts))


# Boundary facts are discharged by CpuBoundary. Instruction bits here
# are the existing startup specifications. The sampled operands are
# LDX immediate, STA zero-page,X and LDA immediate.
facts = {
    39: {89: 1, 985: 1, 646: 1, 1011: 0},
    41: {1186: 1},
    45: {89: 1, 1536: 1},
    51: {89: 1, 1420: 1},
    53: {534: 1},
    57: {89: 1},
    59: {1438: 1},
    63: {89: 1, 1536: 1, 1011: 0, 971: 0},
    65: {1011: 0},
    69: {89: 1, 1567: 0, 971: 1, 862: 0, 646: 0},
}
codes = {39: 0xA2, 45: 0xA2, 51: 0xA9, 57: 0xA9, 63: 0x95, 69: 0x95}
operands = (39, 63, 51)


def seed(t):
    high = int(t % 6 in (1, 2, 3))
    result = {943: high, 710: 1 - high, **facts.get(t, {}), **cpu_vectors.extra.get(t, {})}
    if t in codes:
        result.update({n: 1 - ((codes[t] >> i) & 1) for i, n in enumerate(IR)})
    if t in operands:
        result.update({n: 0 for n in DB})
    return result


def paths(n, w, default):
    # All nodes reached with known high gates, or, dually, all nodes
    # that might be reached before the unknown gates have been resolved.
    route = {n: ()}
    todo = [n]
    for x in todo:
        for g, m in adj[x]:
            if m not in route and w.get(g, default):
                route[m] = route[x] + ((g, m),)
                todo.append(m)
    return route


def resolve(n, v, w):
    sure = paths(n, w, False)
    if G in sure:
        return 0, ("low", sure[G])
    possible = paths(n, w, True)
    if G not in possible:
        for m in sure:
            if pull[m]:
                return 1, ("high", sure[m], tuple(possible))
        if len(possible) == 1 and n in store and n in v:
            return v[n], ("isolated",)
    if n in v:
        for i, (bit, old, off) in enumerate(ks[n]):
            if v[n] == bit and all(v.get(x) == b for x, b in old) and all(
                w.get(g) == 0 for g in off
            ):
                return bit, ("keep", i)


def solve(start=None, times=range(39, 76)):
    if start is None:
        start = seed
    values, reasons = {}, {}
    v = {}
    for t in times:
        w = values[t] = start(t)
        reasons[t] = {n: ("seed",) for n in w}
        while True:
            size = len(w)
            for n in live:
                if n not in w:
                    answer = resolve(n, v, w)
                    if answer is not None:
                        w[n], reasons[t][n] = answer
            if size == len(w):
                break
        v = w
    return values, reasons


def fields(mod, ty):
    text = (options.output / f"{mod}.antt").read_text()
    decl = text.split(f"abbrev pub {ty} :", 1)[1].split("\n\n", 1)[0]
    return [
        line.strip().removesuffix(" ×")
        for line in decl.splitlines()[2:]
        if line.strip().startswith("(")
    ]


def mentioned(line, binder):
    # Select the actual register bits and gate inputs read by the legacy
    # predicates. The checker unfolds their own device lists independently.
    plain = re.sub(r"on [prquvst] \d+ \d+ \w+", "", line)
    result = {(binder[w], int(n)) for w, n in re.findall(r"\b([prquvst]) (\d+)", plain)}
    for w, n, m in re.findall(r"on ([prquvst]) (\d+) (\d+) \w+", line):
        result.update((binder[w], g) for g, y in adj[int(n)] if y == int(m))
    return result


def zero_goals():
    for ty, samples, count in [
        ("ZeroPath", dict(u=63, q=65, r=69, p=71, v=75), 109),
        ("Data", dict(v=63, p=65), 40),
        ("Latch", dict(r=63, p=65, v=69), 83),
        ("Latch", dict(r=69, p=71, v=75), 83),
        ("Sum", dict(v=69), 66),
    ]:
        lines = fields("ResetVector", ty)
        assert len(lines) == count
        yield ty, samples, [mentioned(line, samples) for line in lines]


def buffers():
    text = (options.output / "Ready.antt").read_text()
    body = text.split("abbrev pub Buffers")[1].split("abbrev pub pads")[0]
    rows = re.findall(r"Buffer v ab\d+ (\d+) (\d+) (\d+) (\d+) (\d+)", body)
    assert len(rows) == 13
    return [tuple(map(int, row)) for row in rows]


controls = [
    (65, 1263), (65, 549), (65, 437), (65, 1564), (65, 229), (65, 203),
    (65, 639), (65, 821), (69, 921), (71, 1015), (71, 639), (71, 821),
    (69, 1165), (69, 1372),
]


def zero_needs():
    result = set(controls)
    for ty, samples, goals in zero_goals():
        for inputs in goals:
            for t, n in inputs:
                if n in values[t]:
                    result.add((t, n))
                else:
                    # The high address selector is on here, so the
                    # disabled-latch implication needs no old address.
                    assert ty == "Latch" and t == 63 and (65, 821) in inputs
    for t in (69, 75):
        result.update((t, n) for row in buffers() for n in row)
    return result


def index_needs():
    result = set()

    def need(ts, ns):
        result.update((t, n) for t in ts for n in ns)

    need([41, 42, 47, 48], [1331, 1698, 1263, 801])
    need([42, 46, 48, 52], [534, 1186, 325])
    need([41, 42, 47, 48, 53], [654, 874, 1468, 1700])
    need([43, 44, 45, 49, 50, 51], [654, 874, 534, 325, 1186, 1331, 1698, 1263, 801])
    need(list(range(39, 66)), [943, 710])
    need([41, 42], X)
    need([53], [534])
    need([39, 45, 51, 57, 63], [89])
    result.update(cpu_vectors.requests(A, X, registers))
    return result


def dependencies(t, n, why):
    if why[0] == "seed":
        return []
    if why[0] == "keep":
        _, old, off = ks[n][why[1]]
        return [(t - 1, n)] + [(t - 1, x) for x, b in old] + [(t, g) for g in off]
    if why[0] == "isolated":
        return [(t - 1, n)] + [(t, g) for g, m in adj[n]]
    result = [(t, g) for g, m in why[1]]
    if why[0] == "high":
        mask = why[2]
        result.extend((t, g) for x in mask for g, m in adj[x] if m not in mask)
    return result


def closure(requests, source=None):
    entries = {}
    if source is None:
        source = reasons

    def visit(t, n):
        if (t, n) in entries:
            return
        why = source[t][n]
        for pair in dependencies(t, n, why):
            visit(*pair)
        entries[t, n] = why

    for pair in sorted(requests):
        visit(*pair)
    return entries


values, reasons = solve()
requests = index_needs() | zero_needs()
entries = closure(requests)
bus_values, bus_reasons = solve(lambda t: cpu_store.seed(t, IR))
bus_entries = closure(cpu_store.requests, bus_reasons)
cursor = cpu_cursor.prepare(fields, mentioned, buffers, IR, DB, solve, closure)
first = cpu_first.prepare(fields, mentioned, buffers, DB, solve, closure)
pads = [row[-1] for row in buffers()]
prologue = cpu_entry.prepare(Path(__file__).resolve().parents[1], fields, mentioned, IR, DB, pads, A, X, solve, closure)
pre = cpu_vector.direction(solve, closure)
loading = cpu_vector.prepare(options.output, fields, mentioned, buffers, IR, DB, solve, closure)
reset = cpu_reset.prepare(options.output, adj, solve, closure)

# Keep the incident table complete. Limit storage and feedback laws to
# components used by a selected path or a symbolic register proof.
# Both possible levels of each selected latch obey the same rule.
retained = {n for (_, n), rule in entries.items() if rule[0] == "keep"}
retained.update(n for (_, n), rule in bus_entries.items() if rule[0] == "keep")
retained.update(n for (_, n), rule in cursor[1].items() if rule[0] == "keep")
retained.update(n for (_, n), rule in first[1].items() if rule[0] == "keep")
retained.update(n for (_, n), rule in prologue[1].items() if rule[0] == "keep")
retained.update(n for tr in (pre[0], loading[1]) for (_, n), rule in tr.items() if rule[0] == "keep")
retained.update(n for (_, n), rule in reset[1].items() if rule[0] == "keep")
retained.update(cpu_first.feedback)
retained.update(A + X + Y + [1011, 459])
retained.update(gate(side(n, 654), G) for n in S)
ks = defaultdict(list, {n: laws for n, laws in ks.items() if n in retained})
isolates = {n for (_, n), rule in entries.items() if rule[0] == "isolated"}
isolates.update(n for (_, n), rule in bus_entries.items() if rule[0] == "isolated")
isolates.update(n for (_, n), rule in cursor[1].items() if rule[0] == "isolated")
isolates.update(n for (_, n), rule in first[1].items() if rule[0] == "isolated")
isolates.update(n for (_, n), rule in prologue[1].items() if rule[0] == "isolated")
isolates.update(n for tr in (pre[0], loading[1]) for (_, n), rule in tr.items() if rule[0] == "isolated")
isolates.update(n for (_, n), rule in reset[1].items() if rule[0] == "isolated")
store.intersection_update(isolates | set(A + X + Y + S))
assert all(len(adj[n]) == 1 and adj[n][0][0] == 710 and not pull[n] for n in cpu_store.latches)
store.update(cpu_store.latches)
# The reset tap is a floating, single-channel node whenever 943 is low.
# Its storage rule is independent of the guards on clocked pass latches.
assert adj[1036] == [(943, 67)] and not pull[1036]
assert adj[67] == [(943, 449), (943, 1036), (1395, G)] and pull[67]
store.add(1036)
read_sites = cpu_read.setup(adj, pull, store, keeper)
cpu_loop.setup(adj, pull, store, ks, keeper, S, side, gate)
if options.audit is not None:
    audit(options.audit)
silicon()
print(f"{len(requests)} selected signals, {len(entries)} terms including support")


def product(terms):
    value = "refl"
    for term in reversed(list(terms)):
        value = f"({term}, {value})"
    return value


def both(terms):
    value = "refl"
    for term in reversed(list(terms)):
        value = f"shut {term} ({value})"
    return value


def symbol(t, n):
    return f"w{t}x{n}"


def ref(t, n):
    return f"({symbol(t, n)} c h s)"


def link(t, n, m, witness):
    gates = [g for g, y in adj[n] if y == m]
    assert gates
    if len(gates) == 1:
        return witness
    formula = " || ".join(f"c {t} {g}" for g in gates)
    return f"(let link : ({formula}) ≡ true = grind_qf only {witness} in link)"


def walk(t, n, path):
    terms = []
    for g, m in path:
        terms.append(link(t, n, m, ref(t, g)))
        n = m
    return product(terms)


def closed(t, n, mask):
    return both("refl" if m in mask else ref(t, g) for g, m in adj[n])


def stages():
    chunks = ["""-- Each proof carries an enabled path to a driver, a cut against
-- ground, or the storage/feedback guard of the preceding sample.
from RattleGenerated.Prelude use
  ℕ, true, false, [], refl, ◌∷◌, ◌≡◌, ◌||◌, ◌+◌, ◌*◌
from std.Path use ◌∙◌
from Rattle.dragster.crate.proofs.Tia use Wire
from Rattle.dragster.crate.proofs.Fetch use ir
from Rattle.dragster.crate.proofs.Ready use pad-byte
from Rattle.dragster.crate.proofs.CpuConduction use high, low, shut, isolated
from Rattle.dragster.crate.proofs.CpuSilicon use switches, Circuit

abbrev pub Cycle : (ℕ → Wire) → ℕ → Type 0
Cycle c i =
"""]
    pair = []
    for offset in range(3, 9):
        for n in (943, 710):
            pair.append(f"(c (6 * i + {offset}) {n} ≡ {bitstr(seed(offset)[n])})")
    chunks.append("  " + " ×\n  ".join(pair))
    chunks.append("""
abbrev pub Timing : (ℕ → Wire) → Type 0
Timing c = (i : ℕ) → Cycle c i""")
    initial = ["Timing c"]
    inputs = {}
    for t in facts:
        for n, b in facts[t].items():
            inputs[t, n] = f"s.{len(initial)}"
            initial.append(f"(c {t} {n} ≡ {bitstr(b)})")
    for t in codes:
        for n in IR:
            inputs[t, n] = f"grind_qf only s.{len(initial)}"
        initial.append(f"(ir (c {t}) ≡ 0x{codes[t]:02X})")
    for t in operands:
        for n in DB:
            inputs[t, n] = f"grind_qf only s.{len(initial)}"
        initial.append(f"(pad-byte (c {t}) ≡ 0)")
    for t, nodes in cpu_vectors.extra.items():
        for n, b in nodes.items():
            inputs[t, n] = f"s.{len(initial)}"
            initial.append(f"(c {t} {n} ≡ {bitstr(b)})")
    chunks.append("\nabbrev pub Initial : (ℕ → Wire) → Type 0\nInitial c =\n  " + " ×\n  ".join(initial))
    chunks.extend(signal_terms(inputs, entries, values, requests, "Initial"))
    text = "\n".join(chunks)
    write("CpuStages", text + "\n")


def signal_terms(inputs, entries, values, requests, boundary, circuit="Circuit", *, continuous=False):
    for (t, n), why in entries.items():
        label = symbol(t, n)
        public = "pub " if (t, n) in requests else ""
        cut = circuit == "ResetCircuit" and boundary == "Aligned"
        scope = f"Through {cpu_reset.stop(t)}" if cut else circuit
        ty = f"{public}{label} : (c : ℕ → Wire) → {scope} c → {boundary} c → c {t} {n} ≡ {bitstr(values[t][n])}"

        def prior(node):
            return cpu_reset.signal(t - 1, node, t) if cut else ref(t - 1, node)

        net = f"switches (c {t-1}) (c {t}) {n}"
        rule = f"(h {t-1})" if continuous else f"(h {t-1} refl)"
        reset_step = circuit == "ResetCircuit"
        if why[0] == "seed":
            if n in (943, 710) and (t, n) not in inputs:
                i, q = divmod(t - 3, 6)
                expr = f"(s.0 {i}).{2*q+int(n == 710)}"
            else:
                expr = inputs[t, n]
        elif why[0] == "keep":
            j = why[1]
            b, old, off = ks[n][j]
            prev = product(prior(x) for x, k in old)
            after = product(ref(t, g) for g in off)
            field = ".1" * j + ".0"
            latch = f"{rule}.2 {n} refl" if reset_step else f"{rule}.1 {n}"
            expr = f"({latch}){field} {prior(n)} {prev} {after}"
        elif why[0] == "isolated":
            held = f"{rule}.1 {n} refl" if reset_step else f"isolated {net} {rule}"
            expr = f"{held} refl refl refl refl ({closed(t, n, [])}) ∙ {prior(n)}"
        else:
            if reset_step:
                net = f"switches (c {t}) (c {t}) {n}"
                rule += ".0"
            path = why[1]
            via = "(" + series(m for g, m in path) + ")"
            proof = walk(t, n, path)
            if why[0] == "low":
                expr = f"low {net} {via} {rule} refl {proof}"
            else:
                mask = why[2]
                drive = path[-1][1] if path else n
                cut = both(f"({closed(t, i, mask)})" for i in mask)
                expr = (f"high {net} {drive} {via} ({series(mask)}) {rule} refl refl {proof}\n"
                        f"    refl refl ({cut})")
        yield f"\n{ty}\n{label} c h s =\n  {expr}"


stages()


def use_signals(keys):
    names = [symbol(t, n) for t, n in sorted(keys)]
    return ",\n  ".join(", ".join(names[i:i + 7]) for i in range(0, len(names), 7))


def prove(keys):
    inputs = ", ".join(ref(t, n) for t, n in sorted(keys))
    return f"grind_qf only ({inputs})"


def zero():
    uses = zero_needs()
    chunks = [f"""-- Specialize the first indexed store to its physically sampled
-- operand and loaded X value. These are separate switch proofs on
-- adjacent samples, not an assumption about the ALU or address bus.
from RattleGenerated.Prelude use ℕ, true, false, ◌≡◌
from Rattle.dragster.crate.proofs.Tia use Wire
from Rattle.dragster.crate.proofs.ResetVector use Data, Sum, ZeroPath, Latch
from Rattle.dragster.crate.proofs.Ready use Buffers
from Rattle.dragster.crate.proofs.CpuSilicon use Circuit
from Rattle.dragster.crate.proofs.CpuStages use
  Initial, {use_signals(uses)}
"""]
    calls = {}
    for ty, samples, rows in zero_goals():
        key = f"{ty.lower()}{min(samples.values())}"
        arg = " ".join(f"(c {t})" for t in samples.values())
        terms = [prove(row & uses) for row in rows]
        chunks.append(f"{key} : (c : ℕ → Wire) → Circuit c → Initial c → {ty} {arg}\n"
                      f"{key} c h s = (\n  " + ",\n  ".join(terms) + ")\n")
        calls[key] = f"{key} c h s"
    for t in (69, 75):
        key = f"pads{t}"
        terms = []
        for row in buffers():
            parts = []
            for n in [*row, row[-1]]:
                fields = {(t, n)} | {(t, g) for g, y in adj[n] if y in (G, V)}
                assert fields <= uses
                parts.append(prove(fields))
            terms.append("(" + ",\n   ".join(parts) + ")")
        chunks.append(f"{key} : (c : ℕ → Wire) → Circuit c → Initial c → Buffers (c {t})\n"
                      f"{key} c h s = (\n  " + ",\n  ".join(terms) + ")\n")
        calls[key] = f"{key} c h s"
    names = ["zeropath63", "data63", "latch63", "pads69", "latch69", "pads75", "sum69"]
    terms = [calls[k] for k in names] + [ref(*k) for k in controls]
    chunks.append("""pub first : (c : ℕ → Wire) → Circuit c → Initial c →
  let u = c 63 in let q = c 65 in let r = c 69 in let p = c 71 in let v = c 75 in
  ZeroPath u q r p v × Data u q × Latch u q r × Buffers r ×
  Latch r p v × Buffers v × Sum r ×
  (q 1263 ≡ true) × (q 549 ≡ true) × (q 437 ≡ true) × (q 1564 ≡ true) ×
  (q 229 ≡ true) × (q 203 ≡ true) × (q 639 ≡ true) × (q 821 ≡ true) ×
  (r 921 ≡ true) × (p 1015 ≡ true) × (p 639 ≡ true) × (p 821 ≡ false) ×
  (r 1165 ≡ true) × (r 1372 ≡ false)
first c h s = (
  """ + ",\n  ".join(terms) + ")\n")
    write("CpuZero", "\n".join(chunks))


zero()


def or_term(w, gates):
    expr = f"{w} {gates[0]}"
    for g in gates[1:]:
        expr = f"({expr} || {w} {g})"
    return f"({expr})"


def logic(n, selected, cuts, supply=None):
    # For the current sample, give a direct VSS path when the NOR is
    # active. Otherwise seal the whole cut and exhibit a high source.
    ground = [g for g, m in adj[n] if m == G]
    original = [g for g, m in raw[n] if m == G]
    assert set(ground) == set(original)
    expr = or_term("w", original)
    normalized = or_term("w", ground)
    use = "x" if expr == normalized else (
        f"(let g : {normalized} ≡ true = grind_qf only x in g)"
    )
    proof = f"invert {expr}\n    (λ x. low switches v w {n} [ 558 ] h refl ({use},refl))\n"
    mask = list(selected)
    if supply is None:
        assert pull[n]
        source = f"{n} []"
        path = "refl"
    else:
        assert gate(n, V) == supply
        source = "657 [ 657 ]"
        path = f"({cuts[supply]},refl)"
        mask.append(V)
    if len(ground) == 1:
        off = {ground[0]: "x"}
    else:
        off = {g: f"(let low{g} : w {g} ≡ false = grind_qf only x in low{g})" for g in ground}
    off.update(cuts)
    boundary = both(
        "(" + both("refl" if m in mask else off[g] for g, m in adj[k]) + ")"
        for k in mask
    )
    proof += (f"    (λ x. high switches v w {n} {source} {series(mask)} h refl refl {path}\n"
              f"      refl refl ({boundary}))")
    return f"(w {n} ≡ not {expr})", proof


def pulldown_helper(n):
    assert len(adj[n]) == 1 and adj[n][0][0] == 943
    snippet = [f"pd{n} : (v w : Wire) → Chip switches v w → w 943 ≡ false →",
               f"  (v 943 ≡ false → w {n} ≡ v {n}) × (v 89 ≡ true → w {n} ≡ v {n})",
               f"pd{n} v w h off = ("]
    lines = []
    for guard in [(943, 0), (89, 1)]:
        cases = []
        for b in (0, 1):
            i = ks[n].index((b, [guard], [943]))
            cases.append(f"(λ bit. (h.1 {n}){'.1' * i}.0 bit (old,refl) (off,refl))")
        lines.append(f"  λ old. copy (v {n}) (w {n})\n    " + "\n    ".join(cases))
    return "\n".join(snippet) + "\n" + ",\n".join(lines) + ")\n"


def retained_sample(n, t):
    # The falling edge uses RDY. At the next sample the clock gate
    # has already been closed for one full sample.
    return (f"(pd{n} (c {t+1}) (c {t+2}) (h {t+1} refl) {ref(t+2,943)}).0 {ref(t+1,943)} ∙\n"
            f"      (pd{n} (c {t}) (c {t+1}) (h {t} refl) {ref(t+1,943)}).1 {ref(t,89)}")


def feedback_helpers(n):
    inv, back, wr, outputs = registers[n]
    ty = f"Inverters w {n} {inv} {back}"
    guards = " ".join(f"w {o} ≡ false →" for o in outputs)
    blocker = {o: f"d{o}" for o in outputs}
    bind = " ".join(blocker.values())
    a = logic(inv, [inv], {})[1]
    low_back = logic(back, [back], {**blocker, 943: "off"})[1]
    high_back = logic(back, [back, n], {**blocker, wr: "off"})[1]
    off = {**blocker, wr: "off"}
    restore = []
    for b in (0, 1):
        guard, levels, disabled = ks[n][b]
        assert guard == b and set(dict(levels)) == {inv, back}
        old = product("first" if m == inv else "second" for m, val in levels)
        now = product(off[g] for g in disabled)
        restore.append(f"(λ old first second. (h.1 {n}){'.1' * b}.0 old {old} {now})")
    return f"""fall{n} : (v w : Wire) → Chip switches v w → w 943 ≡ false →
  {guards} {ty}
fall{n} v w h off {bind} =
  ({a},
   {low_back})

rise{n} : (v w : Wire) → Chip switches v w → w {wr} ≡ false →
  {guards} {ty} × (Inverters v {n} {inv} {back} → w {n} ≡ v {n})
rise{n} v w h off {bind} =
  (({a},
    {high_back}),
   λ prev. keep (v {n}) (v {inv}) (v {back}) (w {n}) prev.0 prev.1
     {restore[0]}
     {restore[1]})
"""


def isolated(n, t, cuts):
    assert n in store
    tests = both(cuts[g] for g, m in adj[n])
    return f"isolated switches (c {t-1}) (c {t}) {n} (h {t-1} refl) refl refl refl refl ({tests})"


def register(n, p):
    inv, back, wr, outputs = registers[n]
    v, q = p + 4, p + 6
    sig = f"""reg{n}at{p} : (c : ℕ → Wire) → Circuit c → Initial c →
  Inverters (c {p}) {n} {inv} {back} ×
  (c {v} 943 ≡ true → c {v} {n} ≡ c {p} {back}) ×
  (c {q} 943 ≡ false → c {q} {wr} ≡ false → c {q} {n} ≡ c {v} {n})
reg{n}at{p} c h s ="""
    lines = [sig]
    for t, tag in zip(range(p, v + 1), ["old", "a", "b", "d", "e"], strict=True):
        rising = t > p + 1
        if not rising and cpu_vectors.reading(n, p, A, X):
            lines.append(cpu_vectors.inverters(n, inv, back, t, tag, ref))
            continue
        name = ("rise" if rising else "fall") + str(n)
        chan = wr if rising else 943
        args = " ".join(ref(t, g) for g in [chan] + outputs)
        lines.append(f"  let {tag} = {name} (c {t-1}) (c {t}) (h {t-1} refl) {args} in")
    if (n in X and p == 41) or (n in A and p == 53):
        start = ref(p + 1, n) + " ∙ sym " + ref(p, n)
    else:
        start = isolated(n, p + 1, {g: ref(p + 1, g) for g in [943, wr]})
    lines.append(f"  let first : c {p+1} {n} ≡ c {p} {n} = {start} in")
    if wr == 534 and q == 53:
        end = "absurd (grind_qf only (off," + ref(53, 534) + "))"
    else:
        final = isolated(n, q, {943: "closed", wr: "off"})
        before = isolated(n, q - 1, {g: ref(q - 1, g) for g in [943, wr]})
        end = f"{final} ∙\n     {before}"
    lines.append("  (old,λ _. e.1 d.0 ∙ d.1 b.0 ∙ b.1 a ∙ first ∙ grind_qf only (old.0,old.1),")
    lines.append(f"   λ closed off. {end})\n")
    return "\n".join(lines)


def pass_to(n, m, g):
    assert pull[m] and gate(n, m) == g
    return f"pass switches v w {n} {m} {m} [] h refl refl on on refl refl"


def stack_helpers(n):
    back = side(n, 654)
    pd = gate(back, G)
    inv = side(pd, 943)
    assert gate(inv, G) == n
    neg = logic(inv, [inv, pd], {})
    out = logic(back, [back, n], {874: "off", 1468: "addr", 1700: "send"})
    return f"""{pulldown_helper(pd)}
stack{n} : (v w : Wire) → Chip switches v w →
  {neg[0]} × (w 943 ≡ true → w {pd} ≡ w {inv})
stack{n} v w h =
  ({neg[1]},
   λ on. {pass_to(pd, inv, 943)})

stack-out{n} : (v w : Wire) → Chip switches v w →
  w 874 ≡ false → w 1468 ≡ false → w 1700 ≡ false →
  {out[0]} × (w 654 ≡ true → w {n} ≡ w {back})
stack-out{n} v w h off addr send =
  ({out[1]},
   λ on. {pass_to(n, back, 654)})
"""


def stack(n, p):
    back = side(n, 654)
    pd = gate(back, G)
    inv = side(pd, 943)
    v, q = p + 4, p + 6
    lines = [f"""sp{n}at{p} : (c : ℕ → Wire) → Circuit c → Initial c →
  (c {v} 654 ≡ false → c {v} 874 ≡ false → c {v} {n} ≡ c {p} {n}) ×
  (c {v} {inv} ≡ not (c {v} {n})) ×
  (c {v} 943 ≡ true → c {v} {pd} ≡ c {v} {inv}) ×
  (c {q} 943 ≡ false → c {q} {pd} ≡ c {v} {pd}) ×
  (c {q} {back} ≡ not (c {q} {pd})) ×
  (c {q} 874 ≡ false → c {q} 654 ≡ true → c {q} {n} ≡ c {q} {back})
sp{n}at{p} c h s ="""]
    for t, tag in [(p, "left"), (p + 1, "right"), (q, "last")]:
        args = " ".join(ref(t, g) for g in [874, 1468, 1700])
        lines.append(f"  let {tag} = stack-out{n} (c {t-1}) (c {t}) (h {t-1} refl) {args} in")
    lines.append(f"  let memory = (pd{pd} (c {p}) (c {p+1}) (h {p} refl) {ref(p+1,943)}).0 {ref(p,943)} in")
    lines.append(f"  let first : c {p+1} {n} ≡ c {p} {n} = right.1 {ref(p+1,654)} ∙\n"
                 f"    right.0 ∙ ap not memory ∙ sym left.0 ∙ sym (left.1 {ref(p,654)}) in")
    lines.append(f"  let read = stack{n} (c {v-1}) (c {v}) (h {v-1} refl) in")
    terms = [isolated(n, t, {g: ref(t, g) for g in [654, 874]}) for t in range(v, p + 1, -1)]
    lines.append("  (λ _ _.\n     " + " ∙\n     ".join(terms) + " ∙ first,")
    lines.append(f"   read.0,read.1,λ _. {retained_sample(pd,v)},last.0,λ _. last.1)\n")
    return "\n".join(lines)


def cells(p):
    v, q = p + 4, p + 6
    result = [f"""cells{p} : (c : ℕ → Wire) → Circuit c → Initial c →
  Cells (c {p}) (c {v}) (c {q})
cells{p} c h s ="""]
    terms = []
    for n in A + X + Y:
        result.append(f"  let r{n} = reg{n}at{p} c h s in")
        terms.append(f"r{n}.0.0,r{n}.0.1,r{n}.1,r{n}.2")
    for n in S:
        result.append(f"  let r{n} = sp{n}at{p} c h s in")
        terms.append(",".join(f"r{n}.{i}" for i in range(6)))
    result.append("  (" + ",\n   ".join(terms) + ")\n")
    return "\n".join(result)


def register_bank():
    chunks = [f"""-- Register stages. Every intervening low and high sample participates.
from RattleGenerated.Prelude use
  Bool, ℕ, [], true, false, not, refl, ◌∷◌, ◌≡◌, ◌||◌
from std.Path use ap, sym, ◌∙◌
from Rattle.dragster.crate.proofs.Tia use Wire
from Rattle.dragster.crate.proofs.ResetStart use Cells, XIdle
from Rattle.dragster.crate.proofs.ChipPad use Edge, Tracks
from Rattle.dragster.crate.proofs.CpuConduction use Chip, high, low, shut, isolated, pass
from Rattle.dragster.crate.proofs.CpuSilicon use switches, Circuit
from Rattle.dragster.crate.proofs.CpuStages use
  Initial, {use_signals(index_needs())}

invert : (x : Bool) {{y : Bool}} → (x ≡ true → y ≡ false) →
  (x ≡ false → y ≡ true) → y ≡ not x
invert false lo hi = hi refl
invert true lo hi = lo refl

copy : (x y : Bool) → (x ≡ false → y ≡ false) → (x ≡ true → y ≡ true) → y ≡ x
copy false y lo hi = lo refl
copy true y lo hi = hi refl

abbrev Inverters : Wire → ℕ → ℕ → ℕ → Type 0
Inverters w a i b = (w i ≡ not (w a)) × (w b ≡ not (w i))

keep : (x i b y : Bool) → i ≡ not x → b ≡ not i →
  (x ≡ false → i ≡ true → b ≡ false → y ≡ false) →
  (x ≡ true → i ≡ false → b ≡ true → y ≡ true) → y ≡ x
keep false i b y a d lo hi = lo refl a (d ∙ ap not a)
keep true i b y a d lo hi = hi refl a (d ∙ ap not a)
"""]
    for n in A + X + Y:
        chunks.extend([feedback_helpers(n), register(n, 41), register(n, 47)])
    for n in S:
        chunks.extend([stack_helpers(n), stack(n, 41), stack(n, 47)])
    chunks.extend([cells(41), cells(47)])
    for p in cpu_vectors.samples:
        chunks.extend(register(n, p) for n in A + X + Y)
        chunks.extend(stack(n, p) for n in S)
        chunks.append(cells(p))
    chunks.append(cpu_vectors.vectors())
    return chunks


def idle():
    yield pulldown_helper(1011)
    yield pulldown_helper(459)
    for n in [985, 337, 1214, 879, 786, 1664, 844, 625, 662, 1626]:
        ty, proof = logic(n, [n, 459] if n == 844 else [n], {})
        yield f"gate{n} : (v w : Wire) → Chip switches v w → {ty}\ngate{n} v w h =\n  {proof}\n"
    for n in [895, 702]:
        cell = side(n, 943)
        for phase, mask in [(710, [n, cell, side(cell, 879)]), (943, [n])]:
            ty, proof = logic(n, mask, {phase: "off"})
            key = f"gate{n}off{phase}"
            yield (f"{key} : (v w : Wire) → Chip switches v w → w {phase} ≡ false → {ty}\n"
                   f"{key} v w h off =\n  {proof}\n")
    ty, proof = logic(1186, [1186], {625: "(src x)"}, 625)
    expr = or_term("w", [g for g, m in raw[1186] if m == G])
    yield f"""gate1186 : (v w : Wire) → Chip switches v w → {ty}
gate1186 v w h =
  let src : {expr} ≡ false → w 625 ≡ true = λ x. grind_qf only (x,gate662 v w h) in
  {proof}

link459 : (v w : Wire) → Chip switches v w → w 943 ≡ true → w 459 ≡ w 844
link459 v w h on = {pass_to(459, 844, 943)}

-- The existing instruction-register circuit and the decode stages
-- refer to the identical low and high samples.
refresh-bits : (v q w : Wire) → Edge v q w →
  (q 879 ≡ false → q 119 ≡ v 119) × (q 879 ≡ false → q 1675 ≡ v 1675) ×
  (w 119 ≡ q 702) × (w 1675 ≡ q 895) ×
  (w 119 ≡ q 119) × (w 1675 ≡ q 1675)
refresh-bits v q w edge =
  let h = edge.1.4 in let ph = edge.0 in
  let a : q 1626 ≡ not (q 119) = h.5 in
  let b : q 702 ≡ not (q 1626) = h.6 ph.4 in
  let d : q 337 ≡ not (q 1675) = h.25 in
  let e : q 895 ≡ not (q 337) = h.26 ph.4 in
  let f = h.7 ph.5 ph.6 in let g = h.27 ph.5 ph.6 in
  (h.4 ph.4,h.24 ph.4,f,g,f ∙ grind_qf only (a,b),g ∙ grind_qf only (d,e))
"""
    args = [39, 41, 45, 47, 51, 53, 57, 59, 63, 65]
    lines = ["idle : (c : ℕ → Wire) → Circuit c → Initial c → Tracks c →",
             "  XIdle " + " ".join(f"(c {t})" for t in args),
             "idle c h s track ="]
    for i in range(6, 10):
        t = i * 6 + 3
        lines.append(f"  let a{i} = refresh-bits (c {t}) (c {t+2}) (c {t+6}) (track {i}) in")

    def eq(t, n):
        arg = f"(c {t-1}) (c {t}) (h {t-1} refl)"
        if n in (895, 702):
            phase = 710 if t % 6 == 3 else 943
            return f"gate{n}off{phase} {arg} {ref(t,phase)}"
        if n == 459:
            return f"link459 {arg}"
        if n in (-459, -1011):
            return f"λ _. {retained_sample(-n,t-2)}"
        if isinstance(n, str):
            return n
        return f"gate{n} {arg}"

    write_x = [786, 985, 1664, 844, 459]
    sample_x = [-459, 625, 662, 1186]
    high_x = [337, 895, 1626, 702] + write_x
    saved = [1214, 879, "λ _. a{}.4", "λ _. a{}.5"] + high_x
    groups = [
        [985, 337],
        [-1011, 1214, 879, "a6.1", 337, 895],
        ["λ _. a6.3", 337, 895] + write_x,
        sample_x,
        [x.format(7) if isinstance(x, str) else x for x in saved],
        [-1011, 1214, 879, "a8.1", 337, 895, "a8.0", 1626, 702] + sample_x,
        ["λ _. a8.3", "λ _. a8.2"] + high_x,
        sample_x,
        [x.format(9) if isinstance(x, str) else x for x in saved],
        sample_x,
    ]
    assert sum(map(len, groups)) == 78
    fields = ["(" + ",\n    ".join(eq(t, n) for n in group) + ")"
              for t, group in zip(args, groups, strict=True)]
    lines.append("  (" + ",\n   ".join(fields) + ")\n")
    yield "\n".join(lines)
    yield """pub first : (c : ℕ → Wire) → Circuit c → Initial c → Tracks c →
  Cells (c 41) (c 45) (c 47) × Cells (c 47) (c 51) (c 53) ×
  XIdle (c 39) (c 41) (c 45) (c 47) (c 51) (c 53) (c 57) (c 59) (c 63) (c 65)
first c h s track = (cells41 c h s,cells47 c h s,idle c h s track)
"""


write("CpuIndex", "\n".join(register_bank() + list(idle())))

controls = signal_terms(cpu_store.inputs(IR), bus_entries, bus_values, set(), "Controls")
write("CpuStore", cpu_store.render(controls, adj, registers, A, DB, logic, isolated, ref))

write("CpuCursor", cpu_cursor.render(cursor, IR, DB, fields, mentioned, buffers, adj, bitstr, ref, prove, signal_terms))

write("CpuFirst", cpu_first.render(first, buffers, adj, ref, prove, signal_terms))
boundary, loop_start = cpu_loop.generate(
    options.output, (adj, pull, store, ks), registers, side, gate, A, X, Y, S, DB, pads,
    prologue[2], solve, closure, signal_terms, ref, write)
prologue = cpu_entry.prepare(Path(__file__).resolve().parents[1], fields, mentioned, IR, DB,
                             pads, A, X, solve, closure, boundary)
write("CpuEntry", cpu_entry.render(prologue, fields, mentioned, IR, pads, A, X, ref, prove, signal_terms) + loop_start)
write("CpuVectorHead", cpu_vector.readout(pre, ref, signal_terms))
write("CpuVector", cpu_vector.render(loading, buffers, adj, ref, prove, signal_terms))
input_paths = cpu_inputs.paths(adj, names)
write("InputBank", cpu_inputs.bank(input_paths))
write("InputCharge", cpu_inputs.charging(input_paths))
write("CpuAperture", cpu_reset.aperture(reset, series))
write("CpuReset", cpu_reset.render(reset, ref, prove, signal_terms))

cpu_read.make(adj, pull, store, ks, series, product, both, bitstr, write)

if options.bne:
    import json

    import cpu_bne

    row, delta = (json.loads(p.read_text()) for p in options.bne)
    cpu_bne.table(options.output, row)
    cpu_bne.generator(write, row, delta, (adj, pull, store, ks), DB, pads, Y,
                      fields, solve, closure, signal_terms, ref)
