"""Prove switch identities used by the clear loop.

The instruction-control pass has constant facts. Register data and ALU carry
can vary. For those bits enumerate complete paths to VSS and prove every
alternate pull-up cut against the unpruned net. Repeated six-sample windows
share definitions only when they require the same physical gate levels.
"""

from itertools import product as selections
import re

import cpu_read


def pack(seq):
    return "(" + ", ".join(seq) + ")"


def indexed(seq, width=8):
    idx = {}

    def group(items, prefix):
        if len(items) <= width:
            for i, (k, v) in enumerate(items):
                idx[k] = prefix + "." + str(i)
            return " ×\n   ".join(v for k, v in items)
        size = width
        while width * size < len(items):
            size *= width
        pieces = [items[j : j + size] for j in range(0, len(items), size)]
        if len(pieces[-1]) == 1:
            pieces[-1] = [pieces[-2].pop(), *pieces[-1]]
        return " ×\n  ".join(
            "(" + group(piece, prefix + "." + str(i)) + ")" for i, piece in enumerate(pieces)
        )

    return group(seq, ""), idx


def pick(bit):
    return "true" if bit else "false"


def product(seq):
    r = "refl"
    for x in reversed(list(seq)):
        r = f"({x},{r})"
    return r


def shut(seq):
    r = "refl"
    for x in reversed(list(seq)):
        r = f"shut {x} ({r})"
    return r


def series(ns):
    ns = list(ns)
    return "[ " + ", ".join(map(str, ns)) + " ]" if ns else "[]"


def path(steps):
    return series(m for g, m in steps)


def chain(items):
    return " ∙ ".join(items)


def ctype(t, n, b):
    return f"(c {t} {n} ≡ {pick(b)})"


class Logic:
    def __init__(self, adj, pull, store, ks):
        self.adj = adj
        self.pull = pull
        self.store = store
        self.ks = ks
        self.code = {}
        self.bycode = {}

    def body(self, name, ty, value):
        text = (ty, value)
        if text in self.bycode:
            return self.bycode[text]
        n = name
        while n in self.code:
            n += "a"
        self.code[n] = f"{n} : (v w : Wire) → Chip switches v w → {ty}\n{n} v w h{value}\n"
        self.bycode[text] = n
        return n

    def graph(self, w, n):
        reach = {n: ()}
        todo = [n]
        for k in todo:
            for g, m in self.adj[k]:
                if w.get(g) == 1 and m not in reach:
                    reach[m] = (*reach[k], (g, m))
                    todo.append(m)
        return reach

    def bridge(self, n, g):
        inds = [self.ks[n].index((b, [(g[0], g[1])], [943])) for b in (0, 1)]
        body = " old off =\n  copy (v " + str(n) + ") (w " + str(n) + ")"
        for i in inds:
            body += f"\n    (λ x. (h.1 {n}){'.1' * i}.0 x (old,refl) (off,refl))"
        return self.body(f"save{n}at{g[0]}", f"v {g[0]} ≡ {pick(g[1])} → w 943 ≡ false → w {n} ≡ v {n}", body)

    def move(self, n, src, fr, tag=""):
        assert all(self.pull[k] for k in [src])
        # A full path to a pull-up makes the transfer insensitive to
        # any other conductor attached to this component.
        steps = fr[src]
        assert steps
        args = [g for g, m in steps]
        pre = "".join(f"w {g} ≡ true → " for g in args)
        binds = " ".join("g" + str(j) for j in range(len(args)))
        lines = []
        x = n
        for j, (g, y) in enumerate(steps):
            rest = steps[j + 1 :]
            link = product("g" + str(k) for k in range(j + 1, len(steps)))
            assert self.adj[x].count((g, y)) == 1
            lines.append(f"pass switches v w {x} {y} {src} {path(rest)} h refl refl g{j} g{j} refl {link}")
            x = y
        key = self.body(f"pass{n}to{src}{tag}", pre + f"w {n} ≡ w {src}", f" {binds} =\n  " + chain(lines))
        return key, [(g, 1) for g in args]

    def nor(self, n, w, tag=""):
        reach = self.graph(w, n)
        assert 558 not in reach, (n, tag, reach[558])
        live = [k for k in reach if self.pull[k]]
        assert live, (n, tag, "source", reach)
        exits = [(k, g, m) for k in reach for g, m in self.adj[k] if m not in reach]
        active = [(k, g) for k, g, m in exits if w.get(g) is None]
        assert all(m == 558 or w.get(g) == 0 for k, g, m in exits), (n, tag, exits)
        assert len(active) == 1, (n, tag, active, exits)
        x, bit = active[0]
        down = reach[x] + ((bit, 558),)
        src = live[0]
        up = reach[src]
        req = sorted(set([(g, 1) for g, m in (*up, *reach[x])] + [(g, 0) for k, g, m in exits if g != bit]))
        off = {g: "f" + str(g) for g, b in req}
        off[bit] = "x"
        boundary = shut(
            "(" + shut("refl" if m in reach else off[g] for g, m in self.adj[k]) + ")" for k in reach
        )

        def via(steps):
            return product(off[g] for g, m in steps)

        pre = "".join(f"w {g} ≡ {pick(b)} → " for g, b in req)
        binds = "".join(" " + off[g] for g, b in req)
        code = f"""{binds} =
  invert (w {bit})
    (λ x. low switches v w {n} {path(down)} h refl {via(down)})
    (λ x. high switches v w {n} {src} {path(up)} {series(reach)} h refl refl {via(up)}
      refl refl ({boundary}))"""
        key = self.body(f"nor{n}at{bit}", pre + f"w {n} ≡ not (w {bit})", code)
        return key, req, bit


