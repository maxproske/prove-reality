"""Compares the replayed video with the source pictures.

  uv run --no-project python tools/compare.py OUT.mp4 REF [SKIP]

OUT.mp4 is what Gopher2600 drew (one frame per field); its left two thirds are the picture, the rest is
the input panel. REF is the file convert.py wrote with --ref:
the source scaled to 40x192 and thresholded. The first SKIP frames of OUT.mp4 are the race before the
player starts; after them, field k is compared with source frame k // 2."""
import subprocess, sys

W, H = 40, 192
out, ref = sys.argv[1], open(sys.argv[2], "rb").read()
skip = int(sys.argv[3]) if len(sys.argv) > 3 else 0
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-i", out, "-vf", f"crop=iw*2/3:ih:0:0,scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
thr = bytes(1 if v >= 128 else 0 for v in range(256))
n = exact = bad = 0
worst = (0, -1)
while True:
    g = ff.stdout.read(W * H)
    if len(g) < W * H:
        break
    if skip:
        skip -= 1
        continue
    r = ref[(n // 2) * W * H:(n // 2 + 1) * W * H]
    if len(r) < W * H:
        print(f"field {n}: no source frame"); break
    d = (int.from_bytes(g.translate(thr), "big") ^ int.from_bytes(r, "big")).bit_count()
    exact += d == 0
    bad += d
    if d > worst[0]:
        worst = (d, n)
    n += 1
ff.wait()
src = len(ref) // (W * H)
print(f"fields compared: {n} (source frames: {src}, expected fields: {2 * src})")
print(f"fields identical to the source picture: {exact} of {n}")
print(f"pixels matching: {n * W * H - bad} of {n * W * H} ({100 * (1 - bad / max(1, n * W * H)):.4f}%)")
if bad:
    print(f"worst field: {worst[1]} with {worst[0]} wrong pixels")
sys.exit(0 if n == 2 * src and bad == 0 else 1)
