"""Read the symbolic instruction tables. No cartridge input is required."""

import sys

F = "all.txt"


def load(path=F):
    x = [int(t) for t in open(path).read().split()]
    at = [0]

    def nx():
        at[0] += 1
        return x[at[0] - 1]

    def lst():
        return [nx() for _ in range(nx())]

    n = nx()
    nx()
    nx()
    for _ in range(nx()):
        nodes = lst()
        [nx() for _ in nodes]
        c = nx()
        at[0] += 3 * c
    for _ in range(nx()):
        nx()
        nx()
        b = nx()
        at[0] += 2 * b
        a = nx()
        at[0] += 2 * a
    pins = lst()
    ab = lst()
    db = lst()
    regs = lst()
    tm = lst()
    cases = []
    for ci in range(nx()):
        c = {"i": ci, "op": nx(), "var": nx()}
        rows = nx()
        c["rows"] = [(nx(), nx(), nx()) for _ in range(rows)]
        c["care"] = nx()
        c["care2"] = nx()
        c["start"] = [nx() for _ in range(54)]
        cyc = nx()
        c["cyc"] = []
        for j in range(cyc):
            a = [nx() for _ in range(16)]
            w = nx()
            d = [nx() for _ in range(8)]
            c["cyc"].append((a, w, d))
        c["next"] = [nx() for _ in range(16)]
        c["operand"] = [nx() for _ in range(16)]
        c["after"] = [nx() for _ in range(54)]
        c["value"] = [nx() for _ in range(8)]
        k = nx()
        c["codes"] = [(nx(), nx()) for _ in range(k)]
        cases.append(c)
    assert at[0] == len(x)
    return dict(n=n, pins=pins, ab=ab, db=db, regs=regs, tm=tm, cases=cases)


if __name__ == "__main__":
    D = load()
    for c in D["cases"]:
        print(
            c["i"],
            hex(c["op"]),
            c["var"],
            "rows",
            len(c["rows"]),
            "cyc",
            len(c["cyc"]),
            "care",
            c["care"],
            c["care2"],
            "wr",
            [w for _, w, _ in c["cyc"]],
        )
