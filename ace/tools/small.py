"""The smallest payload: the film and the song in as few bytes through the port as they will go, drawn as an Atari game would.

  uv run --no-project python tools/small.py VIDEO OUT [--lines N] [--top N] [--cost L] [--plain] [--fields N]

Same files and same protocol as tools/tiny.py (at most one address and byte a field), with these changes:
- The film is dark figures against a sky at dusk, one colour to each 16 scanlines, standing on green ground. Under it the
  cartridge's own routine at $F53B draws its own lettering. The sky comes up one colour at a time once the program is in.
- 12 bytes of picture (16x6), 8 of colours and 20 of song. The ring holds the notes that come back soonest (emu/ring.c),
  and a write of the note pointer starts any of them again.
- The song is in the film's key, D sharp minor. AUDF has no good pitches there, so a note is in half steps of AUDF: the odd
  ones take turns between two values, a field each.
- A write is sent only if it is worth L (emu/cells.c). Two writes mirror the picture.
Field f is shown f / 59.92 s into the film, and the notes are held to the same clock. --plain: fewer notes, no chord changes."""
import argparse, bisect, os, subprocess
from concurrent.futures import ThreadPoolExecutor
from asm import assemble
import tiny
from tiny import (VSYNC, WSYNC, PF2, AUDC0, AUDC1, AUDF0, AUDF1, AUDV0, AUDV1, SWCHA, IDLE)

NUSIZ0, NUSIZ1, COLUP0, COLUP1, COLUPF, COLUBK, VDELP0, VDELP1 = 0x04, 0x05, 0x06, 0x07, 0x08, 0x09, 0x25, 0x26
RTS = 0xF52C                           # the end of the cartridge's positioning routine: a call to it is twelve cycles of nothing
PLACE, LETTERS = 0xF4E5, 0xF53B        # the cartridge's routines that place the two sprites at A, and draw seven lines of its lettering
ROWS, LINES, FILM = 6, 16, 128         # a row above the film and one below it are black
LOGO = 9                               # scanlines LETTERS takes; the wait after it is 64, and the song ends in one more
TOP = 262 - FILM - LOGO - 65
SKY = [0x00, 0xD2, 0x38, 0x44, 0x52, 0x60, 0x80, 0x00]      # from the bottom: black, ground, and dusk from orange up to dark blue, black
LETTERX = 15                           # where the game has it; LETTERS changes the sprites in mid-line and works nowhere else
INK = 0x1C                             # the lettering's colour
COL, L, R, SONG = 0xD8, 0xE0, 0xE6, 0xEC
src = [                                # the program starts inside its picture loop, so that the call to LETTERS ends at $94
    ("sky", "sta", "zp", COLUBK),
    (None, "byte", None, 0xB5), ("LO", "byte", None, L - 1),     # LDA left-1,X
    (None, "sta", "zp", PF2),
    (None, "jsr", "abs", RTS),                                   # leaves its return address in "poke", which is put right below
    (None, "byte", None, 0xB5), ("RO", "byte", None, R - 1),     # LDA right-1,X
    (None, "sta", "zp", PF2),
    (None, "dey", None, None), (None, "bpl", "rel", "line"),
    (None, "ldy", "imm", 0x39), (None, "jsr", "abs", LETTERS),   # pushes what "poke" should hold; ends with X = 0, Y = 64
    (None, "ldx", "abs", SWCHA),
    ("b", "dey", None, None), (None, "sta", "zp", WSYNC), (None, "bne", "rel", "b"),
    (None, "ldy", "abs", SWCHA),
    ("poke", "byte", None, 0x94), (None, "byte", None, 0),       # STY 0,X
    (None, "byte", None, 0xA2), ("P1", "byte", None, 0),         # LDX #the note playing
    (None, "dec", "zp", "T1"), (None, "bne", "rel", "T"),
    (None, "inx", None, None), (None, "stx", "zp", "P1"),
    (None, "byte", None, 0xA9), ("E1", "byte", None, 13),        # LDA #fields in a short note
    (None, "byte", None, 0xB4), (None, "byte", None, 0),         # LDY 0,X: bit 7 is a long one
    (None, "bpl", "rel", "s"), (None, "asl", None, None), ("s", "sta", "zp", "T1"),
    ("T", "byte", None, 0xA9), ("T1", "byte", None, 1),          # LDA #fields left: half of it is the volume, the odd bit is C
    (None, "lsr", None, None), (None, "sta", "zp", AUDV0),
    (None, "lda", "zpx", 0), (None, "adc", "imm", 0), (None, "lsr", None, None), (None, "sta", "zp", AUDF0),
    ("go", "lda", "imm", 0x0E), (None, "ldy", "imm", FILM + TOP),
    ("v", "sta", "zp", WSYNC), (None, "sta", "zp", VSYNC), (None, "lsr", None, None), (None, "dey", None, None), (None, "bmi", "rel", "v"),
    ("line", "sta", "zp", WSYNC),
    (None, "tya", None, None), (None, "lsr", None, None), (None, "lsr", None, None), (None, "lsr", None, None), (None, "lsr", None, None),
    (None, "tax", None, None), (None, "lda", "zpx", COL),
    (None, "bvc", "rel", "sky"),                                 # always: nothing here sets V
]
code, at = assemble(src, 0x0080)
assert 0x80 + len(code) == COL and R + ROWS == SONG
JSR = code.index(bytes([0x20, LETTERS & 255, LETTERS >> 8])) + 0x80 + 2
assert code[at["poke"] - 0x80:at["poke"] - 0x7E] == bytes([JSR, 0]), hex(JSR)
STACK = at["poke"] + 1
LO, RO, T1, P1, E1 = (at[k] for k in ("LO", "RO", "T1", "P1", "E1"))
stage1, jump1, _ = tiny.copier(0x84, [(None, "lda", "imm", 0), (None, "sta", "abs", 0x0281), (None, "ldx", "imm", STACK), (None, "txs", None, None),
                                      (None, "lda", "imm", LETTERX), (None, "jsr", "abs", PLACE)])
