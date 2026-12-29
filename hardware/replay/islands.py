"""Locate charge-sharing experiments in a raw replay or the packed joint history."""
import argparse
import ast
import hashlib
import mmap
import re
import struct
import sys
from contextlib import ExitStack
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from visual_channels import index

CPU, TIA = 1725, 2660
HEADER = struct.Struct("=6i")
STRIDE = HEADER.size + CPU + TIA
WIRES = CPU + TIA
BITS = 64 * 57
BYTES = BITS // 8
SAMPLES = 92_452_094  # Includes the final transition back to CPU row 61,867,261.
ARCHIVE = {
    "keys": (444_533_760, "4727f3bc79c004a9edc1c9683075e1926d96ce7ec18242f90d2e0459fc00f7c4"),
    "columns": (908_879_136, "6f261c5bcaffdca7d5e5e3c1052d58794ceafdcb1e2fe2d74eed64c62b88f356"),
}
# A --549-- SB --1060-- IDB --859-- B. Each interval includes its endpoints.
SHAPES = {"A": (0, 1), "B": (2, 3), "AC": (0, 2), "CB": (1, 3), "ACB": (0, 3)}
GATES = (549, 1060, 859)


@dataclass(frozen=True)
class Query:
    name: str
    sites: tuple
    high: tuple
    low: tuple
    old_high: tuple
    old_low: tuple


def lanes():
    source = (Path(__file__).resolve().parents[1] / "PrechargeLoads.antt").read_text()
    rows = ast.literal_eval(source.split("\nlanes = ")[1].split("\n\n")[0])
    if len(rows) != 8 or any(len(row) != 4 for row in rows):
        raise ValueError("expected eight four-terminal lanes")
    return rows


def channels(visual):
    data = (visual / "transdefs.js").read_bytes()
    if hashlib.sha256(data).hexdigest() != "d49b4a9b3c4969048ca6a82d5c2338d3699fb96cee25b34e85630854cd8443d2":
        raise ValueError("expected pinned Visual6502 transdefs.js")
    edges = [tuple(map(int, m)) for m in re.findall(rb"'t(\d+)', *(\d+), *(\d+), *(\d+)", data)]
    if [d[0] for d in edges] != list(range(3510)):
        raise ValueError("incomplete transistor list")
    return index(edges)[1]


def compile_queries(rows, adjacent):
    for bit, row in enumerate(rows):
        for name, (a, b) in SHAPES.items():
            sites = row[a:b + 1]
            internal = {(i, g, j) for i in sites for g, j in adjacent[i] if j in sites}
            expected = {(row[i], GATES[i], row[i + 1]) for i in range(a, b)}
            if internal != expected | {(j, g, i) for i, g, j in expected}:
                raise ValueError(f"unexpected internal switches for {name}{bit}")
            high = GATES[a:b]
            low = {943} | {g for i in sites for g, j in adjacent[i] if j not in sites}
            if low.intersection(high):
                raise ValueError(f"gate also drives an external switch for {name}{bit}")
            # SB and IDB store charge. A must have been empty only when
            # it is the sole load. B has no storage in the switch model.
            buses = tuple(i for i in row[1:3] if i in sites)
            empty = (row[0],) if b < 3 else ()
            yield Query(f"{name}{bit}", sites, high, tuple(sorted(low)), buses, empty)


def mapping(stack, path):
    with path.open("rb") as source:
        return stack.enter_context(mmap.mmap(source.fileno(), 0, access=mmap.ACCESS_READ))


