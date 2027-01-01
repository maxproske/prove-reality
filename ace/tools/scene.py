"""Three more demos for the same route and the same song, each after an effect from a well-loved Atari 2600 demo, with our own
code and pictures (run through rave.py):
  candy     a zooming checkerboard, after Liquid Candy by Noice, with a ball that lands on the snare
  tunnel    a square tunnel and light beams, after Chiphead by Altair
  twister   a twisting column over raster bars, after Bang! by XAYAX
The kick and the snare move things; the arpeggio picks the colours. It swaps two notes every three fields, which would be a
20 Hz strobe, so its two notes are two colours that are on the screen together, and a new phrase brings a new pair."""
import functools, math, re
from asm import assemble
from rave import (AUD, HMOVE, LINES, ORG, PORT, START, TOP, WSYNC, Free, Lines, Timed, envelope, i, nib, onsets, put, sound)

HUES = (0x20, 0xC0, 0x80, 0x50, 0xA0, 0x60, 0xD0, 0x90, 0xE0, 0x70, 0xB0)        # no saturated reds
_pal = [[int(x, 16) for x in q] for q in re.findall(r"\{0x(\w\w),0x(\w\w),0x(\w\w)\}", open("../stella/palette.h").read())]
assert len(_pal) == 128
@functools.lru_cache(None)
def shade(hue, want):
    """The colour of this hue whose luminance (0 to 1, as the eye has it) is nearest to WANT: a new hue, but not a flash."""
    lin = lambda v: v / 255 / 12.92 if v <= 10 else ((v / 255 + 0.055) / 1.055) ** 2.4
    lum = lambda c: sum(k * lin(v) for k, v in zip((0.2126, 0.7152, 0.0722), _pal[c >> 1]))
    return min(range(hue, hue + 16, 2), key=lambda c: abs(lum(c) - want))

