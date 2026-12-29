"""Generate the complete TIA terminal table from the pinned Sim2600 channels."""

import array
import io
import pickle
import runpy
import sys
from hashlib import sha256
from pathlib import Path

if not __debug__:
    raise SystemExit("enable assertions")


class Data(pickle.Unpickler):
    def find_class(self, mod, typ):
        if (mod, typ) == ("array", "array"):
            return array.array
        raise ValueError((mod, typ))


raw = (Path(sys.argv[1]) / "chips/net_TIA.pkl").read_bytes()
if sha256(raw).hexdigest() != "4dbf4f66c07119f3d2b7f1f1d444e4733fa117b34d46a0094b8925236350864f":
    raise ValueError("expected Sim2600 af3bc453")
s = Data(io.BytesIO(raw)).load()
ts = list(zip(s["FET_GATE_INDS"], s["FET_SIDE1_WIRE_INDS"], s["FET_SIDE2_WIRE_INDS"], strict=True))
pu = s["WIRE_PULLED"]
names = s["WIRE_NAMES"]
G = 2229
V = 1756
assert len(ts) == 4535 and names[G] == "VSS" and names[V] == "VCC"

# Enumerate every device in both directions. All non-rail connected
# components are trees after merging one parallel pair, so enumerating
# simple paths yields every possible route to a supply or driven input.
assert len(names) == 2660
adj = [[] for _ in names]
for i, (g, a, b) in enumerate(ts):
    assert a != b and g < len(names)
    adj[a].append((i, g, b))
    adj[b].append((i, g, a))
assert sum(map(len, adj)) == 9070

# Board inputs. Unlike the other input pads, DEL is fixed high.
# Channel 1082 connects it only to VSS, gated by VSS itself.
external = {
    21,
    52,
    64,
    124,
    403,
    436,
    646,
    876,
    955,
    1088,
    1093,
    1100,
    1144,
    1156,
    1160,
    1174,
    1427,
    1577,
    1647,
    1824,
    1841,
    2079,
    2259,
    2333,
    2456,
    2461,
    2571,
}
assert external | {37, 1123} == {a + b - G for g, a, b in ts if g == G}
assert names[37] == "del" and names[769] == "RDY" and names[1123] == "PH0"
assert adj[37] == [(1082, G, G)] and not pu[37] and not pu[769]
assert all(not pu[n] for n in external)
bias = {n for n, high in enumerate(pu) if high} | {37, 769}
nodes = set(range(len(names))) - {G, V}
fanout = {g for g, _, _ in ts} - {G, V}
assert not any(a in (G, V) and b in (G, V) for _, a, b in ts)
assert all(n in nodes and adj[n] for n in fanout)


def inputs(n):
    return {g for _, g, m in adj[n] if m == G}


# A direct pair of opposite rail drivers supplies the voltage at the
# end of a path. The 28 DEL loads instead give ground priority.
rails = {n for n in nodes if inputs(n) and any(m == V for _, _, m in adj[n])}
ratio = {n for n in rails if any(m == V and g == 37 for _, g, m in adj[n])}
driven = rails - ratio - external
assert len(ratio) == 28 and len(driven) == 68
plates = fanout - bias - rails - external
assert len(plates) == 469 and all(len(adj[n]) in (1, 2) for n in plates)


def routes(n, k=None, seen=()):
    if k is None:
        k = n
    assert k not in seen
    for _, g, m in adj[k]:
        if m in seen or g == G:
            continue
        if n in driven and m not in (G, V):
            continue
        if m in (G, V) or m in driven or (n in plates and len(adj[n]) == 1):
            yield (g,), m
        else:
            for path, other in routes(n, m, seen + (k,)):
                yield (g,) + path, other


# Recover storage loops without any list of register addresses.
# A two-contact plate has a pure return inverter controlling
# one of its two neighbouring pull-down networks.
def inverter(n):
    return n in bias and len(adj[n]) == 1 and adj[n][0][2] == G


returns = {}
for n in plates:
    if len(adj[n]) == 2:
        [returns[n]] = [
            z for _, _, m in adj[n] for z in inputs(m) if inverter(z) and adj[z][0][1] == n
        ]
assert len(returns) == 171


# A single transfer gate with two inverted enable lines can open
# between two closed samples as the active discharge changes sides.
def handoff(n):
    [(_, g, _)] = adj[n]
    if len(adj[g]) == len(inputs(g)) == 2 and all(inverter(h) for h in inputs(g)):
        return g, *sorted(inputs(g))


