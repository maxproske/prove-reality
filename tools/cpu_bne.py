"""Prove the first BNE row at CPU sample 110 from the reset contacts.

The template and additional keeper indices direct proof search. AnTT
checks the resulting switch proofs against the same die used by the
engine and checks every constrained row entry. No trace is an input.
"""

import re
from dataclasses import dataclass

import cpu_first
from cpu_loop import pack_by
from cpu_loop_logic import grind, indexed, pick, series


def table(path, xs):
    assert len(xs) == 1725 and all(0 <= n < 111 for n in xs)
    out = [
        """-- Bounds on the particular 208 row are proved by reduction.
from RattleGenerated.Prelude use List, [], ◌∷◌, ◌++◌, true, refl, ℕ, length, ◌≡◌
from Rattle.dragster.crate.proofs.EngineSeed use bounded
"""
    ]

    def cells(lo, hi):
        name = "cells" if (lo, hi) == (0, len(xs)) else f"cells{lo}to{hi}"
        if hi - lo > 24:
            mid = (lo + hi) // 2
            value = cells(lo, mid) + " ++ " + cells(mid, hi)
        else:
            value = series(xs[lo:hi])
        out.append(f"abbrev pub {name} : List ℕ\n{name} = {value}\n")
        return name

    cells(0, len(xs))
    out.append("""pub size : length cells ≡ 1725
size = refl

pub small : bounded cells ≡ true
small = refl
""")
    (path / "EngineBneTemplate.antt").write_text("\n".join(out))


P = "Rattle.dragster.crate.proofs."
base = """from RattleGenerated.Prelude use
  ℕ, Bool, List, true, false, not, [], refl, cond, eqb, ◌∷◌, ◌≡◌, ◌||◌, ◌%◌, ◌<◌
from std.Path use ap, sym, ◌∙◌
from Rattle.dragster.crate.proofs.Tia use Wire
from Rattle.dragster.crate.proofs.CpuConduction use high, low, shut, isolated
"""


def sample(write, solve, closure, fields, db, signal_terms, ref):
    levels, inputs = cpu_first.taps(fields, db)
    inputs = {k: v.replace("s.", "s.0.") for k, v in inputs.items()}
    levels[9, 1672] = 0
    inputs[9, 1672] = "s.1"
    values, reasons = solve(lambda t: cpu_first.seed(t, levels), range(6, 15))

    def emit(taps):
        route = closure(cpu_first.routes, reasons)
        assert not any((14, n) in route for n in cpu_first.address + cpu_first.neg + cpu_first.pc)
        address = closure([(14, n) for n in cpu_first.address], reasons)
        marks = sorted(taps)
        entries = {**route, **address, **closure([(14, n) for n in marks], reasons)}
        for t, n in entries:
            if n in (943, 710):
                inputs[t, n] = cpu_first.clock(t, n).replace("s.", "s.0.")
        signature, index = indexed([(n, f"(p {n} ≡ {pick(values[14][n])})") for n in marks])
        out = [
            """from RattleGenerated.Prelude use ℕ, true, false, [], refl, ◌∷◌, ◌≡◌, ◌||◌, ◌+◌
from std.Path use sym, ◌∙◌
from Rattle.dragster.crate.proofs.Tia use Wire
from Rattle.dragster.crate.proofs.CpuConduction use Chip, high, low, shut, isolated
from Rattle.dragster.crate.proofs.EngineUnion use switches
from Rattle.dragster.crate.proofs.CpuFirstClock use Start

abbrev pub Drive : (ℕ → Wire) → Type 0
Drive c = (i : ℕ) → Chip switches (c i) (c (i + 1))

abbrev pub Origin : (ℕ → Wire) → Type 0
Origin c = Start c × (c 9 1672 ≡ false)
"""
        ]
        out.extend(signal_terms(inputs, entries, values, set(), "Origin", "Drive", continuous=True))
        out.append(f"""
abbrev pub Entry : Wire → Type 0
Entry p =
  {signature}

pub entry : (c : ℕ → Wire) → Drive c → Origin c → Entry (c 14)
entry c h s =
  {pack_by(index, lambda n: ref(14, n))}
""")
        write("EngineBneStart", "\n".join(out))
        return index

    return values[14], emit


