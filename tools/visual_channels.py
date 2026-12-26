"""Index incident channels once, preserving Visual6502 order and duplicate devices."""


def index(edges):
    devices, adjacent = {}, {}
    for i, gate, a, b in edges:
        for n in (a,) if a == b else (a, b):
            devices.setdefault(n, []).append((i, (gate, a, b)))
            adjacent.setdefault(n, []).append((gate, a + b - n))
    return devices, adjacent