# Identify reciprocal direct discharges among the pulled terminals.
# Remove only the two feedback devices when testing whether the
# remaining inputs leave both sides of a pair undriven.
backs = {}
for n in sorted(bias):
    others = [m for m in inputs(n) if m in bias and n in inputs(m)]
    if others:
        [backs[n]] = others
assert len(backs) == 242 and all(backs[m] == n for n, m in backs.items())


def other(n):
    paths = list(routes(n))
    assert all(m == G for p, m in paths)
    assert [p for p, m in paths if backs[n] in p] == [(backs[n],)]
    return [(p, m) for p, m in paths if backs[n] not in p]


def drivers(n):
    return {g for path, _ in other(n) for g in path}


def controls(n):
    return set().union(*(inputs(g) for g in drivers(n)))


def enabled(n):
    m = backs[n]
    common = drivers(n) & drivers(m)
    clocks = controls(n) & controls(m)
    # Colour passes and the ball divider. Both sides of the
    # feedback pair share the relevant clock.
    for gate in (207, 1977):
        if gate in common:
            return f"(closed {gate})"
    # A master can close across a blanking boundary or motion edge.
    if 404 in clocks:
        return "unblanked"
    if 1977 in clocks:
        return "motion"
    # At a change of clock source, a brief handoff may occur between
    # samples. Use both inputs to the reset stages of each divider.
    for clock in sorted(clocks & driven):
        [drive] = list(inputs(clock))
        if 2286 not in inputs(drive):
            continue
        # The serial counter masters have a second, inverted
        # inhibit input on both arms. A transition between the
        # two clock sources can briefly open the clock despite
        # two high endpoint samples. A stable inhibit still holds.
        other = clocks - {clock}
        if len(other) == 1 and inverter(next(iter(other))):
            [inhibit] = other
            return f"(shielded {clock} {inhibit})"
        for right, left in [(m, n), (n, m)]:
            for terminal in drivers(right):
                if clock not in inputs(terminal):
                    continue
                for prior in inputs(terminal) & backs.keys():
                    same = drivers(prior) & drivers(left)
                    reverse = drivers(backs[prior]) & drivers(left)
                    if same or any(inverter(z) for z in reverse):
                        [aux] = inputs(drive) - {2286}
                        return f"(single {aux})"
    return "always"


assert all(enabled(n) == enabled(m) for n, m in backs.items())
assert sum(enabled(n).startswith("(shielded ") for n in backs) == 12


def paths(xs):
    return "[" + ", ".join(f"({list(p)}, {m})" for p, m in xs) + "]"


def relaxed(n):
    a, b = sorted((n, backs[n]))
    return f"(interlock {a} {b} {enabled(n)})"


def terminal(n):
    if n in (G, V):
        return "rail " + ("true" if n == V else "false")
    if n in external or not adj[n]:
        return "terminal"
    links = paths(routes(n))
    if n in backs:
        return f"pair {links} {paths(other(n))} {paths(other(backs[n]))} {relaxed(n)}"
    if n in returns:
        return f"loop {links} {sorted(g for _, g, _ in adj[n])} {returns[n]}"
    if n in plates:
        [(_, g, _)] = adj[n]
        hand = handoff(n)
        guard = f"(stable {g} {hand[1]} {hand[2]})" if hand else "always"
        return f"plate {links} {g} {guard}"
    if n in driven:
        return f"driver {links}"
    if n in bias | ratio:
        return f"pulled {links}"
    return "terminal"


def item(n):
    # Internal high-side drivers are already covered by the rail
    # test and DEL's load rule. Include the two DB6/7 tri-state
    # drivers here as well as every low-side and pass contact.
    links = [] if n in (G, V) else [(g, m) for _, g, m in adj[n] if m != V or n in external]
    body = f"({terminal(n)}, {links})"
    return body.replace("[", "[ ").replace("]", " ]").replace("[  ]", "[]")


def table(nodes, prefix):
    if len(nodes) == 1:
        return item(nodes[0])
    m = len(nodes) // 2
    left = table(nodes[:m], prefix + "  ")
    right = table(nodes[m:], prefix + "  ")
    return f"cond (leb n {nodes[m - 1]})\n{prefix}  ({left})\n{prefix}  ({right})"


