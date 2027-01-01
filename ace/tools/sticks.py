"""The two joysticks of a recording, drawn for tools/record.py.
Every press and release is the recording's own. Where a hand could have made them the sticks move like one: they start a
little early, pass the contact at the recorded moment, lean a few degrees off the axis, and drift. Where the lines change
thousands of times a second no hand is left: a stick snaps to another of the states the port really had in that very
picture, thirty times a second."""
import bisect, math, numpy as np
S, GAP, EDGE, Z = 150, 14, 16, 160 / 148; TW, H = round((S + 2 * EDGE) * Z), round((S + 2 * EDGE) * Z); STEP = round((S + GAP) * Z); W = STEP + TW       # drawn in units of 1/Z pixel
HZ = 1193182
FAST = HZ / 40                                           # two changes of one stick closer than this are no hand's
yy, xx = (np.mgrid[0:H, 0:TW].astype(np.float32) + 0.5) / Z; CX, CY = EDGE + S / 2, EDGE + S / 2 + 6
cover = lambda d: np.clip(0.5 - d * Z, 0, 1)[..., None]      # a signed distance in pixels to how much of the pixel is inside
soft = lambda d, w: np.clip(0.5 - d / w, 0, 1)[..., None] ** 2
disc = lambda x, y, r: np.hypot(xx - x, yy - y) - r
def box(x, y, half, r): a, b = np.abs(xx - x) - half + r, np.abs(yy - y) - half + r; return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r
def over(p, a, c): return p * (1 - a) + a * np.array(c, np.float32)
def rod(x0, y0, x1, y1, r0, r1):
    dx, dy = x1 - x0, y1 - y0; u = np.clip(((xx - x0) * dx + (yy - y0) * dy) / (dx * dx + dy * dy + 1e-6), 0, 1)
    return np.hypot(xx - x0 - u * dx, yy - y0 - u * dy) - (r0 + (r1 - r0) * u)
def plate():
    """The black case, and how much of every pixel it covers with its shadow."""
    m = EDGE + S / 2; body = box(m, m, S / 2 - 1, 15)
    shadow = 0.55 * soft(box(m, m + 4, S / 2 - 2, 16), 22); a = cover(body); alpha = a + (1 - a) * shadow
    light = (38 - 14 * (yy - EDGE) / S)[..., None]; q = np.repeat(light, 3, 2) * np.array([1, 1, 1.06], np.float32)
    return over(q, cover(np.abs(body + 2) - 0.8), (74, 74, 80)), a, alpha
def base():
    q, a, alpha = plate()
    q = over(q, cover(np.abs(disc(CX, CY, 51)) - 2.2), (226, 104, 34))
    for r, c in ((42, 15), (36, 27), (30, 17), (24, 30), (17, 14)): q = over(q, cover(disc(CX, CY, r)), (c, c, c + 2))
    return q * a, alpha                              # premultiplied
BASE, ALPHA = base()
def draw(x, y, fire):
    """One stick leaning to (x, y), each -1 to 1, its button pressed by 0 to 1."""
    p = BASE; bx, by = EDGE + 23, EDGE + 23
    p = over(p, cover(disc(bx, by, 14)), (12, 12, 14)); p = over(p, cover(disc(bx, by + 1.5 * fire, 11.5 - 0.8 * fire)), (206 + 49 * fire, 44 + 40 * fire, 30 + 26 * fire))
    p = over(p, 0.45 * (1 - fire) * cover(disc(bx - 3, by - 4, 3.5)), (255, 190, 170))
    tx, ty = CX + 34 * x, CY - 13 + 31 * y
    p = over(p, 0.5 * soft(rod(CX + 3, CY + 5, tx + 8, ty + 17, 9, 14), 9), (0, 0, 0))
    d = rod(CX, CY, tx, ty, 9, 12.5); p = over(p, cover(d), (48, 48, 54)); p = over(p, cover(d + 4), (66, 66, 73))
    p = over(p, cover(disc(tx, ty, 16)), (92, 92, 100)); p = over(p, cover(disc(tx, ty - 1, 14)), (126, 126, 136)); return over(p, 0.5 * soft(disc(tx - 4, ty - 5, 5), 7), (225, 225, 235))

