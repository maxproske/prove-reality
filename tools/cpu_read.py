"""Generate checkable switch paths and separating cuts for the running CPU."""

import re
from itertools import product as combinations
from pathlib import Path

G, V = 558, 657
HARDWARE = Path(__file__).resolve().parent.parent / "hardware"


def statements(module, name):
    text = (HARDWARE / f"{module}.antt").read_text()
    block = text.split(f"\n{name} ", 1)[1].split("\n\n", 1)[0]
    return [
        s.strip().removesuffix(" ×")
        for s in block.replace("\n    ", " ").splitlines()[1:]
        if s.strip().startswith("(")
    ]


def record(adj, line):
    def gates(match):
        w, n, m = match.groups()
        gates = [g for g, j in adj[int(n)] if j == int(m)]
        if len(gates) > 1:
            return "(" + " || ".join(f"{w} {g}" for g in gates) + ")"
        (gate,) = gates
        return f"{w} {gate}"

    line = re.sub(r"(?:on|path) ([vqw]) (\d+) (\d+)(?: d\d+)?", gates, line)
    assert line[0] == "(" and line[-1] == ")", line
    *guards, claim = line[1:-1].split(" → ")
    dst, rhs = claim.split(" ≡ ")
    w, n = dst.split(" ")
    tests = []
    for t in guards:
        x, sign = t.split(" ≡ ")
        prefix, gate = x.split(" ")
        assert prefix == w and sign in ("true", "false"), line
        tests.append((int(gate), sign == "true"))
    return w, int(n), tests, rhs


def records(adj):
    for name, count in [
        ("Request", 4),
        ("Products", 50),
        ("Pipeline", 32),
        ("Refresh", 32),
        ("Interlock", 66),
        ("Terminate", 12),
        ("Sync", 2),
        ("DelayWith", 14),
    ]:
        lines = statements(
            "BranchPad" if name == "DelayWith" else "ReadDirection",
            "Network" if name == "Interlock" else name,
        )
        assert len(lines) == count, (name, len(lines), lines[-1:])
        if name == "DelayWith":
            lines.insert(3, "(q 943 ≡ false → q 1373 ≡ v 1373)")
        yield name, [record(adj, line) for line in lines]


def setup(adj, pull, store, keeper):
    # Each added storage bit has a single clock-controlled channel.
    # 1373 may change during a stalled operand read and is not a storage bit.
    selected = {402, 759, 1161, 792, 1528, 1533}
    for n in (559, 1176, 799, 1252):
        assert len(adj[n]) == 1 and adj[n][0][0] == 943 and not pull[n]
        for bit in (0, 1):
            keeper(n, bit, [(943, 0)], [943])
    for _, parts in records(adj):
        for w, n, tests, rhs in parts:
            if rhs[0] in "vqw" and rhs[0] != w and len(tests) == 1 and n != 1373:
                assert tests[0][1] is False and int(rhs[2:]) == n
                selected.add(n)
    selected.update({729, 1126, 1452, 1693, 760, 675, 758, 361, 955, 894, 369, 829, 1669, 1690})
    for bit in (0, 1):
        for n, other in [(330, 807), (1032, 297)]:
            keeper(n, bit, [(other, 1 - bit)], [943])
    keeper(698, 1, [(1290, 1), (1481, 0)], [1126])
    for n in selected:
        assert len(adj[n]) == 1 and not pull[n] and adj[n][0][0] in (943, 710), (n, adj[n])
    store.update(selected)
    assert not pull[1373] and adj[1373] == [(943, 188)] and 1373 not in store
    for bit in (0, 1):
        for guard in [(248, 0), (862, 1)]:
            keeper(1373, bit, [guard], [943])
    return selected


def chain(expr, terms):
    seq = list(terms)
    return "(" + f" {expr} ".join(seq) + ")" if len(seq) > 1 else seq[0]


def paths(adj, start, exclude):
    # Parallel channels are one disjunction. No rail has outgoing edges.
    def visit(k, seen, path):
        for m in sorted({j for g, j in adj[k] if g not in exclude} - seen):
            gs = tuple(g for g, j in adj[k] if j == m and g not in exclude)
            line = path + [(m, gs)]
            if m == G:
                yield line
            elif m != V:
                yield from visit(m, seen | {m}, line)

    return list(visit(start, {start}, []))


def apart(adj, n, off):
    mask = [n]
    for k in mask:
        for g, m in adj[k]:
            if g not in off and m not in mask:
                mask.append(m)
    assert G not in mask, (n, off, mask)
    return sorted(mask)


