"""  visual    a music visualizer in the way of Windows Media Player's, drawn from the song's own notes (run through rave.py)
Nothing is guessed from the sound: channel 0 of the song is the melody, so its pitch, its loudness and its phrases are known.
The kaleidoscope takes its number of petals, its size and its colours from the phrase, and sways with the melody's pitch;
the bars are the notes themselves; the kick pushes everything outwards and the snare turns it.
The program is one scanline of: WSYNC, three pairs from the port. They land at cycles 11, 23 and 35, just in time for the
colour, PF1 and PF2 of the line."""
import math
from asm import assemble
from rave import AUD, LINES, ORG, PORT, START, STROBE, TOP, WSYNC, envelope, i, onsets
from scene import HUES, arp, shade

THREE = [i("sta", "zp", WSYNC, "L")] + [i("ldx", "abs", PORT), i("lda", "abs", PORT), i("sta", "zpx", 0)] * 3 + [i("bvc", "rel", "L")]
ROWS, TALL = 48, 4                                       # the kaleidoscope: 48 rows of 4 lines, 18 cells to each side of the middle

class Three:
    def __init__(s): s.out = bytearray(); s.pairs = 0; s.marks = []; s.reg = {}
    def field(s, lines):
        """lines: {(line, place 0 to 2): (address, byte)}"""
        s.marks.append(len(s.out))
        for l in range(LINES):
            for k in range(3):
                p = lines.pop((l, k), None)
                if p and (p[0] in STROBE or s.reg.get(p[0]) != p[1]): s.reg[p[0]] = p[1]; s.pairs += 1; s.out += bytes(p)
                else: s.out += b"\x3f\x3f"
        assert not lines, lines

