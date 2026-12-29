"""Generate the local CPU feedback constructor for PHI2 high.

The channel graph picks the loops, voltage formulas and short path hints.
CpuHints checks every hint and keeper against the merged switch table.
For the global order use runpy.run_path(path, {"net": net})["deps"].
"""
from itertools import combinations
from pathlib import Path
import re
import runpy
import sys

if not __debug__:
    raise SystemExit("enable assertions")

source = runpy.run_path(str(Path(__file__).with_name("cpu-order.py")))
net = Path(net if "net" in globals() else sys.argv[1])
graph = source["read"](net)
pull = list(map(int, net.read_text().splitlines()[1].split()))
G, V = 558, 657
pull[V] = 1

# The phase chain sets 943 and clears 710. The direct pulldowns at
# 943 in turn isolate the register and ALU channels below.
chain = {358: 0, 1715: 1, 1399: 0, 1105: 1, 710: 0, 1129: 1, 1467: 0, 943: 1}
off = {48, 325, 414, 437, 534, 549, 654, 741, 801, 859, 874, 898, 1068, 1186, 1263, 1331, 1698}
assert all((943, G) in graph[i] for i in off)
masked = [[(g, t) for g, t in row if g not in off | {710}] for row in graph]
groups = source["loops"](source["dependencies"](masked))
assert sorted(map(len, groups)) == [1] + [2] * 38 + [3] * 16 + [64]

def neighbors(i):
    q = [i]
    for j in q:
        for g, t in masked[j]:
            if t not in (G, V) and t not in q:
                q.append(t)
    return set(q)

def paths(i, prev=()):
    yield prev + (i,)
    if i not in (G, V):
        for j in sorted({t for g, t in masked[i]} - set(prev)):
            yield from paths(j, prev + (i,))

def hints(i):
    lower, upper = [], []
    for path in paths(i):
        end = path[-1]
        if end == G:
            lower.append(path[1:])
        elif pull[end]:
            upper.append(path[1:])
    block = neighbors(i)
    cuts = []
    if upper:
        for k in range(len(block)):
            for xs in combinations(sorted(block - {i}), k):
                cuts.append([i, *xs, V])
    return lower, upper, cuts

def bits(items):
    return "[ " + ",".join(map(str, items)) + " ]" if items else "[]"

def paths_text(items):
    return bits([bits(x) for x in items])

def witness(i):
    return "(" + ",".join(map(paths_text, hints(i))) + ")"

def held(i, mirror, inv, second=None):
    test = f"same (v {i}) (v {mirror}) && same (not (v {i})) (v {inv})"
    if second is not None:
        test += f" && same (v {i}) (v {second})"
    return f"(cond (hold && {test}) (v {i}) (x {i}))"

form = {}
support = {}
def insert(values):
    assert not values.keys() & form.keys()
    for i, f in values.items():
        form[i] = f
        support[i] = sorted(values)

insert({i: "true" if x else "false" for i, x in chain.items()})
for i in sorted(off):
    insert({i: "false"})

# These isolated ALUB terminals have no storage flag. The two
# predecessor tests on each keeper decide whether to retain the bit.
alub = [96, 235, 704, 977, 1432, 1535, 1645, 1678]
for i in alub:
    assert not masked[i]
    insert({i: f"cond (hold && not (v 879 && v 859)) (v {i}) (x {i})"})

# These two sites do have a storage flag and a closed 710 pass gate.
stored = [698, 1132]
for i in stored:
    assert not masked[i]
    insert({i: f"cond hold (v {i}) (x {i})"})

# These three latches use complementary drivers when neither side
# discharges. Their keepers test the opposite set or clear input.
control = {
    554: (17, 964, 732, 1533),
    1693: (264, 1312, 1149, 1291),
    1252: (1374, 882, 562, 597),
}
# The phase-low keepers on these pairs are inactive. Both gates may
# also be active, in which case both terminals are grounded.
reset = {297: (1032, 1392, 284), 330: (807, 538, 1599), 854: (975, 312, 995)}
loops = []
for c in sorted(groups, key=min):
    if len(c) == 64:
        continue
    loops.extend(sorted(c))
    nodes = set().union(*(neighbors(i) for i in c))
    if c == {206}:
        # 1446 prevents 771 from connecting the feedback arm. The
        # intermediate line 430 is driven by exactly one side or ground.
        insert({1446: "not (x 771 || x 850)", 206: "not (x 1146)",
                465: "x 1146 && not (x 771 && x 850)",
                430: "not (x 850) && cond (x 771) (x 1146) (not (x 1146))"})
    elif c & reset.keys():
        [i] = c & reset.keys()
        j, a, b = reset[i]
        bit = f"not (x {a}) && (x {b} || x {i})"
        insert({i: bit, j: f"not (x {b} || ({bit}))",
                **{k: "false" for k in nodes - c}})
    elif c & control.keys():
        [i] = c & control.keys()
        m, j, a, b = control[i]
        bit = f"not (x {a}) && (x {b} || {held(i, m, j)})"
        insert({k: bit if k != j else f"not (x {b} || ({bit}))" for k in nodes})
    else:
        # A/X/Y bits, IR and the address drivers all include a 943
        # pass gate to a restored copy and one or two inverters.
        [i] = [j for j in c if any(g == 943 for g, _ in masked[j])]
        [m] = [t for g, t in masked[i] if g == 943]
        [inv] = [j for j in c if (i, G) in masked[j]]
        [second] = (c - {i, inv}) or {None}
        bit = held(i, m, inv, second)
        values = {i: bit, m: bit, inv: f"not {bit}"}
        if second is not None:
            values[second] = bit
        # When the input gate is open, the far side has no storage
        # label and the original free terminal value must be retained.
        for j in nodes - values.keys():
            [(g, t)] = masked[j]
            assert t == i
            values[j] = f"cond (x {g}) {bit} (x {j})"
        assert nodes == values.keys()
        insert(values)

