"""Compares the replayed video with the source pictures.

  uv run --no-project python tools/compare.py OUT.mp4 REF [SKIP [full] [each] [thr=N] [order=FILE]]

OUT.mp4 is what Gopher2600 drew (one frame per field); its left two thirds are the picture, the rest is
the input panel. REF is the file convert.py wrote with --ref:
the source scaled to 40x192 and thresholded. The first SKIP frames of OUT.mp4 are the race before the
player starts; after them, field k is compared with source frame k // 2,
or with picture k of REF when "each" is given. With order=FILE, REF is 160x192 and holds each different picture once; FILE has
two bytes a field, which one it shows."""
import subprocess, sys

out, ref = sys.argv[1], open(sys.argv[2], "rb").read()
order = next((open(a[6:], "rb").read() for a in sys.argv[4:] if a.startswith("order=")), None)
if order: order = [order[i] | order[i + 1] << 8 for i in range(0, len(order), 2)]
W, H = 160 if order else 40, 192
skip = int(sys.argv[3]) if len(sys.argv) > 3 else 0
per = 1 if "each" in sys.argv[4:] else 2
crop = "" if "full" in sys.argv[4:] else "crop=iw*2/3:ih:0:0,"   # "full": no input panel, the picture is the whole frame
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-i", out, "-vf", f"{crop}scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
lit = next((int(a[4:]) for a in sys.argv[4:] if a.startswith("thr=")), 128)      # how bright a pixel must be to count as lit
thr = bytes(1 if v >= lit else 0 for v in range(256))
n = exact = bad = 0
worst = (0, -1)
while True:
    g = ff.stdout.read(W * H)
    if len(g) < W * H:
        break
    if skip:
        skip -= 1
        continue
    k = n // per if not order else order[n] if n < len(order) else len(ref)
    r = ref[k * W * H:(k + 1) * W * H]
    if len(r) < W * H:
        print(f"field {n}: no source frame"); break
    d = (int.from_bytes(g.translate(thr), "big") ^ int.from_bytes(r, "big")).bit_count()
    exact += d == 0
    bad += d
    if d > worst[0]:
        worst = (d, n)
    n += 1
ff.wait()
src = len(order) if order else len(ref) // (W * H)
print(f"fields compared: {n} (source frames: {src}, expected fields: {per * src})")
print(f"fields identical to the source picture: {exact} of {n}")
print(f"pixels matching: {n * W * H - bad} of {n * W * H} ({100 * (1 - bad / max(1, n * W * H)):.4f}%)")
if bad:
    print(f"worst field: {worst[1]} with {worst[0]} wrong pixels")
sys.exit(0 if n == per * src and bad == 0 else 1)
