"""Compares two text traces (gref/emu -text, sref): for each column, the first instruction where it differs.

  uv run --no-project python tools/trace_diff.py A.txt B.txt"""
import sys, itertools
names = ["cycle", "PC", "A", "X", "Y", "S", "P", "timer", "bus", "RAM"]
first, n = {}, 0
for n, (a, b) in enumerate(itertools.zip_longest(open(sys.argv[1]), open(sys.argv[2])), 1):
    if a is None or b is None:
        print(f"one trace ends at instruction {n}"); break
    if a != b:
        for name, x, y in zip(names, a.split(), b.split()):
            if x != y and name not in first:
                first[name] = (n, a.strip(), b.strip())
        if "PC" in first or "cycle" in first:
            break
print(f"{n} instructions read")
for name in names:
    if name in first:
        k, a, b = first[name]; print(f"{name:6} first differs at instruction {k}:\n    {a}\n    {b}")
sys.exit(1 if first else 0)
