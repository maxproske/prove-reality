"""Three demos for the Dragster fault route, set to Kulor's "Sample Me Again!" (Battle of the Bits, entry 22766).
  rave.py ribbons|drive|breakout|candy|tunnel|twister|visual OUT [--fields N] [--song FILE]
Every program is one small loop that takes an (address, byte) pair from the joystick port and stores it, so the music,
the sync pulses and the sprites' places need no code; what is left draws. Writes OUT.stage1.bin (what the loader puts at
$84), OUT.stream (the bytes the port must show, in the order they are read), OUT.rows (the six sound registers a field)."""
import argparse, functools, itertools, json, math, random
from asm import OPS, assemble
OPS.update({("adc", "zp"): 0x65, ("sbc", "zp"): 0xE5})
PORT, WSYNC, HMOVE, ENABL = 0x0280, 0x02, 0x2A, 0x1F
AUD = (0x15, 0x17, 0x19, 0x16, 0x18, 0x1A)
ORG = 0xA0                              # the two programs with code of their own sit here
SONG = 6086                             # fields: the length of Kulor's own recording
LINES, TOP = 262, 40                    # scanlines a field, the first one of the picture
i = lambda m, mode=None, a=None, lab=None: (lab, m, mode, a)

def onsets(rows, pitch):
    return [f for f in range(len(rows)) if rows[f][3] == 15 and rows[f][4] == pitch and rows[f][5] >= 12 and (f == 0 or rows[f - 1][3:] != rows[f][3:])]

def envelope(hits, n, keep):
    """1 on a hit, then falling away smoothly."""
    e, v, h = [], 0.0, set(hits)
    for f in range(n): v = 1.0 if f in h else v * keep; e.append(v)
    return e

def copier():
    """The loader of every demo: one pair every 15 cycles, until a pair changes the jump."""
    c, a = assemble([i("lda", "imm", 0), i("sta", "abs", 0x0281), i("ldx", "abs", PORT, "l"), i("lda", "abs", PORT), i("sta", "zpx", 0), i("jmp", "abs", "l", "j")], 0x84)
    return c, a["j"] + 1

class Free:
    """The copier's loop itself as the player: four pairs a scanline, the fifth is WSYNC. At rest the port shows $02."""
    def __init__(s): s.out = bytearray(); s.reg = {}; s.pairs = 0; s.marks = []
    def field(s, lines, strobes=()):
        """lines: {line: [(address, byte), ...]}; a line that holds HMOVE, or a pair marked with bit 8, puts it fifth and runs on into the next one."""
        s.marks.append(len(s.out))
        for l in range(LINES):
            todo = [p for p in lines.pop(l, []) if p[0] in STROBE or s.reg.get(p[0] & 255) != p[1]]
            for a, v in todo: s.reg[a & 255] = v
            last = [p for p in todo if p == (HMOVE, 2) or p[0] > 255]; move = bool(last)
            if move: todo.remove(last[0]); todo += [(0x3F, 2)] * (4 - len(todo)) + [(last[0][0] & 255, last[0][1])]
            assert len(todo) <= (5 if move else 4), (l, todo)
            s.pairs += len(todo)
            for a, v in todo: s.out += bytes((a, v))
            if not move: s.out += bytes((WSYNC, WSYNC))
        assert not lines, lines
STROBE = {0x3F, 0x10, 0x11, 0x12, 0x13, 0x14, HMOVE, 0x2B, 0x2C}

def put(lines, l, *ps, front=False, first=None):
    """Adds pairs to a line, at its end, at its front, or at its front but behind the register FIRST."""
    q = lines.setdefault(l, [])
    if first and q and q[0][0] == first: q[1:1] = ps
    elif front or first: q[:0] = ps
    else: q += ps

def sound(rows, f, first=4):
    r = rows[f]; return {first: [(AUD[k], r[k]) for k in range(3)], first + 1: [(AUD[k], r[k]) for k in range(3, 6)]}

# ------------------------------------------------------------------------------------------------ Breakout
ROWS, PITCH, TALL, WALL = 8, 10, 8, 30       # brick rows, lines from one to the next, lines of a brick, the first row
LEFT, RIGHT, BAT, BALL = 48, 112, 172, 6     # the court, the bat's line, lines of the ball (it is four pixels wide)
HUES = (0x44, 0x36, 0x28, 0x1A, 0xC8, 0xA8, 0x86, 0x66)

