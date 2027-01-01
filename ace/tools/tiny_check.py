"""How loosely the device may time its lines once the small payload runs, and whether the notes sound as written.

  uv run --no-project python tools/tiny_check.py jitter REC [PC]        every line change after the load moved at random, fast emulator
  uv run --no-project python tools/tiny_check.py notes build/tiny-alone   the sound Gopher2600 made against the notes in RAM"""
import math, os, random, subprocess, sys

if sys.argv[1] == "jitter":
    rec = sys.argv[2]; b = rec[:-4]
    end = open(b + ".cyc").read().split()[1]
    def log(r):
        out = subprocess.run(["build/ramlog", r, end, r + ".log", (sys.argv[3:] + ["CF"])[0]], capture_output=True, text=True, check=True).stdout
        d = open(r + ".log", "rb").read(); os.remove(r + ".log"); return out, d
    out, good = log(rec)
    first = int(out.split("cycle ")[1].split(";")[0])
    lines = [l.split() for l in open(rec)]
    random.seed(1)
    def trial(name, move):
        r = f"{b}.jit{name}.rec"
        new = [(int(l[1]) + (move() if l[0] == "A" and int(l[1]) > first else 0), i, l) for i, l in enumerate(lines)]
        new.sort(key=lambda x: (x[0], x[1]))
        open(r, "w").write("".join(f"{l[0]} {c} {' '.join(l[2:])}\n" for c, _, l in new))
        same = log(r)[1] == good; os.remove(r)
        return same
    from concurrent.futures import ThreadPoolExecutor
    jobs = []
    for ms in (1, 2, 3, 4): 
        c = int(ms * 1193.182)
        for k in range(2): jobs.append((f"each change moved at random by up to {ms} ms, trial {k + 1}", f"r{ms}{k}", lambda c=c: random.randint(-c, c)))
    for ms in (-5, -4, -3, 2, 2.5, 3, 4, 5): jobs.append((f"all changes moved by {ms:+} ms", f"s{ms}", lambda c=int(ms * 1193.182): c))
    with ThreadPoolExecutor(4) as ex:
        for (what, *_), ok in zip(jobs, ex.map(lambda j: trial(j[1], j[2]), jobs)): print(("same RAM in every field:  " if ok else "DIFFERENT:                ") + what)
else:
    import array
    b = sys.argv[2]
    s = array.array("h", open(b + ".s16", "rb").read()); ram = open(b + ".ram", "rb").read()
    first = int(open(b + ".first").read().split("cycle ")[1].split(";")[0])
    rate, spf, off = 3579545 / 114, 524, first / 38          # two samples a scanline, one every 38 cycles
    def power(x, f):
        w = 2 * math.pi * f / rate
        return math.hypot(sum(v * math.cos(w * i) for i, v in enumerate(x)), sum(v * math.sin(w * i) for i, v in enumerate(x)))
    n = ok = 0; prev = None
    for f in range(len(ram) // 128):
        m = ram[f * 128:f * 128 + 128]; p = m[0xBF - 0x80]
        if p != prev:
            x = s[int(off + (f + 1) * spf) + 100:][:spf * 8]; mean = sum(x) / len(x); x = [v - mean for v in x]
            # the lead is a square wave of rate / 2 / (AUDF + 1); the bass is on AUDC 1 and has other pitches
            got = max((31, 27, 24, 23, 20, 18, 17, 15, 13, 11), key=lambda a: power(x, rate / 2 / (a + 1)))
            n += 1; ok += got == m[p - 0x80] & 31
            if n == 75: break
        prev = p
    print(f"lead notes whose strongest pitch in the sound is the one in RAM: {ok} of {n} (three times round the song)")