HEADER = """-- Every pull-down branch is a walk to VSS. Every pull-up is
-- accompanied by a cut in the full incidence relation, not a local
-- truth table for a pruned circuit.
from RattleGenerated.Prelude use
  ℕ, Bool, true, false, not, [], refl, ◌∷◌, ◌≡◌, ◌||◌, ◌&&◌, ◌+◌, ◌*◌
from std.Path use ap, sym, subst, ◌∙◌
from Rattle.dragster.crate.proofs.Tia use Wire
from Rattle.dragster.crate.proofs.CpuConduction use Chip, high, low, pass, shut, isolated
from Rattle.dragster.crate.proofs.CpuSilicon use switches
from Rattle.dragster.crate.proofs.ReadDirection use
  Phis, Request, Products, Pipeline, Refresh, Interlock, Terminate, Sync, Inputs
from Rattle.dragster.crate.proofs.BranchPad use Protected, GuardedDelay, Grant, Sampled
from Rattle.dragster.crate.proofs.Ready use clocks, Load
from Rattle.dragster.crate.proofs.HeldInstruction use Contacts, Decoder, Vector
from Rattle.dragster.crate.proofs.HeldFetch use Circuit
from Rattle.dragster.crate.proofs.FreeClock use Clock, levels, wave
from Rattle.dragster.crate.proofs.ClockPad use Phi2Pad
from Rattle.dragster.crate.proofs.ClockRun use Cable

invert : (x : Bool) {y : Bool} → (x ≡ true → y ≡ false) →
  (x ≡ false → y ≡ true) → y ≡ not x
invert false lo hi = hi refl
invert true lo hi = lo refl
"""


