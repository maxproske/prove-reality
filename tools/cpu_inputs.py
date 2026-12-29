"""Read the two PHI2 input paths from each data pad.

No run, opcode, or cartridge input. Every switch lookup used by the
proofs below reduces against the independently checked merged network.
"""
from pathlib import Path


def paths(adj, names):
    ground, supply = 558, 657
    rows = []
    for bit in range(8):
        pad = names[f"db{bit}"]
        down, = (g for g, m in adj[pad] if m == ground)
        up, = (g for g, m in adj[pad] if m == supply)
        assert len(adj[pad]) == 2
        entries = [n for n in adj if (pad, ground) in adj[n]]
        assert len(entries) == 2
        halves = {}
        for source in entries:
            latch, = (n for g, n in adj[source] if g == 943)
            assert len(adj[source]) == 2 and adj[latch] == [(943, source)]
            output, = (n for n in adj if (latch, ground) in adj[n])
            assert len(adj[output]) == 2
            masked = (1077, ground) in adj[output]
            assert masked or any(g == 710 for g, _ in adj[output])
            halves[masked] = (source, latch, output)
        decode, pd, mask = halves[True]
        receive, dl, driver = halves[False]
        rows.append((pad, driver, decode, receive, pd, dl, mask, down, up))
    assert len(set(x for row in rows for x in row[:7])) == 56
    return rows


def numbers(seq):
    return "[ " + ",".join(map(str, seq)) + " ]"


def bank(rows):
    def column(*cols):
        return numbers(n for row in rows for n in (row[i] for i in cols))

    def differs(a, b):
        return f"(({a} && not ({b})) || (not ({a}) && {b}))"

    lookup = "0"
    for row in reversed(rows):
        lookup = f"cond (inside i {numbers(row[:6])}) {row[5]}\n  ({lookup})"
    skew = " ||\n  ".join(differs(f"v {p}", f"v {d}") for *_, p, d, m, g, h in rows)
    movement = " ||\n  ".join(differs(f"v {i}", f"w {i}") for row in rows for i in row[4:6])
    disabled = " &&\n  ".join(f"not (v {g}) && not (v {h})" for *_, g, h in rows)
    return f"""-- Extracted from db0..db7, both PHI2 paths and their outputs.
from RattleGenerated.Prelude use
  ℕ, Bool, List, [], not, cond, ◌∷◌, ◌&&◌, ◌||◌
from Rattle.dragster.crate.proofs.Tia use Wire
from Rattle.physical.specs.Lemmas.CpuConduction use inside
from Rattle.dragster.crate.proofs.InputPins use edited, decode

abbrev pub group : List ℕ
group = {column(0,1,2,3,4,5,6)}

abbrev pub masks : List ℕ
masks = {column(6)}

abbrev pub channel : ℕ → ℕ
channel i =
  {lookup}

abbrev pub capture : Wire → Wire → Wire
capture v w i =
  let bit = w (channel i) in
  cond (edited i) (cond (inside i {column(0,1)}) (not bit) bit) (v i)

abbrev pub align : Wire → Wire
align v i = cond (inside i decode) (v (channel i)) (v i)

abbrev pub skew : Wire → Bool
skew v =
  {skew}

abbrev pub movement : Wire → Wire → Bool
movement v w =
  {movement}

abbrev pub disabled : Wire → Bool
disabled v =
  {disabled}
"""


def chain(entries, end="refl"):
    for item in reversed(entries):
        end = f"({item},{end})"
    return end


