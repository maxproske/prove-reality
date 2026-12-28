"""Generate one StepView proof per semantic instruction path."""

from implied import *
from dispatch import dispatch
import operator

source[0] = (
    source[0]
    .replace(
        "◌+◌, ◌%◌",
        "◌+◌, ◌*◌, ◌^◌, ◌-◌, ◌/◌, ◌%◌, ◌&&◌, ◌||◌, eqb, leb, bit_xor, bit_or, bit_and",
    )
    .replace("One use n8", "One use xor, n8")
    .replace(
        "Step use ahead, exec", "Step use low, high, word, stack, target, ahead, exec"
    )
    .replace("initial, before", "initial, before, octet")
    .replace("take, accept", "take, send, accept")
)
source[0] += """
from Rattle.cpu.specs.Ops use alu, b2n, bit, status, taken
from Rattle.dragster.crate.proofs.EngineSum use blend, acc-plus, acc-minus
from Rattle.dragster.crate.proofs.EngineDigits use dec-add, dec-sub
from Rattle.dragster.crate.proofs.EngineArithmetic use inv
from Rattle.dragster.crate.proofs.EngineTurns use branch-address, branch-page, turn, turn-done, same
from Rattle.dragster.crate.proofs.EngineBranch use sign-extend
from Rattle.dragster.crate.proofs.EngineStack use pushed, pushed-eq, page-one, within, low-next
from Rattle.dragster.crate.proofs.EngineIndexed use cross, crosses, read-end, indexed-done, resolve
from Rattle.dragster.crate.proofs.EngineArithmetic use ripple
from Rattle.dragster.crate.proofs.EngineShift use left, right
from Rattle.dragster.crate.proofs.EngineSplit use join, n16-mod256, n16-div256
from Rattle.dragster.crate.proofs.EngineCompute use
  read-bits, combine, page-zero, plus-byte, plus-word, and-byte, or-byte, xor-byte,
  pick-bit, difference, shift-up, shift-down, up, down
from Rattle.dragster.crate.proofs.EngineByte use n8-eqb-zero
"""


def inputoctet(j):
    return tuple(inputbit(16 + 20 * k + 5 + j) for k in range(8))


def bits_arg(a, i="i"):
    return f"({a.name} {i})"


def page(a):
    return Word(
        a.bits + literal(8, 0),
        f"(join {a.name} clear)",
        a.value,
        f"(page-zero {a.name} {a.value} {a.why})",
    )


def use2(name, a, b):
    return f"({name} {a.name} {b.name} {a.value} {b.value} {a.why} {b.why})"


def pair(a, b):
    return Word(
        a.bits + b.bits,
        f"(join {a.name} {b.name})",
        f"(word {a.value} {b.value})",
        use2("combine", a, b),
    )


def plus(a, b):
    bits, _ = addbits(a.bits, b.bits, zero)
    return Word(
        bits,
        f"(total {a.name} {b.name} false)",
        f"(({a.value} + {b.value}) % 256)",
        use2("plus-byte", a, b),
    )


def plus16(a, b):
    bits, _ = addbits(a.bits, b.bits, zero)
    return Word(
        bits,
        f"(total {a.name} {b.name} false)",
        f"(({a.value} + {b.value}) % 65536)",
        use2("plus-word", a, b),
    )


def low(a):
    return Word(
        a.bits[:8],
        a.name,
        f"(low {a.value})",
        f"(sym (n16-mod256 {a.name}) ∙ ap low {a.why})",
    )


def high(a):
    return Word(
        a.bits[8:],
        f"(λ (i : ℕ). {a.name} (8 + i))",
        f"(high {a.value})",
        f"(sym (n16-div256 {a.name}) ∙ ap high {a.why})",
    )


def logic(k, a, b):
    g, con, name = {
        "And": (operator.and_, "&&", "and"),
        "Ora": (operator.or_, "||", "or"),
        "Eor": (operator.xor, "xor", "xor"),
    }[k]
    bits = tuple(g(x, y) for x, y in zip(a.bits, b.bits))
    term = (
        f"xor {bits_arg(a)} {bits_arg(b)}"
        if k == "Eor"
        else f"{bits_arg(a)} {con} {bits_arg(b)}"
    )
    return Word(
        bits,
        f"(λ (i : ℕ). {term})",
        f"(bit_{name} {a.value} {b.value})",
        use2(name + "-byte", a, b),
    )


