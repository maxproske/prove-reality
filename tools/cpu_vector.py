"""Drive both vector reads and the PC transfer from the reset pipeline.

The first sample here precedes the vector phase origin by three samples.
Read directions precede the board's RDY responses. Pad addresses precede
the cartridge data. These ordering checks also hold in the proof itself.
"""
import re

import cpu_first


isolates = {121, 413, 684, 759, 1242, 1276, 1299, 1437, 1630}
early = [(3, 1132, 1), (3, 1452, 0), (9, 1131, 1), (3, 89, 1), (9, 89, 1)]
reads = (9, 15)


def seed(t, levels):
    phi = int(t % 6 in (1, 2, 3))
    return {943: phi, 710: 1 - phi,
            **{n: b for (at, n), b in levels.items() if at == t}}


def direction(solve, closure):
    levels = {(t, n): b for t, n, b in early}
    values, reasons = solve(lambda t: seed(t, levels), range(3, 16))
    entries = closure([(t, 402) for t in reads], reasons)
    assert all(values[t][402] == 0 for t in reads)
    return entries, values


def taps(fields, ir, db):
    levels, inputs = {}, {}

    def add(t, n, value, proof):
        assert levels.setdefault((t, n), value) == value
        inputs[t, n] = proof

    for name, field, count in [('T5', 1, 86), ('VectorMarks', 2, 22)]:
        lines = ' × '.join(fields('ResetStart', name)).split(' × ')
        assert len(lines) == count
        for i, line in enumerate(lines):
            m = re.fullmatch(r'\(cpu (\d+) (\d+) ≡ (true|false)\)', line)
            if m and int(m[2]) not in (710, 943):
                t = 3 + cpu_first.sample(int(m[1]) - 15)
                add(t, int(m[2]), int(m[3] == 'true'), f's.{field}.{i}')
    for n in ir:
        add(3, n, 1, 'grind_qf only s.1.1')
    add(5, 1132, 1, 's.1.6 ∙ s.1.5')
    add(9, 1132, 1, 's.1.7 ∙ s.1.6 ∙ s.1.5')
    for i, t in enumerate((3, 9, 15, 21)):
        add(t, 89, 1, f's.3.{i}')
    for t, value in zip(reads, [0, 0xF0], strict=True):
        for i, n in enumerate(db):
            add(t, n, (value >> i) & 1, f'grind_qf only (byte{t} c h s)')
    return levels, inputs


def clauses(output, fields, mentioned):
    reset = (output / 'ResetStart.antt').read_text()
    for name, taps, size in [
        ('RemainingSequence', dict(r=3, p=5, v=9, q=11), 64),
        ('RemainingStrobes', dict(r=3, p=5), 14),
        ('RemainingStrobes', dict(r=9, p=11), 14),
        ('RemainingPrecharge', dict(r=3, p=5), 13),
        ('Latch', dict(r=3, p=5, v=9), 83),
        ('RemainingPrecharge', dict(r=9, p=11), 13),
        ('Latch', dict(r=9, p=11, v=15), 83),
        ('Data', dict(v=9, p=11), 40), ('Data', dict(v=15, p=17), 40),
        ('Sum', dict(v=15), 66), ('Paths', dict(p=11, s=15, q=17), 104),
        ('RemainingControl', dict(v=9, q=11, s=15, t=17), 56),
        ('RemainingSelect', dict(s=15, p=17), 23),
    ]:
        if name.startswith('Remaining'):
            body = reset.split(f'\n{name} ', 1)[1].split('\nabbrev ', 1)[0]
            rows = body.strip().splitlines()[1:]
        else:
            rows = fields('ResetVector', name)
        assert len(rows) == size, (name, len(rows))
        goals = []
        for row in rows:
            keys = mentioned(row, taps)
            # 926 pulls 1712 down independently of 264. The disabled
            # high-address alternatives are vacuous on the first read.
            if name == 'RemainingSequence':
                keys = {k for k in keys if k[1] != 264}
            if name == 'Latch' and taps['r'] == 3:
                keys = {k for k in keys if k[0] != 3}
            goals.append(keys)
        yield name, list(taps.values()), goals


