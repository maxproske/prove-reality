"""Stationary optical fixtures in the same units as the light model."""

from dataclasses import dataclass
from fractions import Fraction


def lamps(strip):
    """Nominal bright-paper transfer in photon equivalents, before the new optics."""
    if len(strip) != 320 or not set(strip) <= {0, 102}:
        raise ValueError("expected a 320-sample bright-paper plate")
    return [Fraction(323150*100, 128) * ((156 if c else 84) - 52)**2 for c in strip]


def glare(plate, peak=21_000_000_000, dx=0, dy=0):
    """One emission law at all 320 positions, including the calibration marks."""
    for k, n in enumerate(plate):
        y, x = divmod(k, 40)
        u = Fraction(3*(2*x-7), 4) - dx
        v = Fraction(2*(7-2*y), 5) - dy
        yield n + peak*(100/(100+u*u+v*v))**10


def split(plate, a=Fraction(1, 2), b=Fraction(1, 2)):
    for k, n in enumerate(plate):
        y, x = divmod(k, 40)
        yield n if x >= 8 else a*n + b*plate[40*((y+4) % 8)+(x+4) % 8]


def guide(plate, transmission=1):
    """Mix all the light in the first cell, even the spaces between strokes."""
    if len(plate) != 320 or not 0 <= transmission <= 1:
        raise ValueError("invalid plate or transmission")
    first = [k for k in range(320) if k % 40 < 8]
    out = list(plate)
    level = transmission*Fraction(sum(plate[k] for k in first), 64)
    for k in first:
        out[k] = level
    return out


@dataclass(frozen=True)
class Bundle:
    """Fixed wiring. No runtime digit recognition or control signal."""
    cleared: frozenset
    donors: frozenset
    extra: frozenset
    share: Fraction

    def route(self, plate):
        if len(plate) != 320:
            raise ValueError("incomplete plate")
        white = Fraction(sum(plate[k] for k in self.donors), 12)
        pool = sum(plate[k] for k in self.cleared | self.extra)
        ink = (pool + self.share*white) / (12+len(self.extra))
        out = list(plate)
        for k in self.cleared:
            out[k] = white
        for k in self.donors | self.extra:
            out[k] = ink
        return out


def bundle(seven, one, size):
    """Build the three fixtures from two reference glyphs on the original cartridge."""
    if len(seven) != 320 or len(one) != 320 or size not in (21, 30, 31):
        raise ValueError("invalid layout or bundle size")
    last = frozenset(k for k in range(320) if k % 40 >= 32)
    f = frozenset(k for k in last if seven[k])
    g = frozenset(k for k in last if one[k])
    common = f & g
    if (len(f-g), len(g-f), len(common)) != (9, 12, 11) or not {35, 36} <= common:
        raise ValueError("unexpected last cell")
    if size == 21:
        return Bundle(f-g, g-f, frozenset(), Fraction(7, 4))
    untouched = {35, 36} if size == 30 else {35}
    return Bundle(f-g, g-f, common-untouched, Fraction(3))


GROUPS = ((1, 33, 41), (6, 14, 34), (57, 42, 50))


def prism(plate, digit=1, a=Fraction(1, 2), b=Fraction(1, 2)):
    """Two opposite cyclic images of three groups. Never consult the target bitmap."""
    if len(plate) != 320 or digit not in (1, 3) or min(a, b) < 0 or a + b > 1:
        raise ValueError("invalid plate, cell or passive transmission")
    def site(k):
        return 40*(k//8) + 8*digit + k%8

    output = list(plate)
    # Loss affects every position in the selected digit, even a fixed point.
    for k in range(64):
        output[site(k)] *= a+b
    for group in GROUPS:
        x, y, z = map(site, group)
        output[x] = a*plate[y] + b*plate[z]
        output[y] = a*plate[z] + b*plate[x]
        output[z] = a*plate[x] + b*plate[y]
    return output


def quantize(plate):
    return [round(Fraction(n, 1_000_000)) for n in plate]


def fixed(plate, threshold=630_000_000):
    return bytes(n < threshold for n in plate)
