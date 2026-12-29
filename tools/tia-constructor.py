"""Generate TIA voltage equations, graph ranks and proofs.

Rattle checks local equivalence in both directions for every voltage
and every tie. The rank certificate is checked against the support of
each equation. No execution, sampled history or transfer order is read.
"""

import runpy
import sys
from contextlib import redirect_stdout
from functools import lru_cache
from pathlib import Path

if len(sys.argv) != 3:
    raise SystemExit("usage: tia-constructor.py Sim2600 output_directory")
U = Path(sys.argv[2])
net = runpy.run_path(str(Path(__file__).with_name("terminals.py")))
G = net["G"]
V = net["V"]
nodes = net["nodes"]
external = net["external"]
plates = net["plates"]
returns = net["returns"]
backs = net["backs"]
driven = net["driven"]
inputs = net["inputs"]
inverter = net["inverter"]
adj = net["adj"]
terminal = net["terminal"]
handoff = net["handoff"]
enabled = net["enabled"]
other = net["other"]
routes = net["routes"]
pairs = {n:m for n,m in backs.items() if n<m}
inactive = {n for n in nodes - external if terminal(n) == "terminal"}
def paths(n):
    return list(routes(n))

# Voltage formulas. The unobserved value at an open switch is unrestricted.
def var(n):
    return ('here', n) if n not in (V, G) else n == V

def old(n):
    return ('old', n)

def free(n):
    return ('open-pin', n)

def neg(x):
    if type(x) == bool:
        return not x
    if x[0] == 'inv':
        return x[1]
    return ('inv', x)

def ands(*xs):
    seq = []
    for x in xs:
        if x is False or neg(x) in seq:
            return False
        if x is not True and x not in seq:
            seq.append(x)
    if not seq:
        return True
    out = seq.pop()
    for x in reversed(seq):
        out = ('both', x, out)
    return out

def ors(*xs):
    seq = []
    for x in xs:
        if x is True or neg(x) in seq:
            return True
        if x is not False and x not in seq:
            seq.append(x)
    if not seq:
        return False
    out = seq.pop()
    for x in reversed(seq):
        out = ('either', x, out)
    return out

def mux(c, a, b):
    if type(c) == bool:
        return a if c else b
    if a == b:
        return a
    if a is True:
        return ors(c, b)
    if a is False:
        return ands(neg(c), b)
    if b is True:
        return ors(neg(c), a)
    if b is False:
        return ands(c, a)
    return ('mux', c, a, b)

def fmt(x):
    if type(x) == bool:
        return 'high' if x else 'low'
    if type(x) == int:
        return str(x)
    return '(' + x[0] + ' ' + ' '.join((fmt(e) for e in x[1:])) + ')'

def support(x):
    if type(x) in (bool, int):
        return set()
    if x[0] == 'here':
        return {x[1]}
    return set().union(*(support(e) for e in x[1:]))

def pathcond(paths):
    return ors(*(ands(*(var(g) for g in path), neg(var(m))) for path, m in paths))

def guard(n):
    if n in plates:
        controls = handoff(n)
        if not controls:
            return True
        g, x, y = controls
        return ors(old(g), ands(old(x), var(x)), ands(old(y), var(y)))
    rule = enabled(n).strip('()').split()
    gid, *args = rule
    args = [int(g) for g in args]
    if gid == 'always':
        return True
    if gid == 'closed':
        return neg(var(args[0]))
    if gid == 'motion':
        return ors(ands(neg(old(1977)), var(1977)), ands(old(1047), var(1047)))
    if gid == 'unblanked':
        return ands(old(2379), var(2379), neg(old(2431)), neg(var(2431)))
    if gid == 'single':
        return neg(ands(ors(old(2286), var(2286)), ors(old(args[0]), var(args[0]))))
    if gid == 'shielded':
        c, k = args
        return ors(neg(ands(old(c), var(c))), ands(old(k), var(k)))
    raise ValueError(rule)