def rally(rows, n, seed, slow, fast):
    """Plans the whole match: every brick goes on a drum hit, the bat plays the off beats. Returns the fields."""
    rnd = random.Random(seed); snare, kick = set(onsets(rows, 5)), set(onsets(rows, 20))
    worth = lambda f: 3 if f in snare else 2.4 if f in kick else 0.3 if f % 8 == 1 else -9
    low = lambda r: WALL + PITCH * r + TALL              # the ball's line when it touches row r from below
    wall = [[1] * 8 for _ in range(ROWS)]; down = BAT - BALL
    fold = lambda x: LEFT + (lambda u, w: u if u <= w else 2 * w - u)((x - LEFT) % (2 * (RIGHT - 4 - LEFT)), RIGHT - 4 - LEFT)
    def clear(path, skip=None):
        for x, y in path:
            for r in range(ROWS):
                t = WALL + PITCH * r
                if y < t + TALL and y + BALL > t:
                    for c in range(8):
                        if wall[r][c] and (r, c) != skip and x < LEFT + 8 * c + 8 and x + 4 > LEFT + 8 * c: return False
        return True
    def shots(f, x):
        """Every way to take a brick from here, with the way back down, best first."""
        out = []
        for c in range(8):
            r = max((r for r in range(ROWS) if wall[r][c]), default=None)
            if r is None: continue
            y = low(r)
            for t in range(max(6, round((down - y) / fast)), round((down - y) / slow) + 1):
                if f + t >= n: break
                w = worth(f + t)
                if w < 0: continue
                for k in range(-2, 3):                   # straight, or by way of the side walls
                    goal = LEFT + 8 * c + 2; u = goal + k * 2 * (RIGHT - 4 - LEFT)
                    for g in (u, 2 * LEFT - u):
                        v = (g - x) / t
                        if 0.2 < abs(v) < 3.2: out.append((w - abs(abs(v) - 1.1) * 0.5 + rnd.random() * 1.2 - t * 0.012, t, v, r, c))
        out.sort(reverse=True)
        for _, t, v, r, c in out:
            y = low(r); up = [(fold(x + v * j), down + (y - down) * j / t) for j in range(1, t + 1)]
            if not clear(up[:-1]) or not clear(up[-1:], (r, c)): continue
            wall[r][c] = 0; ways = []; last = not any(map(any, wall))
            for d in range(max(6, round((down - y) / fast)), round((down - y) / slow) + 1):
                if f + t + d < n: ways.append((max(0, worth(f + t + d)) - d * 0.03 + rnd.random() * 0.5, d, v))
            ways.sort(reverse=True); good = None
            for _, d, v2 in ways:
                way = [(fold(x + v * t + v2 * j), y + (down - y) * j / d) for j in range(1, d + 1)]
                if last or clear(way): good = way; break
            wall[r][c] = 1
            if good: yield f + t, r, c, up, good
    # a depth-first search, so that the ball never gets stuck
    path, here, budget, rebuilt = [], [shots(1, 78.0)], 1500, []
    while here and budget:
        budget -= 1; s = next(here[-1], None)
        if s is None:
            here.pop()
            if path: wall[path[-1][1]][path[-1][2]] = 1; path.pop()
            if rebuilt and len(path) <= ROWS * 8 - 1: break        # never back through a wall already cleared
            continue
        path.append(s); wall[s[1]][s[2]] = 0
        if not any(map(any, wall)):
            rebuilt.append(s[0])
            if len(rebuilt) == 2: break
            wall = [[1] * 8 for _ in range(ROWS)]
        here.append(shots(s[0] + len(s[4]), s[4][-1][0]))
    balls, bats, hits = [(78.0, down)] * 2, [(1, 78.0)], []
    for f, r, c, up, way in path:
        balls += up + way; hits.append((f, r, c)); bats.append((f + len(way), way[-1][0]))
    return balls, bats, hits, rebuilt

def nib(right): return (-right & 15) << 4              # HMxx for a move of this many pixels to the right