def arp(rows, n, hold=20):
    """The two colours of every field: they change when channel 0 starts a phrase with other notes than the last one."""
    pitches = sorted({r[1] for r in rows if r[2]}); hue = {p: HUES[k * 4 % len(HUES)] for k, p in enumerate(pitches)}
    snare = set(onsets(rows, 5)); out, pair, last, silent = [], (0x80, 0x50), -99, 0; switches = []
    for f in range(n):
        v, was = rows[f][2], rows[f - 1][2] if f else 0; new = None; silent = 0 if v else silent + 1
        if v > was:
            notes = [q for q in dict.fromkeys(rows[k][1] for k in range(f, min(n, f + 7)) if rows[k][2])][:2]
            a = hue[notes[0]]; b = hue[notes[1]] if len(notes) > 1 else HUES[(HUES.index(a) + 3) % len(HUES)]; new = a, b
        elif silent > 60 and f in snare: new = HUES[f // 64 % 11], HUES[(f // 64 + 4) % 11]      # only drums: the snare does it
        if new and new != pair and f - last >= hold: pair = new; last = f; switches.append(f)
        out.append(pair)
    print(f"{len(switches)} colour switches"); return out

def settle(s, want, strobes=(0x10, 0x11)):
    """Two blank fields that clear the picture's registers and put the two sprites at WANT (see breakout in rave.py)."""
    lines = {0: [(0, 2), (4, 0), (5, 0), (0x0A, 1)], 1: [(0x0E, 0), (0x0D, 0), (0x0F, 0), (9, 0)], 2: [(0x0B, 0), (0x0C, 0), (0x25, 0), (0x26, 0)], 3: [(0, 0), (1, 0), (0x1B, 0), (0x1C, 0)],
             4: [(0x1D, 0), (0x1E, 0), (0x1F, 0), (0x22, 0)], 5: [(0x23, 0), (0x24, 0)], 9: [(0x3F, 2), (0x3F, 2), (0x10, 0)], 10: [(0x3F, 2), (0x3F, 2), (0x11, 0)]}
    at = list(START[:2]); l = 12
    while at != list(want):
        step = [max(-7, min(7, w - x)) for w, x in zip(want, at)]; at = [x + d for x, d in zip(at, step)]
        put(lines, l, (0x20, nib(step[0])), (0x21, nib(step[1]))); put(lines, l + 2, (HMOVE, 2)); l += 4
    put(lines, l, (0x20, 0), (0x21, 0)); s.field(lines)

def cells(on):
    """PF0, PF1, PF2 of the mirrored playfield for ON(k), k = 0 at the middle of the screen to 19 at its edge."""
    b = [1 if on(k) else 0 for k in range(20)]
    return sum(b[16 + k] << 7 - k for k in range(4)), sum(b[8 + k] << k for k in range(8)), sum(b[k] << 7 - k for k in range(8))

LATE = 0x100                                             # with this bit a pair goes fifth on its line: in time for the next line

# ------------------------------------------------------------------------------------------------ candy
def candy(rows, n):
    s = Free(); kicks, snares = onsets(rows, 20), onsets(rows, 5); beat, clap = envelope(kicks, n, 0.9), envelope(snares, n, 0.9)
    pair = arp(rows, n); x = 64; settle(s, (x, x + 16)); s.field({0: [(0, 2), (4, 5), (5, 5)], 3: [(0, 0), (0x0C, 8)]})
    lands = [snares[0] - 64]                             # in the air when the song starts
    for d in snares + [n + 40]:                          # the ball lands on the snare; a long gap gets a bounce more, a short one none
        gap = d - lands[-1]; k = max(1, round(gap / 64))
        if gap < 40: continue
        start = lands[-1]
        lands += [start + gap * j // k for j in range(1, k + 1)]
    b = 0; drift = 0.0
    for f in range(n):
        lines = sound(rows, f); put(lines, 0, (0, 2)); put(lines, 3, (0, 0))
        goal = 64 + round(15 * math.sin(f / 150)); d = max(-2, min(2, goal - x)); x += d
        put(lines, 7, (0x20, nib(d)), (0x21, nib(d)))
        if d: put(lines, 8, (HMOVE, 2))
        size = 17 + 8 * math.sin(f / 256 * math.pi) + 5 * beat[f]; tall = size * 1.7; drift += 0.35 + 1.1 * clap[f]
        put(lines, 10, *zip((0x0D, 0x0E, 0x0F), cells(lambda k: int((4 * k + 2) / size + 0.5) & 1)))
        a, c = pair[f]; shades = shade(a, 0.10), shade(c, 0.16)
        row = math.floor((0 - 96 - drift) / tall); edge = lambda q: math.ceil(q * tall + 96 + drift)
        put(lines, TOP - 2, (9, shades[row & 1]), (8, shades[~row & 1])); row += 1
        while edge(row) < 192:
            y = max(1, edge(row)); put(lines, TOP + y - 1, (LATE | 8, shades[~row & 1])); put(lines, TOP + y, (9, shades[row & 1])); row += 1
        put(lines, TOP + 193, (9, 0), (8, 0))
        while lands[b + 1] <= f: b += 1
        t0, t1 = lands[b], lands[b + 1]; u = (f - t0) / (t1 - t0); h = min(122, 0.06 * (t1 - t0) ** 2 / 2) * 4 * u * (1 - u)
        squash = max(0, 1 - min(f - t0, t1 - f) / 4) if b else 0; ry = 26 * (1 - 0.22 * squash); cy = 184 - ry - h; old = None
        top = math.ceil(cy - ry); bottom = math.floor(cy + ry)
        for y in range(top, bottom + 2):
            w = (1 - min(1, ((y - cy) / ry) ** 2)) ** 0.5 if y <= bottom else 0; w = min(8, round(8 * w + 0.2)) if y <= bottom else 0
            white = 0x0E - 2 * min(4, max(0, int((y - top) / (2 * ry) * 5.5))); v = (1 << w) - 1
            if v != old and 0 <= y < 193:
                l = TOP + y
                while any(p[0] & LATE or p[0] in (9, 0x1B) for p in lines.get(l, [])): l += 1
                put(lines, l, (0x1B, v), (0x1C, v)); old = v
            if y >= 0 and (y - top) % 9 == 0 and y < bottom: put(lines, TOP + y, (6, white), (7, white)) if len(lines.get(TOP + y, [])) < 2 else put(lines, TOP + y + 1, (6, white), (7, white))
        s.field(lines)
    return b"", s

# ------------------------------------------------------------------------------------------------ tunnel
BEAMS = [i("sta", "zp", WSYNC, "L"), i("sta", "zp", HMOVE), i("ldx", "abs", PORT), i("lda", "abs", PORT), i("sta", "zpx", 0), i("bvc", "rel", "L")]
def tunnel(rows, n):
    code, _ = assemble(BEAMS, ORG); s = Timed(0x3F); kicks, snares = onsets(rows, 20), onsets(rows, 5); flash = envelope(snares, n, 0.93); beat = envelope(kicks, n, 0.9)
    pair = arp(rows, n); L = Lines(); L.at(0, (0, 2)); L.at(3, (0, 0))
    L.at(4, (1, 0), (8, 0), (9, 0), (0x0A, 5), (0x0B, 0), (0x0C, 0), (0x0D, 0), (0x0E, 0), (0x0F, 0), (0x1B, 0), (0x1C, 0), (0x1D, 0), (0x1E, 0), (0x1F, 0), (4, 0x10), (5, 0x10),
         (0x20, nib(2)), (0x21, nib(-2)), (0x22, nib(-1)), (0x23, nib(1)), (0x24, 0), (0x25, 0), (0x26, 0)); s.field(L)
    mid = TOP + 96; depth = 0.0; reg = {}
    for f in range(n):
        L = Lines(); L.at(0, (0, 2)); L.at(3, (0, 0)); r = rows[f]; L.at(4, *[(AUD[k], r[k]) for k in range(6) if f == 0 or rows[f - 1][k] != r[k]])
        depth += 0.012 + 0.055 * beat[f]; col = 2 * round(2 + 5 * flash[f])
        L[mid - 118] = (0x10, 0); L[mid - 122] = (0x11, 0); L[mid - 87] = (0x12, 0); L[mid - 69] = (0x13, 0)
        a, c = pair[f]; want = {6: a + col, 7: c + col}
        L.at(24, *[(k, v) for k, v in want.items() if reg.get(k) != v]); reg.update(want)
        reach = round(66 * min(1, flash[f] * 1.3)) if flash[f] > 0.12 else 0
        for q in range(32):                              # rows of six lines, the tunnel's rings as squares round the middle
            y = abs(q - 15.5); l = TOP + 6 * q
            pf = cells(lambda k: math.floor(3.2 * math.log2(max(k + 0.5, y) + 1.2) - 2 * depth) & 1 and max(k, y) > 1)
            hue = pair[max(0, f - int((y - 0.5) * 2))][0]; want = {8: hue + min(12, 2 * round(0.9 + y * 0.3)), 0x0F: pf[2], 0x0E: pf[1], 0x0D: pf[0]}
            order = (8, 0x0D, 0x0E, 0x0F)
            L.at(l, *[(k, want[k]) for k in order if reg.get(k) != want[k]]); reg.update(want)
        if reach:                                        # the beams: on a snare, drawn back towards the middle as it dies away
            L.at(mid - reach, (0x1D, 2), (0x1E, 2), (0x1B, 0x80), (0x1C, 0x80)); L.at(mid + reach, (0x1D, 0), (0x1E, 0), (0x1B, 0), (0x1C, 0))
        L.at(TOP + 193, *[(k, 0) for k in (0x0D, 0x0E, 0x0F) if reg[k]]); reg.update({0x0D: 0, 0x0E: 0, 0x0F: 0})
        s.field(L)
    return code, s

# ------------------------------------------------------------------------------------------------ twister
def twister(rows, n):
    s = Free(); kicks, snares = onsets(rows, 20), onsets(rows, 5); beat, clap = envelope(kicks, n, 0.88), envelope(snares, n, 0.92); pair = arp(rows, n)
    settle(s, (48, 80)); s.field({0: [(0, 2), (4, 7), (5, 7)], 3: [(0, 0)]}); turn, way, twist = 0.0, 1, 2.0; snare = set(snares)
    for f in range(n):
        if f in snare: way = -way
        lines = sound(rows, f); put(lines, 0, (0, 2)); put(lines, 3, (0, 0)); a, c = pair[f]
        twist += (way * (2.2 + 1.2 * math.sin(f / 200)) - twist) * 0.05; turn += 0.02 + 0.08 * beat[f]
        for q in range(48):
            l = TOP + 4 * q; th = turn + twist * (q - 24) / 24 + 0.5 * math.sin(q / 9 + f / 40) * (0.4 + clap[f]); R = 8.2
            k = next(k for k in (0, 2) if math.sin(th + (k + 0.5) * math.pi / 2) >= 0) if abs(math.sin(th + math.pi / 4)) > 1e-9 else 0
            p, e = sorted(R * math.cos(th + j * math.pi / 2) for j in (k, k + 1)); p, e = round(p) + 8, round(e) + 8
            bits = sum(1 << 15 - j for j in range(max(0, p), min(16, e))); half = min(8, round(R * max(abs(math.cos(th)), abs(math.sin(th)))))
            face = math.sin(th + (k + 0.5) * math.pi / 2); side = abs(math.cos(th + (k + 0.5) * math.pi / 2))
            put(lines, l, (0x0F, 0xFF00 >> half & 255), (0x1B, bits >> 8), (0x1C, bits & 255))
            lit = shade(a, round(0.16 + 0.16 * face, 2)); dim = shade(c, round(0.10 + 0.08 * side, 2))
            put(lines, l + 1, (6, lit), (7, lit)); put(lines, l + 2, (8, dim))
        put(lines, TOP + 192, (0x0F, 0), (0x1B, 0), (0x1C, 0)); back = {}
        for k in range(3):                               # the bars behind: they swing with the bar and jump with the kick
            y = 90 + 62 * math.sin(f / 64 * math.pi / 2 + k * 2.1) - 10 * beat[f] * (k - 1); y = 2 * round(y / 2) + 1
            for j, v in enumerate((2, 4, 6, 8, 6, 4, 2, 0)):
                at = y + 4 * j - 14
                if v or at not in back: back[at] = (c, a, c)[k] + v if v else 0
        for y, v in back.items():
            if 0 < y < 191: put(lines, TOP + y, (9, v), front=True)
        s.field(lines)
    return b"", s
