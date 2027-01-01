"""Puts the whole run together as raw 1120x768 RGB frames on stdout and its sound in a file (run through record.sh):
  the picture from power-on, seven times as wide and four times as tall, and in the bottom right corner, all of a size, the
  128 bytes of RAM and the two joysticks (sticks.py). While the race runs on, sound, sticks and RAM with it, the picture is a
  look at the transistor that is about to fail (die.py); the race is back for BEFORE pictures when it does.
  python record.py REC LOG RGB RAMS S16 NODES STREAM STAGE1 FAULT ENTRY OUT.s16 [FROM TO]"""
import sys, multiprocessing as mp, numpy as np
import die, sticks
W, H = 1120, 768; FADE, CUT, BEFORE = 24, round(die.LENGTH * 59.92), 45
rec, log, rgb, rams, s16, nodes, stream, stage1, fault, entry, out = sys.argv[1:12]
start = sticks.load(rec, log); die.load(nodes); N = len(start)
pic = np.memmap(rgb, np.uint8, "r").reshape(-1, 192, 160, 3); N = min(N, len(pic)); ram = np.fromfile(rams, np.uint8)[:N * 128].reshape(-1, 128)
high = [int(l.split()[2]) for l in open(log)]; keep = [k for k in range(N) if k < 9 or high[k] == 262]   # torn pictures of the takeover are left out
hit = next(k for k in range(N) if start[k] > int(fault)) - 1; demo = next(k for k in range(N) if start[k] > int(entry)); back = hit - BEFORE; away = back - CUT
assert 60 < away and keep[:hit] == list(range(hit))
# the bits, eased so that a counter's low bits do not flicker, and in another colour where the loaded program is
bits = np.unpackbits(ram, axis=1).astype(np.float32); ease = np.empty_like(bits); e = bits[0].copy()
for k in range(N): e += (bits[k] - e) * 0.2; ease[k] = e
one, load = open(stage1, "rb").read(), open(stream, "rb").read(); ours = np.zeros(128, bool); ours[4:4 + len(one)] = True; k = 0; want = {4 + j: b for j, b in enumerate(one)}
while 0xA0 <= load[k] < 0x100: ours[load[k] - 128] = True; want[load[k] - 128] = load[k + 1]; k += 2
want[load[k] - 128] = load[k + 1]                       # the last pair turns the loader's jump to the program
wrong = [a for a, b in want.items() if ram[demo + 30][a] != b or ram[-5][a] != b]; assert not wrong, wrong
viewer = (np.arange(128) >= 4) & (np.arange(128) < 73); CELL = 5
# how busy the port is, 0 to 1, smoothed: the loaded program glows with it
moves = np.histogram(sticks.at, bins=np.append(start[:N], start[N - 1] + 19912))[0].astype(np.float32); moves = np.clip(moves / np.percentile(moves[demo:], 95), 0, 1); busy = np.zeros(N, np.float32); e = 0.0
for k in range(N): e += (moves[k] - e) * 0.15; busy[k] = e
# a byte that changes lights up and cools down
heat = np.zeros((N, 128), np.float32); e = np.zeros(128, np.float32)
for k in range(1, N): e = np.maximum(e * 0.90, e + (ram[k] != ram[k - 1]) * (1 - e) * 0.35); heat[k] = e
def memory(n):
    """The RAM as the bitmap it is: 1,024 bits, 32 across, a square of CELL pixels each; $80 is at the top left."""
    own = (ours if n >= demo else viewer if n > hit else ours & False)[:, None, None]; g = 0.62 + 0.38 * busy[n]; h = heat[n][:, None, None] * (1 - own)
    lo = np.where(own, np.array((74, 34, 4)) * (0.6 + 0.4 * g), np.array((16, 20, 28)) + 20 * h); hi = np.where(own, np.array((255, 168, 48)) * g, np.array((104, 116, 132)) + 110 * h)
    c = (lo + (hi - lo) * ease[n].reshape(128, 8, 1)).reshape(32, 32, 3); return np.repeat(np.repeat(c, CELL, 0), CELL, 1)
def film(n):
    """Picture n of the run."""
    k = n - away
    if 0 <= k < CUT:
        f = die.draw(k / 59.92, W, H); a = min(1, (k + 1) / FADE, (CUT - k) / FADE)
        if a < 1: f = (f * a + np.repeat(np.repeat(pic[n], 4, 0), 7, 1) * (1 - a) + 0.5).astype(np.uint8)
        f = f.copy()
    else: f = np.repeat(np.repeat(pic[n], 4, 0), 7, 1).copy()
    s = sticks.frame(n); h, w = s.shape[:2]; y, x = H - h - 6, W - w - 6; f[y:y + h, x:x + w] = np.clip(s[..., :3] + f[y:y + h, x:x + w] * (1 - s[..., 3:] / 255) + 0.5, 0, 255)
    g = memory(n); y += round((sticks.EDGE + 1) * sticks.Z); x += round(sticks.EDGE * sticks.Z) - 14 - 32 * CELL; f[y:y + 32 * CELL, x:x + 32 * CELL] = g
    return f.tobytes()
if __name__ == "__main__":
    a = np.fromfile(s16, np.int16); end = np.cumsum(high) * 2                                                 # two samples a line
    lo, hi = (int(v) for v in sys.argv[12:14]) if len(sys.argv) > 12 else (0, len(keep)); keep = keep[lo:hi]; np.concatenate([a[end[k] - 524:end[k]] for k in keep]).tofile(out)
    print(f"{len(keep)} frames; the chip from picture {away} to {back}, the fault in {hit}, the demo from {demo}; program of {len(want)} bytes in RAM from the takeover to the end", file=sys.stderr)
    with mp.get_context("fork").Pool(8) as pool:
        for b in pool.imap(film, keep, 4): sys.stdout.buffer.write(b)
