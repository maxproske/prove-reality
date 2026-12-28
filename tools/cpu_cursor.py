"""Prove the operand address between the first LDA and indexed STA.

The old counter supplies the values behind the low-phase feedback
switches. Every later transition is certified against the incident
channels. This module only chooses proof terms, never machine states.
"""
import re


pc = [1139, 1022, 655, 1359, 900, 622, 377, 1611,
      1670, 292, 502, 584, 948, 49, 1551, 205]
isolates = set(pc) | {18, 223, 644, 1132, 1395, 1472, 1570, 1581, 1606, 1679}
highs = {45: 0xA2, 51: 0xA9, 57: 0xA9}
lines = {
    45: {89: 1, 159: 1, 223: 0},
    51: {17: 0, 89: 1, 159: 1, 248: 0, 264: 1, 347: 1, 440: 0, 1011: 0, 1536: 0},
    53: {717: 1, 1350: 0},
    57: {17: 1, 89: 1, 248: 0, 862: 1, 1536: 1},
}
control = [(53, 832), (53, 248), (53, 1019), (59, 639), (59, 821)]
enable = [(53, 710), (57, 943), (59, 710), (59, 943), (53, 899),
          (53, 1350), (53, 926), (57, 862), (57, 10)]
routes = [(53, n) for n in (438, 414, 1235, 48, 1382)]


def banks(fields):
    # The odd and even slices alternate the polarity at the feedback
    # capacitor. Check the two pass switches and the intervening inverters.
    count = 0
    for label, item in [('Banks', 1), ('Top', 3)]:
        rows = fields('NextPc', label)
        for i, a in enumerate(rows):
            m = re.match(r'\(on v (\d+) ', a)
            if not m:
                continue
            node = int(m[1])
            bit = int(rows[i - 1].split()[1])
            assert bit == pc[count]
            j = i + 2
            while '≡ not' in rows[j]:
                j += 1
            assert j in (i + 3, i + 4)
            assert '→ q' in rows[j] and f'→ q {bit} ≡ q' in rows[j + 1]
            yield node, bit, item, list(range(i + 2, j + 2)), count
            count += 1
    assert count == 16


def goals(fields, mentioned):
    for ty, taps, size in [
        ('Increment', dict(v=57), 49), ('Banks', dict(p=53, v=57, q=59), 84),
        ('Upper', dict(v=57), 10), ('Top', dict(p=53, v=57, q=59), 20),
        ('ControlNet', dict(p=53, v=57), 13), ('RouteNet', dict(v=57, q=59), 27),
        ('Latch', dict(r=57, p=59, v=63), 83),
    ]:
        rows = fields('ResetVector' if ty == 'Latch' else 'NextPc', ty)
        assert len(rows) == size, (ty, len(rows))
        yield ty, taps, [mentioned(row, taps) for row in rows]


def prepare(fields, mentioned, buffers, ir, db, solve, closure):
    requests = set(control + enable + routes)
    for _, _, rows in goals(fields, mentioned):
        requests.update(*rows)
    requests.update((63, n) for row in buffers() for n in row)
    feedback = list(banks(fields))

    def seed(t):
        phi = int(t % 6 in (1, 2, 3))
        m = {943: phi, 710: 1 - phi, **lines.get(t, {})}
        if t in highs:
            m.update({n: 1 - ((highs[t] >> i) & 1) for i, n in enumerate(ir)})
        if t == 51:
            m.update({n: 0 for n in db})
        if t == 53:
            m[760] = 1
            for n, bit, _, js, i in feedback:
                m[bit] = (0xF006 >> i) & 1
                m[n] = m[bit] ^ (len(js) % 2)
        return m

    values, reasons = solve(seed)
    missing = [(t, n) for t, n in requests if n not in values[t]]
    assert not missing, (len(missing), sorted(missing)[:12])
    # The previous controls are established without assuming the values
    # behind the PC transfer gates or the low-phase interrupt latch.
    before = closure(routes, reasons)
    assert not any((53, n) in before for n in [760] + [a[0] for a in feedback])
    entries = {**before, **closure(requests, reasons)}
    return requests, entries, values, feedback