def load(rec, log):
    """Reads the recording and gref's list of frames; frame(n) draws from them."""
    global at, val, fat, fval, start, stop, HAND
    A, F = [(0, 0xFF)], [(0, 0x3F)]
    for l in open(rec):
        k, c, v = l.split()[:3]
        if k == "A": A.append((int(c), int(v, 16)))
        elif k == "F": F.append((int(c), int(v, 16)))
    at, val = (np.array(z) for z in zip(*A)); fat, fval = (np.array(z) for z in zip(*F))
    start = [int(l.split()[1]) for l in open(log)]; stop = start[1:] + [start[-1] + 19912]; HAND = [events(p) for p in (0, 1)]
    return start
def lean(v, port):
    n = ~(int(v) >> (4 if port == 0 else 0)) & 15; x, y = (n >> 3 & 1) - (n >> 2 & 1), (n >> 1 & 1) - (n & 1); m = math.hypot(x, y) or 1; return x / m, y / m
def events(port):
    """(cycle, lean) where this stick's direction changes, and the cycle from which it is too fast for a hand."""
    out = [(-HZ, (0, 0))]
    for c, v in zip(at[:4000], val[:4000]):
        d = lean(v, port)
        if d != out[-1][1]:
            if len(out) > 2 and c - out[-1][0] < FAST: return out[:-1], out[-1][0]
            out.append((int(c), d))
    return out, int(at[-1]) + HZ
def wander(t, seed): return sum(math.sin(t * w + seed * 2.3 * k) / k for k, w in enumerate((1.1, 2.7, 5.9, 9.3), 1)) / 2
def snap(port, n):
    """The fast part: one of the leans the port had in picture n (or the one before), a far jump from the last; None if it lay still."""
    n -= (n + port) % 2; i, j = np.searchsorted(at, (start[n], stop[n])); d = sorted({lean(v, port) for v in val[i:j]} - {(0, 0)}, key=lambda q: math.atan2(q[1], q[0]))
    if not d: return None
    k = (n + port) // 2; (x, y), a = d[(k * max(1, len(d) // 2) + k // 2 + port) % len(d)], 0.16 * math.sin(k * 2.4 + port); return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
def hand(ev, port, t):
    """Where a hand has the stick at second t."""
    pos = np.zeros(2); now = bisect.bisect_right(ev, t + 0.2, key=lambda e: e[0] / HZ)
    for n in range(max(0, now - 4), now):
        c, (x, y) = ev[n]; rnd = np.random.default_rng((11, port, n))
        turn, far, early, late, bow = rnd.normal(0, 0.16), rnd.uniform(0.86, 1.0), rnd.uniform(0.09, 0.14), rnd.uniform(0.11, 0.17), rnd.normal(0, 0.12); s = c / HZ
        if t <= s - early: continue
        if x or y:
            a = math.atan2(y, x) + turn + 0.06 * wander(t, port + 1); far += 0.03 * wander(t, port + 5); goal = np.array([math.cos(a), math.sin(a)]) * far
        else: goal = np.zeros(2); s += 0.05                 # the spring brings it back, after the contact opens
        u = min(1, (t - s + early) / (early + late)); k = u ** 3 * (10 - 15 * u + 6 * u * u); step = goal - pos
        past = 0.07 * math.sin(min(1, max(0, (t - s - late) / 0.22)) * 2 * math.pi) * math.exp(-4 * max(0, t - s - late))   # a little too far, and back
        pos = pos + step * (k + past) + np.array([-step[1], step[0]]) * bow * math.sin(math.pi * u)
    return pos + 0.018 * np.array([wander(t, port + 7), wander(t, port + 9)])
def press(port, t0, t1):
    """The button: how far down it is, eased over 60 ms; a press shorter than a frame counts by its share of it."""
    def down(c): return 1 - (int(fval[np.searchsorted(fat, c, "right") - 1]) >> (4 + port) & 1)
    return float(np.mean([down(max(0, t0 + (t1 - t0) * k / 8 - j * 0.01 * HZ)) for k in range(8) for j in range(6)]))
def frame(n):
    t0, t1 = start[n], stop[n]; out = np.zeros((H, W, 4), np.float32)
    for port in (0, 1):
        (ev, fast) = HAND[port]; pos = hand(ev, port, (t0 + t1) / 2 / HZ) if t1 < fast else snap(port, n) or (0, 0); pic = draw(*pos, press(port, t0, t1))
        x = port * STEP; tile = np.concatenate([pic, 255 * ALPHA], 2); out[:, x:x + TW] = tile + out[:, x:x + TW] * (1 - ALPHA)
    return out                                           # premultiplied, 0 to 255
