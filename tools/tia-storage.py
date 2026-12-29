"""Emit storage sites, electrical controls, and checked row witnesses."""
from pathlib import Path
import runpy

# Sharing extraction ensures reuse of the pinned input and existing
# guard policies. The generated proof checks every role, feedback path
# and both sides of every reciprocal pair against the compiled cells.
source = runpy.run_path(str(Path(__file__).with_name("terminals.py")))
backs = source["backs"]
adj = source["adj"]
plates = source["plates"]
returns = source["returns"]
roles = {}
proofs = {}
for n in plates:
    if n in returns:
        k = returns[n]
        [g] = [g for _, g, m in adj[n] if k in source["inputs"](m)]
        roles[n] = f"returning {k} {g}"
        proofs[n] = "(refl,refl,refl)"
    else:
        [(_, g, _)] = adj[n]
        controls = source["handoff"](n)
        guard = f"(stable {g} {controls[1]} {controls[2]})" if controls else "always"
        roles[n] = f"isolated {g} {guard}"
for n, m in backs.items():
    roles[n] = f"reciprocal {m} {source['enabled'](n)}"
    proofs[n] = "(refl,refl,refl,refl,refl,refl,refl)"

def cases(keys):
    if len(keys) == 1:
        n = keys[0]
        return f"cond (eqb n {n}) ({roles[n]}) free"
    h = len(keys) // 2
    return f"cond (leb n {keys[h-1]})\n    ({cases(keys[:h])})\n    ({cases(keys[h:])})"

print("""-- Storage sites for the pinned TIA. No compiled discharge paths.
from Prim.Native.Nat use zero, suc
from RattleGenerated.Prelude use ℕ, ⊤, cond, leb, eqb, refl,
  ◌≡◌, ◌+◌, ◌*◌, ◌≤◌, ◌<◌, ◌⊎◌, inl, inr
from std.Path use sym, subst
from Rattle.dragster.crate.proofs.Processor use Pads
from Rattle.dragster.crate.proofs.TiaNetwork use
  Chip, closed, always, stable, shielded, single, motion, unblanked
from Rattle.dragster.crate.proofs.TiaContacts use empty
from Rattle.dragster.crate.proofs.TiaStorage use
  Role, free, isolated, returning, reciprocal, Check, Assigned, State, implement, preserve,
  release, relax

abbrev pub original : ℕ → Role
original n = cond (leb n 2659)
  (""" + cases(sorted(roles)) + """)
  free

abbrev pub role : ℕ → Role
role n = release n (original n)

abbrev Group : ℕ → ℕ → Type 0
Group s zero = ⊤
Group s (suc k) = Check role s × Group (s + 1) k

abbrev Groups : ℕ → ℕ → Type 0
Groups s zero = ⊤
Groups s (suc k) = Group s 32 × Groups (s + 32) k

choose : (s k i : ℕ) → Group s k → s ≤ i → i < s + k → Check role i
choose s zero i batch ge lt = absurd (omega only (ge,lt))
choose s (suc k) i batch ge lt =
  let split : (s ≡ i) ⊎ (s + 1 ≤ i) = omega only ge in
  elim split [
    inl first ↦ subst (Check role) first batch.0
  | inr next ↦ choose (s + 1) k i batch.1 next (omega only lt) ]

pick : (s k i : ℕ) → Groups s k → s ≤ i → i < s + k * 32 → Check role i
pick s zero i batches ge lt = absurd (omega only (ge,lt))
pick s (suc k) i batches ge lt =
  let split : (i < s + 32) ⊎ (s + 32 ≤ i) = omega in
  elim split [
    inl first ↦ choose s 32 i batches.0 ge first
  | inr next ↦ pick (s + 32) k i batches.1 next (omega only lt) ]

outside : (n : ℕ) → 2660 ≤ n → role n ≡ free
outside n ge =
  let old : original n ≡ free = grind only ge in
  subst (λ r. release n r ≡ free) (sym old) refl

all : Groups 0 84
all =
  """ + "".join(
    "(" + "".join("(" + proofs.get(i, "refl") + "," for i in range(s, s + 32)) +
    "tt" + ")" * 32 + ",\n   "
    for s in range(0,2688,32)) + "tt" + ")" * 84 + """

pub verified : (n : ℕ) → Check role n
verified n =
  let split : (n < 2660) ⊎ (2660 ≤ n) = omega in
  elim split [
    inl lt ↦ pick 0 84 n all omega (omega only lt)
  | inr ge ↦
      let id = empty n ge in
      let ok : role n ≡ free = outside n ge in
      subst (λ p. Assigned role n p.0) (sym id.1) ok ]

abbrev pub Physical : Pads → Type 0
Physical = State role

pub previous : (b : Pads) → State original b → Physical b
previous = relax original

pub chip : (b : Pads) → Physical b → Chip b
chip = implement role verified

pub include : (b : Pads) → Chip b → Physical b
include = preserve role verified""")