def charging(rows):
    out = ["""-- Both values on each of the eight paths. The other seven
-- inputs remain arbitrary while checking any one of them.
from RattleGenerated.Prelude use
  ℕ, List, true, false, [], refl, inl, inr, ◌≡◌, ◌∷◌, ◌⊎◌
from Rattle.dragster.crate.proofs.Tia use Wire
from Rattle.physical.specs.Lemmas.CpuConduction use
  Chip, Joined, leak, enclosed, inside, low
from Rattle.unified.specs.Lemmas.EngineUnion use switches, bus
from Rattle.dragster.crate.proofs.OverflowGate use raised, Every, lookup, Local
from Rattle.dragster.crate.proofs.InputBank use capture, group
from Rattle.dragster.crate.proofs.InputCell use Open, undriven, unlatched
"""]
    parts = "refl"
    for j, row in reversed(list(enumerate(rows))):
        pad, driver, src, raw, pd, dl, mask, _, _ = row
        tail = " ∷ ".join(map(str, row[:7])) + " ∷ xs"
        head = f"""
lane{j} : (u v w : Wire) → Chip switches u v → Open v → (xs : List ℕ) →
  Every (Local u (capture v w)) xs → Every (Local u (capture v w)) ({tail})
lane{j} u v w law ctrl xs rest =
  let a = capture v w in let hi = ctrl.0 in
  let off = low switches u v {mask} [ 558 ] law refl (grind_qf only ctrl.2,refl) in
  let pin = undriven u a {pad} refl refl refl (grind_qf only ctrl.3) in
  let cases : (w {dl} ≡ true) ⊎ (w {dl} ≡ false) = grind_qf in
  elim cases ["""
        tailproof = f"((λ _. inl (([ 558 ],(grind_qf only ctrl.2,refl)),off),refl),rest)"
        yes = ["(λ _. pin,refl)",
               f"(λ _. inl (([ 558 ],(bit,refl)),grind_qf only bit),refl)"]
        no = ["(λ _. pin,refl)",
              f"(λ _. raised u a {driver} {driver} [] [ {driver} ] refl refl refl refl (grind_qf only (bit,ctrl.1)) (grind_qf only bit),refl)"]
        for n, latch in [(src, pd), (raw, dl)]:
            yes.append(f"(λ _. raised u a {n} {n} [] [ {n},{latch} ] refl refl refl refl (grind_qf only bit) bit,refl)")
            no.append(f"(λ _. inl (([ 558 ],(grind_qf only bit,refl)),bit),refl)")
        for n, latch in [(src, pd), (raw, dl)]:
            keep = f"unlatched u a {latch} hi"
            yes.append(f"(λ _. raised u a {latch} {n} [ {n} ] [ {n},{latch} ] refl (hi,refl) refl refl (grind_qf only bit) bit,{keep})")
            no.append(f"(λ _. inl (([ {n},558 ],(hi,(grind_qf only bit,refl))),bit),{keep})")
        out.append(head + "\n    inl bit ↦ " + chain(yes, tailproof) +
                   "\n  | inr bit ↦ " + chain(no, tailproof) + " ]\n")
        tail = [n for other in rows[j+1:] for n in other[:7]]
        parts = f"lane{j} u v w law ctrl {numbers(tail) if tail else '[]'} ({parts})"
    cluster = numbers([n for row in rows for n in row[:7]] + [558, 657])
    enter = chain(["refl"] * (7 * len(rows)))
    leave = chain(["refl"] * (7 * len(rows) + 2))
    out.append(f"""
pub local : (u v w : Wire) → Chip switches u v → Open v →
  Every (Local u (capture v w)) group
local u v w law ctrl = {parts}

pub small : (v : Wire) (i j : ℕ) → v 710 ≡ false → inside i group ≡ true →
  Joined switches v i j → bus j ≡ false
small v i j off here path =
  let cluster = {cluster} in
  let enter : Every (λ k. inside k cluster ≡ true) group = {enter} in
  let leave : Every (λ k. bus k ≡ false) cluster = {leave} in
  let start = lookup (λ k. inside k cluster ≡ true) group enter i here in
  let stop : leak switches v cluster cluster ≡ false = grind_qf only off in
  let reached = enclosed switches v cluster i j path.0 stop start path.1 in
  lookup (λ k. bus k ≡ false) cluster leave j reached
""")
    return "".join(out)
