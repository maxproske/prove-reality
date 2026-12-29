"""Instruction-path proof generator, using the CPU's actual table and step."""

from emit import *
from functools import cache
from pathlib import Path

base = Path("clone/cpu/specs/Decode.antt").read_text()
opset = {
    int(h, 16): ins.split()
    for h, ins in re.findall(r"\((0x[0-9A-Fa-f]+),\s*([A-Za-z ]+)\)", base)
}
assert len(opset) == 151 and sorted(opset) == sorted(set(c["op"] for c in views))
source = [
    """-- The only input to the step is the documented opcode and the current CPU.
from RattleGenerated.Prelude use
  Bool, List, [], ◌∷◌, true, false, Some, cond, not, refl, ℕ,
  ◌+◌, ◌%◌, ◌≡◌, ◌<◌
from std.Path use sym, ap, ◌∙◌
from Rattle.engine.specs use Env
"""
    + base[base.index("from Rattle.cpu.types use") : base.index("abbrev pub table")]
    + """
from Rattle.cpu.types use Cpu
from Rattle.cpu.specs.Decode use decode
from Rattle.cpu.specs.Step use ahead, exec
from Rattle.dragster.crate.proofs.Processor use Pads, port
from Rattle.dragster.crate.proofs.FetchCycle use instant
from Rattle.dragster.crate.proofs.EngineOne use n8, n13, n16, n8-same, n13-same, n16-same, low13, more, none, Seen
from Rattle.dragster.crate.proofs.EngineArithmetic use total
from Rattle.dragster.crate.proofs.EngineState use state, state-of
from Rattle.dragster.crate.proofs.EngineSeed use operand
from Rattle.dragster.crate.proofs.EngineOperands use initial, before
from Rattle.dragster.crate.proofs.EngineView use number, data8, Values
from Rattle.dragster.crate.proofs.EngineLinkView use StepView
from Rattle.dragster.crate.proofs.EngineLift use regs
from Rattle.dragster.crate.proofs.EngineStepView use fetch, fetched, take, accept
from Rattle.dragster.crate.proofs.EngineWord use clear, full, advance, advance-one, increment, decrement, bounded, is-zero, is-negative
"""
]
symbols = set()


def collect(text):
    for m in re.findall(r"\b(?:lift|input|fork)-\d+", text):
        symbols.add(m)


def chain(*p):
    p = [x for x in p if x != "refl"]
    if len(p) == 1:
        return p[0]
    if not p:
        return "refl"
    return "(" + " ∙ ".join(p) + ")"


@dataclass(frozen=True)
class Flag:
    b: Bit
    why: str

    def prove(self):
        return chain(self.b.actual(), self.why)


@dataclass(frozen=True)
class Word:
    bits: tuple
    name: str
    value: str
    why: str

    def addr(self):
        return chain(
            encoded(self, 13),
            f"(sym (low13 {self.name}))",
            "refl" if self.why == "refl" else f"(ap (λ x. x % 8192) {self.why})",
        )

    def prove(self):
        return chain(encoded(self, len(self.bits)), self.why)


def reg(k):
    off = [0, 8, 16, 24, 38][k]
    fld = ["c.a", "c.x", "c.y", "c.s", "(ahead c.pc 1)"][k]
    name = "(initial e)" if not k else f"(λ (b : ℕ). initial e ({off} + b))"
    return Word(
        register(off, 16 if k == 4 else 8), name, fld, "h." + str(k if k < 4 else 10)
    )


def incr(a, sub=False):
    if sub:
        bits, _ = addbits(a.bits, literal(8, 255), zero)
        return Word(
            bits,
            f"(total {a.name} full false)",
            f"(({a.value} + 255) % 256)",
            f"(decrement {a.name} {a.value} {a.why})",
        )
    bits, _ = addbits(a.bits, literal(8, 0), one)
    return Word(
        bits,
        f"(total {a.name} clear true)",
        f"(({a.value} + 1) % 256)",
        f"(increment {a.name} {a.value} {a.why})",
    )


@cache
def pc(n):
    if n == 1:
        return reg(4)
    a = pc(n - 1)
    bits, _ = addbits(a.bits, literal(16, 0), one)
    return Word(
        bits,
        f"(total {a.name} clear true)",
        f"(ahead c.pc {n})",
        f"(advance {a.name} c.pc {n - 1} {a.why})",
    )


def pc_after(a):
    bits, _ = addbits(a.bits, literal(16, 0), one)
    return Word(
        bits,
        f"(total {a.name} clear true)",
        f"(ahead {a.value} 1)",
        f"(advance-one {a.name} {a.value} {a.why})",
    )


