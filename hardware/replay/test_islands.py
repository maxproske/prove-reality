"""Self-contained scanner tests. Set VISUAL6502 to repeat with the pinned netlist."""
from contextlib import ExitStack
import hashlib
import os
from pathlib import Path
import random
import struct
import unittest

from islands import (
    BITS, BYTES, HEADER, STRIDE, TIA, WIRES, Packed, Rows, channels,
    compile_queries, lanes, scalar, scan,
)


def pack(rows):
    """Encode by sample number, independently of the block reader."""
    table = bytearray(4 * WIRES * ((len(rows) + BITS + 2) // BITS))
    values = bytearray(BYTES)
    ids = {}
    for k, nodes in enumerate(rows):
        pos = k if k < 61 else k + 3
        group, bit = divmod(pos, BITS)
        for node in nodes:
            index = group * WIRES + TIA + node
            if index not in ids:
                ids[index] = len(values) // BYTES
                values.extend(bytes(BYTES))
                struct.pack_into("<I", table, 4 * index, ids[index])
            values[ids[index] * BYTES + bit // 8] |= 1 << (bit % 8)
    # Poison the three unused bits even in the shared zero column.
    for off in range(7, len(values), BYTES):
        values[off] |= 0xE0
    return table, values


def raw(rows, first):
    data = bytearray(len(rows) * STRIDE)
    for k, nodes in enumerate(rows):
        struct.pack_into("=i", data, k * STRIDE, first + k)
        for n in nodes:
            data[k * STRIDE + HEADER.size + n] = 1
    return data


def fake(rows):
    adj = {}
    for a, s, d, b in rows:
        for n in (a, s, d, b):
            adj[n] = []
        for x, g, y in ((a, 549, s), (s, 1060, d), (d, 859, b)):
            adj[x].append((g, y))
            adj[y].append((g, x))
        for n, g in zip((a, s, d, b), (984, 129, 1042, 437)):
            adj[n].append((g, 558))
        for bus in (s, d):
            adj[bus].append((943, 657))
    return adj


def walk(old, now, lane, adj):
    """Follow switches, with no pattern table. Stop as soon as the lane leaks."""
    if 943 in now:
        return set()
    a, s, d, b = lane
    result = set()
    for root in (s, d):
        seen, todo = {root}, [root]
        for i in todo:
            for g, j in adj[i]:
                if g in now and j not in seen:
                    seen.add(j)
                    if j in lane:
                        todo.append(j)
        if not seen.issubset(lane) or not (seen & {s, d}) <= old:
            continue
        if b in seen or (a in seen and a not in old):
            result.add(tuple(i for i in lane if i in seen))
    return result


def summary(r):
    return (r.hits, r.before, r.at, r.earliest, r.latest, r.errors, r.bad, r.digest())


class Islands(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = lanes()
        visual = os.environ.get("VISUAL6502")
        cls.adj = channels(Path(visual)) if visual else fake(cls.rows)
        cls.queries = list(compile_queries(cls.rows, cls.adj))

    def compare(self, history, queries, start, stop, probe, first=0, raw_too=False):
        expected = {q.sites: [] for q in queries}
        errors = {q.sites: [] for q in queries}
        for k in range(max(1, start), stop):
            for row in self.rows:
                for group in walk(history[k - 1], history[k], row, self.adj):
                    if group in expected:
                        expected[group].append(k)
                        if not set(group) <= history[k]:
                            errors[group].append(k)
        with ExitStack() as stack:
            sources = [Packed(stack, *pack(history), len(history))]
            if raw_too:
                sources.append(Rows(raw(history, first)))
            for source in sources:
                reports = scan(source, queries, start, stop, probe + source.first)
                for q, got in zip(queries, reports):
                    hits, bad = expected[q.sites], errors[q.sites]
                    direct = scalar(source, q, start, stop, probe + source.first)
                    self.assertEqual(summary(got), summary(direct), q.name)
                    mask = bytearray((stop + 7) // 8)
                    for k in hits:
                        mask[k // 8] |= 1 << (k % 8)
                    self.assertEqual(summary(got), (
                        len(hits), sum(i < probe for i in hits), probe in hits,
                        hits[0] + source.first if hits else None,
                        hits[-1] + source.first if hits else None,
                        len(bad), bad[0] + source.first if bad else None,
                        hashlib.sha256(mask).hexdigest(),
                    ), q.name)

    def test_all_topologies(self):
        self.assertEqual(len({q.sites for q in self.queries}), 40)
        self.assertEqual(self.queries[0].sites, (1167, 54))
        self.assertEqual(self.queries[-1].sites, (1522, 1001, 493, 1535))
        controls = (549, 1060, 859)
        extra = {g for row in self.rows for i in row for g, n in self.adj[i] if n not in row}
        history = []
        for inputs in range(16):
            old = {i for row in self.rows for j, i in enumerate(row) if inputs >> j & 1}
            for mask in range(8):
                now = {g for j, g in enumerate(controls) if mask >> j & 1}
                for gate in [None, *sorted(extra)]:
                    history.extend((old, now if gate is None else now | {gate}))
        self.compare(history, self.queries, 0, len(history), 61)

    def test_group_boundaries_and_results(self):
        q = self.queries[0]
        history = [set() for _ in range(2 * BITS + 7)]
        for k in (1, 60, 61, 62, BITS - 4, BITS - 3, BITS - 2, 2 * BITS - 3, len(history) - 1):
            history[k - 1].add(54)
            history[k].update((54, 549))
        history[1].add(1167)
        history[-1].add(1167)
        for start, stop in ((0, 61), (1, 62), (61, BITS - 3), (BITS - 3, len(history)), (0, len(history))):
            self.compare(history, [q], start, stop, BITS - 3, 500_000, raw_too=stop == len(history))

    def test_random(self):
        rng = random.Random(1982)
        nodes = {i for q in self.queries for i in q.sites + q.high + q.low}
        history = [{n for n in nodes if rng.random() < 0.28} for _ in range(509)]
        self.compare(history, self.queries, 21, 507, 461, 1000, raw_too=True)

    def test_reject_corrupt_sources(self):
        with self.assertRaises(ValueError):
            Rows(b"")
        with self.assertRaises(ValueError):
            Rows(bytes(STRIDE + 1))
        with self.assertRaises(ValueError):
            Rows(bytes(2 * STRIDE))
        data = raw([set(), set()], 1000)
        data[HEADER.size + 54] = 2
        with self.assertRaises(ValueError):
            scan(Rows(data), self.queries[:1], 1, 2, 1001)
        with ExitStack() as stack:
            keys, values = pack([set(), set()])
            with self.assertRaises(ValueError):
                Packed(stack, keys[:-4], values, 2)
            struct.pack_into("<I", keys, 4 * (TIA + 54), len(values))
            with self.assertRaises(ValueError):
                scan(Packed(stack, keys, values, 2), self.queries[:1], 1, 2, 1)

    def test_reject_bad_adjacency(self):
        adj = fake(self.rows)
        adj[54].remove((549, 1167))
        with self.assertRaises(ValueError):
            list(compile_queries(self.rows, adj))
        adj = fake(self.rows)
        adj[54].append((549, 558))
        with self.assertRaises(ValueError):
            list(compile_queries(self.rows, adj))


if __name__ == "__main__":
    unittest.main()
