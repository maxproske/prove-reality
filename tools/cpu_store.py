"""Output latches for the first indexed write. Imported by cpu-cells.py.

The instruction and phase seeds are proved in CpuStoreClock and
CpuBoundary. No contents of the accumulator or pin data are fixed.
"""

latches = [402, 1579, 222, 527, 1288, 823, 873, 1266, 1418, 158]
guards = [1331, 1698, 247, 283, 863, 943, 1042, 1060, 437, 1068, 710]
requests = {(t, n) for t in (71, 72) for n in guards}
requests.add((72, 534))
requests.update((69, n) for n in (145, 194, 337, 1320, 1329, 335, 1037, 1086, 266))
requests.update((71, n) for n in (266, 187, 525, 800, 1247))
requests.update((t, 710) for t in (73, 74, 75))
requests.update((t, 1214) for t in (63, 69))

# Projection, time, node and level of the previously proved Address.
fields = [
    (0, 63, 1011, 0), (1, 65, 1011, 0), (2, 69, 1011, 0),
    (3, 69, 1357, 0), (4, 69, 644, 0), (5, 63, 188, 0),
    (6, 63, 378, 0), (7, 63, 678, 0), (8, 69, 248, 0),
    (9, 69, 646, 0), (10, 69, 653, 0), (11, 69, 862, 0),
    (12, 69, 971, 1), (13, 69, 1536, 1), (17, 71, 1036, 0),
    (18, 71, 1132, 0),
]
codes = {63: 14, 65: 15, 69: 16}


def seed(t, ir):
    high = int(t % 6 in (1, 2, 3))
    result = {710: 1 - high, 943: high}
    result.update({n: b for _, at, n, b in fields if at == t})
    if t in (63, 69):
        result[89] = 1
    if t in codes:
        result.update({n: 1 - ((0x95 >> i) & 1) for i, n in enumerate(ir)})
    return result


def inputs(ir):
    proof = {(t, n): f"s.1.{i}" for i, t, n, _ in fields}
    proof.update({(63, 89): "s.2", (69, 89): "s.3"})
    proof.update({(t, n): f"grind_qf only s.1.{i}" for t, i in codes.items() for n in ir})
    return proof


header = """-- Both low phases of the first write use the same pass gates.
-- The stored value is arbitrary. Every keeper or isolated interval is
-- justified one physical sample at a time.
from RattleGenerated.Prelude use
  Bool, ℕ, true, false, not, [], refl, ◌∷◌, ◌≡◌, ◌||◌, ◌&&◌
from std.Path use ap, sym, ◌∙◌
from Rattle.dragster.crate.proofs.Tia use Wire
from Rattle.dragster.crate.proofs.ClockRun use Cable
from Rattle.dragster.crate.proofs.FreeClock use Clock
from Rattle.dragster.crate.proofs.Fetch use ir
from Rattle.dragster.crate.proofs.ResetStart use StorePath
from Rattle.dragster.crate.proofs.ChipPad use Tracks
from Rattle.dragster.crate.proofs.LoopControl use Entry
from Rattle.dragster.crate.proofs.HeldFetch use Circuit as Held, Return
from Rattle.dragster.crate.proofs.CpuConduction use Chip, high, low, shut, isolated, pass
from Rattle.dragster.crate.proofs.CpuSilicon use switches, Circuit
from Rattle.dragster.crate.proofs.CpuStages use Timing
from Rattle.dragster.crate.proofs.CpuBoundary use timing
from Rattle.dragster.crate.proofs.CpuStoreClock use Address, address

abbrev Controls : (ℕ → Wire) → Type 0
Controls c = Timing c × Address c × (c 63 89 ≡ true) × (c 69 89 ≡ true)

invert : (x : Bool) {y : Bool} → (x ≡ true → y ≡ false) →
  (x ≡ false → y ≡ true) → y ≡ not x
invert false lo hi = hi refl
invert true lo hi = lo refl

copy : (x y : Bool) → (x ≡ false → y ≡ false) → (x ≡ true → y ≡ true) → y ≡ x
copy false y lo hi = lo refl
copy true y lo hi = hi refl
"""


