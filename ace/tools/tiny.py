"""The small payload: player, song and picture together in the console's 128 bytes of RAM.

  uv run --no-project python tools/tiny.py VIDEO OUT [--lines N] [--frames N] [--still FRAME] [--fields N]

Writes OUT.stage1.bin (what the loader puts at $84), OUT.stream (the bytes the port must show, in the order
they are read), OUT.ref (the 40x192 picture each field must show) and OUT.ram (all 128 bytes at the end of each field).

The program draws a 16x10 picture (8 scanlines a row) from 20 bytes of RAM and plays 25 notes from 25 bytes of RAM,
for ever, with no input. Once a frame it also reads the joystick port twice, 5 ms apart at least: an address, then a
byte to store there. With nothing plugged in both read $FF, and the byte at $FF is a $FF already: the song's last note.
So the device can change one byte of picture, song or sound register a frame, or do nothing.

Without --still the stream is the whole film and the whole song, one byte a frame. With --still it is the
four-bar loop and one picture of the film, and after the load the lines never move again."""
import argparse, os, subprocess
from asm import assemble

VSYNC, WSYNC, PF2, AUDC0, AUDC1, AUDF0, AUDF1, AUDV0, AUDV1 = 0x00, 0x02, 0x0F, 0x15, 0x16, 0x17, 0x18, 0x19, 0x1A
SWCHA = 0x0280
ROWS, TOP, BOT = 10, 96, 86
L, R, SONG = 0xD3, 0xDD, 0xE7          # left and right half of the picture, then the notes up to $FF
GAP = 0xF71D                           # the score digits' bitmaps, run as code: 38 cycles with the JSR, X and Y kept
src = [
    ("top", "ldy", "imm", TOP),
    ("v", "sta", "zp", WSYNC), (None, "sta", "zp", VSYNC),       # A = $0E, $07, $03, $01, 0...: three lines of sync
    (None, "lsr", None, None), (None, "dey", None, None), (None, "bne", "rel", "v"),
    (None, "ldx", "imm", ROWS - 1),
    ("row", "ldy", "imm", 8),
    ("line", "lda", "zpx", L), (None, "sta", "zp", WSYNC), (None, "sta", "zp", PF2),
    (None, "jsr", "abs", GAP),                                   # pushes $00 $96, which are the bytes already at "poke"
    (None, "lda", "zpx", R), (None, "sta", "zp", PF2),           # cycle 48: the mirrored right half
    (None, "dey", None, None), (None, "bne", "rel", "line"),
    (None, "dex", None, None), (None, "bpl", "rel", "row"),
    (None, "sty", "zp", PF2),
    (None, "ldy", "abs", SWCHA),                                 # the address
    (None, "ldx", "imm", BOT),
    ("b", "sta", "zp", WSYNC), (None, "dex", None, None), (None, "bne", "rel", "b"),
    (None, "ldx", "abs", SWCHA),                                 # the byte
    ("poke", "stx", "zpy", 0),
    (None, "dec", "zp", "T1"), (None, "bpl", "rel", "T"),
    (None, "inc", "zp", "P1"), (None, "bne", "rel", "P"),        # next note, and round again after $FF
    (None, "lda", "imm", SONG), (None, "sta", "zp", "P1"),
    ("P", "byte", None, 0xA5), ("P1", "byte", None, 0xFF),       # LDA note
    (None, "sta", "zp", AUDF0),                                  # low five bits: pitch
    (None, "alr", "imm", 0xE0), (None, "lsr", None, None), (None, "lsr", None, None), (None, "sta", "zp", "T1"),  # high three: length
    ("T", "byte", None, 0xA9), ("T1", "byte", None, 0x00),       # LDA #frames left: also the volume
    (None, "lsr", None, None), (None, "sta", "zp", AUDV0), (None, "sta", "zp", AUDV1),
    ("go", "lda", "imm", 0x0E), (None, "bne", "rel", "top"),
]
code, at = assemble(src, 0x0080)
assert at["poke"] == 0x96 + 0x1A and 0x80 + len(code) == L and R + ROWS == SONG
STACK = at["poke"] + 1                 # S: the JSR writes $00 at "poke"+1 and its own address + 2 at "poke"
T1, P1 = at["T1"], at["P1"]