BANDS = (0x58, 0x68, 0x78, 0x88, 0x98, 0xA8, 0xB8, 0xC8)
def spectrum(row, e):
    """Eight bands, high notes at the top: each jumps to a voice's volume and then falls smoothly."""
    e = [v * 0.955 for v in e]
    def up(b, v): e[b] += max(0.0, v - e[b]) * 0.3
    c0, f0, v0, c1, f1, v1 = row
    if v0: b = min(4, 1 + f0 // 6); up(b, v0 / 15); up(b - 1, v0 / 30)
    if v1 and c1 == 15 and f1 == 5: up(2, v1 / 15); up(3, v1 / 20); up(1, v1 / 25)
    elif v1 and c1 == 15: up(7, v1 / 15); up(6, v1 / 20)
    elif v1 and c1 == 8: up(0, v1 / 12)
    elif v1: up(6 - min(2, f1 // 11), min(1, v1 / 12))
    return e

def breakout(rows, n):
    drums = set(onsets(rows, 5)) | set(onsets(rows, 20)); best = None
    for seed in range(60):
        m = rally(rows, n - 90, seed, 2.2 + (seed % 4) * 0.3, 5.2 + (seed // 4 % 3) * 0.8)
        if len(m[3]) < 2: continue
        k = sum(f in drums for f, *_ in m[2]) * 2 + sum(f in drums for f, _ in m[1]) + m[3][1] / 100
        if best is None or k > best[0]: best = k, seed, m
    _, seed, (balls, bats, hits, done) = best
    print(f"match {seed}: {len(hits)} bricks, {sum(f in drums for f, *_ in hits)} of them on a kick or a snare; the walls are cleared at fields {done}")
    s = Free(); go = Free()                              # go: two fields that put the five objects in their places
    lines = {0: [(0, 2), (4, 0x37), (5, 0x37), (0x0A, 0x25)], 1: [(0x0E, 1), (0x0D, 0), (0x0F, 0), (9, 0)], 2: [(0x0B, 0), (0x0C, 0), (0x25, 0), (0x26, 0)], 3: [(0, 0), (1, 0), (0x1B, 0), (0x1C, 0)], 5: [(0x27, 0)], 4: [(0x1D, 0), (0x1E, 0), (0x1F, 0), (0x28, 0)],
             6: [(0x3F, 2), (0x3F, 2), (0x12, 0)], 7: [(0x3F, 2), (0x3F, 2), (0x13, 0)], 8: [(0x3F, 2), (0x3F, 2), (0x14, 0)], 9: [(0x3F, 2), (0x3F, 2), (0x10, 0)], 10: [(0x3F, 2), (0x3F, 2), (0x11, 0)]}
    bat = round(bats[0][1]) - 6; want = [LEFT, 80, bat, bat + 8, round(balls[0][0])]; at = list(START); l = 12
    while at != want:
        step = [max(-7, min(7, w - x)) for w, x in zip(want, at)]; at = [x + d for x, d in zip(at, step)]
        put(lines, l, *[(0x20 + k, nib(step[k])) for k in range(4)]); put(lines, l + 1, (0x24, nib(step[4]))); put(lines, l + 2, (HMOVE, 2)); l += 4
    put(lines, l, (0x20, 0), (0x21, 0), (0x22, 0), (0x23, 0)); put(lines, l + 1, (0x24, 0))
    s.field(lines)
    wall = [[0] * 8 for _ in range(ROWS)]; glow = [0.0] * ROWS; beat = envelope(sorted(drums), n, 0.86); gone = {f: (r, c) for f, r, c in hits}
    bx, px, bi, bars = at[4], at[2], 0, [0.0] * 8
    for f in range(n):
        if f in gone: r, c = gone[f]; wall[r][c] = 0; glow[r] = 1.0
        for start in (1, done[0]):                       # the wall comes back row by row while the ball falls
            if start <= f < start + 2 * ROWS and (f - start) % 2 == 0:
                r = (f - start) // 2
                wall[r] = [int(not any(h == (r, c) and start < g <= f for g, h in gone.items())) for c in range(8)]
        lines = sound(rows, f); put(lines, 0, (0, 2)); put(lines, 3, (0, 0))
        x, y = balls[f] if f < len(balls) else (None, None)
        while bi + 2 < len(bats) and bats[bi + 1][0] < f: bi += 1
        (f0, x0), (f1, x1) = bats[bi], bats[min(bi + 1, len(bats) - 1)]
        u = min(1, max(0, (f - f0) / max(1, min(f1 - f0, 26)))); u = u * u * (3 - 2 * u)
        aim = lambda x, k: max(LEFT, min(RIGHT - 16, round(x) - 6 + (k * 37 % 9 - 4)))      # not always with the bat's middle
        goal = round(aim(x0, bi) + (aim(x1, bi + 1) - aim(x0, bi)) * u); dp = max(-7, min(7, goal - px)); px += dp
        db = 0 if x is None else max(-7, min(7, round(x) - bx)); bx += db
        put(lines, 7, (0x24, nib(db)), (0x22, nib(dp)), (0x23, nib(dp)))
        if db or dp: put(lines, 8, (HMOVE, 2))
        bars = spectrum(rows[f], bars)
        for b in range(8):                               # the song, band by band, on both sides of the court
            l = TOP + 25 + 20 * b; put(lines, l, (0x0E, (2 << round(7 * bars[b])) - 1), front=True); put(lines, l + 16, (0x0E, 1), front=True)
            put(lines, l - 2, (8, BANDS[b]))
        put(lines, 10, (8, 0x08))
        put(lines, TOP + 12, (0x0F, 255)); put(lines, TOP + 18, (0x0F, 0))
        for r in range(ROWS):
            l = TOP + WALL + PITCH * r; g = [sum(3 << 6 - 2 * c for c in range(4) if wall[r][4 * h + c]) for h in (0, 1)]
            col = HUES[r] + 2 * round(2.4 * glow[r]); glow[r] *= 0.85
            if any(g): put(lines, l - 1, (6, col), (7, col))
            put(lines, l, (0x1B, g[0]), (0x1C, g[1])); put(lines, l + TALL, (0x1B, 0), (0x1C, 0))
        put(lines, TOP + 160, (6, 0x46), (7, 0x46)); put(lines, TOP + BAT, (0x1D, 2), (0x1E, 2)); put(lines, TOP + BAT + 4, (0x1D, 0), (0x1E, 0))
        if y is not None: put(lines, TOP + round(y), (ENABL, 2), first=0x0E); put(lines, TOP + round(y) + BALL, (ENABL, 0), first=0x0E)
        s.field(lines)
    return b"", s
START = [73, 73, 71, 71, 71]                             # where a strobe in the third place of a line puts each object

# ------------------------------------------------------------------------------------------------ one pair a line
class Timed:
    """A program that takes one pair on every scanline. IDLE is the pair shown at rest; the pair (2,2) waits out a line more."""
    def __init__(s, idle): s.out = bytearray(); s.pairs = 0; s.idle = idle; s.marks = []
    def field(s, lines, waits=()):
        """lines: {line: (address, byte)}; waits: lines that hold the pair (2,2), each followed by a line without a pair."""
        s.marks.append(len(s.out)); l = 0
        while l < LINES:
            if l in waits: a = v = WSYNC; l += 1; assert l not in lines and l not in waits, l
            elif l in lines: a, v = lines.pop(l); s.pairs += 1
            else: a = v = s.idle
            s.out += bytes((a, v)); l += 1
        assert l == LINES and not lines, lines

class Lines(dict):
    def at(s, l, *ps):
        """Each pair on the first free line from L on."""
        for p in ps:
            while l in s: l += 1
            s[l] = p; l += 1
        return l

# ------------------------------------------------------------------------------------------------ night drive
GROUND, PH = 112, 0xF0                                   # the row of the horizon; the sum that makes the grid's lines
DRIVE = [i("sta", "zp", WSYNC, "L"), i("sta", "zp", HMOVE), i("sta", "zp", 9), i("ldx", "abs", PORT), i("lda", "abs", PORT), i("sta", "zpx", 0),
         i("iny"), i("tya"), i("adc", "zp", PH), i("sta", "zp", PH), i("lda", "imm", 0x60, "C"), i("sbc", "imm", 0), i("bne", "rel", "L")]
CAR = [0x07, 0x1F, 0x3B, 0x31, 0x7F, 0xFF, 0x9F, 0xFF, 0x70, 0x70]   # its left half, from the roof down
SKIES = [(0x81, 0x71, 0x61, 0x53, 0x45, 0x37), (0x91, 0x81, 0x71, 0x61, 0x53, 0x45), (0x61, 0x61, 0x53, 0x45, 0x37, 0x29), (0x71, 0x61, 0x53, 0x43, 0x35, 0x27)]

def drive(rows, n):
    code, at = assemble(DRIVE, ORG); C = at["C"] + 1; s = Timed(0x3F)
    kicks, snares = onsets(rows, 20), onsets(rows, 5); beat = envelope(kicks, n, 0.88); brake = envelope(snares, n, 0.9)
    L = Lines(); L.at(0, (0, 2)); L.at(3, (0, 0))
    L.at(4, (1, 0), (4, 5), (5, 5), (0x0A, 5), (0x0B, 0), (0x0C, 8), (0x0D, 0), (0x0E, 0), (0x0F, 0), (0x1B, 0), (0x1C, 0), (0x1D, 0), (0x1E, 0), (0x1F, 0),
         (0x20, 0), (0x21, 0), (0x22, nib(-1)), (0x23, nib(1)), (0x24, 0), (0x25, 1), (0x26, 0), (0x10, 0), (0x11, 0), (0x14, 0))
    for o, d in ((0, CARX - P0X), (1, CARX + 16 - P1X), (4, 79 - BLX)):
        l = 40 + 20 * o
        while d: k = max(-7, min(7, d)); d -= k; L.at(l, (0x20 + o, nib(k))); L.at(l + 1, (0x20 + o, 0)); l += 2
    s.field(L, range(150, 150 + 2 * 53, 2)); L = Lines(); L.at(0, (0, 2)); L.at(3, (0, 0)); s.field(L, range(10, 10 + 2 * (SHIFT - 53), 2))
    cx = CARX; phase = 0.0; sway = 0.0
    for f in range(n):
        L = Lines(); L.at(0, (0, 2)); L.at(3, (0, 0)); r = rows[f]
        L.at(4, *[(AUD[k], r[k]) for k in range(6) if f == 0 or rows[f - 1][k] != r[k]])
        # the car leans towards the tune's notes
        if r[2]: sway += ((r[1] - 15) * 1.1 - sway) * 0.05
        else: sway *= 0.985
        goal = CARX + round(sway); d = max(-1, min(1, goal - cx)); cx += d
        if d: L.at(12, (0x20, nib(d)), (0x20, 0)); L.at(14, (0x21, nib(d)), (0x21, 0))
        L[TOP + GROUND - M0UP] = (0x12, 0); L[TOP + GROUND - M1UP] = (0x13, 0)
        pal = SKIES[f // 1024 % 4]
        for k, c in zip((-6, 30, 54, 74, 90, 102), pal): L.at(TOP + k, (C, c))
        # the sun: a disc of playfield, with the slots cut in it
        rise = min(1.0, f / 700) ** 0.7 * (1 - max(0.0, (f - 5500) / 586) ** 1.5); yc = GROUND + 44 - 62 * rise; rad = 36 + 3.0 * beat[f]; old = 0; edges = {}
        slot = f / 64 % 1
        for y in range(20, GROUND):
            u = (y - yc) / rad; w = round(6.4 * (1 - u * u) ** 0.5) if abs(u) < 1 else 0; w = max(0, min(8, w))
            t = (y - (yc - 6)) / 9 + 1 - slot                # slots drift down, wider towards the bottom
            if t > 1 and (t % 1) < 0.10 + 0.07 * t: w = 0
            v = 0xFF00 >> w & 255
            if v != old: edges[y] = v; old = v
        for y, v in edges.items(): L.at(TOP + y, (0x0F, v))
        for y, c in ((36, 0x1E), (64, 0x2C), (80, 0x3A), (94, 0x48)): L.at(TOP + y, (8, c))
        g = TOP + GROUND; L.at(g, (C, 0x60), (0x0F, 0), (PH, round(phase) & 255)); phase += 8
        L.at(g + 3, (0x1D, 2), (0x1E, 2), (6, 0x9C), (7, 0x9C), (8, 0x1C))
        L.at(g + 20, (4, 0x15), (5, 0x15)); L.at(g + 42, (4, 0x25), (5, 0x25))
        y = g + 36; z = phase - 8; on = 0
        for l in range(1, 37):                           # the middle line: a dash on every second cell of the grid
            z += l + HORIZON - 255; want = int(8 < l < 34 and math.floor(z / 256) % 2 == 0)
            if want != on: L.at(g + l, (0x1F, 2 * want)); on = want
        for k, b in enumerate(CAR):
            m = int(f"{b:08b}"[::-1], 2) if 0 else b
            L.at(y + 4 * k, (0x1B, b), (0x1C, m))
            if k == 6: L.at(y + 4 * k - 2, (6, 0x42 + 2 * round(3 * brake[f])), (7, 0x42 + 2 * round(3 * brake[f])))
            if k == 7: L.at(y + 4 * k + 2, (6, 0x9A), (7, 0x9A))
        L.at(y + 4 * len(CAR), (0x1B, 0), (0x1C, 0)); L.at(TOP + 193, (0x1D, 0), (0x1E, 0), (4, 5), (5, 5))
        s.field(L, [240, 242, 244, 246, 248, 250])
    return code, s
CARX, P0X, P1X, BLX, M0UP, M1UP, SHIFT = 64, 12, 12, 9, 87, 69, 118
HORIZON = 0xB0                                           # the counter on the first line of the ground

# ------------------------------------------------------------------------------------------------ neon ribbons
RIBBON = [i("iny", lab="L"), i("tya"), i("sta", "zp", 6), i("asl", lab="S"), i("asl"), i("asl"), i("sta", "zp", 0x20), i("eor", "imm", 255, "E"), i("sta", "zp", 7), i("sta", "zp", 0x21),
          i("ldx", "abs", PORT), i("lda", "abs", PORT), i("sta", "zp", WSYNC), i("sta", "zpx", 0), i("bvc", "rel", "L")]
#         NUSIZ0 NUSIZ1 GRP0  GRP1  shifts, backdrop
SCENES = [(0x00, 0x00, 0xFF, 0xFF, 3, 0x00), (0x05, 0x05, 0xFF, 0xFF, 3, 0x00), (0x07, 0x07, 0xFF, 0xFF, 2, 0x80), (0x03, 0x03, 0xFF, 0xFF, 3, 0x60),
          (0x07, 0x07, 0xFF, 0xFF, 3, 0x70), (0x06, 0x06, 0x7E, 0x7E, 2, 0x50), (0x07, 0x07, 0xFF, 0xFF, 2, 0x90), (0x03, 0x03, 0xFF, 0xFF, 3, 0x40),
          (0x07, 0x07, 0xFF, 0xFF, 3, 0x80), (0x06, 0x06, 0xFF, 0xFF, 2, 0x60), (0x07, 0x07, 0xFF, 0xFF, 3, 0x70), (0x05, 0x05, 0xFF, 0xFF, 3, 0x00)]

def ribbons(rows, n):
    code, at = assemble(RIBBON, ORG); s = Timed(HMOVE); drums = onsets(rows, 20) + onsets(rows, 5)
    push = [0] * (n + 16)
    for d in drums:
        for k, v in enumerate(PUSH): push[d + k] = max(push[d + k], v)
    # a field is counted from the line below the picture here: the sync pulse is on line 30, the picture starts on line 70
    ON, top = LINES - TOP - 192, LINES - 192
    L = Lines(); L.at(ON, (0, 2)); L.at(ON + 3, (0, 0))
    L.at(ON + 4, (1, 0), (8, 0), (9, 0), (0x0A, 0), (0x0B, 0), (0x0C, 0), (0x0D, 0), (0x0E, 0), (0x0F, 0), (0x25, 0), (0x26, 0), (0x1D, 0), (0x1E, 0), (0x1F, 0), (0x1B, 0), (0x1C, 0))
    s.field(L); y = LINES + 1;                 # the loader leaves 1 in the counter
    scene = last = None; missed = worst = 0
    @functools.lru_cache(None)
    def move(q, sh):                                     # what the HMOVE after this turn of the loop does to each ribbon
        h = (q << sh & 255) >> 4; right = lambda h: 16 - h if h > 7 else -h
        return right(h), right(h ^ 15)
    for f in range(n):
        r = rows[f]; sc = SCENES[min(len(SCENES) - 1, f // 512)]
        todo = [(AUD[k], r[k]) for k in range(6) if f == 0 or rows[f - 1][k] != r[k]]
        if sc != scene: todo += [(4, sc[0]), (5, sc[1]), (0x1B, sc[2]), (0x1C, sc[3])] + [(at["S"] + k, 0x0A if k < sc[4] else 0xEA) for k in range(3)]; scene = sc
        glow = sc[5]
        if glow != last: todo.append((9, glow)); last = glow
        waits = max(0, 6 - push[f]); first = 2 * waits + len(todo)
        assert first < ON - 1
        L = Lines(); L.at(2 * waits, *todo); L[ON] = (0, 2); L[ON + 3] = (0, 0)
        ys = [y + 1 + l - min(waits, l // 2) for l in range(top + 1)]; y += LINES - waits     # the counter's value on each line
        sw = 9 * math.sin(f / 256 * math.pi); gap = 20 * math.sin(f / 256 * math.pi / 2)
        mv = [move(q & 255, sc[4]) for q in ys]; mv[ON - 1] = mv[ON + 2] = (0, 0)              # a pair on a line takes the HMOVE's place
        tgt = [round(MID + sw + g - ys[top] * phi(move, sc[4], 256, k) / 256 + phi(move, sc[4], ys[top], k) - mean(move, sc[4], k)) % 160 for k, g in ((0, -gap), (1, gap))]
        sums = [[0] * (top + 1) for _ in (0, 1)]; idx = [{}, {}]
        for k in (0, 1):
            for l in range(top - 1, first - 1, -1):
                sums[k][l] = sums[k][l + 1] + mv[l][k]
                if l < top - 3 and l not in L: idx[k].setdefault((RESX + sums[k][l]) % 160, []).append(l)
        def search():
            for off in NEAR:
                for size in range(0, 3 if off == (0, 0) else 2):
                    for S in itertools.combinations(range(ON + 8, top - 1), size):
                        c = [tgt[k] + off[k] + sum(mv[j - 1][k] for j in S) for k in (0, 1)]
                        for a in (0, 1):                 # the ribbon strobed last; its strobe also stops one move of the other
                            for l1 in idx[a].get(c[a] % 160, ()):
                                for l0 in idx[1 - a].get((c[1 - a] + mv[l1 - 1][1 - a]) % 160, ()):
                                    if l0 < l1 and l1 + 1 < min(S, default=999): return ((l0, l1) if a else (l1, l0)), S, off
        (l0, l1), S, off = search(); missed += off != (0, 0); worst = max(worst, *map(abs, off))
        L[l0] = (0x10, 0); L[l1] = (0x11, 0)
        for j in S: L[j] = (0x3F, 0)
        s.field(L, [2 * k for k in range(waits)])
    print("fields placed a few pixels off:", missed, "worst", worst)
    return code, s
RESX, MID = 3, 18
PUSH = (2, 2, 2)                                   # lines (even, or the stripes shimmer) the ribbons turn after a drum hit, field by field
NEAR = sorted(itertools.product(range(-12, 13), repeat=2), key=lambda p: max(map(abs, p)) + 0.1 * sum(map(abs, p)))
_phi = {}
@functools.lru_cache(None)
def mean(move, sh, k): return sum(phi(move, sh, q, k) - q * phi(move, sh, 256, k) / 256 for q in range(256)) / 256
def phi(move, sh, y, k):
    """The sum of the moves from turn 0 to turn Y, over as many rounds of the counter as it takes."""
    if (sh, k) not in _phi:
        t = [0]
        for q in range(256): t.append(t[-1] + move(q, sh)[k])
        _phi[sh, k] = t
    t = _phi[sh, k]; return t[256] * (y >> 8) + t[y & 255]

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("demo"); ap.add_argument("out"); ap.add_argument("--fields", type=int, default=SONG); ap.add_argument("--song", default="../build/rave/kulor.json")
    a = ap.parse_args(); rows = [tuple(r[:6]) for r in json.load(open(a.song))[0]][:SONG]
    import scene, visual
    code, s = {"visual": visual.visual, "candy": scene.candy, "tunnel": scene.tunnel, "twister": scene.twister, "breakout": breakout, "drive": drive, "ribbons": ribbons}[a.demo](rows, SONG); stage1, jump = copier()
    load = b"".join(bytes((ORG + k, c)) for k, c in enumerate(code)) + (bytes((jump, ORG)) if code else b"")
    data = bytes(load + s.out[:s.marks[min(a.fields, len(s.marks) - 1)]]); moves = sum(x != y for x, y in zip(data, data[1:]))
    open(a.out + ".stage1.bin", "wb").write(stage1); open(a.out + ".stream", "wb").write(data)
    open(a.out + ".rows", "w").write("\n".join(" ".join(map(str, r)) for r in rows))
    print(f"{a.demo}: loader {len(stage1)} bytes, program {len(code)} bytes; {a.fields} fields, {s.pairs} writes in the whole song ({s.pairs / SONG:.1f} a field), the port changes {moves} times ({moves / a.fields * 59.92:.0f} a second)")