class Pulse:
    def __init__(self, logic, w):
        self.g = logic
        self.w = w
        self.need = {}

    def bit(self, t, n, b=None):
        value = self.w[t].get(n)
        if b is not None:
            assert value == b, (t, n, value, b)
        assert value is not None, (t, n)
        self.need[t, n] = value
        return f"X{t}Y{n}Q"

    def call(self, fn, t, extras=""):
        return f"({fn} (c {t - 1}) (c {t}) (h {t - 1}){extras})"

    def nor(self, t, n):
        key, req, output = self.g.nor(n, self.w[t], str(t))
        return self.call(key, t, "".join(" " + self.bit(t, g, b) for g, b in req)), output

    def transfer(self, t, n, src):
        if n == src:
            return "refl"
        key, req = self.g.move(n, src, self.g.graph(self.w[t], n))
        return self.call(key, t, "".join(" " + self.bit(t, g, b) for g, b in req))

    def isolate(self, t, n):
        assert n in self.g.store, n
        tests = shut(self.bit(t, g, 0) for g, m in self.g.adj[n])
        return f"isolated switches (c {t - 1}) (c {t}) {n} (h {t - 1}) refl refl refl refl ({tests})"

    def bridge(self, t, n, g=None):
        if g is None:
            g = next((i, b) for i, b in [(943, 0), (89, 1), (539, 1), (1156, 0)] if self.w[t - 1].get(i) == b)
        return self.call(
            self.g.bridge(n, g), t, " " + self.bit(t - 1, g[0], g[1]) + " " + self.bit(t, 943, 0)
        )

    def emit(self, name, goal, term):
        ty, idx = indexed([((t, n), ctype(t, n, b)) for (t, n), b in sorted(self.need.items())])
        expr = re.sub("X([0-9]+)Y([0-9]+)Q", lambda m: "s" + idx[int(m[1]), int(m[2])], term)
        return f"""abbrev pub {name} : (ℕ → Wire) → Type 0
{name} c =
  {ty}

pub step{name} : (c : ℕ → Wire) → Span c → {name} c →
  {goal}
step{name} c h s =
{expr}
"""


header = """from RattleGenerated.Prelude use
 Bool, ℕ, [], true, false, not, refl, ◌∷◌, ◌≡◌, ◌||◌, ◌&&◌, ◌+◌
from std.Path use ap, sym, ◌∙◌
from Rattle.dragster.crate.proofs.Tia use Wire
from Rattle.dragster.crate.proofs.CpuConduction use Chip, high, low, shut, isolated, pass
from Rattle.dragster.crate.proofs.CpuSilicon use switches
"""
helpers = """
abbrev pub Span : (ℕ → Wire) → Type 0
Span c = (i : ℕ) → Chip switches (c i) (c (i + 1))

invert : (x : Bool) {y : Bool} → (x ≡ true → y ≡ false) →
 (x ≡ false → y ≡ true) → y ≡ not x
invert false lo hi = hi refl
invert true lo hi = lo refl

copy : (x y : Bool) → (x ≡ false → y ≡ false) → (x ≡ true → y ≡ true) → y ≡ x
copy false y lo hi = lo refl
copy true y lo hi = hi refl
"""


