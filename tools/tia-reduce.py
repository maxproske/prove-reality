"""Remove inactive feedback paths. Each change is checked in both directions
against the simultaneous voltage equations, with arbitrary old and input levels.
Run by tia-constructor.py after writing the raw rows.
"""

from collections import defaultdict


def flatten(op, *args):
    for x in args:
        if type(x) is tuple and x[0] == op:
            yield from flatten(op, *x[1:])
        else:
            yield x


def replace(f, values):
    if type(f) is bool:
        return f
    op, *args = f
    if op == 'here':
        return values.get(args[0], f)
    if op in ('old', 'open-pin'):
        return f
    terms = [replace(t, values) for t in args]
    if op == 'both':
        return ands(*flatten(op, *terms))
    if op == 'either':
        return ors(*flatten(op, *terms))
    if op == 'inv':
        return neg(*terms)
    assert op == 'mux'
    return mux(*terms)


original = [f for f, c in rows]
witnesses = defaultdict(set)
clocks = {}


def change(n, new, facts, phase=None):
    if new != rows[n][0]:
        rows[n] = (new, rows[n][1])
        actual[n] = support(new)
        witnesses[n].update(facts)
        if phase:
            clocks[n] = phase


def cyclic():
    return set().union(*map(set, components(actual)))


# A series path containing a wire and its inverse never conducts.
for n in sorted(returns):
    for a, b in [(108, 32), (376, 474)]:
        if {a, b} <= actual[n]:
            updated = replace(rows[n][0], {a: neg(var(b))})
            if len(support(updated)) < len(actual[n]) - 1:
                change(n, updated, {a})


# The input pair is read only on the open phase. Specialize its
# discharges at that phase before expanding either slave terminal.
for n in sorted(cyclic() & backs.keys()):
    m = backs[n]
    common = net['drivers'](n) & net['drivers'](m)
    if not common:
        continue
    [clk] = common
    values = {}
    context = set()
    for path, _ in list(other(n)) + list(other(m)):
        if clk not in path:
            continue
        [q] = set(path) - {clk}
        if q not in backs:
            continue
        disables = {k: replace(original[k], {clk: True})
                    for k in support(original[q]) if clk in support(original[k]) and k != n}
        values[q] = replace(original[q], disables | {clk: True})
        context.add(q)
        context.update(disables)
    if values:
        change(n, replace(original[n], values), context)


# Only the driving phase can open its plate. A plate in the opposite
# bank therefore supplies its old level. Each phase exclusion is proved
# from the actual two clock drivers and their reciprocal discharge pair.
phases = [(693, 2057), (1243, 739), (1480, 868), (540, 1000),
          (371, 834), (1578, 1706)]
for clk, opposite in phases:
    for n in sorted(cyclic() & (plates - returns.keys())):
        [(_, g, source)] = adj[n]
        if g != clk:
            continue
        f = original[n]
        assert f[0] == 'mux'
        inputs = {source} if source in plates else support(original[source])
        held = {k: replace(original[k], {opposite: False}) for k in inputs
                if k in plates and k not in returns and adj[k][0][1] == opposite}
        if held:
            bit = held[source] if source in held else replace(original[source], held)
            change(n, mux(f[1], bit, f[3]), {source, *held}, clk)


# The DB6/7 input latches are shut whenever a write discharge can
# conduct. Even a simultaneous TIA read then cannot feed itself.
for n in sorted(cyclic()):
    facts = set()
    if 718 in actual[n]:
        facts.update({718, 2065, 2092, 801})
    if 1091 in actual[n]:
        facts.update({1091, 532, 160, 801})
    if facts:
        change(n, replace(rows[n][0], {718: old(2092), 1091: old(160)}),
               facts | {32, 108, 376, 474, 902, 972, 2060})


# Likewise the horizontal slave samples the previous reset flag.
change(2371, replace(original[2371], {1131: neg(old(1899))}), {1131, 1899}, 693)


def facts(indices):
    return ','.join('h ' + str(i) for i in sorted(indices))


