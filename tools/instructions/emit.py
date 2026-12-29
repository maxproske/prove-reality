"""Emit proofs of Boolean equalities by Shannon expansion.

The Python graph proposes certificates. The AnTT proof terms use only
case splits on one bit, equalities from Values, and smaller certificates.
"""

from pathlib import Path
from functools import lru_cache
from dataclasses import dataclass
from canonical import compile_cases
import re

rows, _, views = compile_cases("all.txt")
stop = len(rows)
lookup = {r: 2 * i for i, r in enumerate(rows)}
assert len(lookup) == stop
proof = []
head = """-- Generated truth identities for the path projections.
from RattleGenerated.Prelude use
  Bool, true, false, not, cond, refl, ℕ, ◌≡◌, ◌&&◌, ◌||◌
from std.Path use ap, sym, ◌∙◌
from Rattle.engine.specs use Env
from Rattle.dragster.crate.proofs.EngineOne use xor
from Rattle.dragster.crate.proofs.EngineConstants use nodes
from Rattle.dragster.crate.proofs.EngineView use Values
from Rattle.dragster.crate.proofs.EngineGate use
  flat, lit, neg-lit, neg-twice, opposite, mux, mux-eq, use-mux, use-and, use-or, use-xor
"""


def add(s):
    proof.append(s)


def claim(k, stmt, pf):
    add(f"pub {k} : (e f : Env) → Values nodes e f → {stmt}\n{k} e f p =\n  {pf}\n")
    return f"({k} e f p)"


def number(x):
    if x == 0:
        return "false"
    if x == 1:
        return "true"
    if x % 2:
        return f"(not {number(x - 1)})"
    return f"(f {x})" if x // 2 < stop else f"(wire-{x} e f)"


def denote(r):
    if r < 2:
        return f"p.{r}"
    if r % 2:
        return f"(p.3 {r // 2} omega)"
    return "refl"


def cat(x, y):
    if x == "refl":
        return y
    if y == "refl":
        return x
    return f"({x} ∙ {y})"


def flip(r):
    if r < 2 or r % 2 == 0:
        return "refl"
    return f"(neg-twice {number(r - 1)})"


def row(v, l, h):
    if l == h:
        return l
    if l % 2:
        return row(v, l ^ 1, h ^ 1) ^ 1
    k = (v, l, h)
    r = lookup.get(k)
    if r is None:
        r = 2 * len(rows)
        lookup[k] = r
        rows.append(k)
        add(
            f"abbrev pub wire-{r} : Env → Env → Bool\nwire-{r} e f = cond (e {v}) {number(h)} {number(l)}\n"
        )
    return r