def grind(xs):
    xs = list(xs)
    return "grind_qf only " + (xs[0] if len(xs) == 1 else pack(xs))


def boolop(kind, xs):
    xs = list(xs)
    assert xs
    return xs[0] if len(xs) == 1 else "(" + f" {kind} ".join(xs) + ")"


def edge(gs):
    return boolop("||", (f"w {g}" for g in gs))


def cover(adj, mask, off):
    return shut("(" + shut("refl" if y in mask else off[g] for g, y in adj[m]) + ")" for m in mask)


class Gate(Logic):
    def equation(self, n, w):
        assert self.pull[n], (n, "no pull")
        disabled = {g for g, b in w.items() if not b}
        paths = cpu_read.paths(self.adj, n, disabled)
        assert 0 < len(paths) < 16, (n, "path count", len(paths))
        cuts = {
            frozenset(g for hop in c for g in hop) for c in selections(*[[gs for _, gs in p] for p in paths])
        }
        cuts = sorted(sorted(c) for c in cuts if not any(d < c for d in cuts))
        required = set()

        def vias(a, p):
            route = []
            for b, gs in p:
                allgs = [g for g, j in self.adj[a] if j == b]
                assert set(gs) <= set(allgs)
                route.append(
                    "e"
                    if len(p) == 1 and tuple(allgs) == gs
                    else f"(let t : {edge(allgs)} ≡ true = grind_qf only e in t)"
                )
                a = b
            return product(route)

        terms = [boolop("&&", [edge(gs) for k, gs in p]) for p in paths]
        cond = boolop("||", terms)
        body = []
        facts = []
        for j, (term, p) in enumerate(zip(terms, paths)):
            body.append(
                f"  let down{j} : {term} ≡ true → w {n} ≡ false = λ e.\n    low switches v w {n} {series(m for m, gs in p)} h refl {vias(n, p)} in"
            )
            facts.append(f"down{j}")
        for j, cut in enumerate(cuts):
            mask = cpu_read.apart(self.adj, n, disabled | set(cut))
            off = {
                g: ("e" if len(cut) == 1 else f"(let t : w {g} ≡ false = grind_qf only e in t)") for g in cut
            }
            for k in mask:
                for g, m in self.adj[k]:
                    if m not in mask and g not in off:
                        assert g in disabled
                        required.add(g)
                        off[g] = "off" + str(g)
            body.append(
                f"  let up{j} : {edge(cut)} ≡ false → w {n} ≡ true = λ e.\n    high switches v w {n} {n} [] {series(mask)} h refl refl refl refl refl\n      ({cover(self.adj, mask, off)}) in"
            )
            facts.append(f"up{j}")
        body.append("  " + grind(facts))
        required = sorted(required)
        ty = "".join(f"w {g} ≡ false → " for g in required) + f"w {n} ≡ not ({cond})"
        value = "".join(f" off{g}" for g in required) + " =\n" + "\n".join(body)
        fn = self.body("gate" + str(n), ty, value)
        return fn, [(g, 0) for g in required]


class Cycle(Pulse):
    def equation(self, t, n):
        g = self.g
        key, req = g.equation(n, self.w[t])
        return self.call(key, t, "".join(" " + self.bit(t, k, b) for k, b in req))

    def equal(self, t, n, m):
        active = self.g.graph(self.w[t], n)
        assert m in active, (t, n, m, active)
        src = next(y for y in active if self.g.pull[y])
        if src == m:
            return self.transfer(t, n, m)
        if src == n:
            return f"sym {self.transfer(t, m, n)}"
        return self.transfer(t, n, src) + " ∙ sym " + self.transfer(t, m, src)

    def keep(self, t, u, n):
        tests = []
        for j in range(t, u, -1):
            if n in self.g.store and all(self.w[j].get(k) == 0 for k, m in self.g.adj[n]):
                tests.append(self.isolate(j, n))
            elif len(self.g.adj[n]) == 1 and self.g.adj[n][0][0] == 943:
                tests.append(self.bridge(j, n))
            else:
                a, x = self.nor(j, n)
                b, y = self.nor(j - 1, n)
                assert x == y
                via = self.keep(j, j - 1, x)
                tests.append(f"{a} ∙ ap not ({via}) ∙ sym {b}")
        return chain(tests)