def emit_nodes():
    print(
        """-- Generated by tools/terminals.py from the complete pinned TIA.
-- Static voltage follows conducting paths. Retention uses the
-- preceding sample only for isolated plates and closed loops.
from Prim.Native.Nat use zero, suc
from std.Path use subst
from RattleGenerated.Prelude use
  ℕ, Bool, List, ⊤, refl, ◌+◌, [], ◌∷◌, cond, eqb, leb, not, true, false,
  ◌≡◌, ◌-◌, ◌&&◌, ◌||◌
from Rattle.dragster.crate.proofs.Graphics use Wire
from Rattle.dragster.crate.proofs.Processor use Pads

abbrev pub Routes : Type 0
Routes = List (List ℕ × ℕ)

abbrev pub closed : ℕ → Wire → Wire → Bool
closed g u v = not (v g)

abbrev pub always : Wire → Wire → Bool
always u v = true

-- A pair whose two plates were discharged simultaneously has no
-- previously high side to preserve on simultaneous release.
abbrev pub interlock : ℕ → ℕ → (Wire → Wire → Bool) → Wire → Wire → Bool
interlock a b test u v = (u a || u b) && test u v

abbrev pub shielded : ℕ → ℕ → Wire → Wire → Bool
shielded clock inhibit u v =
  not (u clock && v clock) || (u inhibit && v inhibit)

abbrev pub unblanked : Wire → Wire → Bool
unblanked u v = u 2379 && v 2379 && not (u 2431) && not (v 2431)

abbrev pub motion : Wire → Wire → Bool
motion u v = (not (u 1977) && v 1977) || (u 1047 && v 1047)

abbrev pub single : ℕ → Wire → Wire → Bool
single aux u v = not ((u 2286 || v 2286) && (u aux || v aux))

abbrev pub stable : ℕ → ℕ → ℕ → Wire → Wire → Bool
stable g x y u v = u g || (u x && v x) || (u y && v y)

pub data Cell : Type 0 where
  terminal : Cell
  rail : Bool → Cell
  pulled : Routes → Cell
  driver : Routes → Cell
  plate : Routes → ℕ → (Wire → Wire → Bool) → Cell
  loop : Routes → List ℕ → ℕ → Cell
  pair : Routes → Routes → Routes → (Wire → Wire → Bool) → Cell

abbrev pub through : Wire → ℕ → List ℕ → Bool
through v g [] = v g
through v g (h ∷ hs) = v g && through v h hs

abbrev pub conducting : Wire → List ℕ → Bool
conducting v [] = true
conducting v (g ∷ gs) = through v g gs

abbrev pub active : Wire → List ℕ → Bool
active v [] = false
active v (g ∷ gs) = v g || active v gs

abbrev pub follow : Wire → (ℕ → Bool) → Bool → Routes → Bool
follow v test acc [] = acc
follow v test acc (p ∷ ps) = follow v test
  (cond (test p.1) (acc || conducting v p.0) acc) ps

abbrev pub reaches : Wire → (ℕ → Bool) → Routes → Bool
reaches v test ps = follow v test false ps

-- DEL is pulled high by the board. Its ratioed stages resolve
-- simultaneous conducting paths to both supplies in favour of VSS.
abbrev pub charged : Wire → Routes → Bool
charged v ps = not (reaches v (λ k. eqb k 2229 || (not (eqb k 1756) && not (v k))) ps)

abbrev pub ties : Wire → ℕ → List (ℕ × ℕ) → Bool
ties v n [] = true
ties v n (p ∷ ps) =
  (not (v p.0) || cond (v n) (v p.1) (not (v p.1))) && ties v n ps

-- If the only remaining discharge depends on the cell's own
-- inverter, the return path preserves the charge. In a reciprocal
-- pair both sides must be free of forcing inputs for retention.
abbrev pub apply : Wire → Wire → ℕ → Cell → Type 0
apply u v n terminal = ⊤
apply u v n (rail a) = v n ≡ a
apply u v n (pulled ps) = v n ≡ charged v ps
apply u v n (driver ps) = (v n ≡ charged v ps) × (v n ≡ reaches v (eqb 1756) ps)
apply u v n (plate ps g guard) =
  (v g ≡ true → v n ≡ charged v ps) × (v g ≡ false → guard u v ≡ true → v n ≡ u n)
apply u v n (loop ps gates k) =
  (v n ≡ cond (active v gates) (charged v ps) (u n)) ×
  (charged (λ i. cond (eqb i k) false (v i)) ps ≡ true →
   charged (λ i. cond (eqb i k) true (v i)) ps ≡ false → v n ≡ u n)
apply u v n (pair ps left right guard) =
  (v n ≡ charged v ps) ×
  (guard u v ≡ true → charged v left ≡ true → charged v right ≡ true → v n ≡ u n)

abbrev pub device : ℕ → Cell × List (ℕ × ℕ)
device n = cond (leb n 2659)
  ("""
        + table(list(range(2660)), "  ")
        + """)
  (terminal, [])

-- Time zero is the origin of the running beam. At the initial
-- sample both arguments to apply are the same wire snapshot.
abbrev pub Chip : Pads → Type 0
Chip b = (t n : ℕ) →
  let p = device n in
  apply (b (t - 1)) (b t) n p.0 × (ties (b t) n p.1 ≡ true)

-- At the first sample of a suffix no preceding state is observed.
-- Keep every static constraint, including the enabled loop drives.
forget : (u v : Wire) (n : ℕ) (p : Cell) → apply u v n p → apply v v n p
forget u v n terminal h = h
forget u v n (rail a) h = h
forget u v n (pulled ps) h = h
forget u v n (driver ps) h = h
forget u v n (plate ps g mask) h = (h.0,λ _ _. refl)
forget u v n (loop ps gates k) h =
  (grind_qf only h.0,λ _ _. refl)
forget u v n (pair ps left right mask) h = (h.0,λ _ _ _. refl)

pub suffix : (b : Pads) (k : ℕ) → Chip b → Chip (λ t. b (k + t))
suffix b k h zero n =
  let p = h (k + 0) n in
  (forget (b ((k + 0) - 1)) (b (k + 0)) n (device n).0 p.0,p.1)
suffix b k h (suc t) n =
  let p = h (k + suc t) n in
  (subst (λ j. apply (b j) (b (k + suc t)) n (device n).0)
     (let eq : k + suc t - 1 ≡ k + (suc t - 1) = omega in eq) p.0,p.1)"""
    )