def var(r):
    return rows[r // 2][0] if r > 1 else 1000000


def split(r, v):
    if var(r) != v:
        return r, r
    _, l, h = rows[r // 2]
    return h ^ (r % 2), l ^ (r % 2)


@lru_cache(None)
def fact(r):
    assert r >= 2
    v = var(r)
    h, l = split(r, v)
    if r % 2:
        hh, ll = h ^ 1, l ^ 1
        raw = f"(opposite (e {v}) {number(r - 1)} {number(hh)} {number(ll)} {fact(r - 1)})"
        if flip(hh) == "refl" and flip(ll) == "refl":
            term = raw
        else:
            term = cat(
                raw,
                f"(sym (mux-eq (e {v}) {number(h)} {number(l)} (not {number(hh)}) (not {number(ll)}) {flip(hh)} {flip(ll)}))",
            )
    elif r // 2 < stop:
        raw = f"(p.2 {r // 2} omega omega)"
        if denote(h) == denote(l) == "refl":
            term = raw
        else:
            term = cat(
                raw,
                f"(mux-eq (e {v}) (f {h}) (f {l}) {number(h)} {number(l)} {denote(h)} {denote(l)})",
            )
    else:
        return "refl"
    return claim(
        f"fork-{r}", f"{number(r)} ≡ cond (e {v}) {number(h)} {number(l)}", term
    )


def at(r, v):
    return fact(r) if var(r) == v else f"(flat (e {v}) {number(r)})"


count = 0


@lru_cache(None)
def apply(x, h, l):
    global count
    if x == 0:
        return l, "refl"
    if x == 1:
        return h, "refl"
    if h == l:
        return h, f"(flat {number(x)} {number(h)})"
    if (h, l) == (1, 0):
        return x, f"(lit {number(x)})"
    if (h, l) == (0, 1):
        return x ^ 1, cat(flip(x), f"(neg-lit {number(x)})")
    v = min(var(x), var(h), var(l))
    a, b, c = split(x, v), split(h, v), split(l, v)
    rh, ph = apply(a[0], b[0], c[0])
    rl, pl = apply(a[1], b[1], c[1])
    r = row(v, rl, rh)
    args = [x, h, l, r, a[0], b[0], c[0], rh, a[1], b[1], c[1], rl]
    e = " ".join(map(number, args))
    body = f"mux (e {v}) {e}\n    {at(x, v)} {at(h, v)} {at(l, v)} {at(r, v)} {ph} {pl}"
    count += 1
    return r, claim(
        f"mux-{count}", f"{number(r)} ≡ cond {number(x)} {number(h)} {number(l)}", body
    )


@dataclass(frozen=True)
class Bit:
    r: int
    term: str
    why: str

    def __invert__(self):
        return invert(self)

    def __and__(self, y):
        return binary("and", self, y)

    def __or__(self, y):
        return binary("or", self, y)

    def __xor__(self, y):
        return binary("xor", self, y)

    def actual(self):
        assert self.r // 2 < stop
        return cat(denote(self.r), self.why)


invoked = 0


def expr(r, txt, why):
    global invoked
    invoked += 1
    i = invoked
    add(f"abbrev pub term-{i} : Env → Bool\nterm-{i} e = {txt}\n")
    term = f"(term-{i} e)"
    return Bit(r, term, claim(f"lift-{i}", f"{number(r)} ≡ {term}", why))


zero = Bit(0, "false", "refl")
one = Bit(1, "true", "refl")


@lru_cache(None)
def inputbit(v):
    r = row(v, 0, 1)
    return Bit(
        r,
        f"(e {v})",
        claim(
            f"input-{v}", f"{number(r)} ≡ e {v}", cat(fact(r), f"(sym (lit (e {v})))")
        ),
    )


@lru_cache(None)
def invert(a):
    return expr(
        a.r ^ 1,
        f"not {a.term}",
        cat(flip(a.r), "refl" if a.why == "refl" else f"(ap not {a.why})"),
    )


@lru_cache(None)
def binary(op, a, b):
    h, l = {"and": (b.r, 0), "or": (1, b.r), "xor": (b.r ^ 1, b.r)}[op]
    r, p = apply(a.r, h, l)
    if op == "xor" and flip(b.r) != "refl":
        p = cat(
            p,
            f"(mux-eq {number(a.r)} {number(h)} {number(l)} (not {number(b.r)}) {number(b.r)} {flip(b.r)} refl)",
        )
    t = {
        "and": f"{a.term} && {b.term}",
        "or": f"{a.term} || {b.term}",
        "xor": f"xor {a.term} {b.term}",
    }[op]
    return expr(
        r,
        t,
        f"use-{op} {number(r)} {number(a.r)} {number(b.r)} {a.term} {b.term} {p} {a.why} {b.why}",
    )


@lru_cache(None)
def choose(a, b, c):
    r, p = apply(a.r, b.r, c.r)
    return expr(
        r,
        f"cond {a.term} {b.term} {c.term}",
        f"use-mux {number(r)} {number(a.r)} {number(b.r)} {number(c.r)} {a.term} {b.term} {c.term} {p} {a.why} {b.why} {c.why}",
    )


def inp(k):
    return inputbit(
        (16 + 20 * (k % 8) + k // 8)
        if k < 32
        else ((k - 32) if k < 38 else 16 + 20 * (k - 38) + 4)
    )


def literal(n, x):
    return tuple(one if (x >> k) & 1 else zero for k in range(n))


def addbits(a, b, c):
    assert len(a) == len(b)
    out = []
    for x, y in zip(a, b):
        t = x ^ y
        out.append(t ^ c)
        c = (x & y) | (t & c)
    return tuple(out), c


def register(offset, n=8):
    return tuple(inp(k + offset) for k in range(n))


def emit(name="EngineTruth"):
    p = Path(f"proof/{name}.antt")
    p.write_text("\n".join([head, *proof]))
    print(
        "proofs",
        len(proof),
        "apply",
        count,
        "expressions",
        invoked,
        "extra nodes",
        len(rows) - stop,
        "bytes",
        p.stat().st_size,
    )


if __name__ == "__main__":
    ins = tuple(inp(k) for k in range(54))
    pc = ins[38:]
    nxt, _ = addbits(pc, literal(16, 0), one)
    assert [b.r for b in nxt] == views[173]["after"][38:]
    emit()