def symbolic(chip, registers, side, gate, a, x, y, stack_bits, claim, wires, goals, steps, write):
    adj, pull, store, ks = chip
    A, X, Y, S = a, x, y, stack_bits

    def feedback(g, n):
        inv, back, wr, outputs = registers[n]
        terms = []
        for bit in (0, 1):
            guard, levels, disabled = g.ks[n][bit]
            assert guard == bit and set(dict(levels)) == {inv, back}
            old = product("first" if m == inv else "second" for m, val in levels)
            now = product("off" + str(j) for j in disabled)
            terms.append(f"(λ old first second. (h.1 {n}){'.1' * bit}.0 old {old} {now})")
        args = [wr, *outputs]
        pre = "".join(f"w {j} ≡ false → " for j in args)
        bind = "".join(" off" + str(j) for j in args)
        key = g.body(
            f"restore{n}",
            f"{pre}v {inv} ≡ not (v {n}) → v {back} ≡ not (v {inv}) → w {n} ≡ v {n}",
            f"""{bind} a b =
   keep (v {n}) (v {inv}) (v {back}) (w {n}) a b
     {terms[0]}
     {terms[1]}""",
        )
        return key, args

    def bias(e, t, n, m):
        x, k = e.nor(t, n)
        assert k == m, (n, k, m)
        return x

    def stable(e, n):
        a, bit = e.nor(1, n)
        b, k = e.nor(2, n)
        assert k == bit, (k, bit)
        if bit in e.g.store and all(e.w[2].get(g) == 0 for g, m in adj[bit]):
            h = e.isolate(2, bit)
        elif adj[bit][0][0] == 943 and len(adj[bit]) == 1:
            h = e.bridge(2, bit)
        else:
            [(g, link)] = adj[bit]
            assert link == 558
            lo = bias(e, 1, bit, g)
            hi = bias(e, 2, bit, g)
            h = chain([hi, "ap not (" + e.isolate(2, g) + ")", f"sym {lo}"])
        return chain([b, "ap not (" + h + ")", f"sym {a}"])

    def cell(e, n):
        inv, back, wr, out = registers[n]
        if n in A:
            return [
                f"grind_qf only ({e.bit(1, n)}, {e.bit(1, inv)})",
                f"grind_qf only ({e.bit(1, inv)}, {e.bit(1, back)})",
                f"λ _. {e.bit(5, n)} ∙ sym {e.bit(1, back)}",
                f"λ _ _. {e.bit(7, n)} ∙ sym {e.bit(5, n)}",
            ]
        one = bias(e, 1, inv, n)
        two = bias(e, 1, back, inv)
        first = e.isolate(2, n) if e.w[2][wr] == 0 else stable(e, n)
        key, args = feedback(e.g, n)
        chain0 = [f"grind_qf only ({one},{two})", first]
        for t in range(3, 6):
            a = bias(e, t - 1, inv, n)
            b = bias(e, t - 1, back, inv)
            chain0.append(e.call(key, t, "".join(" " + e.bit(t, j, 0) for j in args) + " " + a + " " + b))
        drive = chain(list(reversed(chain0)))
        hold = (
            chain([e.isolate(7, n), e.isolate(6, n)])
            if e.w[7][wr] == 0
            else f"absurd (grind_qf only (off,{e.bit(7, wr)}))"
        )
        return [one, two, "λ _. " + drive, "λ _ off. " + hold]

    def stack(e, n):
        back = side(n, 654)
        pd = gate(back, 558)
        inv = side(pd, 943)
        start = stable(e, n)
        keep = chain([e.isolate(t, n) for t in (5, 4, 3)] + [start])
        transfer = bias(e, 5, inv, n)
        save = e.transfer(5, pd, inv)
        copy = chain([e.bridge(7, pd), e.bridge(6, pd)])
        final = bias(e, 7, back, pd)
        if e.w[7][874]:
            active = f"λ off _. absurd (grind_qf only (off,{e.bit(7, 874)}))"
        else:
            active = "λ _ _. " + e.transfer(7, n, back)
        return ["λ _ _. " + keep, transfer, "λ _. " + save, "λ _. " + copy, final, active]

    extra = """
keep : (x i b y : Bool) → i ≡ not x → b ≡ not i →
  (x ≡ false → i ≡ true → b ≡ false → y ≡ false) →
  (x ≡ true → i ≡ false → b ≡ true → y ≡ true) → y ≡ x
keep false i b y a d lo hi = lo refl a (d ∙ ap not a)
keep true i b y a d lo hi = hi refl a (d ∙ ap not a)
"""

    def emit_cells():
        g = Logic(*chip)
        queries = {}
        results = []
        for label, p in [
            ("Issue", 71),
            ("Step", 83),
            ("Step", 89),
            ("Step", 101),
            ("Take", 107),
            ("Issue", 65),
            ("Halt", 77),
        ]:
            w = steps[label].w
            data = [w.get(j, {}) for j in range(p - 1, p + 7)]
            e = Pulse(g, data)
            terms = []
            for n in A + X + Y:
                terms += cell(e, n)
            for n in S:
                terms += stack(e, n)
            assert len(terms) == 144
            flavor = tuple(sorted(e.need.items()))
            if flavor not in queries:
                name = "Window" + str(len(queries))
                queries[flavor] = name
                results.append(e.emit(name, "Cells (c 1) (c 5) (c 7)", "  (" + ",\n  ".join(terms) + ")"))

        assert len(queries) == 7
        text = "\n".join(
            [
                "-- Clocked register transfers on the clearing loop.",
                header + "from Rattle.dragster.crate.proofs.ResetStart use Cells",
                helpers,
                extra,
                *g.code.values(),
                *results,
            ]
        )
        write("CpuLoopCells", text)

    def branch(g):
        terms = ["off", "carry", "zero", "overflow", "negative"]
        for line, keys in goals("Settled", 107):
            if "pulled" not in line:
                continue
            n = int(line.split()[-1])
            key, req = g.equation(n, {943: 0})
            text = key + " v w h" + (" off" if req else "")
            terms.append("grind_qf only (off, (" + text + "))")
        return (
            """pub decode-zero : (v w : Wire) (x : Cpu) → Chip switches v w →
  w 943 ≡ false → w 32 ≡ x.carry → w 627 ≡ x.zero → w 1625 ≡ x.overflow →
  w 69 ≡ x.negative → Settled w x
decode-zero v w x h off carry zero overflow negative =
  ("""
            + ",\n   ".join(terms)
            + ")\n"
        )

    def zero(e):
        facts = []
        defs = []
        for j, (m, n) in enumerate(adj[744]):
            assert n == 558
            defs.append(f"  let x{j} : c 2 {m} ≡ c 1 {m} = {e.keep(2, 1, m)} in")
            facts.append(f"x{j}")
        for t in (1, 2):
            for n in (744, 1268, 566):
                facts.append(e.equation(t, n))
            facts.append(e.equal(t, 627, 566))
            for n, b in [(755, 1), (781, 0)]:
                facts.append(e.bit(t, n, b))
        return "\n".join(defs + ["  " + grind(facts)])

    def emit_flags():
        w = steps["Step"].w
        g = Gate(*chip)
        pla = branch(g)
        e = Cycle(g, [w[t] for t in range(106, 109)])
        zw = e.emit("ZeroSignal", "c 2 627 ≡ c 1 627", zero(e))
        write(
            "CpuLoopFlag",
            "\n".join(
                [
                    header
                    + """from Rattle.cpu.types use Cpu
from Rattle.dragster.crate.proofs.Pla use Settled""",
                    helpers,
                    *g.code.values(),
                    pla,
                    zw,
                ]
            ),
        )

    def lane(g, xs):
        pos, neg, dn, up, pad = xs
        cap = gate(pos, 558)

        def inv(n):
            key, req = g.equation(n, {})
            assert not req
            return key + " v w h"

        def invsup(n, clip=None):
            a = gate(n, 558)
            mask = cpu_read.apart(adj, n, {a, clip})
            off = {a: "x", clip: "off"}
            return f"""invert (w {a})
     (λ x. low switches v w {n} [ 558 ] h refl (x,refl))
     (λ x. high switches v w {n} 657 [ 657 ] {series(mask)} h refl refl (grind_qf only (x,power),refl) refl refl
       ({cover(adj, mask, off)}))"""

        def keeper():
            terms = []
            for i, (b, prev, now) in enumerate(g.ks[cap][:2]):
                assert b == i and now == [710]
                terms.append(f"""(λ old.
        let a : v {pos} ≡ {pick(not b)} = grind_qf only (old,x) in
        let z : v {neg} ≡ {pick(b)} = grind_qf only (old,x,y) in
        let d : v {dn} ≡ {pick(b)} = grind_qf only (old,x,u) in
        (h.1 {cap}){".1" * i}.0 old {product({pos: "a", neg: "z", dn: "d"}[k] for k, v in prev)} (off,refl))""")
            return g.body(
                "hold" + str(cap),
                f"v {pos} ≡ not (v {cap}) → v {neg} ≡ not (v {pos}) → v {dn} ≡ not (v {pos}) → w 710 ≡ false → w {cap} ≡ v {cap}",
                f" x y u off =\n  copy (v {cap}) (w {cap})\n    " + "\n    ".join(terms),
            )

        powers = {}
        for bit in [710, 943]:
            powers[bit] = g.body(
                "drive" + str(dn) + "at" + str(bit),
                f"w {bit} ≡ false → w {dn} ≡ not (w {pos})",
                f" off =\n  let power : w {neg} ≡ not (w {pos}) = {inv(neg)} in\n  " + invsup(dn, bit),
            )
        mask = cpu_read.apart(adj, pad, {dn})
        pad_pos = inv(pos)
        pad_neg = inv(neg)
        pad_up = g.body(
            "drive" + str(up),
            f"w {up} ≡ not (w {neg})",
            f" =\n  let power : w {neg} ≡ not (w {pos}) = {pad_neg} in\n  " + invsup(up),
        )
        pad_hi = g.body(
            "pad" + str(pad),
            f"w 710 ≡ false → w {up} ≡ true → w {pad} ≡ true",
            f""" off on =
   let power : w {neg} ≡ not (w {pos}) = {pad_neg} in
   let lower : w {dn} ≡ not (w {pos}) = {powers[710]} v w h off in
   let upper : w {up} ≡ not (w {neg}) = {pad_up} v w h in
   let x : w {dn} ≡ false = grind_qf only (power,lower,upper,on) in
   high switches v w {pad} 657 [ 657 ] {series(mask)} h refl refl (on,refl) refl refl
     ({cover(adj, mask, {dn: "x"})})""",
        )
        buf = f"""({pad_pos}, {pad_neg}, {powers[710]} v w h off, {pad_up} v w h,
     λ y. low switches v w {pad} [ 558 ] h refl (grind_qf only y,refl),
     λ y. {pad_hi} v w h off (grind_qf only y))"""
        return buf, cap, powers, keeper(), pad_pos.split()[0], pad_neg.split()[0]

    def emit_address():
        w = steps["Issue"].w
        g = Gate(*chip)
        e = Cycle(g, [w[t] for t in range(68, 76)])
        buffers = []
        latch = []
        lines = list(goals("Latch", (1, 3, 7)))
        for i, (term, keys) in enumerate(goals("Buffers", 7)):
            xs = list(map(int, term.split()[3:]))
            pos, neg, dn, up, pad = xs
            buf, cap, powers, keep, fnpos, fnneg = lane(g, xs)
            buffers.append(buf)
            if i >= 8:
                continue
            mid = side(cap, 639)
            front = side(mid, 710)
            latch.append(e.equation(3, front))
            latch.append("λ _. " + e.transfer(3, mid, front))
            latch.append("λ _. " + e.equal(3, cap, mid))
            latch.append(e.call(fnpos, 3))
            dn3 = e.call(powers[943], 3, " " + e.bit(3, 943, 0))
            latch.append(dn3)
            prior = []
            for t in range(7, 4, -1):
                off = 943 if t == 5 else 710
                a = e.call(fnpos, t - 1)
                b = e.call(fnneg, t - 1)
                c = e.call(powers[off], t - 1, " " + e.bit(t - 1, off, 0))
                prior.append(e.call(keep, t, " " + a + " " + b + " " + c + " " + e.bit(t, 710, 0)))
            first = e.keep(4, 3, cap)
            prior.extend([first, grind([dn3, e.call(fnpos, 3)])])
            latch.append("λ _ _. " + chain(prior))
        for line, needs in lines[48:]:
            facts = [e.bit(t, n) for t, n in sorted(needs)]
            latch.append(grind(facts))
        final = (
            """pub pads-strong : (v w : Wire) → Chip switches v w → w 710 ≡ false → Buffers w
pads-strong v w h off =
  ("""
            + ",\n   ".join(buffers)
            + ")\n"
        )
        ew = e.emit("WriteAddress", "Latch (c 1) (c 3) (c 7)", "  (" + ",\n   ".join(latch) + ")")
        text = "\n".join(
            [
                header
                + """from Rattle.dragster.crate.proofs.ResetVector use Latch
from Rattle.dragster.crate.proofs.Ready use Buffers""",
                helpers,
                *g.code.values(),
                final,
                ew,
            ]
        )

        write("CpuLoopLatch", text)

    def direct(e, stem, item, times):
        args, tree = claim(stem, item)
        taps = dict(zip(args, times))

        def row(s):
            if isinstance(s, list):
                return "(" + ",\n   ".join(map(row, s)) + ")"
            needs = wires(s, taps)
            facts = [e.bit(t, n) for t, n in sorted(needs) if n in e.w[t]]
            if len(facts) == len(needs):
                return grind(facts)
            expr = s.split("→")[-1].strip()
            pre = "λ" + " _" * s.count("→") + ". " if "→" in s else ""
            m = re.match(r"(\w+) (\d+) ≡ not ", expr)
            if m:
                t = taps[m[1]]
                n = int(m[2])
                if n in e.w[t]:
                    return grind(facts)
                eq = e.equation(t, n)
                return grind(facts + [eq])
            m = re.fullmatch(r"(\w+) (\d+) ≡ (\w+) (\d+)", expr)
            if m:
                t, k, u, j = taps[m[1]], int(m[2]), taps[m[3]], int(m[4])
                if t == u:
                    if j not in e.g.graph(e.w[t], k):
                        return grind(facts)
                    return pre + e.equal(t, k, j)
                if k == j:
                    return pre + e.keep(t, u, k)
            raise ValueError((item, s))

        return row(tree)

    def emit_alu():
        g = Gate(*chip)
        results = []
        for label, item, times in [
            ("Step", "TxsPath", (83, 87, 89)),
            ("Step", "InxDecode", (95, 99, 101, 105, 107)),
            ("Step", "IncrementPath", (99, 101, 105, 107)),
            ("Step", "Isolated", (99, 101)),
            ("Step", "Sum", (105,)),
            ("Step", "NzPath", (105, 107)),
            ("Take", "Sum", (117,)),
            ("Issue", "ZeroPath", (63, 65, 69, 71, 75)),
            ("Issue", "Sum", (69,)),
        ]:
            w = steps[label].w
            base = times[0] - 1
            data = [w.get(t, {}) for t in range(base, times[-1] + 1)]
            v = Cycle(g, data)
            stem = "ResetStart" if item in ("InxDecode", "TxsPath", "NzPath") else "ResetVector"
            shifted = [t - base for t in times]
            code = direct(v, stem, item, shifted)
            goal = item + "".join(f" (c {t})" for t in shifted)
            results.append(v.emit(f"{item}At{times[-1]}", goal, "  " + code))
        text = "\n".join(
            [
                header
                + """from Rattle.dragster.crate.proofs.ResetStart use InxDecode, TxsPath, NzPath
from Rattle.dragster.crate.proofs.ResetVector use IncrementPath, ZeroPath, Isolated, Sum""",
                helpers,
                *g.code.values(),
                *results,
            ]
        )

        write("CpuLoopAlu", text)

    emit_cells()
    emit_flags()
    emit_address()
    emit_alu()
