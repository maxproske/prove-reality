"""Do the sound's peaks fall where the film's do?

  uv run --no-project python tools/sync.py VIDEO build/tiny-small

Both sounds get the same treatment: how much the energy of the differenced wave rises over 8 ms, every 2 ms. The song is a
steady 138 beats a minute, so in each 18 s the eighth-note grid is slid until it meets the most of those rises. The two
columns are where it lands, in ms after an exact grid from the film's start; their difference is how late the console is."""
import array, math, subprocess, sys
video, b = sys.argv[1:3]
def rises(x, rate):
    hop = rate * .002; e = []
    for i in range(int(len(x) / hop) - 1):
        k = int(i * hop); e.append(math.log10(1e4 + sum((x[j + 1] - x[j]) ** 2 for j in range(k, k + int(hop)))))
    return [max(0, c - a) for a, c in zip([e[0]] * 4 + e, e)]
orig = array.array("h", subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-ac", "1", "-ar", "31400", "-f", "s16le", "-"], stdout=subprocess.PIPE, check=True).stdout)
mine = array.array("h", open(b + ".s16", "rb").read())
first = int(open(b + ".first").read().split("cycle ")[1].split(";")[0])
o, m = rises(orig, 31400), rises(mine[int(first / 38):], 3579545 / 114)
T = 60 / 138 / 2
def phase(r, a, z):
    best = []
    for p in range(-54, 55):           # 2 ms steps
        ks = range(math.ceil((a - p * .002) / T), int((z - p * .002) / T))
        best.append((sum(r[min(len(r) - 1, max(0, round((k * T + p * .002) / .002)))] for k in ks) / len(ks), -abs(p), p))
    return max(best)[2] * 2
print(f"film's sound {len(orig) / 31400:.2f} s, console's {(len(mine) - first / 38) / (3579545 / 114):.2f} s from the first field")
worst = 0
for a in range(0, 216, 18):
    x, y = phase(o, max(1, a), a + 18), phase(m, max(1, a), a + 18); worst = max(worst, abs(y - x))
    print(f"{a:4}-{a + 18:3} s: film {x:+3d} ms, console {y:+3d} ms, late by {y - x:+d} ms")
print(f"worst {worst} ms; a field is 16.7 ms"); sys.exit(worst > 17)