def melody(rows, n):
    """Pitch in semitones (0 to 1 over the song's range), loudness 0 to 1, and the phrase's own smooth pitch and loudness."""
    div = {1: 15, 4: 2, 5: 2, 12: 6, 13: 6, 6: 31, 7: 31, 15: 93, 8: 400}
    raw = [-12 * math.log2(div.get(r[0], 31) * (r[1] + 1)) if r[2] else None for r in rows[:n]]
    have = sorted(p for p in raw if p is not None); lo, hi = have[len(have) // 50], have[-len(have) // 50]
    pitch, loud, slow, body = [], [], [], []; p = q = 0.5; v = w = 0.0; top = {}
    for f in range(n): top[f // 512] = max(top.get(f // 512, 0), rows[f][2])
    for f in range(n):
        if raw[f] is not None: x = min(1, max(0, (raw[f] - lo) / (hi - lo))); p += (x - p) * 0.5; q += (x - q) * 0.12
        new = (rows[f][2] / max(5, top[f // 512])) ** 0.6 if rows[f][2] else 0
        v = max(new, v * 0.90) if new < v else v + (new - v) * 0.6; w += (new - w) * (0.15 if new > w else 0.035)
        pitch.append(p); loud.append(v); slow.append(q); body.append(w)
    return pitch, loud, slow, body

GRID = [[(math.hypot((k + 0.5) * 6.8, (q - 23.5) * 4), math.atan2(abs(q - 23.5) * 4, (k + 0.5) * 6.8), (k + 0.5) * 6.8, abs(q - 23.5) * 4, (q - 23.5) * 4) for k in range(18)] for q in range(ROWS)]

def visual(rows, n):
    code, _ = assemble(THREE, ORG); s = Three(); kicks, snares = onsets(rows, 20), onsets(rows, 5); beat, clap = envelope(kicks, n, 0.9), envelope(snares, n, 0.93)
    pitch, loud, slow, body = melody(rows, n); pair = arp(rows, n)
    L = {(0, 0): (0, 2), (3, 0): (0, 0)}
    for k, p in enumerate([(1, 0), (4, 0), (5, 0), (0x0A, 1), (0x0B, 0), (0x0C, 8), (8, 0), (9, 0), (0x0D, 0), (0x0E, 0), (0x0F, 0), (0x1B, 0), (0x1C, 0), (0x1D, 0), (0x1E, 0), (0x1F, 0), (0x22, 0), (0x23, 0), (0x24, 0), (0x25, 0), (0x26, 0), (0x20, 0), (0x21, 0)]): L[5 + k, 1] = p
    s.field(L)
    # slow changes: the petals, the turn, the flow outwards; all smooth, so that nothing jumps but the colours
    petals = [5.0] * 4; turn = flow = 0.0; bars = [0.0] * 16; N = 4; held = -99; old = pair[0]
    def mandala(f, r, t, x, y, line): return math.sin(r / 15 - flow * 5 + 1.6 * body[f] * math.cos(N * t + turn * 2 + 2 * slow[f])) > 0.25 - 0.3 * body[f]
    def flower(f, r, t, x, y, line):
        R = 48 + 34 * body[f] + 8 * beat[f] + 6 * loud[f] + (8 + 20 * body[f]) * math.cos(N * t + turn * 3 + 2 * slow[f])
        u = r / R; return 0.74 < u < 1 or u < 0.18 + 0.14 * body[f] + 0.16 * loud[f] or (1.24 < u < 1.42 and body[f] > 0.3)
    def ripple(f, r, t, x, y, line):
        c = 22 + 70 * slow[f]; return math.sin(math.hypot(x - c, y) / 12 - flow * 4) + math.sin(math.hypot(x, y - 90 + 50 * pitch[f]) / 12 - flow * 4) > 0.35
    def keys(f, r, t, x, y, line):
        b = int((line + 96) / 12); return (line + 96) % 12 < 8 and x < 160 * bars[b] - 4
    order = [flower, flower, mandala, keys, ripple, flower, mandala, keys, ripple, mandala, flower, ripple, flower]
    for f in range(n):
        L = {(0, 0): (0, 2), (3, 0): (0, 0)}; l = 5
        for k in range(6):
            if f == 0 or rows[f - 1][k] != rows[f][k]: L[l, 1] = (AUD[k], rows[f][k]); l += 1
        if pair[f] != old: old = pair[f]; N = 3 + int(slow[f] * 97) % 5                     # a new phrase: other petals
        turn += 0.006 + 0.05 * clap[f]; flow += 0.004 + 0.022 * beat[f] + 0.008 * loud[f]
        bars = [v * 0.965 for v in bars]
        def ring(b, v):                                  # a note lights its own bar, and its neighbours a little
            for k, part in ((b, 1), (b - 1, 0.55), (b + 1, 0.55), (b - 2, 0.25), (b + 2, 0.25)):
                if 0 <= k < 16: bars[k] += max(0, part * v - bars[k]) * 0.25
        if rows[f][2]: ring(11 - round(pitch[f] * 9), loud[f])
        if rows[f][5] and rows[f][3] == 6: ring(14 - min(1, rows[f][4] // 16), min(0.8, rows[f][5] / 12))
        sec = f // 512; now, was = order[sec], order[max(0, sec - 1)]; wipe = (f % 512) * 3 if sec else 999
        a, c = pair[f]; ia, ic = HUES.index(a), HUES.index(c)
        for q in range(ROWS):
            l = TOP + q * TALL; y = abs(q - 23.5) * 4; fn = now if y < wipe else was; cells = [fn(f, *g) for g in GRID[q]]
            pf2 = sum(128 >> k for k in range(8) if cells[k]); pf1 = sum(1 << k for k in range(8) if cells[8 + k]); pf0 = sum(128 >> k for k in range(2) if cells[16 + k])
            if fn is keys: hue, lum = RAINBOW[q // 3 * 11 // 16], 0.12 + 0.15 * bars[q // 3]
            else: hue = a if y < 34 or (y < 62 and int(y / 4) % 2) else c; lum = 0.11 + 0.07 * body[f] + 0.06 * (1 - y / 96)
            L[l, 0] = (8, shade(hue, round(lum, 2))); L[l, 1] = (0x0E, pf1); L[l, 2] = (0x0F, pf2); L[l + 1, 0] = (0x0D, pf0)
        L[TOP + 192, 0] = (8, 0); L[TOP + 192, 1] = (0x0E, 0); L[TOP + 192, 2] = (0x0F, 0); L[TOP + 193, 0] = (0x0D, 0)
        s.field(L)
    return code, s
RAINBOW = (0x20, 0xE0, 0xD0, 0xC0, 0xB0, 0xA0, 0x90, 0x80, 0x70, 0x60, 0x50)
