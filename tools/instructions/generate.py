"""Rebuild the numeric CPU proof input from silicon, symbolic tags and instruction rules."""

import argparse, hashlib, json, shutil, subprocess, sys, tempfile
from pathlib import Path

if not __debug__:
    raise SystemExit("Assertions required")
R = Path(__file__).resolve().parent
F = R / "family"
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("network", type=Path, help="output of cpu-cells.py --network")
p.add_argument(
    "output",
    type=Path,
    help="directory for cards.txt, bne.json and intermediate tables",
)
p.add_argument(
    "--compiler", default="clang++", help="C++20 compiler with Clang evaluation order"
)
a = p.parse_args()
out = a.output.resolve()
out.mkdir(parents=True, exist_ok=True)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def put(name, data):
    target = out / name
    if target.is_file():
        if target.read_bytes() != data:
            raise SystemExit(f"Would overwrite {target}. Choose a fresh directory.")
    else:
        target.write_bytes(data)


def expect(name, data, h):
    if sha(data) != h:
        raise SystemExit(f"{name} has hash {sha(data)}, expected {h}")
    return data


sources = json.loads((R / "inputs.json").read_text())
records = {}
with tempfile.TemporaryDirectory(prefix="symbolic-", dir=out) as temp:
    q = Path(temp)
    for name, h in sources.items():
        assert Path(name).name == name
        source = a.network if name == "net.txt" else F / name
        (q / name).write_bytes(expect(name, source.read_bytes(), h))
    # Omitted opcodes have no known sites. Every site occurs once.
    codes, *classes = (q / "classes.txt").read_text().splitlines()
    ops = list(map(int, codes.split()))
    assert len(ops) == len(set(ops)) == 151 and all(0 <= i < 256 for i in ops)
    rows = [bytearray(1725) for _ in range(256)]
    covered = set()
    for line in classes:
        group, tags = line.split(" : ")
        values = bytes(map(int, tags.split()))
        assert len(values) == len(ops) and max(values) <= 110
        for node in map(int, group.split()):
            assert 0 <= node < 1725 and node not in covered
            covered.add(node)
            for op, value in zip(ops, values, strict=True):
                rows[op][node] = value
    assert len(covered) == 1725
    (q / "map.ind").write_bytes(
        expect(
            "symbolic tags",
            b"".join(rows),
            "6764811a9465d34177b74fa6b239adba1234f253c72bf3396fbedfab2447bd0c",
        )
    )
    cmd = [a.compiler, "-std=c++20", "-O2", "dump.cpp", "-o", "dump"]
    subprocess.run(cmd, cwd=q, check=True)
    raw = subprocess.run(
        [sys.executable, "-B", "gen.py"], cwd=q, capture_output=True, check=True
    ).stdout
    expect(
        "all.txt",
        raw,
        "9097f5840969b0bea39baa01e1442996d892988e40e9c7eecc76b0f0c3ef2b34",
    )
    (q / "all.txt").write_bytes(raw)
    sys.path.insert(0, str(q))
    import canonical, rd

    cases = rd.load(q / "all.txt")
    assert len({c["op"] for c in cases["cases"]}) == 151
    bne = cases["tm"][208 * 1725 : 209 * 1725]
    nodes, maps, views = canonical.compile_cases(q / "all.txt")
    assert len(nodes) == 6060 and len(views) == len(maps) == 190
    assert [v["op"] for v in views[153:156]] == [208, 208, 208]

    def line(xs):
        return " ".join(map(str, xs))

    def table(xs):
        return ("\n".join(xs) + "\n").encode()

    def compact(value):
        return json.dumps(value, separators=(",", ":")).encode()

    triples = [line(row) for row in nodes]
    ids = [line([len(row), *row]) for row in maps]
    canonical_table = table(["6060 190", *triples, *ids])
    fields = []
    for view in views:
        words = [
            view["op"],
            len(view["cyc"]) + 1,
            view["care"],
            *view["next"],
            *view["after"],
        ]
        for address, write, data in view["cyc"]:
            words.extend([int(write), *address, *(data if write else [0] * 8)])
        assert len(words) <= 202
        fields.append(line(words + [0] * (202 - len(words))))
    extra = table(["6060", *triples, "190", *ids, *fields])
    values = {
        "all.txt": (
            raw,
            "9097f5840969b0bea39baa01e1442996d892988e40e9c7eecc76b0f0c3ef2b34",
        ),
        "bne.json": (
            compact(bne) + b"\n",
            "147becaaefb95c9b49658bad66abad1c2f1856ea86174fc5224859bd24de7c9f",
        ),
        "canonical.txt": (
            canonical_table,
            "f985da745556bf78e4fe75f666d777da2cac24e08a950290cc1bdb88ce231094",
        ),
        "views.json": (
            compact(views),
            "a6cd5901b96b49e276f7fa45981c5428564a9c6807436512f2ca202bc81aefe4",
        ),
        "cards-extra.txt": (
            extra,
            "2bc93bc01e1a0570b38a5d1c5c9292acfb030f3ade0d7d9cd97f24695d5ecb9a",
        ),
        "cards.txt": (
            raw + b"\n" + extra,
            "88a763778f9e863eb1df10da9ca5a0ae47b99e103a2e5646e68d5875a730d7b3",
        ),
    }
    for name, (data, h) in values.items():
        expect(name, data, h)
    for name, (data, h) in values.items():
        put(name, data)
        records[name] = h
        print(h, name)
    details = {
        "inputs": sources,
        "output": records,
        "compiler": subprocess.check_output(
            [a.compiler, "--version"], text=True
        ).splitlines()[0],
        "compile": cmd,
        "opcodes": 151,
        "paths": 190,
        "nodes": 6060,
    }
    put(
        "manifest.json", (json.dumps(details, indent=2, sort_keys=True) + "\n").encode()
    )
