"""Recover only registers, variant selection, addresses and actual write data."""

import rd, sys


def compile_cases(source):
    cs = rd.load(source)["cases"]
    keys = {}
    rows = [(0, 0, 0)]
    maps = []
    views = []
    assert len(cs) == 190
    for j, c in enumerate(cs):
        assert j == c["i"] and len(c["after"]) == 54 and len(c["next"]) >= 13
        live = set()

        def use(ref):
            x = ref // 2
            if x and x not in live:
                live.add(x)
                v, l, h = c["rows"][x - 1]
                assert l // 2 < x and h // 2 < x
                use(l)
                use(h)

        def add(rs):
            for r in rs:
                use(r)

        add([c["care"]])
        add(c["next"][:13])
        add(c["after"])
        for a, w, d in c["cyc"]:
            assert len(a) >= 13 and (not w or len(d) == 8)
            add(a[:13])
            if w:
                add(d)
        idx = [0]

        def ref(r):
            n = idx[r // 2]
            assert n or r < 2
            return 2 * n + (r % 2)

        def refs(rs):
            return [ref(r) for r in rs]

        for i, (v, l, h) in enumerate(c["rows"], 1):
            if i not in live:
                idx.append(0)
                continue
            k = (v, ref(l), ref(h))
            if k not in keys:
                keys[k] = len(rows)
                rows.append(k)
            idx.append(keys[k])
        maps.append(idx)
        views.append(
            dict(
                i=j,
                op=c["op"],
                var=c["var"],
                care=ref(c["care"]),
                next=refs(c["next"][:13]),
                after=refs(c["after"]),
                cyc=[(refs(a[:13]), w, refs(d) if w else []) for a, w, d in c["cyc"]],
            )
        )
    return rows, maps, views


if __name__ == "__main__":
    import json

    rows, maps, views = compile_cases(sys.argv[1] if len(sys.argv) > 1 else "all.txt")
    assert len(rows) == 6060
    with open("canonical.txt", "w") as f:
        print(len(rows), len(maps), file=f)
        for n in rows:
            print(*n, file=f)
        for m in maps:
            print(len(m), *m, file=f)
    with open("views.json", "w") as f:
        json.dump(views, f, separators=(",", ":"))
    print(
        "Canonical nodes including zero",
        len(rows),
        "retained",
        sum(sum(x != 0 for x in p) for p in maps),
    )