STAGE2 = L                             # the second copier: in the picture, while the sky is still black
stage2, jump2, start2 = tiny.copier(STAGE2, [])

# ---- the song. A pitch is AUDF + 1 in half steps, for AUDC = 4
FPS, CLOCK = 3579545 / (228 * 262), 3579545 / 114
TONIC = 622.254                        # D sharp 5
def pitch(semi):
    f = TONIC * 2 ** (semi / 12)
    import math
    return min(range(63), key=lambda n: abs(math.log2(CLOCK / 4 * (1 / (n // 2 + 1) + 1 / ((n + 1) // 2 + 1)) / f)))
def note(semi, eighths): return (eighths == 2) << 7 | pitch(semi)
BASS = {"i": 26, "VI": 16, "VII": 29, "i+": 24, "VI+": 15, "VII+": 27}   # AUDC = 1
bar = tiny.bar
V = [bar(x) for x in ("0 2 3 5 7*2 12 10", "7*2 0*2 7 5 3 2", "0 2 3 5 7*2 5 3", "2 0 2 3 2 0 -1 2", "2*2 3*2 5*2 7*2")]
C = [bar(x) for x in ("10 12 7 5 7*2 5 7", "5 3 2 -2 0*2 -2 0", "2 3 5 7 0*2 7 10", "10 12 7 5 7*2 12 14", "15 14 12 10 7*2 5 7", "5 3 2 -2 0*2 7 10", "5 3 2 -2 0*2 0*2")]
VERSE, VERSE2 = V[0] + V[1] + V[2] + V[3], V[0] + V[1] + V[2] + V[4]
BASE, VAR, LAST = C[0] + C[0] + C[1] + C[2], C[0] + C[3] + C[4] + C[5], C[0] + C[3] + C[4] + C[6]
RIFF = bar("0*2 0 0*2 0 -2 0")         # in sixteenths: 2 1 2 1 1 1
E8 = 30 / 138 * FPS                    # fields in an eighth note
BAR0 = 3 * 60 / 138 * FPS + 0.6        # the first bar line is three beats in; 0.9: what makes the measured peaks agree (tools/sync.py)
SLIPS = (72, 0.012 * FPS), (104, 0.019 * FPS)   # the sound track itself slips here: the second verse and the change of key

def passes(plain, end):
    """The song in phrases: (time, notes, length of a short note in eighths, chords two a bar)."""
    out, t = [], BAR0 - 6 * E8 + 0.3 * plain   # the looser tempo is early more often than late
    low = 52                           # with AUDC = 1: the low D sharp
    def put(notes, unit=1, chords=()):
        nonlocal t
        out.append((t, notes, unit, chords)); t += sum(2 if n & 0x80 else 1 for n in notes) * unit * E8
    def four(notes, chords, up=0): put([note(s + up, e) for s, e in notes], 1, [("i" if plain else c) + "+" * up for c in chords.split()])
    def riff(bars):
        if plain: 
            for _ in range(2 * bars): put([note(s, 1) for s in (0, 0, 0, -2)])
        else:
            for _ in range(2 * bars): put([note(*n) for n in RIFF], .5)
    iv, ch = "i i i i VI VI VI VII", "VI VI VII VII i i i i"
    for _ in range(6 + 64): put([low])
    riff(8)
    for _ in range(2): four(VERSE, iv); four(VERSE if plain else VERSE2, iv)
    for k in range(8): four(BASE if plain else {3: VAR, 7: LAST}.get(k, BASE), ch)
    riff(8)
    for _ in range(2): four(VERSE, iv); four(VERSE if plain else VERSE2, iv)
    for k in range(4): four(VAR if k == 3 and not plain else BASE, ch)
    for k in range(4): four(LAST if k == 3 and not plain else BASE, ch, 1)
    while t < end + 30: put([low])
    return [(t + sum(d for b, d in SLIPS if t > BAR0 + (8 * b - 1) * E8), *rest) for t, *rest in out]

def ring(notes):
    """A slot for every note. The search is a beam, so a few widths are tried and the best plan kept."""
    exe = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../build/ring")
    def one(w): r = subprocess.run([exe, str(256 - SONG), str(w)], input=notes, capture_output=True, check=True); return int(r.stderr), list(r.stdout)
    with ThreadPoolExecutor(4) as ex: return min(ex.map(one, (1000, 1500, 2000, 2500)))[1]

def song(plain, F):
    """Every write the song needs: (earliest field, latest field, address, value), and the notes' times."""
    ps, want, first, ons = passes(plain, F), [], {}, []
    for t, notes, unit, chords in ps:
        for k, c in enumerate(chords):
            if k == 0 or chords[k - 1] != c: want.append((t + 4 * k * E8 - 2, t + 4 * k * E8 + 2, AUDF1, BASS[c]))
        for n in notes:
            d = (2 if n & 0x80 else 1) * unit * E8
            if t < F + 8: ons.append((t, n, d, unit == 1))
            t += d
    slots = ring(bytes(n for _, n, *_ in ons)); free = {}; prev = None      # free: when a slot was last let go
    for k, ((t, n, d, _), q) in enumerate(zip(ons, slots)):
        a = SONG + q; before = ons[k - 1][0] if k else 0
        if a not in first: first[a] = n
        elif holds[a] != n: want.append((max(free[a] + 2, t - 40), t - 3, a, n))
        if k == 0: first[P1] = a - 1; holds = {}
        elif q != prev + 1: want.append((before + 2, t - 2, P1, a - 1))
        holds[a] = n; free[a] = t + d; prev = q
    ons = [(t, SONG + q, n, d, w) for (t, n, d, w), q in zip(ons, slots)]
    inst = [1 if p[1] == [52] else 4 for p in ps]
    for i in range(1, len(ps)):
        if inst[i] != inst[i - 1]: want.append((ps[i][0] - 2, ps[i][0] + 1, AUDC0, inst[i]))
        if not ps[i][3] and ps[i - 1][3]: want.append((ps[i][0] - 2, ps[i][0] + 3, AUDF1, BASS["i"]))
    seen, out = {AUDF1: BASS["i"]}, []
    for w in sorted(want, key=lambda w: w[1]):
        if w[2] == AUDF1 and seen.get(AUDF1) == w[3]: continue
        seen[w[2]] = w[3]; out.append(w)
    return ps, out, first, ons

def cells(grey, cost, out):
    """The picture's writes in order: (frame, address, value)."""
    open(out + ".grey", "wb").write(grey)
    subprocess.run([os.path.join(os.path.dirname(os.path.abspath(__file__)), "../build/cells"), out + ".grey", str(cost), out + ".cells"], check=True, stderr=open(out + ".plan.txt", "w"))
    d = open(out + ".cells", "rb").read(); n = len(d) // 13
    seen, ev = [d[12 * t:12 * t + 12] for t in range(n)], d[12 * n:]
    mem, pol, mir, w, light = bytearray(12), 0, 0, [], []
    for t in range(n):
        pol ^= ev[t] & 1                # 1: the dark part of the film is the figure, 0: the light part
        light.append(pol)
        if ev[t] & 2: mir ^= 1; w += [(t, LO, (R if mir else L) - 1), (t, RO, (L if mir else R) - 1)]
        for i in range(12):
            k = (i + 6 * mir) % 12; b = seen[t][i] ^ (255 if pol else 0)
            if mem[k] != b: mem[k] = b; w.append((t, L + k, b))
    return w, light

ROM = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../rom.a26"), "rb").read()
def draw(m, top):
    """The 160x192 picture, 1 wherever a colour should show: the sky without the figures, and the lettering."""
    out = bytearray(160 * top)
    for r in range(ROWS + 1, -1, -1):
        bg = m[COL - 0x80 + r] > 0
        cells = [m[m[LO - 0x80] - 0x80 + r] >> i & 1 for i in range(8)] + [m[m[RO - 0x80] - 0x80 + r] >> (7 - i) & 1 for i in range(8)]
        out += (bytes([bg]) * 48 + b"".join(bytes([bg and not c]) * 4 for c in cells) + bytes([bg]) * 48) * LINES
    out += bytes(160)
    for y in range(7): out += bytes(LETTERX) + bytes(ROM[o + y] >> i & 1 for o in (0x7A8, 0x7AF, 0x7B6, 0x7BD) for i in range(7, -1, -1)) + bytes(128 - LETTERX)
    return bytes(out[:160 * 192]) + bytes(160 * 192 - len(out))

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("video"); ap.add_argument("out")
    ap.add_argument("--lines", type=int, default=0); ap.add_argument("--top", type=int, default=77)
    ap.add_argument("--cost", type=float, default=50); ap.add_argument("--plain", action="store_true")
    ap.add_argument("--fields", type=int, default=0)
    a = ap.parse_args()
    # the picture is 64 pixels by 96 lines, which is a little narrower than the film: a fourteenth is cut off each side
    grey = subprocess.run(["ffmpeg", "-v", "error", "-i", a.video, "-vf", f"fps=30,crop=iw*6/7:ih,scale=16:{2 * ROWS}:flags=area,format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, check=True).stdout
    g, size = bytearray(), 32 * ROWS     # left half then right half, each from the bottom row up, outside pixel first
    for k in range(0, len(grey), size):
        for side in (0, 1):
            for r in range(2 * ROWS - 1, -1, -1):
                q = grey[k + r * 16 + 8 * side:k + r * 16 + 8 * side + 8]; g += q[::-1] if side else q
    lit = bytes(v >= 128 for v in range(256)); shown_as = g.translate(lit)
    pics = [bytes(sum(shown_as[j + i] << i for i in range(8)) for j in range(k, k + size, 8)) for k in range(0, len(g), size)]
    F = int(len(pics) / 30 * FPS); frame = lambda f: min(len(pics) - 1, int(f / FPS * 30))
    ps, songw, first, ons = song(a.plain, F)
    pw, light = cells(g, a.cost, a.out)
    busy, LOAD = [None] * (F + 1), len(stage2) + 2
    for r in range(1, ROWS + 1): busy[LOAD + 14 * r] = (COL + r, SKY[r])       # the sky comes up from the horizon
    # the song first: every write in the middle of its window, or next to it
    late = 0; kinds = {"picture": 0, "notes": 0, "chords": 0, "sound and loop registers": 0, "tempo": 0}
    hot = bytearray(F + 2)
    for t, *_ in pw: hot[min(F, int(t / 30 * FPS))] = 1
    for lo, hi, ad, v in sorted(songw, key=lambda w: w[1] - w[0]):
        lo, hi = max(LOAD, round(lo)), round(hi)
        if lo > F: continue
        mid = (lo + hi) // 2
        o = [f for f in sorted(range(lo, hi + 1), key=lambda f: (any(hot[max(0, f - 2):f + 3]) if f < F else 0, abs(f - mid))) if f < F and busy[f] is None]
        assert o, (lo, hi, ad, v)
        busy[o[0]] = (ad, v); kinds["notes" if ad >= SONG else "chords" if ad == AUDF1 else "sound and loop registers"] += 1
    # the tempo: a note that would start more than `tol` fields from its place is set right by writing the fields left
    tol = lambda whole: 1.1 if a.plain else 0.6 if whole else 1.6      # looser in the riff, whose sixteenths are 6 or 7 fields
    mem = bytearray(128); mem[:len(code)] = code
    for ad, v in first.items(): mem[ad - 0x80] = v
    def sim(writes, fix):
        m, on, off = bytearray(mem), 0, 0.0
        for f in range(F):
            n = on
            if fix and writes[f] is None and on < len(ons) and f > LOAD:
                left = m[T1 - 0x80]; due = ons[on][0] - f; lag = round(due - left)
                if abs(due - left) > tol(ons[on][4]) and left >= 3 and 2 <= left + lag < 31: writes[f] = (T1, left + lag); kinds["tempo"] += 1
            w = writes[f]
            if w and w[0] >= 0x80: m[w[0] - 0x80] = w[1]
            m[T1 - 0x80] = m[T1 - 0x80] - 1 & 255
            if m[T1 - 0x80] == 0:
                x = m[P1 - 0x80] + 1 & 255; m[P1 - 0x80] = x; e = m[E1 - 0x80]
                m[T1 - 0x80] = e * 2 if m[x - 0x80] & 0x80 else e
                if on < len(ons):
                    assert x == ons[on][1] and m[x - 0x80] == ons[on][2], (f, on, hex(x), ons[on], ps[0])
                    off = max(off, abs(f - ons[on][0])) if on > 2 else off
                on += 1
            yield f, w, m, off
    # riff: short notes are 6.5 fields; the length takes turns between 6 and 7 every half bar
    e1 = 13
    for i, (t, notes, unit, _) in enumerate(ps):
        e = 13 if unit == 1 else 6 + i % 2
        if e != e1 and t < F:
            o = [f for f in range(round(t) - 2, round(t) - 9, -1) if f > LOAD and busy[f] is None]
            busy[o[0]] = (E1, e); e1 = e; kinds["tempo"] += 1
    for _ in sim(busy, True): pass
    # the picture's writes keep their order; each goes as near its frame as the free fields allow
    free = [f for f in range(LOAD, F) if busy[f] is None]; pos = {}; j = 0
    import bisect
    goal = [bisect.bisect_left(free, t / 30 * FPS - 1) - k for k, (t, *_) in enumerate(pw)]
    blocks = []                        # isotonic regression
    for x in goal:
        blocks.append([x, 1])
        while len(blocks) > 1 and blocks[-2][0] >= blocks[-1][0]:
            b = blocks.pop(); c = blocks[-1]; c[0] = (c[0] * c[1] + b[0] * b[1]) / (c[1] + b[1]); c[1] += b[1]
    k = 0
    for x, n in blocks:
        for _ in range(n):
            i = min(max(0, round(x)) + k, len(free) - 1 - (len(pw) - 1 - k))
            busy[free[i]] = pw[k][1:]; k += 1
    kinds["picture"] = len(pw)
    # the load, then the fields
    first_regs = {AUDC0: 1, AUDC1: 1, AUDF1: BASS["i"]}
    tia = [(0x01, 0), (COLUPF, 0), (COLUBK, 0), (0x0A, 1), (0x0D, 0), (0x0E, 0), (NUSIZ1, 1), (COLUP0, INK), (COLUP1, INK), (VDELP0, 1), (VDELP1, 1), (0x27, 0), (0x1B, 0), (0x1C, 0), (0x1B, 0),
           (0x1D, 0), (0x1E, 0), (0x1F, 0), (AUDV0, 0), (AUDV1, 4)] + list(first_regs.items())
    over = range(STAGE2, STAGE2 + len(stage2))
    pairs = [(STAGE2 + i, b) for i, b in enumerate(stage2)] + [(jump1, start2)] + tia
    pairs += [(0x80 + i, b) for i, b in enumerate(mem) if 0x80 + i not in over] + [(WSYNC, WSYNC)] * a.lines + [(jump2, at["go"])]
    for i in range(len(stage2)): busy[i] = (STAGE2 + i, mem[STAGE2 + i - 0x80])     # clear the second copier away
    start = bytearray(mem)
    for i, b in enumerate(stage2): mem[STAGE2 + i - 0x80] = b
    mem[jump2 - 0x80] = at["go"]; load = len(pairs)
    wrong = off = 0
    n = a.fields or F
    pictures = {}                      # .ref has each different picture once, .order which one a field shows
    with open(a.out + ".ref", "wb") as ref, open(a.out + ".ram", "wb") as rams:
        order, prev = [], bytes(mem)
        for f, w, m, off in sim(busy, False):
            if f >= n: break
            k = prev[COL - 0x80:SONG - 0x80] + prev[LO - 0x80:LO - 0x7F] + prev[RO - 0x80:RO - 0x7F]
            if k not in pictures: pictures[k] = len(pictures); ref.write(draw(prev, a.top))
            order.append(pictures[k])
            want = pics[frame(f)]; no = 255 if light[frame(f)] else 0
            vis = [prev[prev[o] + 1 - 0x80 + r] ^ no for o in (LO - 0x80, RO - 0x80) for r in range(ROWS)]
            wrong += sum((want[2 * ROWS * h + r] ^ vis[ROWS * h + r // 2]).bit_count() for h in (0, 1) for r in range(2 * ROWS))
            pairs.append(w or IDLE[True]); prev = bytes(m); rams.write(prev)
    open(a.out + ".order", "wb").write(b"".join(k.to_bytes(2, "little") for k in order))
    pairs.append(IDLE[True])
    data = b"".join(bytes(p) for p in pairs)
    open(a.out + ".go", "w").write(f"{at['go']:02X}")
    open(a.out + ".stage1.bin", "wb").write(stage1); open(a.out + ".stream", "wb").write(data)
    sent = sum(w is not None for w in busy[len(stage2) + 1:n]); ch = sum(x != y for x, y in zip(data[2 * load:], data[2 * load + 1:]))
    print(f"program {len(code)}, colours {len(SKY)}, picture {2 * ROWS}, song {256 - SONG}: {len(code) + 256 - COL} of 128 bytes")
    print(f"after the load: {sent} writes, {2 * sent} bytes, {sent / (n / FPS):.1f} writes and {ch / (n / FPS):.1f} line changes a second {kinds}")
    print(f"{n} fields, {n / FPS:.2f} s; a note starts at most {off:.1f} fields from its place; {100 * (1 - wrong / (n * size)):.2f}% of pixels right against the film at 16x{2 * ROWS}")
    print(open(a.out + ".plan.txt").read().strip())

if __name__ == "__main__":
    main()
