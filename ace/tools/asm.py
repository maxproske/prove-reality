"""A very small 6502 assembler for the RAM programs (labels, zero page, absolute, immediate, relative)."""
OPS = {
    ("lda", "imm"): 0xA9, ("lda", "absy"): 0xB9, ("cpy", "imm"): 0xC0, ("lda", "zp"): 0xA5, ("lda", "abs"): 0xAD, ("lda", "zpx"): 0xB5,
    ("ldx", "imm"): 0xA2, ("ldx", "zp"): 0xA6, ("ldx", "abs"): 0xAE,
    ("ldy", "imm"): 0xA0, ("ldy", "zp"): 0xA4, ("ldy", "abs"): 0xAC,
    ("sta", "zp"): 0x85, ("sta", "abs"): 0x8D, ("sta", "zpx"): 0x95, ("sta", "absx"): 0x9D,
    ("stx", "zp"): 0x86, ("sty", "zp"): 0x84, ("stx", "abs"): 0x8E, ("sty", "abs"): 0x8C,
    ("adc", "imm"): 0x69, ("sbc", "imm"): 0xE9, ("eor", "imm"): 0x49, ("and", "imm"): 0x29, ("ora", "imm"): 0x09,
    ("adc", "zp"): 0x65, ("eor", "zp"): 0x45, ("cmp", "imm"): 0xC9,
    ("inc", "zp"): 0xE6, ("dec", "zp"): 0xC6, ("jmp", "abs"): 0x4C, ("bit", "zp"): 0x24, ("bit", "abs"): 0x2C,
    ("nop", None): 0xEA, ("inx", None): 0xE8, ("dex", None): 0xCA, ("iny", None): 0xC8, ("dey", None): 0x88,
    ("tax", None): 0xAA, ("txa", None): 0x8A, ("tay", None): 0xA8, ("tya", None): 0x98, ("txs", None): 0x9A,
    ("clc", None): 0x18, ("sec", None): 0x38, ("cld", None): 0xD8, ("clv", None): 0xB8, ("sei", None): 0x78,
    ("asl", None): 0x0A, ("lsr", None): 0x4A, ("rol", None): 0x2A, ("ror", None): 0x6A,
    ("stx", "zpy"): 0x96, ("alr", "imm"): 0x4B, ("jsr", "abs"): 0x20,
    ("bne", "rel"): 0xD0, ("beq", "rel"): 0xF0, ("bcc", "rel"): 0x90, ("bcs", "rel"): 0xB0,
    ("bpl", "rel"): 0x10, ("bmi", "rel"): 0x30, ("bvc", "rel"): 0x50, ("bvs", "rel"): 0x70,
}

def assemble(src, org):
    """src: list of (label|None, mnemonic, mode, operand). Operand is an int or a label name."""
    size = {None: 1, "imm": 2, "zp": 2, "zpx": 2, "zpy": 2, "rel": 2, "abs": 3, "absx": 3, "absy": 3}
    addr, labels = org, {}
    for lab, mn, mode, arg in src:
        if lab:
            labels[lab] = addr
        if mn == "byte":
            addr += 1
        elif mn:
            addr += size[mode]
    out, addr = bytearray(), org
    for lab, mn, mode, arg in src:
        if not mn:
            continue
        val = labels[arg] if isinstance(arg, str) else arg
        if mn == "byte":
            out.append(val & 255); addr += 1; continue
        out.append(OPS[(mn, mode)]); addr += size[mode]
        if mode in ("imm", "zp", "zpx", "zpy"):
            out.append(val & 255)
        elif mode in ("abs", "absx", "absy"):
            out += bytes([val & 255, val >> 8])
        elif mode == "rel":
            d = val - addr
            assert -128 <= d <= 127
            out.append(d & 255)
    return bytes(out), labels