sites = sorted(form)
mask = sorted(off | {710})
deps = {i: sorted(set(map(int, re.findall(r"\bx (\d+)", f))) - form.keys())
        for i, f in form.items()}
assert len(loops) == 125 and len(sites) == 245
assert all(graph[i] for i in sites)
assert not set(sites) & set(source["CAPTURE"])
assert not (set(sites) & set(source["PINS"])) - {943, 710, 854}

def table(rows, indent="  "):
    if len(rows) == 1:
        return rows[0][1]
    mid = len(rows) // 2
    left = table(rows[:mid], indent + " ")
    right = table(rows[mid:], indent + " ")
    return f"cond (ltb n {rows[mid][0]})\n{indent} ({left})\n{indent} ({right})"

def tree(what):
    return table([(n, what(n)) for n in sites])

def facts(ns):
    return ",".join(f"h {n} refl" for n in ns)

if __name__ == "__main__":
    print(f"""-- Generated by tools/cpu-high.py from the incident switch channels.
-- In PHI2 high, 55 feedback groups reduce to explicit Boolean choices.
from RattleGenerated.Prelude use ℕ, Bool, List, [], ◌∷◌, cond, ltb, true, false, not, refl,
  ◌&&◌, ◌||◌, ◌≡◌, ◌⊎◌, inl, inr
from std.Path use fun_ext, subst, ap
from Rattle.dragster.crate.proofs.Tia use Wire
from Rattle.physical.specs.Lemmas.CpuConduction use inside, live
from Rattle.unified.specs.Lemmas.EngineUnion use switches
from Rattle.dragster.crate.proofs.CpuHints use
  Hints, valid, required, Site, Reduced, settle, recover
from Rattle.dragster.crate.proofs.OverflowGate use Every, lookup
from Rattle.dragster.crate.proofs.InputPins use pair
from Rattle.dragster.crate.proofs.KeeperStudy use rest, project
from Rattle.dragster.crate.proofs.KeeperPrior use rest as subset

abbrev pub loops : List ℕ
loops = {bits(sorted(loops))}

abbrev pub sites : List ℕ
sites = {bits(sites)}

abbrev pub mask : List ℕ
mask = {bits(mask)}

abbrev pub depends : ℕ → List ℕ
depends n = cond (inside n sites)
  ({tree(lambda i: bits(deps[i]))}) []

abbrev pub prior : Bool → Wire → Wire → Wire
prior hold v w i = cond hold (v i) (w i)

abbrev same : Bool → Bool → Bool
same a b = cond a b (not b)

abbrev drive : Bool → Wire → Wire → Wire
drive hold v x n =
  {tree(form.get)}

abbrev hints : ℕ → Hints
hints n =
  {tree(witness)}

abbrev pub update : Bool → Wire → Wire → Wire
update hold v x n = cond (inside n sites) (drive hold v x n) (x n)

pub unchanged : (hold : Bool) (v x : Wire) (n : ℕ) →
  inside n sites ≡ false → update hold v x n ≡ x n
unchanged hold v x n outside = grind_qf only outside

-- A surrounding evaluator may provide the control voltages w while
-- a separate choice tape x supplies only the free internal bits.
abbrev pub source : Wire → Wire → Wire
source x w i = cond (inside i sites) (x i) (w i)

abbrev pub apply : Bool → Wire → Wire → Wire → Wire
apply hold v x w = update hold v (source x w)

pub self : (hold : Bool) (v w : Wire) → apply hold v w w ≡ update hold v w
self hold v w = ap (update hold v) (fun_ext (λ i. grind_qf))

abbrev pub Local : Bool → Wire → Wire → Type 0
Local hold v w = (i : ℕ) → inside i sites ≡ true → Site (prior hold v w) w i

abbrev Necessary : Bool → Wire → Wire → Type 0
Necessary hold v w = (i : ℕ) → inside i sites ≡ true →
  required (prior hold v w) w i (hints i) ≡ true

abbrev pub Phase : Wire → Type 0
Phase w = (w 943 ≡ true) × ((w 710 || {' || '.join('w '+str(i) for i in sorted(off))}) ≡ false)

phase : (hold : Bool) (v w : Wire) → w 1171 ≡ true → Necessary hold v w → Phase w
phase hold v w hi h =
  let clk : (w 943 ≡ true) × (w 710 ≡ false) =
    grind_qf only (hi,{facts(chain)}) in
  (clk.0,grind_qf only (clk.0,clk.1,{facts(sorted(off))}))

abbrev Checked : ℕ → Type 0
Checked i =
  ((hold : Bool) (v x : Wire) → x 1171 ≡ true →
    let w = update hold v x in valid (prior hold v w) w i (hints i) ≡ true) ×
  ((hold : Bool) (v w : Wire) → w 1171 ≡ true → Necessary hold v w → Phase w →
    update hold v w i ≡ w i) ×
  ((hold : Bool) (v x w z : Wire) →
    ((j : ℕ) → inside j (depends i) ≡ true → w j ≡ z j) →
    apply hold v x w i ≡ apply hold v x z i)
""")
    for n in sites:
        proof = f"grind_qf only ({facts(deps[n])})" if deps[n] else "refl"
        print(f"""at{n} : Checked {n}
at{n} = (λ hold v x hi. grind_qf only hi,
  λ hold v w hi h ph. grind_qf only (hi,ph.0,ph.1,{facts(support[n])}),
  λ hold v x w z h. {proof})""")
    print(f"""
all : Every Checked sites
all =
  {''.join('(at'+str(i)+',' for i in sites)}refl{')'*len(sites)}

pub solve : (hold : Bool) (v x : Wire) → x 1171 ≡ true → Local hold v (update hold v x)
solve hold v x hi i local =
  let w = update hold v x in
  settle (prior hold v w) w i (hints i) ((lookup Checked sites all i local).0 hold v x hi)

pub independent : (hold : Bool) (v x w z : Wire) (i : ℕ) → inside i sites ≡ true →
  ((j : ℕ) → inside j (depends i) ≡ true → w j ≡ z j) →
  apply hold v x w i ≡ apply hold v x z i
independent hold v x w z i here = (lookup Checked sites all i here).2 hold v x w z

pub reduced : (hold : Bool) (v w : Wire) → w 1171 ≡ true →
  ((i : ℕ) → inside i sites ≡ true → Reduced (prior hold v w) w i) → update hold v w ≡ w
reduced hold v w hi law =
  let h : Necessary hold v w = λ i local.
    recover (prior hold v w) w i (hints i) (law i local) in
  let ph = phase hold v w hi h in
  fun_ext (λ i.
    let split : (inside i sites ≡ true) ⊎ (inside i sites ≡ false) = grind_qf in
    elim split [
      inl local ↦ (lookup Checked sites all i local).1 hold v w hi h ph
    | inr outside ↦ unchanged hold v w i outside ])

pub fixed : (hold : Bool) (v w : Wire) → w 1171 ≡ true → Local hold v w → update hold v w ≡ w
fixed hold v w hi law =
  reduced hold v w hi (λ i local.
    ((law i local).0,project (prior hold v w) w i (law i local).1))

pub phase-high : (hold : Bool) (v x : Wire) → Phase (update hold v x)
phase-high hold v x = (refl,refl)

pub phase-mask : (w : Wire) → Phase w → (i : ℕ) → inside i mask ≡ true → w i ≡ false
phase-mask w ph = lookup (λ i. w i ≡ false) mask
  {'(grind_qf only ph.1,'*len(mask)}refl{')'*len(mask)}

pub disabled : (hold : Bool) (v w : Wire) → w 1171 ≡ true → Local hold v w →
  (i : ℕ) → inside i mask ≡ true → w i ≡ false
disabled hold v w hi law =
  phase-mask w (subst Phase (fixed hold v w hi law) (phase-high hold v w))

pub forced : (hold : Bool) (v x w : Wire) →
  (i : ℕ) → inside i mask ≡ true → apply hold v x w i ≡ false
forced hold v x w = phase-mask (apply hold v x w) (phase-high hold v (source x w))

pub region : (i : ℕ) → inside i sites ≡ true →
  (live (switches i).0 ≡ true) × (pair i ≡ false) × (subset i ≡ rest i)
region = lookup (λ i. (live (switches i).0 ≡ true) × (pair i ≡ false) × (subset i ≡ rest i)) sites
  {'((refl,refl,refl),'*len(sites)}refl{')'*len(sites)}

pub accept : (hold : Bool) (v x w : Wire) → w 1171 ≡ true →
  ((i : ℕ) → inside i sites ≡ true → apply hold v x w i ≡ w i) → Local hold v w
accept hold v x w hi equations =
  let eq : apply hold v x w ≡ w = fun_ext (λ i.
    let split : (inside i sites ≡ true) ⊎ (inside i sites ≡ false) = grind_qf in
    elim split [
      inl here ↦ equations i here
    | inr away ↦ grind_qf only (away,unchanged hold v (source x w) i away) ]) in
  subst (Local hold v) eq (solve hold v (source x w) hi)

pub every : (n : ℕ) → inside n loops ≡ true → inside n sites ≡ true
every = lookup (λ n. inside n sites ≡ true) loops
  {'(refl,'*len(loops)}refl{')'*len(loops)}
""")