def bit(a, k):
    return Flag(a.bits[k], f"(pick-bit {a.name} {a.value} {k} omega {a.why})")


def flag(k):
    return Flag(inp(32 + k), f"h.{4 + k}")


def compare(a, b):
    out, carry = addbits(a.bits, tuple(~x for x in b.bits), one)
    term = use2("difference", a, b)
    name = f"(total {a.name} (λ (i : ℕ). not {bits_arg(b)}) true)"
    r = Word(out, name, f"(({a.value} + 256 - {b.value}) % 256)", f"{term}.0")
    z, n = flags(r)
    return (
        Flag(carry, f"{term}.1"),
        Flag(z.b, f"(sym (n8-eqb-zero {name}) ∙ {term}.2)"),
        n,
    )


def shift(k, x):
    if k in ("Inc", "Dec"):
        return incr(x, k == "Dec"), flag(0)
    rot = k in ("Rol", "Ror")
    up = k in ("Asl", "Rol")
    c = inp(32) if rot else zero
    n = "(initial e 32)" if rot else "false"
    if up:
        val = (
            f"(({x.value} * 2 + b2n c.carry) % 256)"
            if rot
            else f"({x.value} * 2 % 256)"
        )
        why = (
            f"(shift-up {x.name} {x.value} {n} c.carry {x.why} h.4)"
            if rot
            else f"(up {x.name} {x.value} {x.why})"
        )
        return Word((c,) + x.bits[:-1], f"(left {x.name} {n})", val, why), flags(x)[1]
    val = f"({x.value} / 2 + b2n c.carry * 128)" if rot else f"({x.value} / 2)"
    why = (
        f"(shift-down {x.name} {x.value} {n} c.carry {x.why} h.4)"
        if rot
        else f"(down {x.name} {x.value} {x.why})"
    )
    return Word(x.bits[1:] + (c,), f"(right {x.name} {n})", val, why), bit(x, 0)


def const(n, w=8):
    return Word(literal(w, n), f"(λ (i : ℕ). bit (2 ^ i) {n})", str(n), "refl")


def atstack(delta=0):
    s = reg(3)
    if delta:
        return pair(plus(s, const(delta)), const(1))
    a = pair(s, const(1))
    return Word(
        a.bits, a.name, "(stack c.s)", chain(a.why, f"(page-one {s.name} c.s h.3)")
    )


def pushed():
    return Word(
        (inp(32), inp(33), inp(34), inp(35), one, one, inp(36), inp(37)),
        "(pushed (initial e))",
        "(status c)",
        "(pushed-eq (initial e) c h)",
    )


def wrapnext(a):
    s = incr(low(a))
    return Word(
        s.bits,
        s.name,
        f"(({a.value} + 1) % 256)",
        chain(s.why, f"(low-next {a.value})"),
    )


def limit(a):
    return f"(within {a.name} {a.value} {a.why})"