def half(p):
    # The first read is enabled by 926, the last two by 1131.
    v = p + 4
    control = 926 if p == 5 else 1131
    return [
        {(p, n), (p, 710), (p, control)} for n in (402, 759)
    ] + [
        {(p, n), (p, 710), (p, 198)} for n in (1679, 1272)
    ] + [
        {(v, 197), (v, 943), (v, 1449)},
        {(p, 402), (v, 402)}, {(p, 759), (v, 759)},
    ]


def prepare(output, fields, mentioned, buffers, ir, db, solve, closure):
    levels, inputs = taps(fields, ir, db)
    values, reasons = solve(lambda t: seed(t, levels), range(3, 22))
    goals = list(clauses(output, fields, mentioned))
    requests = set()
    for _, _, rows in goals:
        requests.update(*rows)
    for p in (5, 11, 17):
        requests.update(*half(p))
    requests.update((t, n) for t in reads for row in buffers() for n in row)
    before = {(t, n) for t in reads for n in [1156, *[row[-1] for row in buffers()]]}
    requests.update(before)
    missing = [(t, n) for t, n in requests if n not in values[t]]
    assert not missing, (len(missing), sorted(missing)[:12])
    address = closure(before, reasons)
    assert not any(n in db for _, n in address)
    entries = closure(requests, reasons)
    body = {k: r for k, r in entries.items() if k not in address}
    return requests, entries, values, inputs, address, body, goals


preamble = """from RattleGenerated.Prelude use
  ℕ, List, true, false, not, [], refl, ◌∷◌, ◌≡◌, ◌||◌, ◌&&◌, ◌+◌, ◌%◌
from std.Path use ap, sym, ◌∙◌
from Rattle.dragster.crate.proofs.Tia use Wire
from Rattle.dragster.crate.proofs.CpuConduction use high, low, shut, isolated
from Rattle.dragster.crate.proofs.CpuSilicon use switches, BootCircuit
from Rattle.dragster.crate.proofs.CpuStages use Timing
"""


def readout(plan, ref, signal_terms):
    entries, values = plan
    inputs = {(t, n): f's.{i}' for i, (t, n, _) in enumerate(early, 1)}
    out = ["""-- Earlier direction signals suffice for both vector read slots.
-- No RDY for the second byte or subsequent opcode has been used.
""" + preamble + """
abbrev Previous : (ℕ → Wire) → Type 0
Previous c = Timing c × (c 3 1132 ≡ true) × (c 3 1452 ≡ false) ×
  (c 9 1131 ≡ true) × (c 3 89 ≡ true) × (c 9 89 ≡ true)
"""]
    out.extend(signal_terms(inputs, entries, values, set(), 'Previous', 'BootCircuit'))
    out.append("""
pub reads : (c : ℕ → Wire) → BootCircuit c → Previous c →
  (c 9 402 ≡ false) × (c 15 402 ≡ false)
reads c h s = (""" + ','.join(ref(t, 402) for t in reads) + ')\n')
    return '\n'.join(out)