def flags(a):
    z = one
    for b in reversed(a.bits):
        z = (~b) & z
    return Flag(z, f"(is-zero {a.name} {a.value} {a.why})"), Flag(
        a.bits[7], f"(is-negative {a.name} {a.value} {a.why})"
    )


def vec(refs):
    return "(" + " ∷ ".join([*(str(x) for x in refs), "[]"]) + ")"


def more(ps):
    return (
        "".join(f"(more P {j} " for j in reversed(range(len(ps))))
        + "(none P)"
        + "".join(f"\n      {p})" for p in ps)
    )


def encoded(a, width):
    return encode(a.bits[:width], a.name)


@cache
def encode(bits, name):
    n = len(bits)
    assert n in [8, 13, 16]
    idx = encode.cache_info().misses
    key = f"word-{idx}"
    refs = vec(x.r for x in bits)
    at = f"(λ k. f (regs {refs} k))"
    path = more([x.actual() for x in bits])
    collect(path)
    source.append(f"""pub {key} : (e f : Env) → Values nodes e f →
  n{n} {at} ≡ n{n} {name}
{key} e f p =
  let P : ℕ → Type 0 = λ k. f (regs {refs} k) ≡ {name} k in
  n{n}-same {at} {name}
    {path}
""")
    return f"({key} e f p)"


def implied(c):
    op = c["op"]
    cl, kind = opset[op]
    assert cl == "OneByte"
    regs = [reg(i) for i in range(4)]
    fl = [Flag(inp(32 + i), f"h.{4 + i}") for i in range(6)]
    if kind in ("Clc", "Sec", "Cli", "Sei", "Cld", "Sed", "Clv"):
        k = {"c": 0, "i": 2, "d": 3, "v": 4}[kind[-1]]
        fl[k] = Flag(one if kind[0] == "S" else zero, "refl")
    elif kind != "Nop":
        dst = "axys".index(kind[-1])
        if kind[0] == "T":
            a = regs["axys".index(kind[1])]
        else:
            a = incr(regs[dst], kind[0] == "D")
        regs[dst] = a
        if kind != "Txs":
            fl[1], fl[5] = flags(a)
    result = regs + fl + [pc_after(pc(1))]
    oneop(c, result)


def refs(result):
    return [b.r for obj in result for b in (obj.bits if type(obj) == Word else [obj.b])]


def oneop(c, result):
    j = c["i"]
    op = c["op"]
    ins = " ".join(opset[op])
    a = pc(1)
    assert c["cyc"] == [([b.r for b in a.bits[:13]], 0, [])]
    assert c["care"] == 1 and c["next"] == [b.r for b in a.bits[:13]]
    assert c["after"] == refs(result), (op, c["after"], refs(result))
    answer = ",\n      ".join(x.prove() for x in result)
    collect(answer)
    addr = a.addr()
    source.append(f"""pub proof-{j} : (cpu : Pads) (c : Cpu) (t : ℕ) (old f : Env) →
  state (initial old) ≡ c → {op} ≡ (port cpu instant).value (t,[]) c.pc →
  Values nodes (operand cpu t old) f → StepView case-{j} f cpu c t
proof-{j} cpu c t old f start opcode p =
  let e = operand cpu t old in let h = before cpu t old c start in
  let v = case-{j} in let m = port cpu instant in let z = fetch cpu t c.pc in
  let actual = exec m ({ins}) c z in
  let out = λ (k : ℕ). f (regs v.after k) in
  let seen : Seen out actual.cpu =
    ({answer}) in
  let addr : number f v.next ≡ ahead c.pc 1 % 8192 = {addr} in
  accept v f cpu t c ({ins}) (ap decode (sym opcode) ∙ refl) p.1
    (take v f cpu t c.pc 0 z (ahead c.pc 1) (fetched v f cpu t c.pc) refl addr,
     addr,state-of out actual.cpu seen (bounded c.pc 1))
""")


def write(js, name="EngineImplied"):
    emit()
    imports = (
        "from Rattle.dragster.crate.proofs.EngineConstants use nodes, "
        + ", ".join(f"case-{i}" for i in js)
        + "\n"
    )
    imports += (
        "from Rattle.dragster.crate.proofs.EngineTruth use "
        + ", ".join(sorted(symbols))
        + "\n"
    )
    Path(f"proof/{name}.antt").write_text("\n".join([source[0], imports, *source[1:]]))
    print("instructions", len(js), "words", encode.cache_info().misses, "result", name)


if __name__ == "__main__":
    import sys

    filtered = {int(x, 0) for x in sys.argv[1:]}
    use = [
        v
        for v in views
        if opset[v["op"]][0] == "OneByte" and (not filtered or v["op"] in filtered)
    ]
    for c in use:
        implied(c)
    write([c["i"] for c in use])
