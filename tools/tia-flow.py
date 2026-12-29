"""Acyclic default equations for the horizontal and audio clocks.

Run by tia-constructor.py after the unconditional reductions. The ordering
and all changes are checked by the proof kernel.
"""
gates = [f for f, _ in rows]
context = {}
banks = {}
for clock, opposite, stage, taps in [
        (2591, 1703, 829, (2125, 2008)),
        (411, 2516, 1320, (1952, 247, 2075)),
        (325, 1421, None, ()), (99, 1422, None, ())]:
    for n in sorted(cyclic() & (plates - returns.keys())):
        [(_, g, source)] = adj[n]
        if g != clock:
            continue
        inputs = actual[source]
        held = {k: replace(gates[k], {opposite: False}) for k in inputs
                if k in plates and k not in returns and adj[k][0][1] == opposite}
        extra = set()
        if stage in inputs:
            held[stage] = old(taps[1])
            extra.update(taps)
        assert set(held) == inputs
        f = gates[n]
        assert f[0] == 'mux'
        gates[n] = mux(f[1], replace(gates[source], held), f[3])
        context[n] = {n, source, *extra, *inputs}
        banks[n] = clock


# When RSYNC is asserted the reset output 1849 is low. On a low
# phase with both old CPU-clock sides discharged the arm below can
# select the high state. It never overrides a retained charge.
def held(n):
    assert n < backs[n]
    return mux(ors(old(n), old(backs[n])), old(n), free(n))


ph0 = neg(mux(var(1132), ors(held(109), held(1151)), held(846)))
gates[826] = replace(gates[826], {1123: ph0})
context[826] = {826, 1123, 1471, 1318, 846, 1151, 2557, 381, 1849, 2371, 693, 56, 398}
dependency = [support(f) for f in gates]
heights = {}


def height(n):
    if n not in heights:
        heights[n] = 1 + max((height(i) for i in dependency[n]), default=0)
    return heights[n]


levels = [height(n) for n in range(2660)]
depth = 1 + max(levels)


