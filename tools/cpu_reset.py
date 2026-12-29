"""Certify the reset network from CPU switch samples aligned with PH0.

A direction latch closes before that slot's board response is available.
The only RES observations after release are the original high samples.
"""

import re

isolates = {47, 671, 902, 1272}

# Offsets in the reset CPU history. The two initial cycles are numbered
# 20..23 in ResetStart. The first clock of that history is PH0 sample 3.
taps = [12, 15, 17, 18, 21, 24, 27, 30, 33, 36, 39, 42, 45, 48, 51,
        54, 56, 60, 62, 66, 0, 3, 6, 9]


# A reset aligned at 16 through 21 samples places the last cold
# sample at 51 through 56. Expose those cuts and the next high.
def stop(t):
    return max(51, t) if t <= 57 else 141


def prefix(t, source):
    assert t <= source
    if stop(t) == stop(source):
        return "h"
    return f"(shorten c {stop(t)} {stop(source)} h omega)"


def signal(t, n, source):
    return f"(w{t}x{n} c {prefix(t, source)} s)"


def contacts(output, adj):
    text = (output / 'ResetStart.antt').read_text()
    body = text.split('Networks prior cpu =\n')[1].split('\n\n')[0]
    rows = []
    for line in body.splitlines()[24:]:
        if 'Core' in line:
            rows.append([])
        keys = set()
        for i, n, m in re.findall(r'on w(\d+) (\d+) (\d+) d\d+', line):
            keys.update((3 + taps[int(i)], g) for g, y in adj[int(n)] if y == int(m))
        bare = re.sub(r'on w\d+ \d+ \d+ d\d+', '', line)
        keys.update((3 + taps[int(i)], int(n)) for i, n in re.findall(r'w(\d+) (\d+)', bare))
        rows[-1].append((line, keys))
    assert len(rows) == 24 and sum(map(len, rows)) == 1828
    return rows


def prepare(output, adj, solve, closure):
    rows = contacts(output, adj)
    levels, inputs = {}, {}

    def add(t, n, b, proof):
        levels[t + 3, n] = b
        inputs[t + 3, n] = proof

    for t in taps:
        if t <= 12:
            add(t, 159, 0, f's.2 {t} omega')
    for j, t in enumerate(taps[3:18]):
        add(t, 159, 1, f's.3.{j}')
    for t in [0, 6, 12]:
        add(t, 402, 0, f'(s.4 {t} omega).0')
    for t in [0, 3]:
        add(t, 1036, 1, f'(s.4 {t} omega).1')
    for i in range(11):
        add(6 * i + 6, 89, 1, f'(reply{i} c h s).1')

    def seed(t):
        phi = int(t % 6 in (1, 2, 3))
        return {943: phi, 710: 1 - phi,
                **{n: b for (at, n), b in levels.items() if at == t}}

    values, reasons = solve(seed, range(3, 70))
    requests = {(t, n) for terms in rows for _, keys in terms
                for t, n in keys if n in values[t]}
    entries, phases = {}, []

    def group(needs):
        batch = {k: v for k, v in closure(needs, reasons).items() if k not in entries}
        entries.update(batch)
        phases.append(batch)

    for i in range(12):
        t = 6 * i + 3
        assert values[t][402] == 0
        group([(t, 402)])
        assert all(u <= t for u, n in entries if n == 89)
    group(requests)
    return requests, entries, values, inputs, phases, rows


def aperture(plan, series):
    """Publish each sampled node. Every use in CpuReset must prove membership."""
    entries = plan[1]
    out = [
        "from RattleGenerated.Prelude use ℕ, Bool, [], ◌∷◌, eqb, cond, ltb, false, ◌||◌",
        "from Rattle.dragster.crate.proofs.CpuConduction use inside",
    ]
    for why, name in (("isolated", "storage"), ("keep", "keepers")):
        nodes = {}
        for (t, n), rule in entries.items():
            if rule[0] == why:
                nodes.setdefault(t, []).append(n)

        def tree(lo, hi):
            if hi == lo + 1:
                return f"(inside n ({series(sorted(nodes.get(lo, [])))}))"
            mid = (lo + hi) // 2
            return f"(cond (ltb t {mid})\n   {tree(lo, mid)}\n   {tree(mid, hi)})"

        out.append(f"\nabbrev pub {name} : ℕ → ℕ → Bool")
        # The direction proof also uses the isolated R/W latch at 402.
        extra = "eqb n 402 || " if why == "isolated" else ""
        out.append(f"{name} t n = {extra}{tree(0, max(nodes) + 2)}")
    return "\n".join(out) + "\n"


