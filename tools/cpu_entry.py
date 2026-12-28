"""Certify the CPU reads from the reset vector to the first indexed store."""
import re
import cpu_cursor
import cpu_first


isolates = {323, 348, 402, 785, 792, 1360}
# For each accepted (high) phase, the offset of the cartridge read.
# Both dummy reads are independently checked against the selected pads.
reads = [0, 1, 1, 2, 2, 3, 4, 5, 6]


def feedback(ir, side, gate, keeper):
    # Dynamic instruction register. Transfer from the data latch is
    # controlled by 879, feedback from the product input by 943.
    for n in ir:
        back = side(n, 943)
        inv = gate(back, 558)
        for bit in (0, 1):
            for inhibit in (879, 710):
                keeper(n, bit, [(back, bit), (inv, 1 - bit)], [inhibit])
    for bit in (0, 1):
        keeper(297, bit, [(1032, 1 - bit)], [943])
        keeper(554, bit, [(17, bit), (964, 1 - bit)], [732 if bit else 1533])
        keeper(1693, bit, [(264, bit), (1312, 1 - bit)], [1149 if bit else 1291])


def early_counter(fields, mentioned):
    for ty, taps, goals in cpu_cursor.goals(fields, mentioned):
        if ty != 'Latch':
            yield ty, [t + 3 for t in taps.values()], [
                {(t + 3, n) for t, n in row} for row in goals
            ]


def prepare(root, fields, mentioned, ir, db, pads, a, x, solve, closure, boundary=()):
    # The model fixes only these seven offsets here. The independent
    # predicate on the cartridge supplies the values to the proof.
    code = (root / 'specs/Position.antt').read_text().split('Prologue rom =')[1]
    prologue = re.findall(r'get_or rom (\d+) 0 % 256 ≡ (0x[\dA-F]+|0)\)', code)
    assert [int(n) for n, v in prologue[:7]] == list(range(7))
    levels, base = cpu_first.taps(fields, db)
    inputs = {k: v.replace('s.', 's.0.') for k, v in base.items()}
    for k, index in enumerate(reads):
        t = 18 + 6 * k
        if k:
            for j, n in enumerate([159, 103, 1297]):
                levels[t, n] = 1
                inputs[t, n] = f'(s.0.3 {k + 1}).1.{j}'
            levels[t, 89] = 1
            inputs[t, 89] = f'(accept{k} c h s).1'
        byte = int(prologue[index][1], 0)
        for j, n in enumerate(db):
            levels[t, n] = (byte >> j) & 1
            inputs[t, n] = f'grind_qf only (byte{k} c h s)'
    values, why = solve(lambda t: cpu_first.seed(t, levels), range(6, 69))
    extra = {
        35: [879, *ir], 39: [539, 985, 1011], 41: [1186],
        45: [1536], 47: [879, *ir],
        51: [539, 1420, 264, 17, 440, 347, 824, 1011],
        53: [534, 717, 1350, *cpu_first.pc, *a, *x],
        59: [879, *ir],
    }
    goals = {(t + 9, n) for t, ns in extra.items() for n in ns}
    goals.update((68 + delta, n) for delta, n in boundary)
    for _, _, rows in early_counter(fields, mentioned):
        goals.update(*rows)
    gates = closure(cpu_first.routes, why)
    assert not any((14, n) in gates for n in cpu_first.address + cpu_first.neg + cpu_first.pc)
    entries = {**gates, **closure([(14, n) for n in cpu_first.address], why)}
    cuts = {}
    for k, index in enumerate(reads):
        t = 18 + 6 * k
        # Prove the whole address and direction before reading a single
        # data bit of this access. No read ahead, including on dummy cycles.
        tasks = {(t, n) for n in [402, 1156, 89, *pads]}
        support = closure(tasks, why)
        assert not any(i == t and n in db for i, n in support)
        entries.update(support)
        cuts[len(entries)] = k
        assert values[t][402] == 0 and values[t][1156] == 1
        assert sum(values[t][n] << j for j, n in enumerate(pads)) == 4096 + index
    entries.update(closure(goals, why))
    for t, n in entries:
        if n in (943, 710):
            inputs[t, n] = cpu_first.clock(t, n).replace('s.', 's.0.')
    return inputs, entries, values, cuts, [v for n, v in prologue[:7]]


header = """-- The address and read direction at each accepted cycle precede
-- that cycle's cartridge data. RDY follows from the previous read
-- and the fact that no earlier read could have triggered WSYNC.
from RattleGenerated.Prelude use
  ℕ, List, true, false, not, [], refl, ◌∷◌, ◌≡◌, ◌||◌, ◌+◌, ◌*◌, ◌%◌
from native.List use get_or
from std.Path use ap, sym, ◌∙◌
from Rattle.dragster.crate.proofs.Tia use Wire
from Rattle.dragster.crate.proofs.Fetch use ir
from Rattle.dragster.crate.proofs.Ready use pad-byte, pads, pc-storage
from Rattle.dragster.crate.proofs.ResetVector use word
from Rattle.dragster.crate.proofs.NextPc use
  Increment, Banks, Upper, Top, ControlNet, RouteNet, Counter
from Rattle.dragster.crate.proofs.LoopControl use Entry
from Rattle.dragster.crate.proofs.HeldFetch use Return
from Rattle.dragster.crate.proofs.IoSelect use cartridge
from Rattle.dragster.crate.proofs.SocketBus use Socket, Ram
from Rattle.dragster.crate.proofs.StartupPad use ReadStep
from Rattle.dragster.specs.Position use Prologue
from Rattle.dragster.crate.proofs.CpuBoundary use Earlier
from Rattle.dragster.crate.proofs.CpuConduction use high, low, shut, isolated
from Rattle.dragster.crate.proofs.CpuSilicon use switches, VectorCircuit
from Rattle.dragster.crate.proofs.CpuFirstClock use Start
from Rattle.dragster.crate.proofs.CpuLoopState use Frame

abbrev pub Given : (ℕ → Wire) → Type 0
Given c =
  let p = λ (i : ℕ). c (i + 9) in
  Start c ×
  ((b : ℕ → Wire) × (b 9 1482 ≡ false) × ((i : ℕ) → ReadStep b p i)) ×
  ((rom : List ℕ) × (m : Ram) × Socket rom p m × Prologue rom × (get_or rom 6 0 % 256 ≡ 0x95))
"""