class Packed:
    first = 0

    def __init__(self, stack, keys, columns, count):
        if sys.byteorder != "little":
            raise ValueError("packed replay needs a little-endian host")
        if len(keys) != (count + 3 + BITS - 1) // BITS * WIRES * 4 or len(columns) % BYTES:
            raise ValueError("wrong packed dimensions")
        self.keys = stack.enter_context(memoryview(keys).cast("I"))
        self.columns = stack.enter_context(memoryview(columns))
        self.words = stack.enter_context(self.columns.cast("Q"))
        self.count = count

    @classmethod
    def open(cls, stack, path, digest):
        blobs = []
        for name, (size, expected) in ARCHIVE.items():
            data = mapping(stack, path / name)
            if len(data) != size or (digest and hashlib.sha256(data).hexdigest() != expected):
                raise ValueError(f"unexpected packed replay {name}")
            blobs.append(data)
        return cls(stack, *blobs, SAMPLES)

    def at(self, k, n):
        page, bit = divmod(k + 3, 64)
        key = self.keys[page // 57 * WIRES + TIA + n]
        return self.words[key * 57 + page % 57] >> (bit if page else k) & 1

    def blocks(self, stop):
        for tile in range((stop + 3 + BITS - 1) // BITS):
            base = tile * WIRES + TIA
            start = max(0, tile * BITS - 3)
            end = min(stop, (tile + 1) * BITS - 3)

            def read(n, base=base, gap=tile == 0):
                pos = self.keys[base + n] * BYTES
                if pos + BYTES > len(self.columns):
                    raise ValueError("packed column outside file")
                x = int.from_bytes(self.columns[pos:pos + BYTES], "little")
                if gap:
                    x = (x & ((1 << 61) - 1)) | (x >> 64 << 61)
                return x

            yield start, end - start, read


class Rows:
    def __init__(self, data):
        self.data = data
        self.count, extra = divmod(len(data), STRIDE)
        if extra or not self.count:
            raise ValueError("partial or missing raw replay row")
        self.first = HEADER.unpack_from(data)[0]
        for i in range(self.count):
            if HEADER.unpack_from(data, STRIDE * i)[0] != self.first + i:
                raise ValueError(f"nonconsecutive raw rows at offset {i}")

    def at(self, k, n):
        bit = self.data[k * STRIDE + HEADER.size + n]
        if bit > 1:
            raise ValueError("expected a binary node")
        return bit

    def blocks(self, stop):
        for start in range(0, stop, BITS):
            end = min(start + BITS, stop)

            def read(n, start=start, end=end):
                data = self.data[start * STRIDE + HEADER.size + n:end * STRIDE:STRIDE]
                if data.translate(None, b"\0\1"):
                    raise ValueError("expected a binary node")
                return int(data[::-1].translate(BINARY), 2)

            yield start, end - start, read


BINARY = bytes.maketrans(b"\0\1", b"01")


class Report:
    """Stream the little-endian bitmap into a digest, even across unaligned blocks."""

    def __init__(self, first, probe):
        self.first = first
        self.probe = probe
        self.hits = self.before = self.errors = 0
        self.at = False
        self.earliest = self.latest = self.bad = None
        self.hash = hashlib.sha256()
        self.bits = self.tail = 0

    def add(self, start, width, hits, errors):
        base = self.first + start
        pos = self.probe - base
        self.hits += hits.bit_count()
        if hits:
            if self.earliest is None:
                self.earliest = base + (hits & -hits).bit_length() - 1
            self.latest = base + hits.bit_length() - 1
            self.before += (hits & ((1 << min(max(pos, 0), width)) - 1)).bit_count()
            if 0 <= pos < width:
                self.at = bool(hits >> pos & 1)
        if errors:
            self.errors += errors.bit_count()
            if self.bad is None:
                self.bad = base + (errors & -errors).bit_length() - 1
        data = self.tail | (hits << self.bits)
        size, self.bits = divmod(self.bits + width, 8)
        self.tail = data >> (8 * size)
        self.hash.update((data & ((1 << (8 * size)) - 1)).to_bytes(size, "little"))

    def digest(self):
        h = self.hash.copy()
        if self.bits:
            h.update(bytes([self.tail]))
        return h.hexdigest()


def scalar(source, query, start, stop, probe):
    """Independent row-at-a-time baseline. No test on the proposed result until a hit."""
    at, q = source.at, query
    result = Report(source.first, probe)
    for base in range(0, stop, BITS):
        end = min(base + BITS, stop)
        hits = errors = 0
        for k in range(max(1, base, start), end):
            if not at(k, q.high[0]) or not at(k - 1, q.old_high[0]):
                continue
            if q.old_low and at(k - 1, q.old_low[0]):
                continue
            if any(not at(k, g) for g in q.high[1:]) or any(not at(k - 1, n) for n in q.old_high[1:]):
                continue
            if any(at(k, g) for g in q.low):
                continue
            hits |= 1 << (k - base)
            if any(not at(k, n) for n in q.sites):
                errors |= 1 << (k - base)
        result.add(base, end - base, hits, errors)
    return result


def scan(source, queries, start, stop, probe):
    results = [Report(source.first, probe) for q in queries]
    carry = [0] * len(queries)
    for base, width, read in source.blocks(stop):
        # Materialize a column only once even if many lanes share gates.
        cache = {}

        def col(n):
            if n not in cache:
                cache[n] = read(n)
            return cache[n]

        valid = (1 << width) - 1
        valid &= -1 << min(width, max(0, 1 - base, start - base))
        for index, q in enumerate(queries):
            old = col(q.old_high[0])
            if len(q.old_high) == 2:
                old &= col(q.old_high[1])
            if q.old_low:
                old &= ~col(q.old_low[0])
            hits = valid & ((old << 1) | carry[index])
            carry[index] = old >> (width - 1) & 1
            for n in q.high:
                hits &= col(n)
            if hits:
                for n in q.low:
                    hits &= ~col(n)
                    if not hits:
                        break
            good = hits
            if hits:
                for n in q.sites:
                    good &= col(n)
            results[index].add(base, width, hits, hits ^ good)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("visual", type=Path, help="pinned Visual6502 directory")
    parser.add_argument("trace", type=Path, help="boot.bin, nodes.bin, or packed film directory")
    parser.add_argument("--query", help="e.g. A0 for t53, CB5 for SB5-IDB5-B5 (default all 40)")
    parser.add_argument("--start", type=int, default=712, help="first absolute sample to test")
    parser.add_argument("--stop", type=int, help="exclusive absolute upper bound")
    parser.add_argument("--probe", type=int, default=18424, help="report rank at this sample")
    parser.add_argument("--scalar", action="store_true", help="use slow row-by-row reference")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--skip-hash", action="store_true", help="time scans after checking the packed files once")
    mode.add_argument("--check", action="store_true", help="prepare the queries and check inputs only")
    args = parser.parse_args()
    with ExitStack() as stack:
        queries = list(compile_queries(lanes(), channels(args.visual)))
        if args.query is not None:
            queries = [q for q in queries if q.name == args.query]
            if not queries:
                parser.error("expected shape A, B, AC, CB or ACB followed by lane 0..7")
        if args.trace.is_dir():
            source = Packed.open(stack, args.trace, not args.skip_hash)
        else:
            source = Rows(mapping(stack, args.trace))
        stop = source.count if args.stop is None else args.stop - source.first
        start = max(1, args.start - source.first)
        if not start < stop <= source.count:
            parser.error("empty or out-of-range sample interval")
        print(f"first={source.first} start={source.first+start} stop={source.first+stop} queries={len(queries)}")
        if args.check:
            return
        if args.scalar:
            reports = [scalar(source, q, start, stop, args.probe) for q in queries]
        else:
            reports = scan(source, queries, start, stop, args.probe)
        for q, r in zip(queries, reports):
            print(f"{q.name} hits={r.hits} first={r.earliest} last={r.latest} before={r.before} "
                  f"at[{r.probe}]={int(r.at)} low={r.errors} first_low={r.bad} sha256={r.digest()}")
        print(f"total={sum(r.hits for r in reports)} low={sum(r.errors for r in reports)}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, IndexError) as err:
        raise SystemExit(str(err)) from err