def flow():
    print('''-- A direct total evaluator under the audio clock invariant.
from Prim.Native.Nat use zero, suc
from RattleGenerated.Prelude use ℕ, ⊤, true, false, cond, leb, ltb, refl,
  ◌≡◌, ◌+◌, ◌*◌, ◌≤◌, ◌<◌, ◌⊎◌, inl, inr, ◌&&◌, ◌||◌
from std.Path use ap, sym, subst, ◌∙◌
from Rattle.dragster.crate.proofs.Graphics use Wire
from Rattle.dragster.crate.proofs.Pick use skipped
from Rattle.dragster.crate.proofs.TiaFormula use
  Formula, old, open-pin, here, inv, both, either, mux, value
from Rattle.dragster.crate.proofs.TiaContacts use all as verify, select
from Rattle.dragster.crate.proofs.TiaOrder use before
from Rattle.dragster.crate.proofs.TiaAudio use Safe
from Rattle.dragster.crate.proofs.TiaReduction use row, Reduced, outside as original
from Rattle.dragster.crate.proofs.TiaAcyclic use Ranked, Solution, evaluate, total, unique

abbrev candidate : ℕ → Formula
candidate n =
  (''' + tree([fmt(f) if n in context else '(row n).0'
              for n, f in enumerate(gates)]) + ''')

abbrev pub gate : ℕ → Formula
gate n = cond (leb n 2659) (candidate n) (open-pin n)

abbrev pub rank : ℕ → ℕ
rank n = cond (leb n 2659)
  (''' + tree(list(map(str, levels))) + ''')
  1

abbrev pub depth : ℕ
depth = ''' + str(depth) + '''

abbrev valid : Wire
valid n = ltb (rank n) depth && before rank (rank n) (gate n)

certificate : verify valid 0 2660 ≡ true
certificate = refl

pub outside : (n : ℕ) → 2660 ≤ n → gate n ≡ open-pin n
outside n ge = skipped (leb n 2659) (candidate n) (open-pin n) (grind only ge)

pub ranked : Ranked gate rank depth
ranked n =
  let split : (n < 2660) ⊎ (2660 ≤ n) = omega in
  elim split [
    inl lt ↦ grind only (select valid 0 n 2660 certificate omega (omega only lt))
  | inr ge ↦
      let small : rank n ≡ 1 = grind only ge in
      let trivial = ap (before rank (rank n)) (outside n ge) in
      (omega only small,trivial) ]

abbrev pub Armed : Wire → Wire → Type 0
Armed u x = (u 56 || u 398 || u 1899) ≡ false →
  (u 1465 ≡ false) × (x 846 ≡ true)

abbrev Push : ℕ → Type 0
Push i = (u x v : Wire) → Reduced u x v → Safe v →
  v i ≡ value u x v (gate i)

abbrev Pull : ℕ → Type 0
Pull i = (u x v : Wire) → Solution gate u x v → Safe v → Armed u x →
  v i ≡ value u x v (row i).0

abbrev Checked : ℕ → Type 0
Checked n = Push n × Pull n

pub safe : (u x v : Wire) → Safe u → Solution gate u x v → Safe v
safe u x v prior h =
  let decoded : ((v 755 || v 232) && (v 2602 || v 2238)) ≡ false =
    grind_qf only (h 755,h 1010,h 1275,h 1478,h 2602,h 2238) in
  let gated : ((v 1768 || v 2278) && (v 1692 || v 2082)) ≡ false =
    grind_qf only (prior.1,decoded,h 1768,h 2278,h 1692,h 2082) in
  (grind_qf only (prior.0,gated,h 825,h 1186,h 1745,h 1437),gated)
''')
    for n, ids in sorted(context.items()):
        if n in banks:
            ids = ids | {657, 1491, 971, 1468, banks[n],
                         {2591: 1703, 411: 2516, 325: 1421, 99: 1422}[banks[n]]}
        for typ in ['Push', 'Pull']:
            name = typ.lower()
            print(f'{name}{n} : {typ} {n}')
            args = 'u x v h ok' + (' arm' if typ == 'Pull' else '')
            extra = ',ok.0' if n != 826 else (',arm' if typ == 'Pull' else '')
            print(f'{name}{n} {args} = grind_qf only ({facts(ids)}{extra})')
    print(groups)
    for start in range(0, 2660, 28):
        line = ''
        for n in range(start, start + 28):
            p = f'push{n},pull{n}' if n in context else f'λ _ _ _ h _. h {n},λ _ _ _ h _ _. h {n}'
            line += f'(({p}),'
        print('  (' + line + 'tt' + ')' * 28 + ',')
    print('   tt' + ')' * 95)
    print('''
complete : (n : ℕ) → Checked n
complete n =
  let split : (n < 2660) ⊎ (2660 ≤ n) = omega in
  elim split [
    inl lt ↦ pick 0 95 n all omega (omega only lt)
  | inr ge ↦
      let same = ap (λ p. p.0) (original n ge) ∙ sym (outside n ge) in
      (λ u x v h _. h n ∙ ap (value u x v) same,
       λ u x v h _ _. h n ∙ sym (ap (value u x v) same)) ]

abbrev pub compute : Wire → Wire → Wire
compute u x = evaluate gate u x depth

pub settle : (u x : Wire) → Safe u → Armed u x →
  Reduced u x (compute u x) × Safe (compute u x)
settle u x prior arm =
  let v = compute u x in
  let h = total gate rank depth ranked u x in
  let ok = safe u x v prior h in
  (λ n. (complete n).1 u x v h ok arm,ok)

pub recover : (u x v : Wire) → Reduced u x v → Safe v → compute u x ≡ v
recover u x v h ok =
  unique gate rank depth ranked u x v (λ n. (complete n).0 u x v h ok)
''')


with (U / 'TiaFlow.antt').open('w') as out, redirect_stdout(out):
    flow()


