"""Item 3: random payloads through the whole chain.

For each seed: make a random straight-line 6502 program (up to 72 bytes, at $84), let the fast model
write the recording, replay the recording in Gopher2600, and check there
  - the 128 bytes of RAM at the loader's first instruction hold the payload byte for byte,
  - the program ran to its final self-jump and left the values an independent interpreter (below) predicts,
  - the first instruction outside the cartridge's 778 addresses is the faulty return, and
  - with the fault left out the same inputs never leave those 778 addresses.
Usage: payloads.py COUNT [FIRST_SEED]
"""
import random, subprocess, sys, os, concurrent.futures as cf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "build")
ORG, MAXLEN = 0x84, 72
SCRATCH = list(range(0xD0, 0xF0))

def gen(seed):
    """Returns (bytes, list of (op, arg)) for a random program that only reads cells it has written."""
    r = random.Random(seed)
    prog = [("lda#", r.randrange(256)), ("ldx#", r.randrange(256)), ("ldy#", r.randrange(256)), ("clc", None)]
    size = {"lda#": 2, "ldx#": 2, "ldy#": 2, "adc#": 2, "sbc#": 2, "eor#": 2, "and#": 2, "ora#": 2, "sta": 2, "stx": 2, "sty": 2,
            "lda": 2, "adc": 2, "eor": 2, "inc": 2, "dec": 2, "inx": 1, "dex": 1, "iny": 1, "dey": 1, "tax": 1, "txa": 1,
            "tay": 1, "tya": 1, "asl": 1, "lsr": 1, "rol": 1, "ror": 1, "clc": 1, "sec": 1}
    tail = 2 * 3 + 2 + 2 + 2 + 3          # sta/stx/sty results, lda #0, adc #0, sta carry, jmp
    used = sum(size[o] for o, _ in prog)
    written = []
    while True:
        op = r.choice(list(size))
        if op in ("lda", "adc", "eor", "inc", "dec") and not written:
            continue
        if used + size[op] + tail > MAXLEN:
            break
        if op.endswith("#"):
            arg = r.randrange(256)
        elif op in ("sta", "stx", "sty"):
            arg = r.choice(SCRATCH); written.append(arg)
        elif op in ("lda", "adc", "eor", "inc", "dec"):
            arg = r.choice(written)
        else:
            arg = None
        prog.append((op, arg)); used += size[op]
    prog += [("sta", 0xF0), ("stx", 0xF1), ("sty", 0xF2), ("lda#", 0), ("adc#", 0), ("sta", 0xF3)]
    enc = {"lda#": 0xA9, "ldx#": 0xA2, "ldy#": 0xA0, "adc#": 0x69, "sbc#": 0xE9, "eor#": 0x49, "and#": 0x29, "ora#": 0x09,
           "sta": 0x85, "stx": 0x86, "sty": 0x84, "lda": 0xA5, "adc": 0x65, "eor": 0x45, "inc": 0xE6, "dec": 0xC6,
           "inx": 0xE8, "dex": 0xCA, "iny": 0xC8, "dey": 0x88, "tax": 0xAA, "txa": 0x8A, "tay": 0xA8, "tya": 0x98,
           "asl": 0x0A, "lsr": 0x4A, "rol": 0x2A, "ror": 0x6A, "clc": 0x18, "sec": 0x38}
    out = bytearray()
    for op, arg in prog:
        out.append(enc[op])
        if arg is not None:
            out.append(arg)
    end = ORG + len(out)
    out += bytes([0x4C, end, 0x00])
    assert len(out) <= MAXLEN
    return bytes(out), prog, end