def reductions():
    print('''-- Equivalent equations after eliminating paths disabled by a
-- complementary phase. No precondition on the previous TIA sample.
from Prim.Native.Nat use zero, suc
from RattleGenerated.Prelude use ℕ, ⊤, false, cond, leb,
  ◌≡◌, ◌+◌, ◌*◌, ◌≤◌, ◌<◌, ◌⊎◌, inl, inr, ◌&&◌
from std.Path use ap, sym, subst, ◌∙◌
from Rattle.dragster.crate.proofs.Graphics use Wire
from Rattle.dragster.crate.proofs.TiaFormula use
  Formula, high, old, open-pin, here, inv, both, either, mux, value
from Rattle.dragster.crate.proofs.TiaEquations use row as raw, System
from Rattle.dragster.crate.proofs.TiaRows use outside as original

abbrev pub row : ℕ → Formula × Formula
row n = cond (leb n 2659)
  ((''' + tree([fmt(f) if n in witnesses else '(raw n).0'
               for n, (f, _) in enumerate(rows)]) + '''),(raw n).1)
  (open-pin n,high)

abbrev Source : Wire → Wire → Wire → Type 0
Source u x v = (n : ℕ) → v n ≡ value u x v (raw n).0

abbrev pub Reduced : Wire → Wire → Wire → Type 0
Reduced u x v = (n : ℕ) → v n ≡ value u x v (row n).0

abbrev Push : ℕ → Type 0
Push i = (u x v : Wire) → Source u x v → v i ≡ value u x v (row i).0

abbrev Pull : ℕ → Type 0
Pull i = (u x v : Wire) → Reduced u x v → v i ≡ value u x v (raw i).0

abbrev Checked : ℕ → Type 0
Checked n = Push n × Pull n
''')
    for clk, opposite in phases:
        pair = min(n for n in actual[clk] if backs.get(n) in actual[opposite])
        keys = {clk, opposite, pair, backs[pair]}
        for prefix, law in [('push', 'Source'), ('pull', 'Reduced')]:
            ids = keys | {i for i in support(original[pair]) if i in backs}
            print(f'{prefix}Clock{clk} : (u x v : Wire) → {law} u x v → '
                  f'v {clk} && v {opposite} ≡ false')
            print(f'{prefix}Clock{clk} u x v h = grind_qf only ({facts(ids)})')
    for n, ids in sorted(witnesses.items()):
        for typ in ['Push', 'Pull']:
            name = typ.lower()
            phase = f',{name}Clock{clocks[n]} u x v h' if n in clocks else ''
            print(f'{name}{n} : {typ} {n}')
            print(f'{name}{n} u x v h = grind_qf only ({facts(ids | {n})}{phase})')
    print(groups)
    for start in range(0, 2660, 28):
        line = ''
        for n in range(start, start + 28):
            both = f'push{n},pull{n}' if n in witnesses else f'λ _ _ _ h. h {n},λ _ _ _ h. h {n}'
            line += f'(({both}),'
        print('  (' + line + 'tt' + ')' * 28 + ',')
    print('   tt' + ')' * 95)
    print('''
pub outside : (n : ℕ) → 2660 ≤ n → row n ≡ (open-pin n,high)
outside n ge = grind only ge

complete : (n : ℕ) → Checked n
complete n =
  let split : (n < 2660) ⊎ (2660 ≤ n) = omega in
  elim split [
    inl lt ↦ pick 0 95 n all omega (omega only lt)
  | inr ge ↦
      let same = original n ge ∙ sym (outside n ge) in
      (λ u x v h. h n ∙ ap (λ p. value u x v p.0) same,
       λ u x v h. h n ∙ sym (ap (λ p. value u x v p.0) same)) ]

pub lift : (u x v : Wire) → System u x v → Reduced u x v
lift u x v h n = (complete n).0 u x v (λ k. (h k).0)

pub direct : (u x v : Wire) → Reduced u x v → Source u x v
direct u x v h n = (complete n).1 u x v h
''')


with (U / 'TiaReduction.antt').open('w') as out, redirect_stdout(out):
    reductions()