def copier(org, first):
    """LDX port / LDA port / STA 0,X / JMP: one (address, byte) pair every 15 cycles, until a pair changes the JMP."""
    s = first + [("l", "ldx", "abs", SWCHA), (None, "lda", "abs", SWCHA), (None, "sta", "zpx", 0), ("j", "jmp", "abs", "l")]
    c, a = assemble(s, org)
    return c, a["j"] + 1, a["l"]

stage1, jump1, _ = copier(0x84, [(None, "lda", "imm", 0), (None, "sta", "abs", 0x0281), (None, "ldx", "imm", STACK), (None, "txs", None, None)])
stage2, jump2, start2 = copier(L, [])   # the second copier sits where the picture will be

# ---- the song, in C sharp minor: semitones above the tonic to AUDF with AUDC = 4, all within 20 cents of each other
PITCH = {-2: 31, 0: 27, 2: 24, 3: 23, 5: 20, 7: 18, 8: 17, 10: 15, 12: 13, 15: 11}
BASS = {"i": 14, "VI": 18, "VII": 16}   # AUDC = 1
def bar(s): return [(int(x.split("*")[0]), int((x.split("*") + [1])[1])) for x in s.split()]
V = [bar(x) for x in ("0 2 3 5 7*2 12 10", "7*2 0*2 7 5 3 2", "0 2 3 5 7*2 5 3", "2 0 2 3 2 0 -2 2",
                      "0 2 3 5 7*2 12 10", "7*2 0*2 7 5 3 2", "0 2 3 5 7*2 5 3", "2*2 3*2 5*2 7*2")]
C = [bar(x) for x in ("10 12 7 5 7*2 5 7", "10 12 7 5 7*2 5 7", "5 3 2 -2 0*2 -2 0", "2 3 5 7 0*2 7 10")] * 2 + \
    [bar(x) for x in ("10 12 7 5 7*2 5 7", "10 12 7 5 7*2 0 2", "3 2 0 -2 7*2 5 7", "5 3 2 -2 0*2 7 10",
                      "10 12 7 5 7*2 5 7", "10 12 7 5 7*2 0 2", "3 2 0 -2 7*2 5 7", "5 3 2 -2 0*2 0*2")]
LOOP = V[0] + V[1] + V[2] + bar("2*2 3*2 2 0 -2*2")   # the 25 notes that play on their own
def note(semi, eighths): return {1: 3, 2: 6}[eighths] << 5 | PITCH[semi]
loop = bytes(note(*n) for n in LOOP[:-1]) + b"\xff"     # the last one: the low seventh, 29 frames
assert len(loop) == 256 - SONG

E8 = 60 * 30 / 138                     # fields in an eighth note
BAR0 = 1.29 * 60                       # field of the first bar line (measured on the sound track)
def score():
    """Notes (ideal field, byte) and register writes (field, address, value) for the whole film."""
    notes, regs, t = [], [(0, AUDC0, 1)], BAR0 - 6 * E8
    def put(eighths, b):
        nonlocal t
        notes.append((t, b)); t += eighths * E8
    def chords(names):   # two a bar
        for i, c in enumerate(names.split()): regs.append((BAR0 + (b * 8 + i * 4) * E8, AUDF1, BASS[c]))
    low = 3 << 5 | BASS["i"]
    for _ in range(6): put(1, low)
    b = 0
    for _ in range(8):                  # drums only in the song: a low pulse
        for _ in range(8): put(1, low)
        b += 1
    def riff(n):
        nonlocal b
        for _ in range(2 * n):
            put(1.5, 5 << 5 | PITCH[0]); put(1, 3 << 5 | PITCH[0]); put(.75, 2 << 5 | PITCH[-2]); put(.75, 2 << 5 | PITCH[0])
        chords("i i"); b += n
    def verse():
        nonlocal b
        for k in range(16):
            chords(("i i", "i i", "VI VI", "VI VII")[k % 4])
            for n in V[k % 8]: put(n[1], note(*n))
            b += 1
    def chorus():
        nonlocal b
        for k in range(16):
            chords(("VI VI", "VII VII", "i i", "i i")[k % 4])
            for n in C[k]: put(n[1], note(*n))
            b += 1
    regs.append((BAR0 + 8 * 8 * E8, AUDC0, 4))
    riff(8); verse(); chorus(); chorus(); riff(8); verse(); chorus(); chorus()
    while b < 130:                      # the end: the low pulse again until the film stops
        if b == 120: regs.append((t, AUDC0, 1))
        for _ in range(8): put(1, low)
        b += 1
    return notes, sorted(regs)