def row(n):
    if n in (V, G):
        return (n == V, True)
    if n in external:
        if n in (403, 876, 2333, 2456):
            return (ands(neg(var(727)), free(n)), True)
        if n in (1427, 2571):
            read = ands(var(124), var(646), var(955), neg(var(21)), neg(var(1174)), neg(var(1093)))
            return (mux(read, var(22 if n == 1427 else 1013), free(n)), True)
        return (free(n), True)
    if n in inactive:
        val = free(n)
        for _, g, m in reversed(adj[n]):
            val = mux(var(g), var(m), val)
        return (val, True)
    if n in backs:
        m = backs[n]
        a, b = (pathcond(other(n)), pathcond(other(m)))
        # A simultaneous release from both low has no retained high
        # terminal. Pick one free bit for the pair, in either direction.
        st = ands(ors(old(n), old(m)), guard(n))
        start = min(n, m)
        selected = mux(st, old(start), free(start))
        bit = mux(a, False, mux(b, True, selected if n < m else neg(selected)))
        # Both old terminals high is impossible after a DC solution.
        # Do not require the older sample to be complementary when
        # both sides discharged.
        return (bit, ors(a, b, neg(st), neg(ands(old(n), old(m)))) if n < m else True)
    if n in returns:
        k = returns[n]
        [g] = [g for _, g, m in adj[n] if k in inputs(m)]
        rest = pathcond([(p, m) for p, m in paths(n) if k not in p])
        return (ands(neg(rest), ors(neg(var(g)), old(n))), True)
    if n in plates:
        [(_, g, m)] = adj[n]
        return (mux(var(g), var(m), mux(guard(n), old(n), free(n))), True)
    return (neg(pathcond(paths(n))), True)

def tree(values, start=0):
    if len(values) == 1:
        return values[0]
    m = len(values) // 2
    return f'cond (leb n {start + m - 1})\n    ({tree(values[:m], start)})\n    ({tree(values[m:], start + m)})'

def table():
    print('''-- Candidate computed voltage and any residual consistency check.
from RattleGenerated.Prelude use ℕ, cond, leb, true, ◌≡◌
from Rattle.dragster.crate.proofs.Graphics use Wire
from Rattle.dragster.crate.proofs.TiaFormula use
  Formula, low, high, old, open-pin, here, inv, both, either, mux, value

abbrev pub row : ℕ → Formula × Formula
row n = cond (leb n 2659)
  (''' + tree(['(' + fmt(f) + ',' + fmt(c) + ')' for f, c in rows]) + ''')
  (open-pin n,high)

abbrev pub At : Wire → Wire → Wire → ℕ → Type 0
At u x v n = (v n ≡ value u x v (row n).0) × (value u x v (row n).1 ≡ true)

abbrev pub System : Wire → Wire → Wire → Type 0
System u x v = (n : ℕ) → At u x v n''', file=(U / 'TiaEquations.antt').open('w'))

def local(n, reverse):
    need = {n}
    if n in (403, 876, 2333, 2456):
        need.add(727)
    if n in (1427, 2571):
        need.update({1283, 2420, 2016, 1413, 328, 891, 1532, 1612, 400, 1883, 726, 783})
        need.update({313, 1744, 1636} if n == 1427 else {50, 1402, 1041})
    if any((g == V for _, g, _ in adj[n])):
        need.add(V)
    if n == 1123:
        need.add(793)
    if n == 1820:
        need.add(1462)
    if n in driven and any((801 in path and 1817 in path for _, _, k in adj[n] if k == V for path, _ in paths(next((g for _, g, m in adj[n] if m == V))))):
        need.add(801)
    if n in backs:
        need.add(backs[n])
    if n in returns:
        need.add(returns[n])
        for _, g, _ in adj[n]:
            if inverter(g) and adj[g][0][1] in [h for _, h, _ in adj[n]]:
                need.add(g)
    if n in external or n in inactive or n in plates:
        need.update([V, G])
    if not reverse:
        return sorted(need)
    need.update([G, V])
    for _, g, m in adj[n]:
        if m not in (V, G):
            need.add(m)
            if m in returns:
                need |= set(local(m, False))
                need |= {j for _, _, j in adj[m]}
    if n in driven:
        need |= {g for _, g, m in adj[n] if m in (V, G) and g != G}
    return sorted(need)

