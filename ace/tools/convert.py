"""Turns a video into the byte stream the player reads from the left controller port.

  uv run --no-project python tools/convert.py VIDEO OUT.stream [--pad LINES] [--frames N] [--ref FILE]

The picture is 40 playfield pixels by 192 scanlines, black and white. Every source frame (30 per second)
is sent as two 262-line fields, nine bytes per scanline, so the stream is 2358 bytes per field. The ninth
byte is a 4-bit sound sample: the sound track at 524 samples per source frame (15720 Hz), one per scanline.
--ref writes the thresholded 40x192 pictures (one byte per pixel, 0 or 1) for the comparison."""
import argparse, subprocess

W, H, LINES = 40, 192, 262
VSYNC, VBLANK, NUSIZ0, NUSIZ1, COLUPF, COLUBK, CTRLPF = 0x00, 0x01, 0x04, 0x05, 0x08, 0x09, 0x0A
AUDC0, AUDC1, AUDV0, AUDV1, GRP0, GRP1, ENAM0, ENAM1, ENABL, VDELP0, VDELP1, VDELBL = 0x15, 0x16, 0x19, 0x1A, 0x1B, 0x1C, 0x1D, 0x1E, 0x1F, 0x25, 0x26, 0x27
SWACNT = 0x81   # $0281: the player writes at $0200+X
IDLE = (0x3F, 0x00)  # an address with no register behind it
TOP = 40        # 3 lines of vertical sync, 37 blank, 192 of picture, 30 blank

def pokes():
    p = {0: (VSYNC, 2), 3: (VSYNC, 0), TOP - 1: (VBLANK, 0), TOP + H: (VBLANK, 2)}
    setup = [(SWACNT, 0), (COLUBK, 0), (COLUPF, 0x0E), (CTRLPF, 0), (VDELP0, 0), (VDELP1, 0), (VDELBL, 0),
             (GRP0, 0), (GRP1, 0), (GRP0, 0), (ENAM0, 0), (ENAM1, 0), (ENABL, 0), (AUDV1, 0), (AUDC1, 0), (AUDC0, 0)]  # AUDC0 = 0: the output is the volume register
    for i, s in enumerate(setup):
        p[4 + i] = s
    return [p.get(i, IDLE) for i in range(LINES)]

POKES = pokes()

def half(b):
    """20 pixels (bytes 0/1) to PF0, PF1, PF2"""
    pf0 = sum(b[i] << (4 + i) for i in range(4))
    pf1 = sum(b[4 + i] << (7 - i) for i in range(8))
    pf2 = sum(b[12 + i] << i for i in range(8))
    return pf0, pf1, pf2

cache = {}
def line(row, poke):
    k = (row, poke)
    if k not in cache:
        l, r = half(row[:20]), half(row[20:])
        cache[k] = bytes([l[0], l[1], l[2], r[0], poke[0], poke[1], r[1], r[2]])
    return cache[k]

BLANK = bytes(W)
def field(pic, snd):
    out = []
    for i in range(LINES):
        row = pic[(i - TOP) * W:(i - TOP + 1) * W] if TOP <= i < TOP + H else BLANK
        out.append(line(row, POKES[i]))
        out.append(snd[i:i + 1])
    return b"".join(out)

def sound(video, n):
    """n 4-bit samples at 15720 Hz: peak-normalised, rounded with the rounding error carried to the next sample"""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vn", "-ac", "1", "-ar", "15720", "-f", "s16le", "-"], stdout=subprocess.PIPE).stdout
    s = list(memoryview(raw[:len(raw) & ~1]).cast("h"))[:n]
    if not s:
        return bytes([8]) * n
    gain = 7.5 / max(1, max(abs(v) for v in s))
    out, err = bytearray(), 0.0
    for v in s:
        t = 7.5 + v * gain + err
        q = min(15, max(0, int(t + 0.5)))
        err = t - q
        out.append(q)
    return bytes(out) + bytes([8]) * (n - len(out))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("out")
    ap.add_argument("--pad", type=int, default=0, help="idle scanlines before the first field")
    ap.add_argument("--frames", type=int, default=0, help="stop after this many source frames")
    ap.add_argument("--ref", help="write the 40x192 reference pictures here")
    a = ap.parse_args()
    cmd = ["ffmpeg", "-v", "error", "-i", a.video, "-vf", f"fps=30,scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-"]
    if a.frames:
        cmd[-3:-3] = ["-frames:v", str(a.frames)]
    ff = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    thr = bytes(1 if v >= 128 else 0 for v in range(256))
    ref = open(a.ref, "wb") if a.ref else None
    n = 0
    total = a.frames or int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", a.video], capture_output=True, text=True).stdout.strip().strip(","))
    snd = sound(a.video, (total + 1) * 2 * LINES)
    with open(a.out, "wb") as out:
        out.write((line(BLANK, IDLE) + b"\x08") * a.pad)
        while True:
            g = ff.stdout.read(W * H)
            if len(g) < W * H:
                break
            pic = g.translate(thr)
            if ref:
                ref.write(pic)
            out.write(field(pic, snd[2 * n * LINES:])); out.write(field(pic, snd[(2 * n + 1) * LINES:]))
            n += 1
        out.write(field(bytes(W * H), bytes([8]) * LINES)[:8 * 9])  # the closing vertical sync, so the last field is a whole frame
    ff.wait()
    print(f"{n} source frames, {2 * n} fields, {a.pad * 9 + 2 * n * LINES * 9 + 72} bytes")

main()
