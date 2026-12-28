"""Reify common rows and CPU views. No Rust or Python code is trusted by the proof."""

from pathlib import Path
from canonical import compile_cases
from textwrap import wrap
import hashlib, sys

if not __debug__:
    raise SystemExit("Assertions required")
nodes, ids, views = compile_cases("all.txt")
assert len(nodes) == 6060 and len(views) == 190


def slab(v):
    xs = [v["op"], len(v["cyc"]) + 1, v["care"], *v["next"], *v["after"]]
    assert len(xs) == 70
    for a, w, d in v["cyc"]:
        assert len(a) == 13 and len(d) == 8 * w
        xs.extend((int(w), *a, *(d if w else [0] * 8)))
    assert len(xs) <= 202
    return xs + [0] * (202 - len(xs))


slots = list(map(slab, views))


def antt(name, out, elty, decode, expected, xs, by):
    parts = []
    for start in range(0, len(xs), by):
        chunk = xs[start : start + by]
        stem = f"{name}-{start}"
        items = ["[ " + ", ".join(map(str, row)) + " ]" for row in chunk]
        out.append(
            f"abbrev pub {stem} : List (List ℕ)\n{stem} =\n  "
            + " ∷\n  ".join(items)
            + " ∷ []\n"
        )
        out.append(
            f"pub {stem}-bound : Block {decode} {expected} {stem} {start}\n{stem}-bound =\n  let P : ℕ → Type 0 = λ i. {decode} (get_or {stem} i []) ≡ {expected} ({start} + i) in"
        )
        expr = "none P"
        for i in range(len(chunk)):
            expr = "more P " + str(i) + " (" + expr + ") refl"
        out.append(
            "  "
            + "\n  ".join(
                wrap(expr, 115, break_long_words=False, break_on_hyphens=False)
            )
            + "\n"
        )
        parts.append((start, stem))

    def join(parts):
        if len(parts) == 1:
            return parts[0]
        i = len(parts) // 2
        start, l = join(parts[:i])
        rstart, r = join(parts[i:])
        s = f"{name}-span-{start}-{parts[-1][0]}"
        out.append(f"abbrev pub {s} : List (List ℕ)\n{s} = {l} ++ {r}\n")
        out.append(
            f"pub {s}-bound : Block {decode} {expected} {s} {start}\n{s}-bound = combine {decode} {expected} {l} {r} {start} {l}-bound {r}-bound\n"
        )
        return start, s

    _, root = join(parts)
    out.append(f"abbrev pub {name} : List (List ℕ)\n{name} = {root}\n")
    out.append(
        f"pub {name}-bound : (i : ℕ) → i < {len(xs)} → {decode} (get_or {name} i []) ≡ {expected} i\n{name}-bound = indexed {decode} {expected} {name} {root}-bound\n"
    )


head = """-- Generated from canonical.py. Kernel-checked equality for each packed entry.
from RattleGenerated.Prelude use List, [], ◌∷◌, ◌++◌, ℕ, ◌≡◌, ◌+◌, ◌<◌, refl
from native.List use get_or
from Rattle.dragster.crate.proofs.EngineOne use none, more
from Rattle.dragster.crate.proofs.EngineConstants use nodes, views
from Rattle.dragster.crate.proofs.EnginePacking use Block, combine, indexed, triple, summary
"""
for mod, name, decode, expected, rows, by in [
    ("EngineTriples", "triples", "triple", "nodes", nodes, 32),
    ("EnginePages", "pages", "summary", "views", slots, 16),
]:
    out = [head]
    antt(name, out, None, decode, expected, rows, by)
    Path("proof", mod + ".antt").write_text("\n".join(out))
    print(mod, len(rows), hashlib.sha256("\n".join(out).encode()).hexdigest())
