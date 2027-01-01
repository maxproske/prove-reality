"""Checks a demo made by rave.sh in both emulators:  uv run --no-project --with numpy python tools/rave_check.py DEMO
The same picture in Gopher2600 and Stella (each has its own palette, so colour for colour), the sound registers against the
song's in every field, and how much of the screen ever flashes more than three times a second."""
import sys, numpy as np
d = sys.argv[1]; S = 160 * 192 * 3; bad = False
g, s = (np.memmap(f"build/rave-{d}{e}.rgb", np.uint8, "r") for e in ("", "-stella"))
n = min(len(g), len(s)) // S; g, s = (x[:len(x) // S * S].reshape(-1, 192, 160, 3) for x in (g, s))
pack = lambda f: f[..., 0].astype(np.int64) << 16 | f[..., 1].astype(np.int64) << 8 | f[..., 2]
def same(k, j, seen):
    """Whether recolouring Stella's picture gives Gopher2600's, each colour in the same way as in all the fields before."""
    for c in np.unique(pack(g[k]) << 24 | pack(s[j])):
        a, b = int(c) >> 24, int(c) & 0xFFFFFF
        if seen.setdefault(b, a) != a: return False
    return True
def score(o): return sum(same(k, k + o, {}) for k in range(300, 420, 7))
off = max(range(-3, 4), key=score); seen = {}
ks = [k for k in range(3, n - 3) if 0 <= k + off < len(s)]; diff = [k for k in ks if not same(k, k + off, seen)]
print(f"{d}: {len(ks) - len(diff)} of {len(ks)} fields the same in Gopher2600 and Stella, every pixel, {len(seen)} colours" + (f"; first different {diff[:5]}" if diff else "")); bad |= bool(diff)
alike = [a for a in set(seen.values()) if list(seen.values()).count(a) > 1]
if alike: print(f"{d}: Gopher2600's palette shows two of Stella's colours alike in {len(alike)} cases (hues 1 and 15 at the same brightness)"); bad |= len(alike) > 8
rows = [l.strip() for l in open(f"build/rave-{d}.rows")]; got = [l.strip() for l in open(f"build/rave-{d}.sound")]
at = next((o for o in range(8) if got[o:o + len(rows)][:-1] == rows[:len(got) - o][:-1]), None)
k = len(rows[:len(got) - (at or 0)]) - 1
print(f"{d}: sound registers " + (f"as in Kulor's song in all of {k} fields" if at is not None else "DIFFERENT")); bad |= at is None
# flashes: a pair of opposite changes of a tenth of full luminance or more at one place, where the darker side is below 0.8;
# at every eighth pixel, and for patches of 16 x 12 pixels (about a degree of the eye's field), where thin moving lines average out
v = (s[:, :, ::2].astype(np.float32) / 255); L = np.empty(v.shape[:3], np.float32); lin = np.array([0.2126, 0.7152, 0.0722], np.float32)
for k in range(len(v)): x = v[k]; L[k] = np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4) @ lin
def flashing(v):
    lo, hi, way = v[0].copy(), v[0].copy(), np.zeros(v[0].shape, np.int8); turns = np.zeros(v.shape, np.int8)
    for k in range(1, len(v)):
        x = v[k]; up = (x - lo >= 0.1) & (lo < 0.8) & (way != 1); dn = (hi - x >= 0.1) & (x < 0.8) & (way != -1) & ~up
        turns[k] = up | dn; way[up] = 1; way[dn] = -1
        lo = np.where(up | dn, x, np.minimum(lo, x)); hi = np.where(up | dn, x, np.maximum(hi, x))
    c = np.cumsum(turns, 0, dtype=np.int16); fast = c[60:] - c[:-60] > 6; H, W = fast.shape[1:]; worst = (0, 0); parts = []
    for y in range(0, H - H // 3 + 1, max(1, H // 12)):
        for x in range(0, W - W // 3 + 1, max(1, W // 12)): m = fast[:, y:y + H // 3, x:x + W // 3].mean((1, 2)); worst = max(worst, (float(m.max()), int(m.argmax()))); parts.append([float(m[i:i + 512].max()) for i in range(0, len(m), 512)])
    flashing.parts = [round(100 * max(p)) for p in zip(*parts)]; return worst
dots = flashing(L[:, 2::4, 1::2]); tiles = flashing(L.reshape(len(L), 16, 12, 10, 8).mean((2, 4)))
print(f"{d}: the same by sections of 512 fields, patches: {flashing.parts} %")
print(f"{d}: flashing more than three times in a second, in the worst ninth of the screen: {100 * tiles[0]:.1f}% of its patches (field {tiles[1]}; limit 25%), {100 * dots[0]:.1f}% of its single dots (field {dots[1]}; moving edges count here)"); bad |= tiles[0] > 0.25
sys.exit(bad)