def unique(items):
    one, = items
    return one


def seal(terms):
    result = 'refl'
    for term in reversed(list(terms)):
        result = f'shut {term} ({result})'
    return result


def drive(adj, node, pos, neg, disable=False):
    """Complementary rail drivers. DB is driven only in the active case."""
    low = sorted(g for g, m in adj[node] if m == 558)
    assert low == (sorted([353, neg]) if disable else [neg])
    assert sorted(adj[node]) == sorted([(pos, 657)] + [(g, 558) for g in low])
    condition = " w 353 ≡ false →" if disable else ""
    binder = " off" if disable else ""
    lhs = " || ".join(f"w {g}" for g in low)
    guards = {pos: 'refl', neg: 'down', 353: 'off'}
    cut = seal(guards[g] for g, m in adj[node])
    return f"""driver{node} : (v w : Wire) → Chip switches v w →{condition}
  w {neg} ≡ not (w {pos}) → w {node} ≡ w {pos}
driver{node} v w h{binder} inv =
  copy (w {pos}) (w {node})
    (λ bit. let down : ({lhs}) ≡ true = grind_qf only (inv,bit) in
      low switches v w {node} [ 558 ] h refl (down,refl))
    (λ bit. let down : w {neg} ≡ false = grind_qf only (inv,bit) in
      high switches v w {node} 657 [ 657 ] [ {node}, 657 ] h refl refl (bit,refl)
        refl refl (shut ({cut}) (shut refl refl)))
"""


def fresh(n, isolated, ref):
    return " ∙\n    ".join(
        isolated(n, t, {710: ref(t, 710)}) for t in (75, 74, 73)
    )


def lane(adj, registers, logic, isolated, ref, n, latch, db):
    inv, back, wr, outputs = registers[n]
    assert wr == 534 and outputs == [1331, 1698]
    bus = unique(m for g, m in adj[back] if g == 1331)
    alu = unique(m for g, m in adj[bus] if g == 859)
    source = unique(m for g, m in adj[latch] if g == 710)
    assert adj[latch] == [(710, source)]
    assert sorted(adj[source]) == sorted([(bus, 558), (710, latch)])
    cuts = {g: f"d{g}" for g in guards}
    steps = [logic(inv, [inv], {}), logic(back, [back, bus, alu], cuts),
             logic(source, [source, latch], {})]
    args = ' '.join(f"w {g} ≡ {'true' if g in (1331, 710) else 'false'} →" for g in guards)
    bind = ' '.join(cuts.values())
    lines = [f"""lane{n} : (v w : Wire) → Chip switches v w →
  {args}
  {steps[0][0]} × {steps[1][0]} × {steps[2][0]} ×
  (w {bus} ≡ w {back}) × (w {latch} ≡ w {source})
lane{n} v w h {bind} =
  ({steps[0][1]},
   {steps[1][1]},
   {steps[2][1]},
   pass switches v w {bus} {back} {back} [] h refl refl d1331 d1331 refl refl,
   pass switches v w {latch} {source} {source} [] h refl refl d710 d710 refl refl)
"""]
    args = {t: ' '.join(ref(t, g) for g in guards) for t in (71, 72)}
    store = isolated(n, 72, {g: ref(72, g) for g in (534, 943)})
    lines.append(f"""carry{n} : (c : ℕ → Wire) → Circuit c → Controls c →
  (c 71 {inv} ≡ not (c 71 {n})) × (c 71 {back} ≡ not (c 71 {inv})) ×
  (c 71 {source} ≡ not (c 71 {bus})) × (c 71 {bus} ≡ c 71 {back}) ×
  (c 71 {latch} ≡ c 71 {source}) × (c 75 {latch} ≡ c 71 {latch})
carry{n} c h s =
  let a = lane{n} (c 70) (c 71) (h 70 refl) {args[71]} in
  let b = lane{n} (c 71) (c 72) (h 71 refl) {args[72]} in
  let old = {store} in
  let same : c 72 {latch} ≡ c 71 {latch} =
    grind_qf only (old,a.0,a.1,a.2,a.3,a.4,b.0,b.1,b.2,b.3,b.4) in
  (a.0,a.1,a.2,a.3,a.4,
    {fresh(latch, isolated, ref)} ∙ same)
""")
    pos = unique(g for g, m in adj[db] if m == 657)
    neg = unique(g for g, m in adj[db] if m == 558)
    high = unique(g for g, m in adj[pos] if m == 657)
    low = unique(g for g, m in adj[neg] if m == 657)
    assert adj[high] == [(latch, 558)]
    assert sorted(adj[low]) == sorted([(353, 558), (high, 558)])
    lines += [drive(adj, pos, high, low, True),
              drive(adj, neg, low, high, True), drive(adj, db, pos, neg)]
    a = logic(high, [high], {})
    b = logic(low, [low], {})
    lines.append(f"""output{n} : (v w : Wire) → Chip switches v w →
  {a[0]} × {b[0]} ×
  (w 353 ≡ false → w {pos} ≡ w {high}) ×
  (w 353 ≡ false → w {neg} ≡ w {low}) ×
  (w {pos} ≡ not (w {neg}) → w {db} ≡ w {pos})
output{n} v w h =
  let a : {a[0]} = {a[1]} in
  let b : {b[0]} = {b[1]} in
  (a,b,λ off. driver{pos} v w h off (grind_qf only (off,b)),
   λ off. driver{neg} v w h off (grind_qf only (off,b)),
   λ inv. driver{db} v w h (grind_qf only inv))
""")
    return lines