def plan(grey, free, out):
    """The picture's writes: build/fbplan (emu/fbplan.c) searches for the best byte to send in every free field."""
    d = bytearray()                     # 8 greys for each of the 20 bytes, bit 0 first
    for k in range(0, len(grey), 16 * ROWS):
        for side in (0, 1):
            for r in range(ROWS - 1, -1, -1):
                q = grey[k + r * 16 + 8 * side:k + r * 16 + 8 * side + 8]; d += q[::-1] if side else q
    for name, b in ((".grey", d), (".free", bytes(free))): open(out + name, "wb").write(b)
    subprocess.run([os.path.join(os.path.dirname(os.path.abspath(__file__)), "../build/fbplan"), out + ".grey", out + ".free", out + ".plan", "600", "16", "0.7"], check=True, stderr=subprocess.DEVNULL)
    w = open(out + ".plan", "rb").read()
    return [None if w[i] == 255 else (L + w[i], w[i + 1]) for i in range(0, len(w), 2)]

def pictures(video, frames):
    cmd = ["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps=30,scale=16:{ROWS}:flags=area,format=gray", "-f", "rawvideo", "-"]
    if frames: cmd[-3:-3] = ["-frames:v", str(frames)]
    g = subprocess.run(cmd, stdout=subprocess.PIPE, check=True).stdout
    out = []
    pictures.grey = g
    for i in range(0, len(g), 16 * ROWS):
        p = g[i:i + 16 * ROWS]; fb = bytearray(2 * ROWS)
        for r in range(ROWS):           # row ROWS-1 is at the top; PF2 draws bit 0 first on the left, bit 7 first when mirrored
            q = p[(ROWS - 1 - r) * 16:]
            fb[r] = sum((q[i] >= 128) << i for i in range(8)); fb[ROWS + r] = sum((q[8 + i] >= 128) << (7 - i) for i in range(8))
        out.append(bytes(fb))
    return out

LINE = [bytes(b >> i & 1 for i in range(8)) for b in range(256)]
def draw(fb, top):
    out = bytearray()
    for r in range(ROWS - 1, -1, -1): out += (bytes(12) + LINE[fb[r]] + LINE[fb[ROWS + r]][::-1] + bytes(12)) * 8
    return bytes(top * 40) + bytes(out) + bytes((192 - top - ROWS * 8) * 40)