def render(plan, ref, prove, signal_terms):
    requests, _, values, inputs, phases, rows = plan
    high = []
    takes = []
    for i in range(3, 18):
        high.append(f'(cpu {i} 159 ≡ true)')
        [index] = [k for k, (line, _) in enumerate(rows[i]) if f'w{i} 159 ≡ true' in line]
        takes.append(f'h.{i}.{index}')
    out = ["""-- The reset pin is external. The old Networks predicate contains
-- exactly these high samples. Its lows are covered by ResetHold.Pins.
from Prim.Native.Nat use zero, suc
from RattleGenerated.Prelude use
  ℕ, true, false, cond, eqb, leb, ltb, [], refl, ◌∷◌, ◌≡◌, ◌||◌, ◌&&◌,
  ◌+◌, ◌-◌, ◌*◌, ◌/◌, ◌%◌, ◌<◌, ◌≤◌
from std.Path use ap, subst, fun_ext, ◌∙◌
from Rattle.dragster.crate.proofs.Tia use Wire
from Rattle.dragster.crate.proofs.CpuConduction use high, low, pass, shut
from Rattle.dragster.crate.proofs.CpuSilicon use switches
from Rattle.dragster.crate.proofs.ResetSteps use ResetCircuit, Step
from Rattle.dragster.crate.proofs.CpuStages use Timing, Cycle
from Rattle.dragster.crate.proofs.ResetStart use Networks
from Rattle.dragster.crate.proofs.ClockRun use Cable

abbrev pub Release : (ℕ → Wire) → Type 0
Release cpu =
  """ + ' ×\n  '.join(high) + """

pub released : (prior cpu : ℕ → Wire) → Networks prior cpu → Release cpu
released prior cpu h =
  (""" + ','.join(takes) + """)

abbrev prefix : (ℕ → Wire) → ℕ → Wire
prefix c i = cond (ltb i 15)
  (c (3 + cond (eqb i 0) 12 (cond (eqb i 1) 15 (cond (eqb i 2) 17 (9 + 3 * i)))))
  (c (3 + (54 + (6 * ((i - 15) / 2) + 2 * ((i - 15) % 2)))))

abbrev pub Seed : (ℕ → Wire) → Type 0
Seed c =
  Timing c ×
  ((b : ℕ → Wire) × Cable b c × (b 3 1482 ≡ false) ×
    ((i : ℕ) → i < 12 → let k = 6 * i in
      b (k + 3) 1482 ≡ false → c (3 + k) 402 ≡ false →
      (b (k + 9) 1482 ≡ false) × (c (3 + (k + 6)) 89 ≡ true))) ×
  ((i : ℕ) → i ≤ 12 → c (3 + i) 159 ≡ false) × Release (prefix c) ×
  ((i : ℕ) → i ≤ 12 → (c (3 + i) 402 ≡ false) × (c (3 + i) 1036 ≡ true))
"""]
    # The divider may still be synchronizing when the first of the
    # two pre-reset high contacts occurs. Factor out all terms before
    # index 9, including the RDY response at that index. The regular
    # case proves those terms with the original per-step switch proof.
    head = sorted((t, n) for t, n in requests if t < 9)
    assert set(t for t, n in head) == {3, 6}
    assert len(phases) == 13
    before, late = {}, []
    for batch in phases:
        after = {}
        for key, reason in batch.items():
            if key[0] < 9 or key in {(9, 710), (9, 1395)}:
                before[key] = reason
            if key[0] >= 9:
                after[key] = ('seed',) if key == (9, 1395) else reason
        late.append(after)
    # w9x710 and w9x1395 occur on both sides of the decomposition.
    # Their two proofs have different input types.
    for term in signal_terms(inputs, before, values, set(), 'Seed', 'ResetCircuit'):
        out.append(term.replace('w9x710 ', 'first-clock ').replace('w9x1395 ', 'first-charge '))
    out.append("""
-- The first high is at a. The first low is at 6. Sample 9 is the
-- first regular high on which the reset path has to observe RDY.
abbrev pub Opening : (ℕ → Wire) → ℕ → Type 0
Opening c a =
  """ + ' ×\n  '.join(f"(c {'a' if t == 3 else 6} {n} ≡ {str(bool(values[t][n])).lower()})"
                       for t, n in head) + """

abbrev pub Through : ℕ → (ℕ → Wire) → Type 0
Through k c = (i : ℕ) → (leb 2 i && ltb i k) ≡ true → Step (i + 1) (c i) (c (i + 1))

pub shorten : (c : ℕ → Wire) (m k : ℕ) → Through k c → m ≤ k → Through m c
shorten c m k h le i range = h i (grind_qf only (range,le))

abbrev pub Aligned : (ℕ → Wire) → Type 0
Aligned c =
  ((i : ℕ) → 1 ≤ i → Cycle c i) ×
  ((b : ℕ → Wire) × Cable b c × (b 9 1482 ≡ false) ×
    ((i : ℕ) → 1 ≤ i → i < 12 → let k = 6 * i in
      b (k + 3) 1482 ≡ false → c (3 + k) 402 ≡ false →
      (b (k + 9) 1482 ≡ false) × (c (3 + (k + 6)) 89 ≡ true))) ×
  ((i : ℕ) → i ≤ 12 → c (3 + i) 159 ≡ false) × Release (prefix c) ×
  ((i : ℕ) → 6 ≤ i → i ≤ 12 → (c (3 + i) 402 ≡ false) × (c (3 + i) 1036 ≡ true)) ×
  (c 9 1395 ≡ false) × (c 9 89 ≡ true)

align : (c : ℕ → Wire) → ResetCircuit c → Seed c → Aligned c
align c h s =
  let first = s.1.3 0 omega s.1.2 (w3x402 c h s) in
  (λ i _. s.0 i,(s.1.0,s.1.1,first.0,λ i _. s.1.3 i),s.2,s.3,λ i _. s.4 i,
   first-charge c h s,first.1)
""")
    assert not late[0]
    rest = {(t, n): proof for (t, n), proof in inputs.items() if t >= 9}
    rest[9, 1395] = 's.5'
    rest[9, 89] = 's.6'
    for i in range(1, 11):
        t = 6 * i + 9
        rest[t, 89] = f'(reply{i} c {prefix(t-6, t)} s).1'
    expose = {
        51: {14, 17, 24, 67, 89, 119, 188, 223, 248, 310, 378, 402, 541, 653, 678,
             710, 862, 927, 943, 1300, 1481, 1575, 1609, 1620, 1675},
        57: {14, 17, 24, 67, 89, 119, 188, 223, 248, 310, 378, 402, 541, 653, 678,
             710, 862, 927, 943, 1300, 1338, 1481, 1575, 1609, 1620, 1675},
    }
    for t in (52, 53, 54):
        expose[t] = {40, 197, 294, 456, 537, 554, 596, 706, 899, 943, 1011, 1438}
    for t in (55, 56):
        expose[t] = {17, 18, 24, 223, 323, 644, 653, 666, 710, 943, 1360, 1606}
    use = {(t, n) for t, wires in expose.items() for n in wires}
    assert use <= plan[1].keys()
    for t in (9, 15):
        rest[t, 402] = f'(s.4 {t-3} omega omega).0'
    for t in (9, 12):
        rest[t, 1036] = f'(s.4 {t-3} omega omega).1'
    for i, batch in enumerate(late[1:], 1):
        for (t, n), reason in batch.items():
            if reason[0] == 'seed' and n in (943, 710):
                j, q = divmod(t - 3, 6)
                rest[t, n] = f"(s.0 {j} omega).{2*q+int(n == 710)}"
        out.extend(signal_terms(rest, batch, values, use, 'Aligned', 'ResetCircuit'))
        if i == 12:
            break
        k = 6 * i
        old = f'(reply{i-1} c {prefix(k-3, k+3)} s).0' if i > 1 else 's.1.2'
        out.append(f"""
reply{i} : (c : ℕ → Wire) → Through {stop(k+3)} c → (s : Aligned c) →
  (s.1.0 {k+9} 1482 ≡ false) × (c {k+9} 89 ≡ true)
reply{i} c h s = s.1.3 {i} omega omega {old} {ref(k+3,402)}""")
    bundles = []
    for i, terms in enumerate(rows):
        t = taps[i] + 3
        assert 'Core' in terms[0][0] and '558 ≡ false' in terms[1][0]
        at = "a" if t == 3 else str(t)
        parts = [f'(s.1.1 {at}).0.0', f'(s.1.1 {at}).0.1']
        if i == 2:
            # Raw 17 precedes the falling-edge RDY sample. The four
            # READY contacts are independent of the external bit.
            assert t == 20 and all(f'w2 {n}' in terms[j][0]
                                   for j, n in enumerate((958, 1449, 944, 197), 2))
            parts.extend(f'grind_qf only (s.1.1 20).0.0.{j}' for j in (8, 9, 10))
            parts.append('λ on. pass switches (c 20) (c 20) 197 944 944 [] '
                         '(h 19 refl).0 refl refl on on refl refl')
        for line, keys in terms[len(parts):]:
            assert keys & requests, line
            used = keys & requests
            if any(t <= 57 for t, n in used):
                facts = [f'early.{head.index((t, n))}' if t < 9 else signal(t, n, 141)
                         for t, n in sorted(used)]
                parts.append('grind_qf only (' + ', '.join(facts) + ')')
            else:
                parts.append(prove(used))
        bundles.append('(' + ',\n   '.join(parts) + ')')
    out.append("""
-- The last read is a consequence of the preceding CPU high and the
-- board response. No CPU transition after sample 51 is needed.
pub ready57 : (c : ℕ → Wire) → Through 51 c → Aligned c → c 57 89 ≡ true
ready57 c h s = (reply8 c h s).1

abbrev pub taps : (ℕ → Wire) → ℕ → ℕ → Wire
taps c a i = c (cond (eqb i 0) a (3 + 3 * i))

pub linked : (c : ℕ → Wire) (a : ℕ) → ResetCircuit c → Opening c a → Aligned c →
  Networks (taps c a) (prefix c)
linked c a h early s =
  (""" + ',\n  '.join(bundles) + ')\n')
    out.append("""
same : (c : ℕ → Wire) (i : ℕ) → taps c 3 i ≡ c (3 + 3 * i)
same c zero = refl
same c (suc i) = ap c (grind)

pub network : (c : ℕ → Wire) → ResetCircuit c → Seed c →
  Networks (λ i. c (3 + 3 * i)) (prefix c)
network c h s =
  let start : Opening c 3 =
    (""" + ','.join(ref(t, n) for t, n in head) + """) in
  subst (λ p. Networks p (prefix c)) (fun_ext (same c)) (linked c 3 h start (align c h s))
""")
    directions = " ×\n  ".join(f"(c {9+6*i} 402 ≡ false)" for i in range(11))
    contacts = " ×\n  ".join(f"(c {15+6*i} 89 ≡ true)" for i in range(11))
    out.append(f"""
-- Each reply uses the read signal established before that reply.
pub replies : (c : ℕ → Wire) → ResetCircuit c → (s : Aligned c) →
  {directions} ×
  {contacts} × (s.1.0 75 1482 ≡ false)
replies c h s =
  ({','.join(signal(9+6*i, 402, 141) for i in range(11))},
   {','.join(f'(reply{i} c {prefix(6*i+3, 141)} s).1' for i in range(1, 12))},(reply11 c h s).0)
""")
    return '\n'.join(out)