def check(ns):
    with (U / 'TiaRows.antt').open('w') as f:
        print('''from Prim.Native.Nat use zero, suc
from RattleGenerated.Prelude use ℕ, true, refl, ◌≡◌, [], ◌∷◌, ⊤, ◌+◌,
  ◌*◌, ◌≤◌, ◌<◌, ◌⊎◌, inl, inr
from std.Path use sym, subst
from Rattle.dragster.crate.proofs.TiaFormula use open-pin, high, value
from Rattle.dragster.crate.proofs.TiaContacts use Edges, empty
from Rattle.dragster.crate.proofs.TiaNetwork use ties, apply, device
from Rattle.dragster.crate.proofs.Graphics use Wire
from Rattle.dragster.crate.proofs.TiaEquations use row, At, System

abbrev Pin : Wire → Wire → ℕ → Type 0
Pin u v n = apply u v n (device n).0 × (ties v n (device n).1 ≡ true)

push : (v : Wire) (n g m : ℕ) (l : Edges) → (v g ≡ true → v n ≡ v m) →
  ties v n l ≡ true → ties v n ((g,m) ∷ l) ≡ true
push v n g m l h rest = grind_qf only (h,rest)

abbrev pub Old : Wire → Wire → Type 0
Old u v = (n : ℕ) → Pin u v n

abbrev Encode : ℕ → Type 0
Encode i = (u v : Wire) → Old u v → At u v v i

abbrev Decode : ℕ → Type 0
Decode i = (u x v : Wire) → System u x v → Pin u v i
''', file=f)
        for n in ns:
            for reverse in [False, True]:
                keys = local(n, reverse)
                title = 'Decode' if reverse else 'Encode'
                name = title.lower() + str(n)
                args = 'u x v h' if reverse else 'u v h'

                def grind(ids):
                    return 'grind_qf only (' + ','.join(('h ' + str(k) for k in sorted(set(ids)))) + ')'
                difficult = reverse and n in (278, 361, 718, 889, 987, 1016, 1091, 1360, 1474, 2030, 2223, 2538)
                if difficult:
                    body = 'refl'
                    tails = []
                    for _, g, m in reversed(adj[n]):
                        if m == V:
                            continue
                        edge = {n, m, G, V}
                        if m in returns:
                            edge.update(local(m, False))
                        tail = '[ ' + ','.join(map(str, tails)) + ' ]' if tails else '[]'
                        body = f'push v {n} {g} {m} {tail} ({grind(edge)})\n    ({body})'
                        tails.insert(0, (g, m))
                    ids = [n, G, V, 801] + [g for _, g, m in adj[n] if m in (V, G)]
                    result = f'\n  ({grind(ids)},\n    {body})'
                else:
                    result = ' ' + grind(keys)
                print(f'{name} : {title} {n}\n{name} {args} ={result}', file=f)
        if len(ns) == 2660:
            with redirect_stdout(f):
                close_rows(len(ns))

rows = [row(n) for n in range(len(net["names"]))]
actual = {n:support(expr) for n,(expr,_) in enumerate(rows)}

# The two whole-chip proofs use the same indexed selection lemma.
groups='''abbrev Block : ℕ → ℕ → Type 0
Block s zero = ⊤
Block s (suc k) = Checked s × Block (s + 1) k

abbrev Blocks : ℕ → ℕ → Type 0
Blocks s zero = ⊤
Blocks s (suc k) = Block s 28 × Blocks (s + 28) k

choose : (s k i : ℕ) → Block s k → s ≤ i → i < s + k → Checked i
choose s zero i batch ge lt = absurd (omega only (ge,lt))
choose s (suc k) i batch ge lt =
  let split : (s ≡ i) ⊎ (s + 1 ≤ i) = omega only ge in
  elim split [
    inl first ↦ subst Checked first batch.0
  | inr next ↦ choose (s + 1) k i batch.1 next (omega only lt) ]

pick : (s k i : ℕ) → Blocks s k → s ≤ i → i < s + k * 28 → Checked i
pick s zero i batches ge lt = absurd (omega only (ge,lt))
pick s (suc k) i batches ge lt =
  let split : (i < s + 28) ⊎ (s + 28 ≤ i) = omega in
  elim split [
    inl first ↦ choose s 28 i batches.0 ge first
  | inr next ↦ pick (s + 28) k i batches.1 next (omega only lt) ]

all : Blocks 0 95
all ='''
def close_rows(n):
    assert n == 2660
    print('''abbrev Checked : ℕ → Type 0
Checked n = Encode n × Decode n

''' + groups)
    out = []
    for s in range(0, n, 28):
        parts = ''.join((f'((encode{i},decode{i}),' for i in range(s, s + 28)))
        out.append('(' + parts + 'tt' + ')' * 28 + ',')
    print('  ' + '\n  '.join(out) + 'tt' + ')' * 95)
    print('''
pub outside : (n : ℕ) → 2660 ≤ n → row n ≡ (open-pin n,high)
outside n ge = grind only ge

pub complete : (n : ℕ) → Checked n
complete n =
  let split : (n < 2660) ⊎ (2660 ≤ n) = omega in
  elim split [
    inl lt ↦ pick 0 95 n all omega (omega only lt)
  | inr ge ↦
      let x = outside n ge in
      let id = (empty n ge).1 in
      (λ u v law.
         subst (λ p. (v n ≡ value u v v p.0) × (value u v v p.1 ≡ true))
           (sym x) (refl,refl),
       λ u x v sys.
         subst (λ p. apply u v n p.0 × (ties v n p.1 ≡ true))
           (sym id) (tt,refl)) ]

pub encode : (u v : Wire) → Old u v → System u v v
encode u v prior n = (complete n).0 u v prior

pub decode : (u x v : Wire) → System u x v → Old u v
decode u x v sys n = (complete n).1 u x v sys
''')