def interpret(prog):
    """Plain binary-mode semantics, written from the 6502 manual, not from either emulator."""
    a = x = y = c = 0
    mem = {}
    for op, arg in prog:
        if op == "lda#": a = arg
        elif op == "ldx#": x = arg
        elif op == "ldy#": y = arg
        elif op == "lda": a = mem[arg]
        elif op in ("adc#", "adc"):
            t = a + (arg if op == "adc#" else mem[arg]) + c; a, c = t & 255, t >> 8
        elif op == "sbc#":
            t = a - arg - (1 - c); a, c = t & 255, 0 if t < 0 else 1
        elif op in ("eor#", "eor"): a ^= arg if op == "eor#" else mem[arg]
        elif op == "and#": a &= arg
        elif op == "ora#": a |= arg
        elif op == "sta": mem[arg] = a
        elif op == "stx": mem[arg] = x
        elif op == "sty": mem[arg] = y
        elif op == "inc": mem[arg] = (mem[arg] + 1) & 255
        elif op == "dec": mem[arg] = (mem[arg] - 1) & 255
        elif op == "inx": x = (x + 1) & 255
        elif op == "dex": x = (x - 1) & 255
        elif op == "iny": y = (y + 1) & 255
        elif op == "dey": y = (y - 1) & 255
        elif op == "tax": x = a
        elif op == "txa": a = x
        elif op == "tay": y = a
        elif op == "tya": a = y
        elif op == "asl": c, a = a >> 7, (a << 1) & 255
        elif op == "lsr": c, a = a & 1, a >> 1
        elif op == "rol": c, a = a >> 7, ((a << 1) | c) & 255
        elif op == "ror": c, a = a & 1, (a >> 1) | (c << 7)
        elif op == "clc": c = 0
        elif op == "sec": c = 1
    return mem

JSR = os.environ.get("ROUTE", "jsr") == "jsr"   # the fault: the transistor fault at a JSR, or (ROUTE=flip) the RAM bit flip
def run(seed, arm, rts):
    code, prog, end = gen(seed)
    p = os.path.join(B, f"pay{seed}")
    open(p + ".bin", "wb").write(code)
    r = subprocess.run([os.path.join(B, "boot"), arm, str(rts), p + ".bin", p + ".rec"] + ["-jsr"] * JSR, capture_output=True, text=True)
    if r.returncode:
        return seed, False, "fast model: " + r.stderr.strip()
    entry = int(r.stdout.split()[0])
    g = subprocess.run([os.path.join(B, "gref"), "-rec", p + ".rec", "-cycles", str(entry + 5000), "-code", os.path.join(ROOT, "code778.txt"),
                        "-first-pc", "0x2584", "-first-ram", p + ".first", "-stop-pc", hex(end), "-ram", p + ".end"], capture_output=True, text=True)
    out = g.stdout
    if f"first instruction outside the cartridge's code: PC={'6658' if JSR else 'E167'}" not in out or f"first instruction at PC=2584 at cycle {entry}" not in out or f"stopped at PC={end:04X}" not in out:
        return seed, False, "gopher2600: " + out.strip().replace("\n", " | ")
    first, last = open(p + ".first", "rb").read(), open(p + ".end", "rb").read()
    if first[ORG - 0x80:ORG - 0x80 + len(code)] != code or last[ORG - 0x80:ORG - 0x80 + len(code)] != code:
        return seed, False, "payload bytes differ in RAM"
    want = interpret(prog)
    bad = [(hex(k), hex(v), hex(last[k - 0x80])) for k, v in want.items() if last[k - 0x80] != v]
    if bad:
        return seed, False, f"results differ: {bad[:4]}"
    n = subprocess.run([os.path.join(B, "gref"), "-rec", p + ".rec", "-cycles", str(entry + 2000000), "-code", os.path.join(ROOT, "code778.txt"), "-noflip"], capture_output=True, text=True)
    if "every instruction started inside the cartridge's code" not in n.stdout:
        return seed, False, "without the fault: " + n.stdout.strip().replace("\n", " | ")
    return seed, True, f"{len(code)} bytes exact at cycle {entry}, {len(want)} result cells right, no-fault run stays in the 778"

if __name__ == "__main__":
    count = int(sys.argv[1]); first = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    arm = os.path.join(B, "arm.rec")
    rts = int(subprocess.run([os.path.join(B, "arm"), "159", "621", "2", arm, "90"], capture_output=True, text=True).stdout.split()[2])
    if JSR:
        rts = next(int(l.split()[1]) for l in subprocess.run([os.path.join(B, "jsrs"), arm, "6", str(rts)], capture_output=True, text=True).stdout.splitlines() if " F055 " in l)
    ok = 0
    with cf.ThreadPoolExecutor(8) as ex:
        for seed, good, msg in ex.map(lambda s: run(s, arm, rts), range(first, first + count)):
            print(f"seed {seed}: {'PASS' if good else 'FAIL'} {msg}"); ok += good
    print(f"{ok} of {count} payloads passed")
    sys.exit(0 if ok == count else 1)