def render(plan, buffers, adj, ref, prove, signal_terms):
    requests, _, values, inputs, address, body, goals = plan
    out = ["""-- Address drivers first, then the memory socket, and finally the
-- sampled data, decode, and PC paths. No pad data informs its address.
""" + preamble + """from native.List use get_or
from Rattle.dragster.specs.Bound use vector
from Rattle.dragster.crate.proofs.ClockRun use Cable
from Rattle.dragster.crate.proofs.CpuVectorClock use pulses, before
from Rattle.dragster.crate.proofs.Ready use Buffers, pad-byte, pads
from Rattle.dragster.crate.proofs.IoSelect use cartridge
from Rattle.dragster.crate.proofs.SocketBus use Ram, Socket
from Rattle.dragster.crate.proofs.ResetVector use Latch, Data, Sum, Paths
from Rattle.dragster.crate.proofs.ResetStart use VectorLaws, Half, T5, VectorMarks,
  RemainingSequence, RemainingStrobes, RemainingControl, RemainingPrecharge, RemainingSelect

abbrev Seed : (ℕ → Wire) → Type 0
Seed c = Timing c × T5 (before c) × VectorMarks (before c) ×
  ((c 3 89 ≡ true) × (c 9 89 ≡ true) × (c 15 89 ≡ true) × (c 21 89 ≡ true)) ×
  (c 9 1156 ≡ true → pads (c 9) ≡ 0x1FFC → pad-byte (c 9) ≡ 0) ×
  (c 15 1156 ≡ true → pads (c 15) ≡ 0x1FFD → pad-byte (c 15) ≡ 0xF0)
"""]
    common = '(c : ℕ → Wire) → BootCircuit c → Seed c →'
    out.extend(signal_terms(inputs, address, values, set(), 'Seed', 'BootCircuit'))
    for i, t in enumerate(reads):
        addr = prove({(t, row[-1]) for row in buffers()})
        byte = ['0', '0xF0'][i]
        out.append(f"""
byte{t} : {common} pad-byte (c {t}) ≡ {byte}
byte{t} c h s = s.{4+i} {ref(t,1156)} ({addr})
""")
    out.extend(signal_terms(inputs, body, values, set(), 'Seed', 'BootCircuit'))
    for ty, times, rows in goals:
        name = ty[0].lower() + ty[1:] + str(times[0])
        params = ' '.join(f'(c {t})' for t in times)
        out.append(f'\n{name} : {common} {ty} {params}\n{name} c h s = (\n  '
                   + ',\n  '.join(prove(row) for row in rows) + ')')
    for t in reads:
        terms = []
        for row in buffers():
            parts = []
            for n in [*row, row[-1]]:
                keys = {(t, n)} | {(t, g) for g, y in adj[n] if y in (558, 657)}
                assert keys <= requests
                parts.append(prove(keys))
            terms.append('(' + ',\n   '.join(parts) + ')')
        out.append(f'\ndrivers{t} : {common} Buffers (c {t})\ndrivers{t} c h s = (\n  '
                   + ',\n  '.join(terms) + ')')
    for p in (5, 11, 17):
        v = p + 4
        e = list(map(prove, half(p)))
        out.append(f"""
half{p} : (b : ℕ → Wire) → {common} Cable b c → Half (c {p}) (c {v})
half{p} b c h s link =
  ((link {p}).0.0,(link {v}).0.0,
   ({e[0]},{e[1]},{e[2]},{e[3]}),
   {e[4]},(link {p}).0.1,(link {v}).0.1,
   {e[5]},{e[6]})""")
    out.append("""
pub load : (rom : List ℕ) (m : Ram) (b c : ℕ → Wire) →
  BootCircuit c → Cable b c → Timing c → T5 (before c) × VectorMarks (before c) →
  (c 3 89 ≡ true) × (c 9 89 ≡ true) × (c 15 89 ≡ true) × (c 21 89 ≡ true) →
  vector rom ≡ 0xF000 → Socket rom c m →
  VectorLaws rom (pulses c) × (c 9 1156 ≡ true) × (c 15 1156 ≡ true)
load rom m b c h link clock marks ready value sock =
  let lo : c 9 1156 ≡ true → pads (c 9) ≡ 0x1FFC → pad-byte (c 9) ≡ 0 =
    λ rd addr. let sample : pad-byte (c 9) ≡ get_or rom 0x7FC 0 % 256 =
      cartridge rom (c 9) (sock 0 rd ready.1).0 (omega only addr) ∙
      ap (λ i. get_or rom (i % 2048) 0 % 256) addr in
      omega only (sample,value) in
  let hi : c 15 1156 ≡ true → pads (c 15) ≡ 0x1FFD → pad-byte (c 15) ≡ 0xF0 =
    λ rd addr. let sample : pad-byte (c 15) ≡ get_or rom 0x7FD 0 % 256 =
      cartridge rom (c 15) (sock 1 rd ready.2).0 (omega only addr) ∙
      ap (λ i. get_or rom (i % 2048) 0 % 256) addr in
      omega only (sample,value) in
  let s : Seed c = (clock,marks.0,marks.1,ready,lo,hi) in
  ((half5 b c h s link,half11 b c h s link,half17 b c h s link,
    remainingSequence3 c h s,remainingStrobes3 c h s,remainingStrobes9 c h s,
    remainingPrecharge3 c h s,latch3 c h s,drivers9 c h s,
    remainingPrecharge9 c h s,latch9 c h s,drivers15 c h s,
    (sock 0 (w9x1156 c h s) ready.1).0,(sock 1 (w15x1156 c h s) ready.2).0,
    data9 c h s,data15 c h s,sum15 c h s,paths11 c h s,
    remainingControl9 c h s,remainingSelect15 c h s),
   w9x1156 c h s,w15x1156 c h s)
""")
    return '\n'.join(out)