IDLE = {True: (0x3F, 0x3F), False: (0xFF, 0xFF)}   # no register at $3F; $FF is what an empty port reads
class Console:
    """What the program does with its RAM in a field, to know where the song is."""
    def __init__(self, ram): self.ram, self.onsets = ram, 0
    def field(self, a, v):
        m = self.ram
        if a >= 0x80: m[a - 0x80] = v
        m[T1 - 0x80] = (m[T1 - 0x80] - 1) & 255
        if m[T1 - 0x80] & 0x80:
            m[P1 - 0x80] = m[P1 - 0x80] + 1 & 255 or SONG
            m[T1 - 0x80] = m[m[P1 - 0x80] - 0x80] >> 5 << 2
            self.onsets += 1

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("video"); ap.add_argument("out")
    ap.add_argument("--lines", type=int, default=0, help="scanlines to wait before the first field")
    ap.add_argument("--frames", type=int, default=0, help="source frames")
    ap.add_argument("--still", type=int, default=-1, help="load this picture of the film and send nothing more")
    ap.add_argument("--fields", type=int, default=1800, help="fields to run with --still")
    ap.add_argument("--top", type=int, default=0, help="line of the 192 where the picture starts")
    a = ap.parse_args()
    pics = pictures(a.video, a.frames or (a.still + 1 if a.still >= 0 else 0))
    notes, regs = score()
    mem = bytearray(128); mem[:len(code)] = code
    film = a.still < 0
    if film: mem[SONG - 0x80:] = bytes(n[1] for n in notes[:256 - SONG])
    else: mem[SONG - 0x80:] = loop; mem[L - 0x80:SONG - 0x80] = pics[a.still]
    first = {AUDC0: 1 if film else 4, AUDC1: 1, AUDF1: BASS["i"]}
    tia = [(0x01, 0), (0x08, 0), (0x09, 0), (0x0A, 1), (0x25, 0), (0x26, 0), (0x27, 0), (0x1B, 0), (0x1C, 0), (0x1B, 0),
           (0x1D, 0), (0x1E, 0), (0x1F, 0), (AUDV0, 0), (AUDV1, 0)] + list(first.items())
    pairs = [(L + i, b) for i, b in enumerate(stage2)] + [(jump1, start2)]
    pairs += tia + [(0x80 + i, b) for i, b in enumerate(mem) if not L <= 0x80 + i < L + len(stage2)]
    pairs += [(WSYNC, WSYNC)] * a.lines + [(jump2, at["go"])]
    ram = bytearray(mem); ram[L - 0x80:L - 0x80 + len(stage2)] = stage2; ram[jump2 - 0x80] = at["go"]
    load = len(pairs); off = L - 0x80; want0 = bytes(mem[off:off + 20])
    F = 2 * len(pics) if film else a.fields
    show = lambda m, lit: m[off:off + 20] if lit else bytes(20)

    def sound():
        """Field by field, every write that is not the picture's (None: the field is free). The song comes first; a note
        that is not due yet waits for a field in which the picture has little to gain."""
        cur, con, ri, out, late, kinds = bytearray(ram), None, 0, [], 0, {}
        con = Console(cur)
        for f in range(F):
            do, kind = None, None
            if f < len(stage2): do, kind = (L + f, want0[f]), "picture"      # clear the second copier away
            elif f == len(stage2): do, kind = (0x08, 0x0E), "sound and colour registers"
            elif film:
                j, slot = con.onsets, None        # the next note to start is number j; a slot is free once its note has started
                for k in range(j, min(j + 24, len(notes))):
                    if cur[SONG - 0x80 + k % 25] != notes[k][1]: slot = k; break
                due = notes[j][0] - f if j < len(notes) else 99
                t = cur[T1 - 0x80]; lag = round(due - t - 1) if j < len(notes) else 0
                still = pics[f // 2] == pics[min(len(pics) - 1, f // 2 + 3)]
                if ri < len(regs) and regs[ri][0] <= f + 1: do, kind = regs[ri][1:], "sound and colour registers"; ri += 1
                elif slot is not None and (slot - j < 2 or still): do, kind = (SONG + slot % 25, notes[slot][1]), "notes"
                elif abs(lag) >= 1 and t >= 2 and 1 <= t + lag < 30: do, kind = (T1, t + lag), "tempo"
            out.append(do)
            if kind: kinds[kind] = kinds.get(kind, 0) + 1
            n = con.onsets; con.field(*(do or (0x3F, 0x3F)))
            if con.onsets > n and film and n < len(notes): late = max(late, abs(f - notes[n][0]))
        return out, late, kinds

    writes, late, kinds = sound()
    if film:
        p = plan(pictures.grey, [w is None for w in writes], a.out)
        kinds["picture"] += sum(w is None and q is not None for w, q in zip(writes, p))
        writes = [w or q for w, q in zip(writes, p)]
    used = sum(w is not None for w in writes)
    cur = ram; con = Console(cur); wrong = 0; lit = False
    with open(a.out + ".ref", "wb") as ref, open(a.out + ".ram", "wb") as rams:
        for f, do in enumerate(writes):
            ref.write(draw(show(cur, lit), a.top))
            if film: wrong += sum((x ^ y).bit_count() for x, y in zip(show(cur, lit), pics[f // 2]))
            do = do or IDLE[film]           # both reads the same, so the lines rest
            lit = lit or do[0] == 0x08
            pairs.append(do); con.field(*do); rams.write(cur)
    pairs.append(IDLE[film])                # one more field, so that the last one counted is whole
    data = b"".join(bytes(p) for p in pairs)
    open(a.out + ".stage1.bin", "wb").write(stage1); open(a.out + ".stream", "wb").write(data)
    ch = sum(x != y for x, y in zip(data[2 * load:], data[2 * load + 1:]))
    print(f"first stage {len(stage1)} bytes, program {len(code)}, picture 20, song {len(loop)}: {len(code) + 20 + len(loop)} of 128 bytes")
    print(f"load: {load} pairs; then {F} fields, {used} with something to store {kinds}")
    print(f"changes of the joystick lines after the load: {ch}, {ch / (F / (3579545 / (228 * 262))):.1f} a second")
    if film: print(f"picture against the film at 16x{ROWS}: {100 * (1 - wrong / (F * 160)):.2f}% of pixels right; a note starts at most {late:.1f} fields from its place")

if __name__ == "__main__":
    main()
