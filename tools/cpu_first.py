"""Certify the first instruction fetch from the two vector reads.

All times are relative to the vector window. The phase origin of
the running CPU is nine samples later.
"""
import re


isolates = {24, 50, 223, 653, 666, 1132, 1149, 1161, 1291, 1338,
            1395, 1528, 1533, 1553}
feedback = {449, 596, 294}
pc = [1139, 1022, 655, 1359, 900, 622, 377, 1611,
      1670, 292, 502, 584, 948, 49, 1551, 205]
address = [413, 1282, 1242, 684, 1437, 1630, 121, 1299,
           407, 52, 1651, 315, 1160]
neg = [394, 697, 276, 495, 1490, 893, 68, 1123]
routes = [(14, n) for n in [1015, 414, 48]]


def sample(k):
    return 6 * (k // 2) + 2 * (k % 2)


def taps(fields, db):
    """Map each source signal to its level and proof in the vector window."""
    levels, inputs = {}, {}

    def add(t, n, bit, term):
        assert levels.setdefault((t, n), bit) == bit
        inputs[t, n] = term

    rows = ' × '.join(fields('ResetStart', 'T5')).split(' × ')
    assert len(rows) == 86, len(rows)
    for j, row in enumerate(rows):
        m = re.fullmatch(r'\(cpu (\d+) (\d+) ≡ (true|false)\)', row)
        if m and int(m[1]) >= 17:
            add(sample(int(m[1]) - 15), int(m[2]), int(m[3] == 'true'), f's.1.{j}')
    add(6, 1132, 1, 's.1.7 ∙ s.1.6 ∙ s.1.5')
    for i, t in enumerate([6, 12, 18]):
        add(t, 89, 1, f's.2.{i}')
    for i, t in enumerate([12, 18]):
        for j, n in enumerate([159, 103, 1297]):
            add(t, n, 1, f'(s.3 {i}).1.{j}')
    for t, data, field in [(6, 0, 4), (12, 0xF0, 5)]:
        for i, n in enumerate(db):
            add(t, n, (data >> i) & 1, f'grind_qf only s.{field}')
    for i, n in enumerate(pc):
        add(14, n, int(i >= 12), 'grind_qf only s.6')
    for i, n in enumerate(address):
        add(14, n, int(i >= 12), f'sym (s.7.{13 * i + 10} (w14x414 c h s)) ∙ '
            'grind_qf only s.6' if i < 8 else
            f'sym (s.7.{13 * (i - 8) + 12} (w14x48 c h s)) ∙ grind_qf only s.6')
    for i, n in enumerate(neg):
        add(14, n, 1, f'grind_qf only (s.7.{13 * i + 8},s.7.{13 * i + 9} '
            f'(w14x1015 c h s),w14x{address[i]} c h s)')
    add(6, 56, 1, 's.8.0')
    add(9, 294, 0, 's.8.1')
    add(9, 819, 0, 's.8.2')
    return levels, inputs


def seed(t, levels):
    phi = int(t % 6 in (0, 4, 5))
    return {943: phi, 710: 1 - phi,
            **{n: bit for (i, n), bit in levels.items() if i == t}}


def clock(t, n):
    i, q = divmod(t - 6, 6)
    return f'(s.0 {i}).{2 * q + int(n == 710)}'


def prepare(fields, mentioned, buffers, db, solve, closure):
    levels, inputs = taps(fields, db)
    values, reasons = solve(lambda t: seed(t, levels), range(6, 21))
    access = []
    for row in fields('ResetStart', 'Access'):
        m = re.fullmatch(r'\(cpu (\d+) (\d+) ≡ (true|false)\)', row)
        assert m, row
        t, n = sample(int(m[1])), int(m[2])
        access.append((t, n))
    latch = [mentioned(row, dict(r=12, p=14, v=18))
             for row in fields('ResetVector', 'Latch')]
    assert len(access) == 47 and len(latch) == 83
    # The disconnected address-high clauses in Latch have false
    # antecedents here, since both address paths are selected.
    requests = set(routes + access)
    requests.update(k for row in latch for k in row if k[0] != 12)
    requests.update((18, n) for row in buffers() for n in row)
    missing = [(t, n) for t, n in requests if n not in values[t]]
    assert not missing, (len(missing), sorted(missing)[:12])
    controls = closure(routes, reasons)
    assert not any((14, n) in controls for n in address + neg + pc)
    lines = closure([(14, n) for n in address], reasons)
    entries = {**controls, **lines, **closure(requests, reasons)}
    for t, n in entries:
        if n in (943, 710):
            inputs[t, n] = clock(t, n)
    return requests, entries, values, inputs, access, latch


def render(plan, buffers, adj, ref, prove, signal_terms):
    requests, entries, values, inputs, access, latch = plan
    out = ["""-- The last low phase of the vector load drives the first opcode
-- address. Check each switch path through the falling edge of the read.
from RattleGenerated.Prelude use
  ℕ, List, true, false, not, [], refl, ◌∷◌, ◌≡◌, ◌||◌, ◌&&◌, ◌+◌
from std.Path use sym, ◌∙◌
from Rattle.dragster.crate.proofs.Tia use Wire
from Rattle.dragster.crate.proofs.Ready use Buffers, sampled
from Rattle.dragster.crate.proofs.ResetVector use Latch, Reset
from Rattle.dragster.crate.proofs.ResetStart use Access, FirstCycle
from Rattle.dragster.crate.proofs.SocketBus use Ram, Socket
from Rattle.dragster.crate.proofs.CpuConduction use high, low, shut, isolated
from Rattle.dragster.crate.proofs.CpuSilicon use switches, VectorCircuit
from Rattle.dragster.crate.proofs.CpuFirstClock use Start, pulses
"""]
    out.extend(signal_terms(inputs, entries, values, set(), 'Start', 'VectorCircuit'))
    terms = [ref(t, n) for t, n in access]
    common = '(c : ℕ → Wire) → VectorCircuit c → Start c →'
    out.append(f'\naccess : {common} Access (pulses c)\naccess c h s = (\n  '
               + ',\n  '.join(terms) + ')\n')
    terms = [prove(row & requests) for row in latch]
    out.append(f'latch : {common} Latch (c 12) (c 14) (c 18)\nlatch c h s = (\n  '
               + ',\n  '.join(terms) + ')\n')
    terms = []
    for row in buffers():
        parts = []
        for n in [*row, row[-1]]:
            keys = {(18, n)} | {(18, g) for g, y in adj[n] if y in (558, 657)}
            assert keys <= requests
            parts.append(prove(keys))
        terms.append('(' + ',\n   '.join(parts) + ')')
    out.append(f'drivers : {common} Buffers (c 18)\ndrivers c h s = (\n  '
               + ',\n  '.join(terms) + ')\n')
    out.append("""pub first : (rom : List ℕ) (m : Ram) (c : ℕ → Wire) →
  VectorCircuit c → Start c → Reset rom (pulses c) → Socket rom (λ i. c (i + 9)) m →
  FirstCycle rom (pulses c)
first rom m c h s reset sock =
  let t = c 14 in let u = c 18 in
  let e = access c h s in
  let gate : t 187 ≡ not (((((((t 710) && false) || (t 1131)) || (t 248)) ||
    ((t 710) && false)) || ((t 710) && false)) || (t 926)) = reset.2.0.14 in
  let read : u 1156 ≡ true = grind_qf only (gate,e.2,(sampled t u reset.2).0) in
  (e,latch c h s,drivers c h s,(s.3 1).0.0.0,(sock 0 read s.2.2).0)
""")
    return '\n'.join(out)