class PathProof:
    def __init__(self, v):
        self.v = v
        self.j = v["i"]
        self.op = v["op"]
        self.ins = opset[self.op]
        self.regs = [reg(i) for i in range(4)]
        self.fl = [flag(i) for i in range(6)]
        self.cycle = 1
        self.code = []
        self.care = "p.1"
        self.end = ""
        self.guard = ""
        self.param = ""
        self.actual = None

    def access(self, a, d=None):
        i = self.cycle
        self.cycle += 1
        expected = (
            [b.r for b in a.bits[:13]],
            int(d is not None),
            [b.r for b in d.bits] if d else [],
        )
        assert expected == self.v["cyc"][i - 1], (
            self.j,
            self.ins,
            i,
            expected,
            self.v["cyc"][i - 1],
        )
        if d is not None:
            reading = f"let z{i + 1} = m.after_write z{i} {a.value} {d.value} in"
            event = f"send v f cpu t c.pc {i - 1} z{i} {a.value} {d.value} bus{i} refl {a.addr()} {d.prove()}"
        else:
            reading = f"let z{i + 1} = m.after_read z{i} {a.value} in"
            event = f"take v f cpu t c.pc {i - 1} z{i} {a.value} bus{i} refl {a.addr()}"
        self.code.extend([f"let bus{i + 1} = {event} in", reading])
        if d is None:
            return Word(
                inputoctet(i),
                f"(octet e {i})",
                f"(m.value z{i} 0)",
                f"(read-bits cpu t old z{i} {i} omega omega omega)",
            )

    def addressing(self, mode, wr):
        a = self.access(pc(1))
        if mode == "Zp":
            return page(a), 2
        if mode in ("ZpX", "ZpY", "IndX"):
            self.access(page(a))
            at = plus(a, reg(2 if mode == "ZpY" else 1))
            if mode != "IndX":
                return page(at), 2
            l = self.access(page(at))
            h = self.access(page(incr(at)))
            return pair(l, h), 2
        if mode == "Abs":
            return pair(a, self.access(pc(2))), 3
        if mode in ("AbsX", "AbsY", "IndY"):
            if mode == "IndY":
                l = self.access(page(a))
                h = self.access(page(incr(a)))
                n = 2
            else:
                l = a
                h = self.access(pc(2))
                n = 3
            base = pair(l, h)
            idx = reg(1 if mode == "AbsX" else 2)
            target = plus16(base, page(idx))
            extra = wr or len(self.v["cyc"]) == self.cycle + 1
            if not wr:
                _, carry = addbits(l.bits, idx.bits, zero)
                guard = carry if extra else ~carry
                assert guard.r == self.v["care"], (self.j, guard.r, self.v["care"])
                self.guard = f"f case-{self.j}.q ≡ true → "
                self.param = " g"
                self.care = "g"
                args = f"{self.ins[1]} {n} z{self.cycle} {base.value} {idx.value} {str(extra).lower()}"
                same = f"(cross {l.name} {h.name} {idx.name} {l.value} {h.value} {idx.value} {l.why} {h.why} {idx.why})"
                eq = f"(resolve {str(extra).lower()} (ripple {l.name} {idx.name} false 8) (f v.q) (crosses {base.value} {idx.value}) {guard.actual()} {same} g)"
                self.actual = f"read-end cpu c {args}"
                self.end = f"indexed-done v f cpu t c {args} {eq}\n      "
                collect(self.end)
            if extra:
                self.access(pair(low(target), high(base)))
            return target, n
        raise ValueError(mode)

    def arithmetic(self, k, v):
        sub = k == "Sbc"
        a = reg(0)
        b = tuple(~x for x in v.bits) if sub else v.bits
        d = inp(35)
        ci = inp(32)
        binary, bcarry = addbits(a.bits, b, ci)

        def digit(x, y, c):
            u, t = addbits(x, y, c)
            if not sub:
                t = t | (u[3] & (u[2] | u[1]))
            r, _ = addbits(u, literal(4, 10 if sub else 6), zero)
            return (
                tuple(
                    choose(t, orig, fix) if sub else choose(t, fix, orig)
                    for orig, fix in zip(u, r)
                ),
                t,
                u[3],
            )

        lo, t, _ = digit(a.bits[:4], b[:4], ci)
        hi, decCarry, decSign = digit(a.bits[4:], b[4:], t)
        out = tuple(choose(d, x, y) for x, y in zip(lo + hi, binary))

        def overflow(n):
            return (~(a.bits[7] ^ b[7])) & (n ^ a.bits[7])

        n = binary[7]
        if sub:
            decSign = n
            decCarry = bcarry
        z = one
        for r in reversed(binary):
            z = (~r) & z
        proof = "acc-minus" if sub else "acc-plus"
        self.code.append(
            f"let u = {proof} {a.name} {v.name} (initial e 32) (initial e 35) c {v.value} h.0 {v.why} h.4 h.7 in"
        )
        spec = f"(alu {k} c {v.value})"
        name = (
            f"(blend (initial e 35) (dec-{'sub' if sub else 'add'} {a.name} {v.name} (initial e 32)) (total {a.name} "
            + (f"(inv {v.name})" if sub else v.name)
            + " (initial e 32)))"
        )
        self.regs[0] = Word(out, name, spec + ".a", "u.0")
        for i, field in enumerate(("x", "y", "s"), 1):
            r = self.regs[i]
            self.regs[i] = Word(
                r.bits, r.name, spec + "." + field, chain(r.why, f"u.{i + 4}")
            )
        for i, bit0 in enumerate(
            (
                choose(d, decCarry, bcarry),
                z,
                choose(d, overflow(decSign), overflow(n)),
                choose(d, decSign, n),
            )
        ):
            self.fl[(0, 1, 4, 5)[i]] = Flag(bit0, "u." + str(i + 1))
        for i in (2, 3):
            self.fl[i] = Flag(inp(32 + i), chain(f"h.{i + 4}", f"u.{i + 6}"))

    def readop(self, k, v):
        r, s = self.regs, self.fl
        if k in ("Adc", "Sbc"):
            self.arithmetic(k, v)
        elif k in ("Lda", "Ldx", "Ldy"):
            dest = "axy".index(k[-1])
            r[dest] = v
            s[1], s[5] = flags(v)
        elif k in ("Ora", "And", "Eor"):
            r[0] = logic(k, r[0], v)
            s[1], s[5] = flags(r[0])
        elif k in ("Cpx", "Cpy", "Cmp"):
            s[0], s[1], s[5] = compare(r[{"Cmp": 0, "Cpx": 1, "Cpy": 2}[k]], v)
        elif k == "Bit":
            s[1] = flags(logic("And", r[0], v))[0]
            s[4] = bit(v, 6)
            s[5] = bit(v, 7)
        else:
            raise ValueError(k)

    def branch(self, k):
        d = self.access(pc(1))
        p = pc(2)
        j = {
            "Bcc": 0,
            "Bcs": 0,
            "Bne": 1,
            "Beq": 1,
            "Bvc": 4,
            "Bvs": 4,
            "Bpl": 5,
            "Bmi": 5,
        }[k]
        y = inp(32 + j)
        yn = f"(initial e {32 + j})"
        yg = f"h.{4 + j}"
        if k in ("Bcc", "Bne", "Bvc", "Bpl"):
            y = ~y
            yn = f"(not {yn})"
            yg = f"(ap not {yg})"
        go = len(self.v["cyc"]) > 1
        page = len(self.v["cyc"]) == 2
        bits, _ = addbits(p.bits, d.bits + (d.bits[7],) * 8, zero)
        to = Word(
            bits,
            f"(total {p.name} (sign-extend {d.name}) false)",
            f"(target {p.value} {d.value})",
            use2("branch-address", p, d),
        )
        _, carry = addbits(p.bits[:8], d.bits, zero)
        same = ~(d.bits[7] ^ carry)
        guard = (y & (same if page else ~same)) if go else ~y
        assert guard.r == self.v["care"], (self.ins, guard.r, self.v["care"])
        self.guard = f"f case-{self.j}.q ≡ true → "
        self.param = " g"
        self.care = "g"
        if go:
            self.access(p)
            if not page:
                self.access(pair(low(to), high(p)))
        args = f"z2 {p.value} {d.value} {str(go).lower()} {str(page).lower()}"
        self.actual = f"turn cpu c {args}"
        self.end = f"turn-done v f cpu t c {args} {yn} (same {p.name} {d.name}) (taken {k} c) {guard.actual()} {yg} {use2('branch-page', p, d)} g\n      "
        collect(self.end)
        self.finish(to if go else p, limit(to if go else p))

    def control(self, k):
        a = self.access(pc(1))
        nextpc = pc(1)
        if k in ("Pha", "Php"):
            self.access(atstack(), reg(0) if k == "Pha" else pushed())
            self.regs[3] = plus(reg(3), const(255))
        elif k in ("Pla", "Plp", "Rti", "Rts"):
            self.access(atstack())
            j = 0
            if k != "Rts":
                j += 1
                p = self.access(atstack(j))
                if k == "Pla":
                    self.readop("Lda", p)
                else:
                    self.fl = [bit(p, b) for b in [0, 1, 2, 3, 6, 7]]
            if k in ("Rti", "Rts"):
                l = self.access(atstack(j + 1))
                h = self.access(atstack(j + 2))
                j += 2
                nextpc = pair(l, h)
                if k == "Rts":
                    self.access(nextpc)
                    nextpc = pc_after(nextpc)
            self.regs[3] = plus(reg(3), const(j))
        elif k in ("Jmp", "JmpInd"):
            nextpc = pair(a, self.access(pc(2)))
            if k == "JmpInd":
                l = self.access(nextpc)
                h = self.access(pair(wrapnext(nextpc), high(nextpc)))
                nextpc = pair(l, h)
        elif k in ("Jsr", "Brk"):
            if k == "Jsr":
                self.access(atstack())
            self.access(atstack(), high(pc(2)))
            self.access(atstack(255), low(pc(2)))
            if k == "Brk":
                self.access(atstack(254), pushed())
                self.regs[3] = plus(reg(3), const(253))
                self.fl[2] = Flag(one, "refl")
                nextpc = pair(
                    self.access(const(65534, 16)), self.access(const(65535, 16))
                )
            else:
                self.regs[3] = plus(reg(3), const(254))
                nextpc = pair(a, self.access(pc(2)))
        else:
            raise ValueError(k)
        self.finish(nextpc, limit(nextpc))

    def generate(self):
        c = self.ins[0]
        k = self.ins[1] if len(self.ins) > 1 else None
        if c == "Branch":
            return self.branch(k)
        if c == "ReadImm":
            self.readop(k, self.access(pc(1)))
            n = 2
        elif c == "ModifyA":
            self.access(pc(1))
            n = 1
            self.regs[0], self.fl[0] = shift(k, self.regs[0])
            self.fl[1], self.fl[5] = flags(self.regs[0])
        elif c in ("ReadMem", "Store", "ModifyMem"):
            a, n = self.addressing(self.ins[2], c != "ReadMem")
            if c == "ReadMem":
                self.readop(k, self.access(a))
            elif c == "Store":
                self.access(a, reg({"RegA": 0, "RegX": 1, "RegY": 2}[k]))
            else:
                v = self.access(a)
                self.access(a, v)
                changed, self.fl[0] = shift(k, v)
                self.fl[1], self.fl[5] = flags(changed)
                self.access(a, changed)
        else:
            return self.control(c)
        self.finish(pc(n), f"(bounded c.pc {n})")

    def finish(self, nextpc, limit):
        v = self.v
        j = self.j
        op = self.op
        ins = " ".join(self.ins)
        assert len(v["cyc"]) + 1 == self.cycle
        assert v["next"] == [b.r for b in nextpc.bits[:13]], (
            j,
            ins,
            v["next"],
            nextpc.bits[:3],
        )
        result = self.regs + self.fl + [pc_after(nextpc)]
        assert v["after"] == refs(result), (
            j,
            ins,
            [
                (i, a, b)
                for i, (a, b) in enumerate(zip(v["after"], refs(result)))
                if a != b
            ][:12],
        )
        if self.care == "p.1":
            assert v["care"] == 1
        answer = ",\n      ".join(x.prove() for x in result)
        code = "\n  ".join(self.code)
        addr = nextpc.addr()
        collect(answer)
        collect(code)
        collect(self.care)
        actual = self.actual or f"exec m ({ins}) c z1"
        source.append(f"""pub proof-{j} : (cpu : Pads) (c : Cpu) (t : ℕ) (old f : Env) →
  state (initial old) ≡ c → {op} ≡ (port cpu instant).value (t,[]) c.pc →
  Values nodes (operand cpu t old) f → {self.guard}StepView case-{j} f cpu c t
proof-{j} cpu c t old f start opcode p{self.param} =
  let e = operand cpu t old in let h = before cpu t old c start in
  let v = case-{j} in let m = port cpu instant in let z1 = fetch cpu t c.pc in
  let bus1 = fetched v f cpu t c.pc in
  {code}
  let actual = {actual} in
  let out = λ (k : ℕ). f (regs v.after k) in
  let seen : Seen out actual.cpu =
    ({answer}) in
  accept v f cpu t c ({ins}) (ap decode (sym opcode) ∙ refl) {self.care}
    ({self.end}(bus{self.cycle},{addr},state-of out actual.cpu seen {limit}))
""")


def runpaths():
    for view in views:
        if opset[view["op"]][0] == "OneByte":
            implied(view)
        else:
            PathProof(view).generate()
    dispatch(views)
    write([view["i"] for view in views], "EngineCalculated")


if __name__ == "__main__":
    runpaths()