# In a closed cell the physical rule above refers to charge, not to
# an evaluation order. The legacy gate equations sample a return
# inverter or re-evaluate the other half of a pair. Supply just the
# neighbouring physical facts needed to prove that these agree.
def facts(n):
    now = [n]
    if n in ratio:
        now.append(37)
    for _, g, _ in adj[n]:
        if inverter(g) and adj[g][0][1] in {k for _, k, _ in adj[n]}:
            now.append(g)
    if n in backs:
        now.append(backs[n])
    if n in returns:
        now.append(returns[n])
    # A path through both a gate and its inverse is always open
    # at one contact. Some legacy entries drop this path.
    for path, _ in routes(n):
        for x in path:
            if inverter(x) and adj[x][0][1] in path:
                now.append(x)
    if n in plates and len(adj[n]) == 1:
        now.append(adj[n][0][2])
    out = [f"(h t {k}).0" for k in dict.fromkeys(now)]
    if n in returns:
        out.append(f"(h (t - 1) {returns[n]}).0")
    if n in backs and n in feedback:
        # Recover the preceding DC state from both arms, including
        # the input to each clock driver and any inverted slave bit
        # that clears a reset latch. No stored value is assumed.
        m = backs[n]
        gates = drivers(n) | drivers(m)
        control = controls(n) | controls(m)
        previous = {n, m} | gates | control
        for gate in control & driven:
            previous.update(inputs(gate))
        for gate in gates:
            if inverter(gate):
                for k in inputs(gate) & backs.keys():
                    previous.add(backs[k])
                    previous.update(drivers(k))
        out.extend(f"(h (t - 1) {k}).0" for k in sorted(previous))
    return ",".join(out)


def branch(keys, depth=2):
    if len(keys) == 1:
        [k] = keys
        return f"chip-leaf b n {k} (eqb n {k}) refl tap{k}"
    mid = len(keys) // 2
    pre = " " * (depth + 2)
    return (
        f"chip-fork b n (leb n {keys[mid - 1]})\n"
        f"{pre}({branch(keys[:mid], depth + 2)})\n"
        f"{pre}({branch(keys[mid:], depth + 2)})"
    )