@dataclass
class Variant:
    k: int
    b: int
    initial: dict
    actual: int
    values: dict
    terms: dict
    goals: list


def variants(fixed, xs, y, solve, closure):
    # Sample each Y bit independently. C uses feedback node 1051.
    # The initial overflow is high if 44 is low or the SO path is active.
    for k in [*range(16, 24), 32, 36]:
        reg = 32 if k == 32 else 1625 if k == 36 else y[k - 16]
        outputs = [n for n, x in enumerate(xs) if x >= 3 and (x - 3) // 2 == k]
        for b in range(3 if k == 36 else 2):
            if k == 32:
                start = {1051: 1 - b}
            elif k == 36:
                start = {44: 0} if b == 1 else {44: 1, 1177: b // 2}
            else:
                start = {reg: b}

            def seed(t, start=start):
                return {**fixed[t], **start} if t == 5 else fixed[t].copy()

            levels, why = solve(seed, range(5, 111))
            goals = [(110, n) for n in outputs] + [(5, reg)]
            assert all(n in levels[t] for t, n in goals), (
                k,
                b,
                [(t, n) for t, n in goals if n not in levels[t]],
            )
            entries = closure(goals, why)
            for n in outputs:
                assert levels[110][n] == levels[5][reg] ^ ((xs[n] - 3) % 2)
            yield Variant(k, b, start, reg, levels, entries, goals)


def generator(write, xs, delta, chip, db, pads, y, fields, solve, closure, signal_terms, ref):
    _, _, store, ks = chip
    # Additional storage and keepers, exclusively from EngineUnion.extra.
    # The positive keeper after the original 698 row does not shift any
    # indices because no 698 keeper is appended in this delta.
    store.update(delta["addmem"])
    for n, b, prior, after in delta["addkeep"]:
        assert n != 698 and [n, b] in prior and all(not f for g, f in after)
        ks[n].append((b, [(g, f) for g, f in prior if (g, f) != (n, b)], [g for g, f in after]))
    early, expose = sample(write, solve, closure, fields, db, signal_terms, ref)
    offsets = {
        9: 0,
        15: 1,
        21: 1,
        27: 2,
        33: 2,
        39: 3,
        45: 4,
        51: 5,
        57: 6,
        63: 7,
        81: 8,
        87: 9,
        93: 9,
        99: 10,
        105: 10,
    }
    # These constants are goals, not a cartridge input. The proof uses
    # the same Prologue and LoopBytes as the physical startup proof.
    code = [0x78, 0xD8, 0xA2, 0, 0xA9, 0, 0x95, 0, 0x9A, 0xE8, 0xD0]

    def first(t):
        high = int(t % 6 in (1, 2, 3))
        gates = {1171: high, 710: 1 - high, 943: high, 159: 1, 103: 1, 1297: 1, 1672: 0}
        if t % 6 == 3:
            gates[89] = 1
        if t in offsets:
            v = code[offsets[t]]
            gates.update({n: v >> j & 1 for j, n in enumerate(db)})
        if t == 5:
            gates.update(early)
        return gates

    fixed, why = solve(first, range(5, 111))
    variable = {*range(16, 24), 32, 36}
    certain = {(110, n) for n, x in enumerate(xs) if x and (x < 3 or (x - 3) // 2 not in variable)}
    outputs = {(105, 862), (105, 89)}
    base_goals = certain | outputs
    cases = list(variants(fixed, xs, y, solve, closure))
    for case in cases:
        base_goals.update((t, n) for t, n in case.terms if n in fixed[t])
    entries = {}
    pauses = {}
    for t, offset in offsets.items():
        pins = closure([(t, n) for n in [*pads, 1156, 89]], why)
        assert not any((t, n) in pins for n in db)
        assert sum(fixed[t][n] << j for j, n in enumerate(pads)) == 4096 + offset
        assert fixed[t][89] == fixed[t][1156] == 1
        entries.update(pins)
        pauses[len(entries)] = t
    entries.update(closure(base_goals, why))
    taps = {
        n
        for (t, n), rule in entries.items()
        if t == 5 and rule[0] == "seed" and n not in (943, 710, 159, 103, 1297, 1672, 1171)
    }
    at = expose(taps)
    inputs = {}
    for (t, n), rule in entries.items():
        if rule[0] != "seed":
            continue
        if n in (943, 710):
            continue
        if n in (1171, 159, 103, 1297, 1672):
            inputs[t, n] = f"(s.1 {t} omega).{(1171, 159, 103, 1297, 1672).index(n)}"
        elif n == 89:
            inputs[t, n] = f"s.2 {(t - 9) // 6} omega"
        elif n in db and t in offsets:
            inputs[t, n] = f"grind_qf only (byte{t} c h s)"
        else:
            assert t == 5
            inputs[t, n] = f"s.3{at[n]}"
    out = [
        base
        + """from native.List use get_or
from Rattle.dragster.crate.proofs.Ready use pads, pad-byte
from Rattle.dragster.crate.proofs.IoSelect use cartridge
from Rattle.dragster.crate.proofs.CpuStages use Timing
from Rattle.dragster.crate.proofs.CpuLoopState use Reply
from Rattle.dragster.crate.proofs.FetchCycle use Ready
from Rattle.dragster.crate.proofs.EngineUnion use switches
from Rattle.dragster.crate.proofs.EngineCycle use Board
from Rattle.dragster.crate.proofs.EngineBneStart use Entry, Drive
from Rattle.dragster.specs.Position use Prologue, LoopBytes

abbrev pub Given : (ℕ → Wire) → Type 0
Given c =
  Timing c × Board c 3 × ((i : ℕ) → i < 18 → Ready c i) × Entry (c 5) ×
  ((rom : List ℕ) × Prologue rom × LoopBytes rom × Reply rom c)
"""
    ]
    for i, term in enumerate(
        signal_terms(inputs, entries, fixed, set(), "Given", "Drive", continuous=True), 1
    ):
        out.append(term)
        if i not in pauses:
            continue
        t = pauses[i]
        offset = offsets[t]
        pin = grind(ref(t, n) for n in pads)
        fact = f"s.4.1.{offset}" if offset < 6 else f"s.4.2.{offset - 6}"
        out.append(f"""
byte{t} : (c : ℕ → Wire) → Drive c → Given c → pad-byte (c {t}) ≡ {code[offset]}
byte{t} c h s =
  let addr : pads (c {t}) ≡ {4096 + offset} = {pin} in
  let read = s.4.3 {(t - 9) // 6} {ref(t, 1156)} {ref(t, 89)} in
  cartridge s.4.0 (c {t}) read (omega only addr) ∙
    ap (λ j. get_or s.4.0 (j % 2048) 0 % 256) addr ∙ {fact}
""")
    out.append(f"""
pub opcode : (c : ℕ → Wire) → Drive c → Given c →
  (c 105 862 ≡ true) × (c 105 1156 ≡ true) × (pads (c 105) ≡ 4106) × (pad-byte (c 105) ≡ 208)
opcode c h s = ({ref(105, 862)},{ref(105, 1156)},{grind(ref(105, n) for n in pads)},byte105 c h s)

split-bit : (x : Bool) (P : Type 0) → (x ≡ true → P) → (x ≡ false → P) → P
split-bit true P hi lo = hi refl
split-bit false P hi lo = lo refl
""")
    print(
        "Engine BNE",
        len(entries),
        "fixed signals and",
        len(cases),
        "variable branches,",
        len(taps),
        "entry pins",
    )
    measured(out, y)
    variable_terms(out, cases, xs, fixed, signal_terms, ref)
    joined(out, xs, fixed, ref)
    write("EngineBneFixed", "\n".join(out))


def previous(k):
    return 16 + 20 * (k % 8) + k // 8 if k < 32 else k - 32 if k < 38 else 20 + 20 * (k - 38)


def variable_terms(out, cases, xs, fixed, signal_terms, ref):
    # Distinguish names of freshly specialized terms. References to common
    # facts instead project the original, unconditional Given component.
    reference = re.compile(r"\bw(\d+)x(\d+)( c h s)?\b")
    for case in cases:
        z = f"v{case.k}via{case.b}"
        sig = f"Side{case.k}via{case.b}"
        seed = case.initial
        inputs = {(5, n): f"s.{j}" for j, n in enumerate(seed, 1)}
        extra = " × ".join(f"(c 5 {n} ≡ {pick(b)})" for n, b in seed.items())
        out.append(f"abbrev {sig} : (ℕ → Wire) → Type 0\n{sig} c = Given c × {extra}\n")
        terms = {(t, n): v for (t, n), v in case.terms.items() if n not in fixed[t]}

        def expand(m, terms=terms, z=z):
            t, n = int(m[1]), int(m[2])
            if (t, n) in terms:
                return z + m[0]
            assert m[3] and n in fixed[t]
            return m[0] + ".0"

        for text in signal_terms(inputs, terms, case.values, set(), sig, "Drive", continuous=True):
            out.append(reference.sub(expand, text))
    for case in cases:
        if case.b:
            continue
        for t, n in case.goals:
            if t != 110:
                continue
            k = case.k
            goal = f"c 110 {n} ≡ expected (old (c 5)) {xs[n]}"

            def get(i, argument, k=k, n=n, case=case):
                z = f"v{k}via{i}w"
                left = f"({z}110x{n} c h {argument})"
                right = f"(sym ({z}5x{case.actual} c h {argument}))"
                if (xs[n] - 3) % 2:
                    right = f"ap not {right}"
                return left + " ∙ " + right

            if k == 36:
                body = f"""split-bit (c 5 44) ({goal})
    (λ high. split-bit (c 5 1177) ({goal})
      (λ pulse. {get(2, "(s,high,pulse)")})
      (λ none. {get(0, "(s,high,none)")}))
    (λ low. {get(1, "(s,low)")})"""
            else:
                hi = 0 if k == 32 else 1
                body = f"""split-bit (c 5 {next(iter(case.initial))}) ({goal})
    (λ high. {get(hi, "(s,high)")})
    (λ low. {get(1 - hi, "(s,low)")})"""
            out.append(f"\nvar{n} : (c : ℕ → Wire) → Drive c → Given c → {goal}\nvar{n} c h s =\n  {body}\n")


def joined(out, xs, fixed, ref):
    names = []

    def visit(lo, hi):
        name = "cells" if (lo, hi) == (0, len(xs)) else f"cells{lo}to{hi}"
        names.append(name)
        label = f"at{lo}to{hi}"
        if hi - lo > 24:
            mid = (lo + hi) // 2
            a, aa = visit(lo, mid)
            b, bb = visit(mid, hi)
            body = f"join (c 110) (old (c 5)) {lo} {a} {b} ({aa} c h s) ({bb} c h s)"
        else:
            terms = []
            for n in range(lo, hi):
                if xs[n]:
                    terms.append(ref(110, n) if n in fixed[110] else f"var{n} c h s")
            body = "refl"
            for term in reversed(terms):
                body = f"({term},{body})"
        out.append(
            f"{label} : (c : ℕ → Wire) → Drive c → Given c → Chunk (c 110) (old (c 5)) {lo} {name}\n{label} c h s =\n  {body}\n"
        )
        return name, label

    _, root = visit(0, len(xs))
    imports = ",\n  ".join(", ".join(names[j : j + 8]) for j in range(0, len(names), 8))
    out.insert(0, f"from {P}EngineBneTemplate use\n  {imports}")
    out.append(f"""pub wires : (c : ℕ → Wire) → Drive c → Given c → Wires cells (old (c 5)) (c 110)
wires c h s = match (c 110) (old (c 5)) cells ({root} c h s)
""")


def measured(out, y):
    # A=0, X=1, S=0 and the next PC is $F00B. Preserve arbitrary Y,C,V.
    # All these levels must be proved in the wire ordering of the input.
    old = {previous(k): "true" for k in [8, 34, *[38 + j for j in range(16) if (0xF00B >> j) & 1]]}
    for k, n in [*enumerate(y, 16), (32, 32), (36, 1625)]:
        old[previous(k)] = f"(v {n})"
    body = "false"
    for i, z in sorted(old.items(), reverse=True):
        body = f"cond (eqb x {i}) {z} (\n  {body})"
    out.insert(
        0,
        """from Rattle.engine.specs use Env
from Rattle.dragster.crate.proofs.EngineInitialize use expected, Wires
from Rattle.dragster.crate.proofs.EngineBneFold use Chunk, join, match""",
    )
    out.append(f"abbrev pub old : Wire → Env\nold v x =\n  {body}\n")