def render(plan, ir, db, fields, mentioned, buffers, adj, bitstr, ref, prove, signal_terms):
    requests, entries, values, feedback = plan
    out = ["""-- CPU address transfer, from the LDA feedback cells through the STA
-- operand address. The driver only selects paths on the same netlist.
from RattleGenerated.Prelude use
  ℕ, true, false, not, [], refl, ◌∷◌, ◌≡◌, ◌||◌, ◌+◌, ◌*◌
from std.Path use ◌∙◌
from Rattle.dragster.crate.proofs.Tia use Wire
from Rattle.dragster.crate.proofs.Fetch use ir
from Rattle.dragster.crate.proofs.Ready use pad-byte, Buffers
from Rattle.dragster.crate.proofs.ResetVector use word, Latch
from Rattle.dragster.crate.proofs.NextPc use
  Increment, Banks, Upper, Top, ControlNet, RouteNet, Counter, Enable
from Rattle.dragster.crate.proofs.ReadDirection use Inputs
from Rattle.dragster.crate.proofs.CpuConduction use high, low, shut, isolated
from Rattle.dragster.crate.proofs.CpuSilicon use switches, Circuit
from Rattle.dragster.crate.proofs.CpuStages use Timing

abbrev pub Start : (ℕ → Wire) → Type 0
Start c ="""]
    start = ['Timing c', 'Counter (c 47) (c 51) (c 53)', 'Inputs (c 51) (c 53) (c 57)',
             '(word (c 53) ≡ 0xF006)', '(pad-byte (c 51) ≡ 0)']
    source = {(51, n): 'grind_qf only s.4' for n in db}
    for t, op in highs.items():
        source.update({(t, n): f'grind_qf only s.{len(start)}' for n in ir})
        start.append(f'(ir (c {t}) ≡ 0x{op:02X})')
    for t, row in lines.items():
        for n, b in row.items():
            source[t, n] = f's.{len(start)}'
            start.append(f'(c {t} {n} ≡ {bitstr(b)})')
    out.append('  ' + ' ×\n  '.join(start))
    source[53, 760] = ('let cause : c 53 1350 ≡ not (c 53 760 || c 53 1382) = s.2.42 in\n'
                       f'  grind_qf only (cause,{ref(53, 1382)},{source[53, 1350]})')
    for n, bit, item, js, i in feedback:
        source[53, bit] = 'grind_qf only s.3'
        feed, write = (438, 414) if i < 8 else (1235, 48)
        pins = [source[53, bit].split()[-1], ref(53, feed), ref(53, write)]
        pins.extend(f's.1.{item}.{j}' for j in js)
        source[53, n] = 'grind_qf only (' + ', '.join(pins) + ')'
    out.extend(signal_terms(source, entries, values, set(), 'Start'))
    names = []
    for ty, taps, rows in goals(fields, mentioned):
        name = ty.lower()
        arg = ' '.join(f'(c {t})' for t in taps.values())
        terms = [prove(row) for row in rows]
        out.append(f'\n{name} : (c : ℕ → Wire) → Circuit c → Start c → {ty} {arg}\n'
                   f'{name} c h s = (\n  ' + ',\n  '.join(terms) + ')')
        names.append(f'{name} c h s')
    parts = []
    for row in buffers():
        terms = []
        for n in [*row, row[-1]]:
            support = {(63, n)} | {(63, g) for g, y in adj[n] if y in (558, 657)}
            assert support <= requests
            terms.append(prove(support))
        parts.append('(\n    ' + ',\n    '.join(terms) + ')')
    out.append('\npads : (c : ℕ → Wire) → Circuit c → Start c → Buffers (c 63)\n'
               'pads c h s = (\n  ' + ',\n  '.join(parts) + ')')
    bits = [ref(*pair) for pair in enable]
    bits[7] = prove({enable[7]})
    all_terms = ['(' + ', '.join(names[:6]) + ')', '(' + ', '.join(bits) + ')',
                 *(ref(*k) for k in control), names[-1], 'pads c h s']
    out.append("""
pub first : (c : ℕ → Wire) → Circuit c → Start c →
  let w = c 53 in let x = c 57 in let y = c 59 in
  Counter w x y × Enable w x y ×
  (w 832 ≡ false) × (w 248 ≡ false) × (w 1019 ≡ false) ×
  (y 639 ≡ true) × (y 821 ≡ true) × Latch x y (c 63) × Buffers (c 63)
first c h s = (
  """ + ',\n  '.join(all_terms) + ')\n')
    return '\n'.join(out)
