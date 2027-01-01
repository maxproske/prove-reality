"""The fault on the chip itself, drawn for tools/record.py: the 6502's layout (docs/die.js, Visual6502 revision D, CC BY-NC-SA
3.0) in grey relief, the way a lidar map shades a landscape: what is higher is lighter. It goes from the whole die down to transistor t53. What every wire holds is what the
transistor model has in the JSR that goes wrong (check/t53.c with T53_DUMP): node 54 holds a 1, t53 comes on and joins it to
node 1167. The pair floats and ought to read 1; the fault is that it reads 0. The heights, the materials and the moving
specks of charge are an illustration."""
import json, math, pathlib, re, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates
T, FULL, NEAR = (2646, 3993), (4477, 5020), 190          # the transistor; the die's middle; units across at the closest
SB, IN, GATE, GND, VCC = 54, 1167, 549, 558, 657; CHANNEL = (2627, 3982, 2657, 4001)
TIMES = dict(zoom=3.2, rest=1.1, gate=0.5, wait=1.1, fall=0.8, hold=1.3); LENGTH = sum(TIMES.values())
ease = lambda u: (lambda u: u * u * u * (10 - 15 * u + 6 * u * u))(min(1, max(0, u)))
begins = lambda name: sum(list(TIMES.values())[:list(TIMES).index(name)])
def load(nodes):
    global SHAPES, BEFORE, AFTER, GRAIN
    js = open(pathlib.Path(__file__).resolve().parents[2] / "docs/die.js").read(); layers = json.loads(re.search(r"const layers=(.*);", js)[1])
    SHAPES = [(k, p[0], np.array(p[1:], np.float32).reshape(-1, 2)) for k in (3, 4, 1, 2, 5, 0) for p in layers[k]]
    SHAPES = [(k, n, p, p.min(0), p.max(0)) for k, n, p in SHAPES]
    rows = [l.split() for l in open(nodes)]; hit = next(k for k, r in enumerate(rows) if r[0] == "1"); BEFORE, AFTER = rows[hit - 1][1], rows[hit][1]
    assert [BEFORE[n] for n in (SB, IN, GATE)] == list("100") and [AFTER[n] for n in (SB, IN, GATE)] == list("001")
    g = np.random.default_rng(3).normal(0, 1, (512, 512)).astype(np.float32); GRAIN = gaussian_filter(g, 0.8, mode="wrap") * 1.8 + gaussian_filter(g, 5, mode="wrap") * 9