# Decompose the directed support graph and cut remaining cycles.
def scc(graph):
    index = 0
    stack = []
    out = []
    topo = {}
    low = {}
    instack = set()

    def go(n):
        nonlocal index
        low[n] = topo[n] = index
        index += 1
        stack.append(n)
        instack.add(n)
        for m in sorted(graph.get(n, ())):
            if m not in graph:
                continue
            if m not in topo:
                go(m)
                low[n] = min(low[n], low[m])
            elif m in instack:
                low[n] = min(low[n], topo[m])
        if low[n] == topo[n]:
            c = []
            while True:
                m = stack.pop()
                c.append(m)
                instack.remove(m)
                if m == n:
                    break
            out.append(sorted(c))
    for n in sorted(graph):
        if n not in topo:
            go(n)
    return out

def components(graph):
    return [c for c in scc(graph) if len(c) > 1 or c[0] in graph[c[0]]]

def key(graph):
    return tuple(((n, tuple(sorted(graph[n]))) for n in sorted(graph)))

def small_cycle(graph):
    best = None
    for root in sorted(graph):
        wins = {root: (root,)}
        wait = [root]
        for x in wait:
            cur = wins[x]
            if best and len(cur) >= len(best):
                break
            if root in graph[x]:
                best = cur
                break
            for y in sorted(graph[x]):
                if y not in wins:
                    wins[y] = cur + (y,)
                    wait.append(y)
    return best

@lru_cache(None)
def solve(k):
    graph = {n: set(v) for n, v in k}
    fixed = []
    while True:
        if not graph:
            return tuple(fixed)
        incoming = {n: set() for n in graph}
        for n, s in graph.items():
            for m in s:
                incoming[m].add(n)
        loops = [n for n, s in graph.items() if n in s]
        if loops:
            fixed.extend(loops)
            for x in loops:
                for m in incoming[x]:
                    if m in graph:
                        graph[m].discard(x)
                del graph[x]
            continue
        choices = [n for n in graph if min(len(graph[n]), len(incoming[n])) <= 1]
        if not choices:
            break
        x = min(choices, key=lambda n: (min(len(graph[n]), len(incoming[n])), n))
        for m in incoming[x]:
            graph[m].discard(x)
            graph[m] |= graph[x]
        del graph[x]
    active = components(graph)
    if len(active) != 1 or len(active[0]) != len(graph):
        for c in active:
            fixed.extend(solve(key({n: graph[n] & set(c) for n in c})))
        return tuple(fixed)
    cycle = small_cycle(graph)
    answers = []
    for x in cycle:
        rest = {n: s - {x} for n, s in graph.items() if n != x}
        ans = (x,) + solve(key(rest))
        answers.append(ans)
    return tuple(fixed) + min(answers, key=lambda a: (len(a), a))

def ranked():
    stages = scc(actual)
    cuts = []
    groups = []
    for c in stages:
        if len(c) == 1 and c[0] not in actual[c[0]]:
            continue
        group = solve(key({n: actual[n] & set(c) for n in c}))
        cuts.extend(group)
        groups.append((c, group))
    fset = set(cuts)
    r = {}

    def rank(n):
        if n not in r:
            r[n] = 0 if n in fset else 1 + max([0] + [rank(m) for m in sorted(actual[n])])
        return r[n]
    for n in actual:
        rank(n)
    return (cuts, groups, r)

