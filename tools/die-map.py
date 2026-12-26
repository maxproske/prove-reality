"""Build docs/die.js from Visual6502 and a hardware/generate.sh checkout."""
import ast
import hashlib
import json
from pathlib import Path
import re
import sys

visual, generated = map(Path, sys.argv[1:])
modules = ['Ready', 'Pla', 'ResetVector', 'ResetStart', 'ClockPad', 'NextPc']


def rows(name, digest):
    raw = (visual / (name + '.js')).read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError('wrong Visual6502 revision')
    for line in raw.decode().splitlines():
        if line.startswith('['):
            yield ast.literal_eval(line.rstrip(', '))


devices = []
for label, gate, a, b, rect, *_ in rows('transdefs', 'd49b4a9b3c4969048ca6a82d5c2338d3699fb96cee25b34e85630854cd8443d2'):
    if label != 't' + str(len(devices)):
        raise ValueError(label)
    devices.append([gate, a, b, *rect, 0])

# A table entry is an index into the proof source, not a verdict.
for bit, name in enumerate(modules):
    text = (generated / 'proofs' / (name + '.antt')).read_text()
    ids = set()
    for gate, a, b, idx in re.findall(r'\((\d+), (\d+), (\d+)\),? +-- t(\d+)\b', text):
        row = devices[int(idx)]
        if row[:3] != list(map(int, (gate, a, b))):
            raise ValueError((name, idx))
        row[-1] |= 1 << bit
        ids.add(int(idx))
    if not ids:
        raise ValueError(name)
    print(name, len(ids))

layers = [[] for _ in range(6)]
for node, _, layer, *points in rows('segdefs', '52bec71bdee12e8bca8bffb15753a9472b17c3e69878f1bb1fc8881ca7356e2e'):
    layers[layer].append([node, *points])

print('Listed', sum(bool(row[-1]) for row in devices), 'of', len(devices))
print('Bounds', [(min(p), max(p)) for p in ([z for layer in layers for row in layer for z in row[i::2]] for i in (1, 2))])
notice = """// Derived from Visual6502 rev D, original by Greg James, www.visual6502.org
// Copyright 2010 Greg James, Brian Silverman, Barry Silverman.
// Layout and this adaptation: https://creativecommons.org/licenses/by-nc-sa/3.0/
// Repacked coordinates and added Rattle module references with tools/die-map.py.
"""
out = Path(__file__).resolve().parents[1] / 'docs' / 'die.js'
with out.open('w') as f:
    f.write(notice)
    for key, value in [('modules', modules), ('devices', devices), ('layers', layers)]:
        f.write('const ' + key + '=' + json.dumps(value, separators=(',', ':')) + ';\n')