def tree(keys, what, table, args):
    assert keys == sorted(set(keys))
    print(f"  let query = λ (k : ℕ). {what} b k ({table} k) in")
    for k in keys:
        if k in bias and len(adj[k]) > 12:
            proof = f"(h t {k}).0"
        else:
            proof = f"grind_qf only ({facts(k)})"
        print(f"  let tap{k} : query {k} = λ {args}. {proof} in")
    print("  " + branch(keys))


def forks(kind, prop):
    print(f"""
-- Reconstruct the original finite lookup on an arbitrary query.
chip-fork : (b : Pads) (n : ℕ) (x : Bool) {{u v : Option {kind}}} →
  {prop} b n u → {prop} b n v → {prop} b n (cond x u v)
chip-fork b n true a d = a
chip-fork b n false a d = d

chip-leaf : (b : Pads) (n k : ℕ) (x : Bool) {{p : {kind}}} →
  x ≡ eqb n k → {prop} b k (Some p) →
  {prop} b n (cond x (Some p) None)
chip-leaf b n k true {{p}} h g =
  subst (λ i. {prop} b i (Some p)) (grind only h) g
chip-leaf b n k false h g = tt""")


def emit_pads(old):
    forks("Contact", "observe")
    print("""
pub from-chip : (b : Pads) → Chip b → Switches b
from-chip b h n =""")
    tree(old["terms"], "observe", "contact", "t lo")


def emit_registers(old):
    print("""
-- First prove each electrical equation at an arbitrary beam time.
abbrev Capture : Pads → ℕ → Option Probe → Type 0
Capture b n None = ⊤
Capture b n (Some p) = (t : ℕ) → Resolve (eqb p.0 1756) (b (t - 1)) (b t) n p""")
    forks("Probe", "Capture")
    print("""
-- A shifted observation begins strictly after its local origin.
-- The preceding sample is the same one used by the unshifted chip.
forward : (b : Pads) (e f l : ℕ) (w : Window) (n : ℕ) (p : Option Probe) →
  Capture b n p → Observe b e f l w n p
forward b e f l w n None h = tt""")
    windows = {"all-samples": old["continuous"], "high-colour": []} | old["windows"]
    for name in windows:
        w = f"({name} g)" if name in old["shifted"] else name
        call = f"forward b e f l {w} n (Some p) h = λ t ok."
        if w in ("all-samples", "high-colour", "motion", "nibbles"):
            print(call + " h t")
        else:
            shift = "g" if name in old["shifted"] else "f"
            print(
                call
                + f"""
  let i = 6 * {shift} + t in
  subst (λ u. Resolve (eqb p.0 1756) u (b i) n p)
    (ap b (omega only ok)) (h i)"""
            )
    print("""
common-chip : (b : Pads) → Chip b → (w : Window) (n : ℕ) → Capture b n (paths w n)""")
    for name, keys in windows.items():
        w = f"({name} g)" if name in old["shifted"] else name
        print(f"common-chip b h {w} n =" + ("" if keys else " tt"))
        if keys:
            tree(keys, "Capture", "paths " + w, "t")
    for label, keys in [
        ("point", old["point_nodes"]),
        ("colour", sorted(old["chroma"] + old["held"])),
    ]:
        print(f"""
{label}-chip : (b : Pads) → Chip b → (n : ℕ) → Capture b n ({label}-path n)
{label}-chip b h n =""")
        tree(keys, "Capture", label + "-path", "t")
    print("""
pub from-chip : (b : Pads) → Chip b → (e f lines : ℕ) (dot tuned : Bool) →
  SurveyFor b e f lines dot tuned
from-chip b h e f lines dot tuned (common w) n =
  forward b e f lines w n (paths w n) (common-chip b h w n)
from-chip b h e f lines false tuned point n = tt
from-chip b h e f lines true tuned point n =
  forward b e f lines all-samples n (point-path n) (point-chip b h n)
from-chip b h e f lines dot false colour n = tt
from-chip b h e f lines dot true colour n =
  forward b e f lines high-colour n (colour-path n) (colour-chip b h n)""")


if __name__ == "__main__":
    if len(sys.argv) == 2:
        emit_nodes()
    else:
        [_, _, target] = sys.argv
        assert target in ("ports", "registers")
        print("from Rattle.dragster.crate.proofs.TiaNetwork use Chip")
        if target == "ports":
            print("from std.Path use subst")
        old = runpy.run_path(str(Path(__file__).with_name(target + ".py")))
        assert old["ts"] == ts
        feedback = old.get("cross", backs)
        if target == "ports":
            emit_pads(old)
        else:
            emit_registers(old)