def render(plan, fields, mentioned, ir, pads, a, x, ref, prove, signal_terms):
    inputs, entries, values, cuts, code = plan
    out = [header]
    ty = '(c : ℕ → Wire) → VectorCircuit c → Given c → '
    signals = signal_terms(inputs, entries, values, set(), 'Given', 'VectorCircuit')
    for j, line in enumerate(signals, start=1):
        out.append(line)
        if j not in cuts:
            continue
        i = cuts[j]
        t = 18 + 6 * i
        index = reads[i]
        known = f's.2.3.{index}' if index < 6 else 's.2.4'
        out.append(f"""
addr{i} : {ty}pads (c {t}) ≡ {4096 + index}
addr{i} c h s = {prove({(t, n) for n in pads})}

byte{i} : {ty}pad-byte (c {t}) ≡ {code[index]}
byte{i} c h s =
  let addr = addr{i} c h s in
  let pins = (s.2.2 {i} {ref(t, 1156)} {ref(t, 89)}).0 in
  cartridge s.2.0 (c {t}) pins (omega only addr) ∙
    ap (λ z. get_or s.2.0 (z % 2048) 0 % 256) addr ∙ {known}""")
        if i + 1 < len(reads):
            old = f'(accept{i} c h s).0' if i else 's.1.1'
            out.append(f"""
accept{i + 1} : {ty}
  (s.1.0 {t - 3} 1482 ≡ false) × (c {t + 6} 89 ≡ true)
accept{i + 1} c h s = s.1.2 {i + 1} {old} {ref(t, 402)}""".replace(
                '→ Given c →', '→ (s : Given c) →'))
    names = []
    for label, ticks, goals in early_counter(fields, mentioned):
        name = label.lower()
        arg = ' '.join(f'(c {t})' for t in ticks)
        out.append(f'\n{name} : {ty}{label} {arg}\n{name} c h s = (\n  ' +
                   ',\n  '.join(prove(row) for row in goals) + ')')
        names.append(name + ' c h s')
    def bit(t, n):
        return ref(t + 9, n)
    def number(t, nodes):
        return prove({(t + 9, n) for n in nodes})
    def clause(ns):
        return ' × '.join(f'(p 53 {n} ≡ false)' for n in ns)
    def group(terms):
        return '(' + ', '.join(terms) + ')'
    out.append(f"""
abbrev pub Seen : (ℕ → Wire) → Type 0
Seen p =
  Entry p × Return (p 51) (p 53) ×
  ((p 21 1156 ≡ true) × (p 33 1156 ≡ true) × (p 39 1156 ≡ true) ×
   (p 45 1156 ≡ true) × (p 51 1156 ≡ true) × (p 57 1156 ≡ true) ×
   (p 15 402 ≡ false) × (p 27 402 ≡ false)) × Earlier p ×
  ((p 35 879 ≡ true) × (word (p 53) ≡ 0xF006) × (pc-storage (p 53) ≡ 0x1006)) ×
  Counter (p 47) (p 51) (p 53) × (p 57 402 ≡ false) × (pads (p 57) ≡ 0x1006) ×
  (p 39 1011 ≡ false) × (p 51 1011 ≡ false) × (p 45 1536 ≡ true) ×
  ({clause(a)}) ×
  ({clause(x)})

pub first : (c : ℕ → Wire) → VectorCircuit c → (s : Given c) →
  Seen (λ i. c (i + 9)) × (s.1.0 57 1482 ≡ false)
first c h s =
  ((""")
    terms = [group([number(35, ir), bit(39, 539), bit(47, 879), number(47, ir),
                    bit(51, 539), bit(59, 879), number(59, ir)]),
             group([bit(51, n) for n in [89, 264, 17, 440, 347, 824]] +
                   [bit(53, 717), bit(53, 1350)]),
             group([bit(t, 1156) for t in [21, 33, 39, 45, 51, 57]] +
                   [bit(15, 402), bit(27, 402)]),
             group([bit(39, 89), bit(39, 985), bit(41, 1186), bit(45, 89), bit(51, 89),
                    bit(51, 1420), bit(53, 534), bit(57, 89), 'byte5 c h s', 'byte7 c h s']),
             group([bit(35, 879), number(53, cpu_first.pc), number(53, cpu_first.pc[:13])]),
             group(names), bit(57, 402), 'addr8 c h s', bit(39, 1011), bit(51, 1011),
             bit(45, 1536), group(bit(53, n) for n in a), group(bit(53, n) for n in x)]
    out.append('    ' + ',\n    '.join(terms) + '), (accept8 c h s).0)\n')
    return '\n'.join(out)