def make(adj, pull, store, ks, series, product, both, bitstr, write):
    code = {}

    def boundary(mask, off):
        return both(
            "(" + both("refl" if m in mask else off[g] for g, m in adj[k]) + ")" for k in mask
        )

    def gate(n, clip=None):
        name = f"gate{n}" + (f"off{clip}" if clip else "")
        if name in code:
            return name
        assert pull[n], (n, adj[n])
        excluded = {clip} if clip else set()
        rows = paths(adj, n, excluded)
        assert rows and len(rows) < 12, (n, rows)
        # In the inactive case, choose one blocked hop from each path.
        # Supersets of another cut may be discarded.
        cuts = {
            frozenset(g for hop in c for g in hop)
            for c in combinations(*[[gs for _, gs in path] for path in rows])
        }
        cuts = sorted(sorted(c) for c in cuts if not any(d < c for d in cuts))

        def edge(gs):
            return chain("||", [f"w {g}" for g in gs])

        terms = [chain("&&", [edge(gs) for _, gs in path]) for path in rows]
        cond = chain("||", terms)
        guard = f"w {clip} ≡ false → " if clip else ""
        args = " off" if clip else ""
        text = [
            f"{name} : (v w : Wire) → Chip switches v w → {guard}w {n} ≡ not ({cond})",
            f"{name} v w h{args} =",
        ]
        facts = []
        for j, (p, term) in enumerate(zip(rows, terms, strict=True)):
            port = series(m for m, gs in p)
            link = product(
                "e"
                if len(p) == 1 and len(gs) == 1
                else f"(let b : {edge(gs)} ≡ true = grind_qf only e in b)"
                for _, gs in p
            )
            text.append(
                f"  let down{j} : {term} ≡ true → w {n} ≡ false = λ e.\n"
                f"    low switches v w {n} {port} h refl {link} in"
            )
            facts.append(f"down{j}")
        for j, cut in enumerate(cuts):
            mask = apart(adj, n, set(cut) | excluded)
            off = {
                g: ("e" if len(cut) == 1 else f"(let b : w {g} ≡ false = grind_qf only e in b)")
                for g in cut
            }
            if clip:
                off[clip] = "off"
            text.append(
                f"  let up{j} : {edge(cut)} ≡ false → w {n} ≡ true = λ e.\n"
                f"    high switches v w {n} {n} [] {series(mask)} h refl refl refl refl refl\n"
                f"      ({boundary(mask, off)}) in"
            )
            facts.append(f"up{j}")
        text.append("  grind_qf only (" + ", ".join(facts) + ")")
        code[name] = "\n".join(text) + "\n"
        return name

    def powered(n, source, off, driven):
        mask = apart(adj, n, set(off))
        assert V in mask and (source, V) in adj[n]
        return (
            f"high switches v w {n} 657 [ 657 ] {series(mask)} h refl refl "
            f"({driven},refl) refl refl ({boundary(mask, off)})"
        )

    def complementary(n, g, supply, reason):
        name = f"stage{n}"
        turn = powered(n, supply, {g: "b"}, "(drive ∙ ap not b)")
        code[name] = f"""{name} : (v w : Wire) → Chip switches v w → w {n} ≡ not (w {g})
{name} v w h =
  let drive : w {supply} ≡ not (w {g}) = {reason} v w h in
  invert (w {g}) (λ b. low switches v w {n} [ 558 ] h refl (b,refl))
    (λ b. {turn})
"""
        return name

    complementary(539, 445, 417, complementary(417, 445, 317, gate(317)))
    complementary(248, 198, 424, gate(424))
    for n in [187, 944, 732, 964, 17]:
        gate(n)

    # Direct push-pull drivers. Their two gates and the preceding
    # inverters establish that exactly one rail is selected.
    outputs = {
        1105: (1399, 1715, [1399]),
        710: (1105, 1399, [1105]),
        1467: (1129, 358, [358, 1715, 1399, 1105, 710, 1129]),
        943: (1467, 1129, [1467]),
        102: (400, 834, [400]),
        1696: (834, 400, [400]),
        1156: (1696, 102, [102, 1696, 400]),
        135: (127, 519, [358, 1715, 1399, 1105, 710, 519, 127]),
        421: (135, 127, [135]),
    }

    def phase_gate(n):
        if n in outputs:
            return f"push{n}"
        return "stage248" if n == 248 else gate(n)

    for n, (g, power, deps) in outputs.items():
        assert not pull[n] and sorted(adj[n]) == sorted([(g, G), (power, V)])
        turn = powered(n, power, {g: "b"}, "(drive ∙ ap not b)")
        reasons = ", ".join(f"{phase_gate(k)} v w h" for k in deps)
        code[f"push{n}"] = f"""push{n} : (v w : Wire) → Chip switches v w → w {n} ≡ not (w {g})
push{n} v w h =
  let drive : w {power} ≡ not (w {g}) = grind_qf only ({reasons}) in
  invert (w {g}) (λ b. low switches v w {n} [ 558 ] h refl (b,refl))
    (λ b. {turn})
"""

    def gates_at(nodes):
        return ",\n   ".join(f"grind_qf only ({phase_gate(n)} v w h,ground)" for n in nodes)

    core = [
        358,
        1715,
        1399,
        1105,
        710,
        1129,
        1467,
        943,
        958,
        1449,
        944,
        198,
        424,
        248,
        187,
        834,
        400,
        102,
        1696,
        1156,
        879,
    ]
    code["phi2"] = f"""pub phi2-pad : (v w : Wire) → Chip switches v w → w 558 ≡ false → Phi2Pad w
phi2-pad v w h ground =
  (({gates_at(core)}),ground,
   {gates_at([519, 127, 135, 421])})
"""

    def keep(n, index, h):
        return f"({h}.1 {n})" + ".1" * index + ".0"

    def guard(n, b, old, disable, h):
        assert (b, sorted(old), sorted(disable)) in ks[n], (n, b, old, disable, ks[n])
        j = ks[n].index((b, sorted(old), sorted(disable)))
        return keep(n, j, h)

    def link(n, m, rule, test, phase=None):
        if pull[m]:
            return f"pass switches {rule[0]} {rule[1]} {n} {m} {m} [] {rule[2]} refl refl {test} {test} refl refl"
        if pull[n]:
            return f"sym ({link(m, n, rule, test)})"
        assert phase and len(adj[m]) == 2, (n, m)
        (y,) = [k for g, k in adj[m] if g == 710]
        assert pull[y]
        return (
            f"pass switches {rule[0]} {rule[1]} {n} {m} {y} [ {y} ] "
            f"{rule[2]} refl refl {test} {test} refl ({phase},refl)"
        )

    def ir(n, back, inv):
        name = f"ir{n}"
        if name in code:
            return
        rows = []
        for disable, on in [(879, True), (879, False), (710, False), (710, True)]:
            back_rule = (
                link(back, n, ("u", "v", "a"), "clk") if on else f"{gate(back, 943)} u v a clk"
            )
            name1 = f"{name}x{disable}y{int(on)}"
            rows.append(f"""{name1} : (u v w : Wire) → Chip switches u v → Chip switches v w →
  v 943 ≡ {bitstr(int(on))} → w {disable} ≡ false → w {n} ≡ v {n}
{name1} u v w a h clk off =
  let inv = {gate(inv)} u v a in
  let back = {back_rule} in""")
            for b in [0, 1]:
                props = [(back, b), (inv, 1 - b)]
                clause = guard(n, b, props, [disable], "h")
                proof = product(
                    f"(let g : v {i} ≡ {bitstr(s)} = grind_qf only (e,inv,back) in g)"
                    for i, s in sorted(props)
                )
                rows.append(
                    f"  let k{b} : v {n} ≡ {bitstr(b)} → w {n} ≡ {bitstr(b)} = λ e.\n"
                    f"    {clause} e {proof} (off,refl) in"
                )
            rows.append("  grind_qf only (k0,k1)\n")
        code[name] = "\n".join(rows)

    code["guarded"] = (
        """-- The two alternatives are the advancing and fetch enables.
guarded : (v w : Wire) → Chip switches v w → Grant v → w 943 ≡ false → w 1373 ≡ v 1373
guarded v w h ok off =
"""
        + "".join(
            f"  let k{b}x{g} : v 1373 ≡ {bitstr(b)} → v {g} ≡ {bitstr(s)} → w 1373 ≡ {bitstr(b)} =\n"
            f"    λ e f. {guard(1373, b, [(g, s)], [943], 'h')} e (f,refl) (off,refl) in\n"
            for b in (0, 1)
            for g, s in [(248, 0), (862, 1)]
        )
        + "  grind_qf only (ok,k0x248,k0x862,k1x248,k1x862)\n"
    )

    code["timing"] = (
        """-- 732 and 1533 have already settled when 710 opens.
-- A forced value overrides feedback. Otherwise the two keeper cases apply.
timing : (v q w : Wire) → Chip switches v q → Chip switches q w →
  w 943 ≡ true → w 710 ≡ false → w 554 ≡ q 17
timing v q w a h hi off =
  let f = gate17 v q a in let g = gate964 v q a in
  let d = gate17 q w h in let e = gate964 q w h in
  let pass17 = pass switches q w 554 17 17 [] h refl refl hi hi refl refl in
  let same : (w 792 ≡ q 792) × (w 1528 ≡ q 1528) × (w 1161 ≡ q 1161) × (w 1533 ≡ q 1533) =
    (isolated switches q w 792 h refl refl refl refl (shut off refl),
     isolated switches q w 1528 h refl refl refl refl (shut off refl),
     isolated switches q w 1161 h refl refl refl refl (shut off refl),
     isolated switches q w 1533 h refl refl refl refl (shut off refl)) in
  let clock : w 732 ≡ q 732 = grind_qf only (gate732 v q a,gate732 q w h,same.0,same.1,same.2) in
"""
        + "".join(
            f"  let k{b} : q 554 ≡ {bitstr(b)} → q 17 ≡ {bitstr(b)} → q 964 ≡ {bitstr(1 - b)} → "
            f"w {x} ≡ false → w 554 ≡ {bitstr(b)} =\n"
            f"    λ i j k u. {guard(554, b, [(17, b), (964, 1 - b)], [x], 'h')} i (j,(k,refl)) (u,refl) in\n"
            for b, x in [(0, 1533), (1, 732)]
        )
        + "  grind_qf only (f,g,d,e,pass17,clock,same.3,k0,k1)\n"
    )

    # Only the signals actually carried into the next high phase need
    # agreement at the middle and last low samples. The branch data path
    # can still change between those two samples.
    def ff(n):
        (back,) = [j for g, j in adj[n] if g == 943]
        (inv,) = [g for g, j in adj[back] if j == G]
        ir(n, back, inv)
        return back, inv

    def fixed(n, old="q", new="r", h="b", off="roff", prev="qoff"):
        assert len(adj[n]) == 1 and adj[n][0][0] == 943
        if n in store:
            return f"isolated switches {old} {new} {n} {h} refl refl refl refl (shut {off} refl)"
        k0, k1 = (guard(n, b, [(943, 0)], [943], h) for b in (0, 1))
        return (
            f"(let k0 : {old} {n} ≡ false → {new} {n} ≡ false = "
            f"λ z. {k0} z ({prev},refl) ({off},refl) in\n"
            f"   let k1 : {old} {n} ≡ true → {new} {n} ≡ true = "
            f"λ z. {k1} z ({prev},refl) ({off},refl) in grind_qf only (k0,k1))"
        )

    # The two loaded cross-coupled inverters are complementary at
    # every observed clock level. When 943 closes their feedback
    # holds, even if the corresponding external input changes.
    for n, inv, select in [(854, 975, 995), (330, 807, 538), (1032, 297, 284)]:
        code[f"hold{n}"] = f"""hold{n} : (u v w : Wire) → Chip switches u v → Chip switches v w →
  w 943 ≡ false → w {n} ≡ v {n}
hold{n} u v w a b off =
  let paired : v {inv} ≡ not (v {n}) = grind_qf only
    ({gate(n)} u v a,{gate(inv)} u v a,{gate(select)} u v a) in
  let lo : v {n} ≡ false → w {n} ≡ false =
    λ e. {guard(n, 0, [(inv, 1)], [943], "b")} e (paired ∙ ap not e,refl) (off,refl) in
  let hi : v {n} ≡ true → w {n} ≡ true =
    λ e. {guard(n, 1, [(inv, 0)], [943], "b")} e (paired ∙ ap not e,refl) (off,refl) in
  grind_qf only (lo,hi)
"""

    # With 248 high and 1126 low, 698 drives the input of its own
    # latch through two inverters. Both feedback keepers are needed.
    assert len(ks[698]) == 1 and ks[698][0] == (1, [(1290, 1), (1481, 0)], [1126])
    code["vectorhold"] = f"""vectorhold : (u v w : Wire) → Chip switches u v → Chip switches v w →
  v 248 ≡ true → v 1126 ≡ false → w 248 ≡ true → w 1126 ≡ false → w 698 ≡ v 698
vectorhold u v w a b enabled clear drive off =
  let inv = {gate(1481)} u v a in
  let back : v 1290 ≡ v 698 = grind_qf only ({gate(1290)} u v a,inv,enabled,clear) in
  let lo : v 698 ≡ false → w 698 ≡ false =
    λ e. (b.1 698).1.0 e (back ∙ e,(inv ∙ ap not e,refl)) (drive,refl) in
  let hi : v 698 ≡ true → w 698 ≡ true =
    λ e. (b.1 698).0 e (back ∙ e,(inv ∙ ap not e,refl)) (off,refl) in
  grind_qf only (lo,hi)
"""

    code["nmi"] = f"""nmi : (v q w : Wire) → Chip switches v q → Chip switches q w →
  w 943 ≡ true → w 710 ≡ false → w 1693 ≡ q 264
nmi v q w a h hi off =
  let prev = {gate(264)} v q a in
  let back = {gate(1312)} v q a in
  let front = gate264 q w h in
  let hold = gate1312 q w h in
  let link = pass switches q w 1693 264 264 [] h refl refl hi hi refl refl in
  let mask = isolated switches q w 1291 h refl refl refl refl (shut off refl) in
  let stored = isolated switches q w 1149 h refl refl refl refl (shut off refl) in
  let lo : q 1693 ≡ false → q 264 ≡ false → q 1312 ≡ true → w 1291 ≡ false → w 1693 ≡ false =
    λ i j k l. {guard(1693, 0, [(264, 0), (1312, 1)], [1291], "h")} i (j,(k,refl)) (l,refl) in
  let highbit : q 1693 ≡ true → q 264 ≡ true → q 1312 ≡ false → w 1149 ≡ false → w 1693 ≡ true =
    λ i j k l. {guard(1693, 1, [(264, 1), (1312, 0)], [1149], "h")} i (j,(k,refl)) (l,refl) in
  grind_qf only (prev,back,front,hold,link,mask,stored,lo,highbit)
"""

    stable_args = "x q r a b qon qoff ron roff"
    stable_ty = """(x q r : Wire) → Chip switches x q → Chip switches q r →
  q 710 ≡ true → q 943 ≡ false → r 710 ≡ true → r 943 ≡ false → """
    visiting = set()

    def same(n):
        key = f"same{n}"
        call = f"{key} {stable_args}"
        if key in code:
            return call
        assert n not in visiting, (n, visiting)
        visiting.add(n)

        def use(*xs):
            return "grind_qf only (" + ",\n    ".join(xs) + ")"

        if n in [710, 943]:
            proof = "ron ∙ sym qon" if n == 710 else "roff ∙ sym qoff"
        elif n in (854, 330, 1032):
            proof = f"hold{n} x q r a b roff"
        elif n == 698:
            proof = use(
                link(698, 1290, ("x", "q", "a"), "qon"),
                link(698, 1290, ("q", "r", "b"), "ron"),
                f"{gate(1290)} x q a",
                "gate1290 q r b",
                same(248),
                same(1126),
                "vectorhold x q r a b",
            )

        elif n == 1132:
            # The two regenerative cases use the keeper. If either
            # pull-down is driven, its gate suffices.
            gate(717)
            gate(1087)
            proof = f"""let qback = pass switches x q 1132 1087 1087 [] a refl refl qon qon refl refl in
  let rback = pass switches q r 1132 1087 1087 [] b refl refl ron ron refl refl in
  let lo : q 1132 ≡ false → q 717 ≡ true → q 1087 ≡ false → r 1036 ≡ false → r 1132 ≡ false =
    λ i j k l. {guard(n, 0, [(717, 1), (1087, 0)], [1036], "b")} i (j,(k,refl)) (l,refl) in
  let hi : q 1132 ≡ true → q 717 ≡ false → q 1087 ≡ true → r 1382 ≡ false → r 1132 ≡ true =
    λ i j k l. {guard(n, 1, [(717, 0), (1087, 1)], [1382], "b")} i (j,(k,refl)) (l,refl) in
  grind_qf only (qback,rback,lo,hi,gate717 x q a,gate1087 x q a,gate1087 q r b,
    {same(1036)},{same(1382)})"""
        elif n == 206:
            # The two extra paths through 430 require 1446 together
            # with either 771 or 850, excluded by the pull-downs on 1446.
            proof = use(
                f"{gate(206)} x q a",
                f"{gate(206)} q r b",
                f"{gate(1446)} x q a",
                f"{gate(1446)} q r b",
                same(1146),
            )
        elif n == 248:
            proof = use("stage248 x q a", "stage248 q r b", same(198))
        elif n in (310, 119, 1300, 1620, 927, 1609, 1675, 541):
            ff(n)
            (mid,) = [j for g, j in adj[n] if g == 879]
            assert sum(g == 710 for g, _ in adj[mid]) == 1
            proof = f"""let disable = ir{n}x879y0 x q r a b qoff in
  let qload : q 879 ≡ true → q {n} ≡ q {mid} = λ z. {link(n, mid, ("x", "q", "a"), "z", "qon")} in
  let rload : r 879 ≡ true → r {n} ≡ r {mid} = λ z. {link(n, mid, ("q", "r", "b"), "z", "ron")} in
  grind_qf only (disable,qload,rload,{same(879)},{same(mid)})"""
        elif pull[n]:

            def deps(clip):
                return {g for p in paths(adj, n, clip) for m, gs in p for g in gs}

            clipped = deps({943})
            clip = 943 if deps(set()) != clipped else None
            fn = gate(n, clip)
            proof = use(
                f"{fn} x q a" + (" qoff" if clip else ""),
                f"{fn} q r b" + (" roff" if clip else ""),
                *(same(j) for j in sorted(clipped)),
            )
        elif len(adj[n]) == 1 and adj[n][0][0] == 943:
            proof = fixed(n)
        else:
            assert adj[n][0][0] == 710 and (
                len(adj[n]) == 1 or [g for g, _ in adj[n]] == [710, 879]
            ), (n, adj[n], visiting)
            m = adj[n][0][1]
            proof = use(
                link(n, m, ("x", "q", "a"), "qon"), link(n, m, ("q", "r", "b"), "ron"), same(m)
            )
        visiting.remove(n)
        code[key] = f"{key} : {stable_ty}r {n} ≡ q {n}\n{key} {stable_args} =\n  {proof}\n"
        return call

    code["phase"] = (
        """phase : (v q s w : Wire) → Chip switches v q → Chip switches s w →
  q 710 ≡ true → w 943 ≡ true → w 402 ≡ q 402 → w 759 ≡ q 759 → Phis q w
phase v q s w a h l r h402 h759 =
  let high402 = pass switches v q 402 187 187 [] a refl refl l l refl refl in
  let high759 = pass switches v q 759 187 187 [] a refl refl l l refl refl in
  let rd = gate187 v q a in
  let v197 = pass switches s w 197 944 944 [] h refl refl r r refl refl in
  let q424 = gate424 v q a in
"""
        + "".join(
            f"  let lo{n} : q 198 ≡ true → q {n} ≡ false = λ e.\n"
            f"    low switches v q {n} [ 248, 558 ] a refl (l,(e,refl)) in\n"
            f"  let hi{n} : q 198 ≡ false → q {n} ≡ true = λ e.\n"
            f"    high switches v q {n} 657 [ 248, 657 ] {series(apart(adj, n, {198}))} a refl refl\n"
            f"      (l,(q424 ∙ ap not e,refl)) refl refl ({boundary(apart(adj, n, {198}), {198: 'e'})}) in\n"
            for n in [1679, 1272]
        )
        + """  ((grind_qf only (l,high402,rd),grind_qf only (l,high759,rd),
    grind_qf only (l,lo1679,hi1679),grind_qf only (l,lo1272,hi1272)),
   grind_qf only (v197,gate944 s w h,r),
   h402,h759)
"""
    )

    late = {430, 959, 1154, 323, 1380, 666, 109, 1161, 732, 17}
    wires = "u v x q r p s w"
    samples = ["uv", "vx", "xq", "qr", "rp", "ps", "sw"]
    gates = [
        "von",
        "xon",
        "xoff",
        "qon",
        "qoff",
        "ron",
        "roff",
        "pon",
        "poff",
        "son",
        "soff",
        "won",
        "woff",
    ]
    phases = [943, 710, 943, 710, 943, 710, 943, 943, 710, 943, 710, 943, 710]
    prefix = (
        f"({wires} : Wire) →\n  "
        + " → ".join(f"Chip switches {k[0]} {k[1]}" for k in samples)
        + " →\n  "
    )
    prefix += (
        " → ".join(
            f"{name[0]} {num} ≡ {bitstr(int(name.endswith('on')))}"
            for name, num in zip(gates, phases, strict=True)
        )
        + " →\n  "
    )
    args = " ".join([wires, *samples, *gates])

    def nextlow(n):
        same(n)
        return f"same{n} x q r xq qr qon qoff ron roff"

    def through(n, earlier=True):
        assert n in store and len(adj[n]) == 1 and adj[n][0][0] == 710
        seq = [
            f"isolated switches {k[0]} {k[1]} {n} {k} refl refl refl refl (shut {k[1]}off refl)"
            for k in ["sw", "ps", "rp"]
        ]
        if earlier:
            seq.append(nextlow(n))
        return " ∙\n     ".join(seq)

    def transfer(n):
        ff(n)
        return (
            f"ir{n}x710y1 p s w ps sw son woff ∙\n     "
            f"ir{n}x710y1 r p s rp ps pon soff ∙\n     "
            f"ir{n}x710y0 q r p qr rp roff poff ∙\n     {nextlow(n)}"
        )

    # 554 is driven by 17 in each high sample. Feedback through the
    # second and third high samples keeps the level from the last low.
    code["branch"] = f"""branch : {prefix}w 554 ≡ r 17
branch {args} =
  timing p s w ps sw won woff ∙
  sym (pass switches p s 554 17 17 [] ps refl refl son son refl refl) ∙
  timing r p s rp ps son soff ∙
  sym (pass switches r p 554 17 17 [] rp refl refl pon pon refl refl) ∙
  timing q r p qr rp pon poff
"""

    def falling(n):
        assert n in store
        return fixed(n, "x", "q", "xq", "qoff") + " ∙\n     " + fixed(n, "v", "x", "vx", "xoff")

    def derive(name, w, n, tests, rhs):
        last = name == "Interlock" and w == "q" and n in late
        rule = (
            ("q", "r", "qr")
            if last
            else {"v": ("u", "v", "uv"), "q": ("x", "q", "xq"), "w": ("s", "w", "sw")}[w]
        )
        ctx = " ".join(rule)
        bind = ("λ " + " ".join(f"t{j}" for j in range(len(tests))) + ". ") if tests else ""
        if name == "Inputs" and rhs == "true":
            return f"pads.{[159, 103, 1297].index(n)}"
        if name == "Inputs" and n in (854, 330, 1032) and w == "q":
            return bind + f"hold{n} v x q vx xq qoff ∙ hold{n} u v x uv vx xoff"
        if name == "Vector" and n == 698 and rhs == "v 698":
            same(698)
            return (
                bind
                + f"""let keep1126 = {fixed(1126, "v", "x", "vx", "xoff")} in
     let low1126 : x 1126 ≡ false = sym ({fixed(1126, "x", "q", "xq", "qoff")}) ∙ t3 in
     let keep197 = {fixed(197, "v", "x", "vx", "xoff")} in
     let control : x 248 ≡ v 248 = grind_qf only
       (keep197,{gate(198)} u v uv,gate198 v x vx,stage248 u v uv,stage248 v x vx) in
     let enable : x 248 ≡ true = sym (same248 v x q vx xq xon xoff qon qoff) ∙ t2 in
     same698 v x q vx xq xon xoff qon qoff ∙
       vectorhold u v x uv vx (sym control ∙ enable) (sym keep1126 ∙ low1126) enable low1126"""
            )
        if name == "Inputs" and n == 1132 and w == "q":
            same(1132)
            return f"""λ _ _ active.
     let mask = {gate(717)} u v uv in
     let before : v 1132 ≡ false = grind_qf only (mask,active) in
     let after : x 1036 ≡ false = {fixed(1036, "v", "x", "vx", "xoff")} ∙ grind_qf only (mask,active) in
     let lowbit : v 1087 ≡ false = grind_qf only ({gate(1087)} u v uv,active) in
     same1132 v x q vx xq xon xoff qon qoff ∙
       {guard(1132, 0, [(717, 1), (1087, 0)], [1036], "vx")} before (active,(lowbit,refl)) (after,refl) ∙ sym lowbit"""
        if name == "Inputs" and n == 1693 and w == "w":
            return (
                bind
                + f"""nmi p s w ps sw won woff ∙
     sym (pass switches p s 1693 264 264 [] ps refl refl son son refl refl) ∙
     nmi r p s rp ps son soff ∙
     sym (pass switches r p 1693 264 264 [] rp refl refl pon pon refl refl) ∙
     nmi q r p qr rp pon poff ∙ {nextlow(264)}"""
            )

        if rhs.startswith("not "):
            clip = 943 if (n in (571, 1083, 1605) or tests == [(943, False)]) else None
            func = "stage539" if n == 539 else gate(n, clip)
            proof = [f"{func} {ctx}" + (" qoff" if clip else "")]
            if last:
                heads = {g for p in paths(adj, n, []) for _, gs in p for g in gs}
                proof.extend(nextlow(k) for k in sorted(heads - late))
            return bind + "grind_qf only (" + ",".join(proof) + ")"
        if rhs == "false":
            assert n == 430 and tests == [(850, True)]
            return bind + f"low switches q r 430 [ 558 ] qr refl ({nextlow(850)} ∙ t0,refl)"
        y, m = rhs.split(" ")
        m = int(m)
        if w == y:
            assert len(tests) == 1 and tests[0][1] and (tests[0][0], m) in adj[n], (w, n, m, tests)
            assert not last or tests[0][0] == 710 and m in late
            return bind + link(n, m, rule, "ron" if last else "t0", "qon" if w == "q" else None)
        if n == 1373:
            return (
                "λ ok _. "
                + fixed(n, "x", "q", "xq", "qoff", "xoff")
                + " ∙\n     guarded v x vx ok xoff"
            )
        if len(tests) == 1:
            assert n == m and not tests[0][1]
            if w == "q":
                return bind + falling(n)
            return bind + through(n, n not in late)
        if n == 554:
            return bind + "branch " + args
        back, inv = ff(n)
        if w == "q":
            assert tests == [(943, False), (879, False)]
            same(879)
            return bind + (
                f"ir{n}x879y0 v x q vx xq xoff t1 ∙\n     "
                f"ir{n}x879y1 u v x uv vx von (sym (same879 v x q vx xq xon xoff qon qoff) ∙ t1)"
            )
        assert w == "w" and m == back and tests == [(943, True), (710, False)]
        return bind + (
            f"let saved = {transfer(n)} in\n     "
            f"grind_qf only (saved,{gate(back, 943)} x q xq qoff,{gate(inv)} x q xq)"
        )

    groups = ["phase x q s w xq sw qon won\n    (" + through(402) + ")\n    (" + through(759) + ")"]
    for name, parts in records(adj):
        out = {
            "Request": "Request v q",
            "Sync": "Sync v",
            "Products": "Products v",
            "DelayWith": "GuardedDelay v q w",
        }.get(name, f"{name} v q w")
        proofs = [derive(name, *p) for p in parts]
        key = f"prove{name}"
        body = "(" + ",\n   ".join(proofs) + ")"
        if name == "Interlock":
            body = "(r, " + body + ")"
        code[key] = f"{key} : {prefix}{out}\n{key} {args} =\n  {body}\n"
        groups.append(f"{key} {args}")
    code["edge"] = (
        f"pub edge : {prefix}Protected v q w\nedge {args} =\n  (" + ",\n   ".join(groups) + ")\n"
    )

    def load():
        taps = [
            "λ ok. low switches u v 539 [ 558 ] uv refl ((let bit : v 445 ≡ true = grind_qf only ok in bit),refl)",
            f"grind_qf only ({gate(445)} u v uv)",
            "λ ok. " + link(1011, 862, ("u", "v", "uv"), "ok"),
            falling(1011),
            f"grind_qf only ({gate(1214)} x q xq)",
            f"grind_qf only ({gate(827)} x q xq)",
            "λ a b. low switches x q 1077 [ 380, 558 ] xq refl (a,(b,refl))",
        ]
        # Ready.Load fixes all eight lanes, in order. Its fields
        # check each mask, inverter and destination independently.
        for src, pd, mask, inv, mid, reg in [
            (93, 758, 1622, 409, 724, 310),
            (1319, 361, 809, 1641, 237, 119),
            (111, 955, 1671, 571, 343, 1300),
            (1281, 894, 1587, 1083, 1590, 1620),
            (1075, 369, 540, 227, 703, 927),
            (1588, 829, 667, 928, 1378, 1609),
            (374, 1669, 1460, 1309, 74, 1675),
            (62, 1690, 1410, 1605, 1183, 541),
        ]:
            items = [
                f"grind_qf only ({gate(src)} u v uv)",
                "λ ok. " + link(pd, src, ("u", "v", "uv"), "ok"),
                falling(pd),
                f"grind_qf only ({gate(mask)} x q xq)",
                f"grind_qf only ({gate(inv, 943)} x q xq qoff)",
                "λ ok. " + link(mid, inv, ("x", "q", "xq"), "ok"),
                "λ ok. " + link(reg, mid, ("x", "q", "xq"), "ok", "qon"),
            ]
            taps.append("(" + ",\n    ".join(items) + ")")
        return "(" + ",\n   ".join(taps) + ")"

    code["load"] = f"fetchLoad : {prefix}Load v q\nfetchLoad {args} =\n  {load()}\n"
    code["pads"] = """abbrev pub External : Wire → Type 0
External v = (v 159 ≡ true) × (v 103 ≡ true) × (v 1297 ≡ true)
"""
    for name, count, ty in [
        ("Decoder", 15, "Decoder v q"),
        ("Vector", 15, "Vector v q w"),
        ("Inputs", 45, "Inputs v q w"),
    ]:
        mod = "ReadDirection" if name == "Inputs" else "HeldInstruction"
        lines = statements(mod, name)
        assert len(lines) == count, (name, len(lines))
        parts = ["fetchLoad " + args] if name == "Decoder" else []
        for i, line in enumerate(lines):
            # Here one of the enabling conditions is a disjunction of
            # gates on the preceding sample. The proof needs only 717.
            if name == "Inputs" and i == 25:
                assert line.endswith("v 717 ≡ true → q 1132 ≡ v 1087)")
                parts.append(derive(name, "q", 1132, [], "v 1087"))
            else:
                parts.append(derive(name, *record(adj, line)))
        label = "prove" + name
        ext, ev = ("External v → ", " pads") if name == "Inputs" else ("", "")
        body = "(" + ",\n   ".join(parts) + ")"
        code[label] = f"{label} : {prefix}{ext}{ty}\n{label} {args}{ev} =\n  {body}\n"
    code["combined"] = f"""contacts : {prefix}External v → Contacts v q w × Inputs v q w
contacts {args} pads =
  ((proveDecoder {args},proveVector {args}),proveInputs {args} pads)
"""

    code["observe"] = f"""observe : {prefix}
  Protected v q w × (External v → Contacts v q w × Inputs v q w)
observe {args} =
  (edge {args},
   contacts {args})
"""

    # One consecutive-sample law, with no observation for an older
    # high/low pair and no new condition on the length of a stall.
    code["stream"] = """abbrev pub Conduction : (ℕ → Wire) → Type 0
Conduction c = (i : ℕ) → Chip switches (c i) (c (i + 1))

abbrev pub Enabled : (ℕ → Wire) → Type 0
Enabled c = (n : ℕ) → External (c (6 * n + 3))

observed : (b c : ℕ → Wire) → Clock b → Cable b c → Conduction c →
  (n : ℕ) → let k = 6 * n in let v = c (k + 3) in let q = c (k + 5) in let w = c (k + 9) in
  Protected v q w × (External v → Contacts v q w × Inputs v q w)
observed b c clk cable chip n =
  let k = 6 * n in
  let level = wave b n clk in
  let hi : b (k + 9) 1123 ≡ true = ap (λ t. b t 1123) omega ∙ (levels b (n + 1) clk).0 in
"""
    for j, w in enumerate("vxqrpsw"):
        i = f"(k + {j + 3})"
        sig = f"level.{j}" if j < 6 else "hi"
        code["stream"] += f"""  let {w}pin = cable {i} in
  let {w}clk = clocks (c {i}) {w}pin.0.0 {w}pin.0.1 in
  let {w}in = {w}pin.1 ∙ {sig} in
"""
    levels = []
    for name, gate_number in zip(gates, phases, strict=True):
        w = name[0]
        levels.append(f"({w}clk.1 ∙ {w}in)" if gate_number == 943 else f"({w}clk.0 ∙ ap not {w}in)")
    code["stream"] += (
        "  observe "
        + " ".join(f"(c (k + {j}))" for j in range(2, 10))
        + "\n    "
        + " ".join(
            f"(subst (Chip switches (c (k + {j}))) (ap c omega) (chip (k + {j})))"
            for j in range(2, 9)
        )
        + "\n    "
        + "\n    ".join(levels)
        + "\n"
    )
    code[
        "public"
    ] = """pub sampled : (b c : ℕ → Wire) → Clock b → Cable b c → Conduction c → Sampled c
sampled b c clk cable chip n = (observed b c clk cable chip n).0

pub held : (b c : ℕ → Wire) → Clock b → Cable b c → Conduction c → Enabled c → Circuit c
held b c clk cable chip inputs n =
  let v = c (6 * n + 3) in let q = c (6 * n + 5) in
  subst (λ i. Contacts v q (c i) × Inputs v q (c i))
    (let eq : 6 * n + 9 ≡ 6 * (n + 1) + 3 = omega in eq)
    ((observed b c clk cable chip n).1 (inputs n))
"""
    write("CpuRead", "\n".join([HEADER, *code.values()]))