def rebase():
    print('''-- Selecting a fresh side of the CPU clock pair cannot change any
-- existing solution. The only exceptional rows are the two terminals
-- themselves, including the previous-sample inputs used at startup.
from Prim.Native.Nat use zero, suc
from RattleGenerated.Prelude use ℕ, ⊤, true, cond, eqb, not,
  ◌≡◌, ◌+◌, ◌*◌, ◌≤◌, ◌<◌, ◌⊎◌, inl, inr, ◌&&◌, ◌||◌
from std.Path use ap, sym, subst, ◌∙◌
from Rattle.dragster.crate.proofs.Graphics use Wire
from Rattle.dragster.crate.proofs.TiaFormula use value
from Rattle.dragster.crate.proofs.TiaReduction use row, Reduced, outside
from Rattle.dragster.crate.proofs.TiaPrior use seed
from Rattle.dragster.crate.proofs.TiaRows use Old, encode
from Rattle.dragster.crate.proofs.TiaFlow use Armed

abbrev pub arm : Wire → Wire → Wire
arm u x n = cond (eqb n 846 && not (u 56 || u 398 || u 1899)) true (x n)

pub prepared : (q u x : Wire) → Old q u → Armed u (arm u x)
prepared q u x prior hold =
  let h = encode q u prior in
  (grind_qf only (hold,(h 1465).0,(h 1849).0,(h 2371).0,(h 693).0,(h 1131).0),
   grind_qf only hold)

abbrev Valid : Wire → Type 0
Valid u = ((u 56 || u 1043) ≡ true) × ((u 398 || u 567) ≡ true)

valid : (q u : Wire) → Old q u → Valid u
valid q u prior =
  let h = encode q u prior in
  (grind_qf only ((h 56).0,(h 1043).0,(h 615).0,(h 597).0),
   grind_qf only ((h 398).0,(h 567).0,(h 487).0,(h 575).0))

abbrev Warm : ℕ → Type 0
Warm n = (u v : Wire) → Valid u → Reduced u v v →
  v n ≡ value u (arm u v) v (row n).0

abbrev Cold : ℕ → Type 0
Cold n = (v : Wire) → Reduced (seed v) v v →
  v n ≡ value (seed (arm v v)) (arm v v) v (row n).0

abbrev Checked : ℕ → Type 0
Checked n = Warm n × Cold n
''')
    for n in (846, 1465):
        proof = facts({56, 398, 693, 826, 846, 1123, 1151, 1318, 1465, 1471, 1849, 2371, 2557})
        print(f'warm{n} : Warm {n}\nwarm{n} u v h0 h = grind_qf only (h0.0,h0.1,{proof})')
        print(f'cold{n} : Cold {n}\ncold{n} v h = grind_qf only ({proof})')
    print(groups)
    for start in range(0, 2660, 28):
        line = ''
        for n in range(start, start + 28):
            p = f'warm{n},cold{n}' if n in (846, 1465) else f'λ _ _ _ h. h {n},λ _ h. h {n}'
            line += f'(({p}),'
        print('  (' + line + 'tt' + ')' * 28 + ',')
    print('   tt' + ')' * 95)
    print('''
complete : (n : ℕ) → Checked n
complete n =
  let split : (n < 2660) ⊎ (2660 ≤ n) = omega in
  elim split [
    inl lt ↦ pick 0 95 n all omega (omega only lt)
  | inr ge ↦
      let id = outside n ge in
      (λ u v ok h. sym (ap (λ p. value u (arm u v) v p.0) id ∙ (grind only ge)),
       λ v h. sym (ap (λ p. value (seed (arm v v)) (arm v v) v p.0) id ∙ (grind only ge))) ]

pub warm : (q u v : Wire) → Old q u → Reduced u v v → Reduced u (arm u v) v
warm q u v prior h n = (complete n).0 u v (valid q u prior) h

pub cold : (v : Wire) → Reduced (seed v) v v → Reduced (seed (arm v v)) (arm v v) v
cold v h n = (complete n).1 v h
''')


with (U / 'TiaRebase.antt').open('w') as out, redirect_stdout(out):
    rebase()