def first(accumulator, logic, isolated, ref):
    # The direction copy and output-enable copy are fed by the same pull
    # at 71 and 72. The phase circuit holds 402 to 75, so we can transport
    # 1579 without assuming the value of the interrupt latch at 72.
    parts = ["""direction : (v w : Wire) → Chip switches v w → w 710 ≡ true →
  (w 402 ≡ w 187) × (w 1579 ≡ w 187)
direction v w h on =
  (pass switches v w 402 187 187 [] h refl refl on on refl refl,
   pass switches v w 1579 187 187 [] h refl refl on on refl refl)
"""]
    for n in (221, 1035, 251):
        ty, term = logic(n, [n], {})
        parts.append(f"gate{n} : (v w : Wire) → Chip switches v w → {ty}\ngate{n} v w h =\n  {term}\n")
    parts.append(f"""pub first : (beam c : ℕ → Wire) → Clock beam → Cable beam c → Tracks c → Entry c →
  Held c → Return (c 51) (c 53) → Circuit c → c 63 89 ≡ true → c 69 89 ≡ true →
  StorePath (c 59) (c 63) (c 65) (c 69) (c 71) (c 75)
first beam c clk link net entry hold ret h ready again =
  let a = address c net entry hold ret h ready again in
  let s : Controls c = (timing beam c clk link,a,ready,again) in
  let d = net 10 in let e = net 11 in
  let u = d.0.0 in let q = d.0.2.0 in let r = e.0.0 in
  let p = e.0.2.0 in let v = e.0.2.1 in let product = e.1.2 in
  let request = e.1.1 in let active = (hold 11).1 in
  let first = direction (c 70) (c 71) (h 70 refl) {ref(71, 710)} in
  let second = direction (c 71) (c 72) (h 71 refl) {ref(72, 710)} in
  let old : c 75 402 ≡ c 72 402 =
    {fresh(402, isolated, ref)} in
  let copy : c 75 1579 ≡ c 72 1579 =
    {fresh(1579, isolated, ref)} in
  let latch = copy ∙ second.1 ∙ sym second.0 ∙ sym old ∙ e.0.2.8 ∙ first.0 ∙ sym first.1 in
  let output : c 75 1579 ≡ true = latch ∙ first.1 ∙ {ref(71, 187)} in
  let lo = gate221 (c 74) (c 75) (h 74 refl) in
  let hi = gate1035 (c 74) (c 75) (h 74 refl) in
  let pair = gate251 (c 74) (c 75) (h 74 refl) in
  let enabled : c 75 251 ≡ true = grind_qf only (output,lo,hi,pair,e.0.5) in
  let bus = low switches (c 74) (c 75) 353 [ 558 ] (h 74 refl) refl (enabled,refl) in""")
    for i, n in enumerate(accumulator):
        parts.append(f"  let b{i} = carry{n} c h s in let o{i} = output{n} (c 74) (c 75) (h 74 refl) in")
    a = "λ _. grind_qf only (entry.6,a.14)"
    b = "λ _. grind_qf only (a.14,a.15)"
    f = "λ _. grind_qf only (a.15,a.16)"
    parts.append(f"""  ((a.0,grind_qf only (a.0,{ref(63, 1214)}),grind_qf only u.20,
    {a},{a},{a},
    {a},{a},{a},{a}),
   (a.1,d.1.3.19,grind_qf only q.20,
    {b},{b},{b},
    {b},{b},{b},{b}),
   (a.2,grind_qf only (a.2,{ref(69, 1214)}),grind_qf only r.20,
    {f},product.0,{f},product.2,
    {f},product.3,{f},product.4,
    {f},product.5,{f},product.6,
    {f},product.7,
    grind_qf only (product.15 e.0.1,product.7),grind_qf only (product.8 e.0.1,product.0),
    grind_qf only (product.10 e.0.1,product.2),grind_qf only (product.12 e.0.1,product.4),
    a.3,a.4,product.47,product.19,product.24,product.27,product.28,product.29,product.30,request.0,
    grind_qf only ({ref(69, 145)},{ref(69, 194)},{ref(69, 337)},{ref(69, 1320)},{ref(69, 1329)}),
    grind_qf only ({ref(69, 1037)},{ref(69, 1086)},{ref(69, 145)},{ref(69, 335)}),
    grind_qf only r.8,grind_qf only r.9,grind_qf only r.10,request.1,
    λ on. pass switches (c 68) (c 69) 266 1037 1037 [] (h 68 refl) refl refl on on refl refl,
    λ on. pass switches (c 68) (c 69) 197 944 944 [] (h 68 refl) refl refl on on refl refl),
   (request.2,λ _. {ref(71, 266)} ∙ sym {ref(69, 266)},request.3,
    grind_qf only p.11,grind_qf only p.13,a.17,a.18,active.27,active.28,
    grind_qf only p.14,λ _. first.0,λ _. first.1,
    grind_qf only ({ref(71, 525)},{ref(71, 266)},e.0.4),
    grind_qf only ({ref(71, 800)},{ref(71, 525)}),
    grind_qf only ({ref(71, 1247)},e.0.3),λ _ _. {ref(71, 1331)},""")
    parts.append(",\n".join(
        f"    b{i}.0,b{i}.1,b{i}.2,λ _. b{i}.3,λ _. b{i}.4" for i in range(8)
    ) + "),")
    parts.append("""   (λ _. e.0.2.8,λ _. latch,grind_qf only v.15,v.18,grind_qf only v.19,
    lo,grind_qf only hi,grind_qf only pair,grind_qf only (enabled,bus),""")
    parts.append(",\n".join(
        f"    o{i}.0,o{i}.1,λ _. b{i}.5,o{i}.2,o{i}.3,λ _ inv. grind_qf only (o{i}.4 inv)" for i in range(8)
    ) + "))\n")
    return "\n".join(parts)


def render(controls, adj, registers, accumulator, data, logic, isolated, ref):
    body = [header, *controls]
    for n, latch, db in zip(accumulator, latches[2:], data, strict=True):
        body.extend(lane(adj, registers, logic, isolated, ref, n, latch, db))
    body.append(first(accumulator, logic, isolated, ref))
    return "\n".join(body)
