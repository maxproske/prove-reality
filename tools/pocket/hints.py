"""Propose proof cuts for this diagnostic. These guesses have no authority.

Use the emitter's instruction subset to predict the registers, RAM and
elapsed cycles at the cuts. AnTT re-executes every instruction from ROM
with cpu/specs/Step.antt. A wrong guess breaks a reflexivity proof.
"""

from dataclasses import dataclass

from build import BRANCH, IMPLIED, MODES, ORIGIN


@dataclass(frozen=True)
class Mark:
    count: int
    ticks: int
    pc: int
    registers: tuple
    flags: tuple
    ram: bytes


def cuts(image, names):
    stop = names["report"]
    watch = {names[k] for k in ("complete", "tally", "witness", "report")}
    implied = {v: k for k, v in IMPLIED.items()}
    branch = {v: k for k, v in BRANCH.items()}
    forms = {v: (op, i) for op, modes in MODES.items()
             for i, v in enumerate(modes) if v is not None}

    ram = bytearray(128)
    pc = ORIGIN
    a = x = y = sp = ticks = 0
    carry = zero = irq = decimal = overflow = negative = False

    def flags(value):
        nonlocal zero, negative
        value &= 255
        zero, negative = value == 0, value >= 128
        return value

    def read(addr):
        if ORIGIN <= addr < 65536:
            return image[addr - ORIGIN]
        if 128 <= addr < 256:
            return ram[addr - 128]
        raise ValueError(f"unexpected read {addr:04x}")

    def write(addr, value):
        if 128 <= addr < 256:
            ram[addr - 128] = value
        elif not 0 <= addr <= 0x29:
            raise ValueError(f"unexpected write {addr:04x}")

    for count in range(1000000):
        if pc in watch:
            yield Mark(count, ticks, pc, (a, x, y, sp),
                       (carry, zero, irq, decimal, overflow, negative), bytes(ram))
            if pc == stop:
                return
        opcode = read(pc)
        pc += 1
        if opcode in implied:
            ticks += 2
            op = implied[opcode]
            if op == "sei":
                irq = True
            elif op == "cld":
                decimal = False
            elif op == "txs":
                sp = x
            elif op in ("sec", "clc"):
                carry = op == "sec"
            elif op in ("dex", "inx"):
                x = flags(x + (1 if op == "inx" else -1))
            elif op in ("dey", "iny"):
                y = flags(y + (1 if op == "iny" else -1))
            elif op in ("txa", "tya"):
                a = flags(x if op == "txa" else y)
            elif op == "asl":
                carry, a = a >= 128, flags(a * 2)
            elif op == "lsr":
                carry, a = bool(a & 1), flags(a >> 1)
            else:
                raise ValueError(op)
            continue
        arg = read(pc)
        pc += 1
        if opcode in branch:
            taken = {"beq": zero, "bne": not zero, "bcc": not carry, "bcs": carry,
                     "bpl": not negative, "bmi": negative}[branch[opcode]]
            ticks += 2
            if taken:
                dest = pc + (arg - 256 if arg >= 128 else arg)
                ticks += 1 + (dest // 256 != pc // 256)
                pc = dest
            continue

        op, mode = forms[opcode]
        if mode >= 3:
            arg += 256 * read(pc)
            pc += 1
        if op == "jmp":
            pc = arg
            ticks += 3
            continue
        ticks += (2, 3, 4, 4, 4, 4)[mode]
        addr = arg + (x if mode in (2, 4) else y if mode == 5 else 0)
        if mode == 2:
            addr %= 256
        if mode >= 4 and (op.startswith("st") or addr // 256 != arg // 256):
            ticks += 1
        if op.startswith("st"):
            write(addr, {"sta": a, "stx": x, "sty": y}[op])
            continue
        value = arg if mode == 0 else read(addr)
        if op == "lda":
            a = flags(value)
        elif op == "ldx":
            x = flags(value)
        elif op == "ldy":
            y = flags(value)
        elif op == "and":
            a = flags(a & value)
        elif op in ("cmp", "cpx", "cpy"):
            diff = {"cmp": a, "cpx": x, "cpy": y}[op] - value
            carry = diff >= 0
            flags(diff)
        elif op in ("inc", "dec"):
            ticks += 2
            write(addr, flags(value + (1 if op == "inc" else -1)))
        elif op in ("adc", "sbc"):
            if op == "sbc":
                value ^= 255
            raw = a + value + carry
            overflow = bool((a ^ raw) & (value ^ raw) & 128)
            carry, a = raw >= 256, flags(raw)
        else:
            raise ValueError(op)
    raise ValueError("no report")