# Emit the machine-checked rank map.
table()
check(list(range(len(rows))))
from runpy import run_path
reduced = run_path(str(Path(__file__).with_name("tia-reduce.py")), init_globals=globals())
cuts,components_ordered,r=ranked()
with (U/'TiaRanks.antt').open('w') as f:
 print('''-- Rank zero is the only permitted set of unresolved candidates.
-- Every other row reads only strictly lower-ranked nodes.
from RattleGenerated.Prelude use ℕ, true, cond, leb, refl, ◌≡◌,
  ◌≤◌, ◌<◌, ◌⊎◌, inl, inr
from std.Path use ap
from Rattle.dragster.crate.proofs.TiaContacts use all, select
from Rattle.dragster.crate.proofs.TiaOrder use check, Sorted, before
from Rattle.dragster.crate.proofs.TiaReduction use outside

abbrev pub rank : ℕ → ℕ
rank n = cond (leb n 2659)
  ('''+tree([str(r[n]) for n in range(2660)])+''')
  1

abbrev pub limit : ℕ
limit = '''+str(max(r.values())+1)+'''

certificate : all (check rank limit) 0 2660 ≡ true
certificate = refl

pub sorted : Sorted rank limit
sorted n =
  let split : (n < 2660) ⊎ (2660 ≤ n) = omega in
  elim split [
    inl lt ↦ select (check rank limit) 0 n 2660 certificate omega (omega only lt)
  | inr ge ↦
      let past : rank n ≡ 1 = grind only ge in
      let known = ap (λ r. before rank (rank n) r.0) (outside n ge) in
      grind_qf only (past,known) ]''',file=f)

def head():
    print('''-- A fresh register pair takes one free bit. No previous TIA sample
-- is needed at the origin. Subsequent reads have the full previous DC.
from Prim.Native.Nat use zero, suc
from RattleGenerated.Prelude use ℕ, ⊤, true, not, cond, leb, refl,
  ◌≡◌, ◌+◌, ◌*◌, ◌≤◌, ◌<◌, ◌⊎◌, inl, inr
from std.Path use ap, sym, subst
from Rattle.dragster.crate.proofs.Graphics use Wire
from Rattle.dragster.crate.proofs.TiaEquations use row, System
from Rattle.dragster.crate.proofs.TiaFormula use value
from Rattle.dragster.crate.proofs.TiaRows use Old, outside
from Rattle.dragster.crate.proofs.TiaSolve use Settled

abbrev pub seed : Wire → Wire
seed x n = ''' + tree(['not (x ' + str(backs[i]) + ')' if i in backs and i > backs[i] else 'x n' for i in range(2660)]) + '''

abbrev First : ℕ → Type 0
First n = (x : Wire) → System x x x → x n ≡ value (seed x) x x (row n).0

abbrev Cold : ℕ → Type 0
Cold n = (x v : Wire) → value (seed x) x v (row n).1 ≡ true

abbrev Prev : ℕ → Type 0
Prev n = (q u x v : Wire) → Old q u → value u x v (row n).1 ≡ true

abbrev Checked : ℕ → Type 0
Checked n = First n × Cold n × Prev n
''')

def emit():
    for n in sorted(backs):
        m = backs[n]
        print(f'first{n} : First {n}\nfirst{n} x law = grind_qf only (law {n},law {m})')
        if n < m:
            print(f'cold{n} : Cold {n}\ncold{n} x v = grind_qf')
            print(f'prev{n} : Prev {n}\nprev{n} q u x v prior = grind_qf only (prior {n},prior {m})')

def witness(n):
    a = 'first' + str(n) if n in backs else f'λ x law. (law {n}).0'
    if n in pairs:
        b = 'cold' + str(n)
        c = 'prev' + str(n)
    else:
        b = 'λ _ _. refl'
        c = 'λ _ _ _ _ _. refl'
    return f'({a},{b},{c})'

def close_history():
    print(groups)
    for start in range(0, 2660, 28):
        print('  (' + ''.join(('(' + witness(n) + ',' for n in range(start, start + 28))) + 'tt' + ')' * 28 + ',')
    print('   tt' + ')' * 95)
    print('''
complete : (n : ℕ) → Checked n
complete n =
  let split : (n < 2660) ⊎ (2660 ≤ n) = omega in
  elim split [
    inl lt ↦ pick 0 95 n all omega (omega only lt)
  | inr ge ↦
      let id = outside n ge in
      (λ x law. sym (ap (λ r. value (seed x) x x r.0) id),
       λ x v. ap (λ r. value (seed x) x v r.1) id,
       λ q u x v law. ap (λ r. value u x v r.1) id) ]

pub preserve : (x : Wire) → System x x x → System (seed x) x x
preserve x law n = ((complete n).0 x law,(complete n).1 x x)

pub cold : (x v : Wire) → Settled (seed x) x v →
  System (seed x) x v
cold x v now n = (now n,(complete n).1 x v)

pub previous : (q u x v : Wire) → Old q u → Settled u x v → System u x v
previous q u x v prior now n = (now n,(complete n).2 q u x v prior)
''')

with (U / "TiaPrior.antt").open("w") as output, redirect_stdout(output):
    head()
    emit()
    close_history()
run_path(str(Path(__file__).with_name("tia-flow.py")), init_globals=reduced)
