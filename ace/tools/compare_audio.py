"""Checks the sound Gopher2600 produced against the samples that were sent.

  uv run --no-project python tools/compare_audio.py SOUND.s16 STREAM PAD

SOUND.s16 is gref's -audio output (two samples per scanline, from power-on). STREAM is the port stream;
every ninth byte is the 4-bit sample the player writes to AUDV0 on that scanline. With AUDC0 = 0 and the
second channel silent, Gopher2600's output for volume v is LEVEL[v]. Of its two samples for a scanline
the first is the level sent for that line. The second is a mean over 38 CPU cycles (Gopher2600 sums the
volume every cycle), of which the last four already have the next line's volume."""
import sys

LEVEL = [0, 1056, 2047, 2978, 3854, 4681, 5461, 6199, 6898, 7561, 8191, 8791, 9362, 9906, 10425, 10922]
raw = open(sys.argv[1], "rb").read()
got = memoryview(raw[:len(raw) & ~1]).cast("h")
pad = int(sys.argv[3])
# skip the idle lines and the first field, in which the sound registers are still being set up
sent = open(sys.argv[2], "rb").read()[8::9][pad + 262:]
want = [LEVEL[v] for v in sent]
half = [LEVEL[(34 * a + 4 * b) // 38] for a, b in zip(sent, sent[1:] + sent[-1:])]
guess = len(got) - 2 * len(want)
best = (-1, 0)
mid = len(want) // 2  # the song starts with silence, which fits any offset
for o in range(max(0, guess - 1500), guess + 1500):
    m = sum(1 for i in range(mid, mid + 6000, 5) if 0 <= o + 2 * i < len(got) and got[o + 2 * i] == want[i])
    if m > best[0]:
        best = (m, o)
o = best[1]
n = min(len(want), (len(got) - o) // 2)
bad = sum(1 for i in range(n) if got[o + 2 * i] != want[i] or got[o + 2 * i + 1] != half[i])
print(f"sound: {n} scanlines compared ({len(want) - n} at the very end were not yet written out by Gopher2600), {n - bad} with exactly the levels that follow from what was sent")
sys.exit(0 if bad == 0 and n > 0 else 1)