def draw(t, W, H):
    """Second t of the shot, W by H."""
    u = ease(t / TIMES["zoom"]); wide = 10000 * W / H; units = math.exp(math.log(wide) + u * (math.log(NEAR) - math.log(wide))); z = W / units; far = (units - NEAR) / (wide - NEAR)
    cx, cy = (T[k] + (FULL[k] - T[k]) * far for k in (0, 1)); gate, fall = ease((t - begins("gate")) / TIMES["gate"]), ease((t - begins("fall")) / TIMES["fall"])
    near = ease((u - 0.72) / 0.28); tilt = math.radians(46) * near; R = int(H / math.cos(tilt) + 160 * near) // 2 * 2    # rows of the surface, seen from above
    def high(n):
        if n in (GND, VCC): return 0
        a, b = int(BEFORE[n]), int(AFTER[n]); return a + (b - a) * (fall if n in (SB, IN) else gate)
    sx, sy = lambda x: (x - cx) * z + W / 2, lambda y: R / 2 - (y - cy) * z
    lo, hi = np.array([cx - units / 2, cy - R / 2 / z]), np.array([cx + units / 2, cy + R / 2 / z])
    S = 2; img = {k: Image.new("L", (W * S, R * S)) for k in ("diff", "poly", "metal", "lit", "gate", "litm")}; pen = {k: ImageDraw.Draw(v) for k, v in img.items()}
    for k, n, p, a, b in SHAPES:
        if b[0] < lo[0] or a[0] > hi[0] or b[1] < lo[1] or a[1] > hi[1]: continue
        q = np.empty_like(p); q[:, 0] = sx(p[:, 0]) * S; q[:, 1] = sy(p[:, 1]) * S; q = [tuple(v) for v in q.tolist()]; h = high(n)
        pen["metal" if k == 0 else "poly" if k == 5 else "diff"].polygon(q, fill=255)
        share = 1 if n in (SB, IN) else 1 - near            # up close only the wires of this story stay lit
        if k == 5: pen["lit"].polygon(q, fill=0); pen["gate"].polygon(q, fill=round(255 * h * (1 if n == GATE else 1 - near)))
        elif k == 0: pen["litm"].polygon(q, fill=round(255 * h * share))
        else: pen["lit"].polygon(q, fill=round(255 * h * share))
    box = [sx(CHANNEL[0]) * S, sy(CHANNEL[3]) * S, sx(CHANNEL[2]) * S, sy(CHANNEL[1]) * S]; pen["diff"].rectangle(box, fill=255)
    m = {k: np.asarray(v.reduce(S), np.float32) / 255 for k, v in img.items()}; strip = 1 - 0.93 * near      # the metal is peeled off to show the switch under it
    soft = lambda v, w: gaussian_filter(v, max(0.5, w * z)); diff, poly, metal = soft(m["diff"], 0.9), soft(m["poly"], 0.9), soft(m["metal"], 1.1)
    h = 5.5 * (1 - diff) + 6 * poly; h = h + metal * strip * (soft(h, 3) - h + 9); h *= z * (0.35 + 0.65 * near)     # heights in pixels
    M = m["metal"] * strip; c = 0.20 + 0.10 * (1 - m["diff"]); c = c + (0.50 - c) * m["poly"]; c = c + (0.72 - c) * M          # lighter by height
    yy, xx = np.mgrid[0:R, 0:W].astype(np.float32); gx, gy = (xx - W / 2) / z + cx, cy - (yy - R / 2) / z
    grain = map_coordinates(GRAIN, [gy * 2.2 % 511, gx * 2.2 % 511], order=1, mode="wrap") if z > 0.5 else np.zeros_like(h); h += grain * 0.02 * z * near
    dy, dx = np.gradient(h); n = np.sqrt(dx * dx + dy * dy + 1); light = np.array((-0.52, -0.50, 0.69)); diffuse = np.clip((-dx * light[0] - dy * light[1] + light[2]) / n, 0, None)
    pit = np.clip(1 - np.clip(gaussian_filter(h, max(1, 5 * z)) - h, 0, None) / (7 * z + 1), 0.35, 1)             # deep places get less light
    c = c * (0.12 + 1.25 * diffuse) * pit
    # what the wires hold, as light from inside them, and the charge itself as specks
    lit = m["lit"] * (1 - m["poly"]) * (1 - M) + m["litm"] * M * 0.8; on = m["gate"] * (1 - M)
    ch = np.zeros_like(h); x0, y0, x1, y1 = (round(v / S) for v in box); ch[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = gate * near
    for v, a in ((lit, 0.16 + 0.26 * near), (on, 0.10 + 0.13 * near), (ch * m["poly"], 0.07)): c = c + v * a + gaussian_filter(v, max(1, 5 * z)) * 0.16 * near
    if near > 0.5:
        rnd = np.random.default_rng(5); alive = (1 - ease((fall - 0.35) / 0.65)) * ease((near - 0.5) * 2)
        for _ in range(46):
            a, b, s = rnd.uniform(0, 1, 2), rnd.uniform(0, 6.28, 2), rnd.uniform(1.2, 2.6, 2); px = 2631 + 32 * a[0] + 2.2 * math.sin(t * s[0] + b[0]); py = 3944 + 33 * a[1] + 2.2 * math.sin(t * s[1] + b[1])
            go = ease(min(1, max(0, (fall * 1.5 - 0.5 * a[0])))) if a[1] > 0.45 else 0; py += go * (3992 - py); px += go * 0.6 * (2642 - px)   # some set out through the channel, and are gone
            X, Y, r = sx(px), sy(py), 1.25 * z; i0, i1, j0, j1 = (int(v) for v in (max(0, Y - 3 * r), min(R, Y + 3 * r), max(0, X - 3 * r), min(W, X + 3 * r)))
            if i1 > i0 and j1 > j0 and alive > 0: g = np.exp(-((xx[i0:i1, j0:j1] - X) ** 2 + (yy[i0:i1, j0:j1] - Y) ** 2) / (r * r) * 1.3) * alive; c[i0:i1, j0:j1] = c[i0:i1, j0:j1] * (1 - g) + g
    # the surface seen from a slant: every screen pixel takes the nearest row that reaches as high (rows run from the front)
    co, si = math.cos(tilt), math.sin(tilt); up = lambda row, hh: (R / 2 - row) * co + hh * si             # height on the screen above its middle
    if near > 0:
        Y = np.maximum.accumulate(up(yy, h)[::-1], axis=0); big = 1e5; flat = (Y + np.arange(W) * big).T.ravel(); want = ((np.arange(H)[::-1] - H / 2)[None, :] + np.arange(W)[:, None] * big).ravel()
        r = np.clip(np.searchsorted(flat, want).reshape(W, H) - np.arange(W)[:, None] * R, 0, R - 1).T; c = c[R - 1 - r[::-1][::-1], np.arange(W)[None, :]]
    c = np.clip(c, 0, 1) ** 0.9 * (0.55 + 0.45 * ease((u - 0.9) / 0.1))                                        # darker while the wires rush past, so that they do not flash
    v = ((np.mgrid[0:H, 0:W][1] - W / 2) / W) ** 2 + ((np.mgrid[0:H, 0:W][0] - H / 2) / H) ** 2; c *= 1 - 0.7 * near * v
    return np.repeat((c * 255).astype(np.uint8)[..., None], 3, 2)
