"""Derive test coverage from the actual lists of guards and opcodes."""

from implied import *


def disjoin(qs):
    x = qs[0]
    nx = number(x)
    ex = f"(f {x})"
    px = "refl" if denote(x) == "refl" else f"(sym {denote(x)})"
    if len(qs) == 1:
        return x, ex, px
    y, ey, py = disjoin(qs[1:])
    z, p = apply(x, 1, y)
    return (
        z,
        f"({ex} || {ey})",
        f"(use-or {number(z)} {nx} {number(y)} {ex} {ey} {p} {px} {py})",
    )


def dispatch(use):
    by = {}
    for v in use:
        by.setdefault(v["op"], []).append(v)
    source[0] += """
from native.List use get_or
from Rattle.dragster.crate.proofs.EngineChoice use Result, Handles, choose-two, choose-three
from Rattle.dragster.crate.proofs.EngineLinkView use Computed
from Rattle.dragster.crate.proofs.EngineConstants use views
from Rattle.dragster.crate.proofs.EngineRoute use codes
"""
    for op, vs in sorted(by.items()):
        assert len(vs) == len([v for v in views if v["op"] == op])

        def branch(v, guarded):
            j = v["i"]
            e = (
                f"({j},omega,refl,proof-{j} cpu c t old f start code p"
                + (" g" if guarded else "")
                + ")"
            )
            return "(λ g. " + e + ")" if guarded else e

        if len(vs) == 1:
            assert vs[0]["care"] == 1
            term = branch(vs[0], False)
        else:
            qs = [v["care"] for v in vs]
            z, ey, py = disjoin(qs)
            assert z == 1
            key = f"covers-{op}"
            pf = claim(key, f"{ey} ≡ true", f"sym {py}")
            symbols.add(key)
            term = (
                "choose-"
                + {2: "two", 3: "three"}[len(vs)]
                + f" (Result {op} cpu c t f) "
                + " ".join(f"(f {q})" for q in qs)
                + "\n    "
                + pf
                + "\n    "
                + "\n    ".join(branch(v, True) for v in vs)
            )
        source.append(f"""pub byte-{op} : Handles {op}
byte-{op} cpu c t old f start code p =
  let e = operand cpu t old in
  {term}
""")
    if len(by) == 151:
        assert sorted(by) == sorted(opset)
        # The AnTT checker performs the actual membership and order checks.
        source.append(f"""pub computed : Computed views nodes
computed =
  let P = λ (i : ℕ). Handles (get_or codes i 0) in
  {more([f"byte-{op}" for op in sorted(by)])}
""")
