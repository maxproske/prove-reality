"""Balanced lookups keep replay of references logarithmic in table size."""

from pathlib import Path
from canonical import compile_cases
from textwrap import wrap

rows, indices, views = compile_cases("all.txt")
assert len(rows) == 6060 and len(views) == 190
out = [
    """-- Generated from the selected rows of the checked instruction paths.
from Prim.Native.Nat use zero, suc
from RattleGenerated.Prelude use Bool, List, [], ◌∷◌, true, false, cond, ℕ, ltb
from native.List use get_or
from Rattle.engine.types use Node
from Rattle.dragster.crate.proofs.EngineOne use nd
from Rattle.dragster.crate.proofs.EngineView use View

abbrev pub Line : Type 0
Line = Bool × List ℕ × List ℕ

abbrev pub at-line : List Line → ℕ → Line
at-line xs zero = (false,[],[])
at-line xs (suc k) = get_or xs k (false,[],[])

abbrev pub vue : ℕ → ℕ → ℕ → List ℕ → List ℕ → List Line → View
vue byte n q next after xs = record {
  byte = byte; n = n; q = q; next = next; after = after;
  wr = λ i. (at-line xs i).0; a = λ i. (at-line xs i).1;
  d = λ i. (at-line xs i).2 }
"""
]


def seq(x):
    return "(" + " ∷ ".join([*map(str, x), "[]"]) + ")"


def write(name, typ, expr):
    out.append(
        f"abbrev pub {name} : {typ}\n{name} =\n  "
        + "\n  ".join(wrap(expr, 110, break_long_words=False, break_on_hyphens=False))
        + "\n"
    )


def table(name, typ, xs, block):
    def tree(els):
        if len(els) == 1:
            return els[0][1]
        mid = len(els) // 2
        return f"cond (ltb i {els[mid][0]}) ({tree(els[:mid])}) ({tree(els[mid:])})"

    parts = []
    for start in range(0, len(xs), block):
        nm = f"{name}-{start}"
        write(
            nm,
            "ℕ → " + typ,
            "λ i. " + tree(list(enumerate(xs[start : start + block], start))),
        )
        parts.append((start, f"{nm} i"))
    write(name, "ℕ → " + typ, "λ i. " + tree(parts))


table("nodes", "Node", [f"nd {v} {l} {h}" for v, l, h in rows], 32)
for v in views:
    ev = [f"({'true' if w else 'false'},{seq(a)},{seq(d)})" for a, w, d in v["cyc"]]
    write(
        f"case-{v['i']}",
        "View",
        f"vue {v['op']} {len(ev) + 1} {v['care']} {seq(v['next'])} {seq(v['after'])} {seq(ev)}",
    )
table("views", "View", [f"case-{i}" for i in range(len(views))], 16)
Path("proof/EngineConstants.antt").write_text("\n".join(out))
