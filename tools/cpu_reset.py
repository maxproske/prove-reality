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

    for i in range(11):
        t = 6 * i + 3
        assert values[t][402] == 0
        group([(t, 402)])
        assert all(u <= t for u, n in entries if n == 89)
    group(requests)
    return requests, entries, values, inputs, phases, rows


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
from RattleGenerated.Prelude use
  ℕ, true, false, cond, eqb, ltb, [], refl, ◌∷◌, ◌≡◌, ◌||◌,
  ◌+◌, ◌-◌, ◌*◌, ◌/◌, ◌%◌, ◌<◌, ◌≤◌
from std.Path use ◌∙◌
from Rattle.dragster.crate.proofs.Tia use Wire
from Rattle.dragster.crate.proofs.CpuConduction use high, low, pass, shut, isolated
from Rattle.dragster.crate.proofs.CpuSilicon use switches, ResetCircuit
from Rattle.dragster.crate.proofs.CpuStages use Timing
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
    for i, batch in enumerate(phases):
        out.extend(signal_terms(inputs, batch, values, set(), 'Seed', 'ResetCircuit'))
        if i == 11:
            break
        old = f'(reply{i-1} c h s).0' if i else 's.1.2'
        k = 6 * i
        out.append(f"""
reply{i} : (c : ℕ → Wire) → ResetCircuit c → (s : Seed c) →
  (s.1.0 {k+9} 1482 ≡ false) × (c {k+9} 89 ≡ true)
reply{i} c h s = s.1.3 {i} omega {old} {ref(k+3,402)}""")
    bundles = []
    for i, terms in enumerate(rows):
        t = taps[i] + 3
        assert 'Core' in terms[0][0] and '558 ≡ false' in terms[1][0]
        parts = [f'(s.1.1 {t}).0.0', f'(s.1.1 {t}).0.1']
        if i == 2:
            # Raw 17 precedes the falling-edge RDY sample. The four
            # READY contacts are independent of the external bit.
            assert t == 20 and all(f'w2 {n}' in terms[j][0]
                                   for j, n in enumerate((958, 1449, 944, 197), 2))
            parts.extend(f'grind_qf only (s.1.1 20).0.0.{j}' for j in (8, 9, 10))
            parts.append('λ on. pass switches (c 19) (c 20) 197 944 944 [] '
                         '(h 19 refl) refl refl on on refl refl')
        for line, keys in terms[len(parts):]:
            assert keys & requests, line
            parts.append(prove(keys & requests))
        bundles.append('(' + ',\n   '.join(parts) + ')')
    out.append("""
pub network : (c : ℕ → Wire) → ResetCircuit c → Seed c →
  Networks (λ i. c (3 + 3 * i)) (prefix c)
network c h s =
  (""" + ',\n  '.join(bundles) + ')\n')
    return '\n'.join(out)
