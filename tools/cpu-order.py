"""Generate a suggested switch dependency order. CpuRank.check verifies every edge."""
import sys
from pathlib import Path

N, GND, VCC = 1725, 558, 657
PINS = (
    558, 103, 1297, 1171, 89, 159, 1672, 421, 1156, 943, 710, 854,
    268, 451, 1340, 211, 435, 736, 887, 1493, 230, 148, 1443, 1237,
    1005, 82, 945, 650, 1393, 175, 1591, 1349,
)
CAPTURE = (116, 576, 1485, 1284, 1516, 498, 1537, 529,
           758, 361, 955, 894, 369, 829, 1669, 1690)


def read(path):
    lines = path.read_text().splitlines()
    assert lines[0].split() == [str(N), '3220'] and len(lines) == 3222
    graph = [[] for _ in range(N)]
    for line in lines[2:]:
        g, a, b = map(int, line.split())
        assert 0 <= g < N and 0 <= a < b < N
        if a not in (GND, VCC):
            graph[a].append((g, b))
        if b not in (GND, VCC):
            graph[b].append((g, a))
    return graph


def dependencies(graph):
    # All channels may conduct. A walk ends at either supply.
    lookup = {}
    for start in range(N):
        if not graph[start] or start in lookup:
            continue
        controls = set()
        group = [start]
        lookup[start] = controls
        for i in group:
            for gate, end in graph[i]:
                controls.add(gate)
                if graph[end] and end not in lookup:
                    lookup[end] = controls
                    group.append(end)
    return lookup


def loops(graph):
    order, low, stack, live = {}, {}, [], set()
    result = []

    def visit(x):
        low[x] = order[x] = len(order)
        stack.append(x)
        live.add(x)
        for y in sorted(graph[x]):
            if y not in graph:
                continue
            if y not in order:
                visit(y)
                low[x] = min(low[x], low[y])
            elif y in live:
                low[x] = min(low[x], order[y])
        if low[x] == order[x]:
            group = set()
            while x not in group:
                y = stack.pop()
                live.remove(y)
                group.add(y)
            if len(group) > 1 or x in graph[x]:
                result.append(group)

    for i in sorted(graph):
        if i not in order:
            visit(i)
    return result


def reduce_cycles(graph):
    result = []
    for group in loops(graph):
        adj = {i: graph[i] & group for i in group}
        incoming = {i: set() for i in group}
        for x, row in adj.items():
            for y in row:
                incoming[y].add(x)

        def weight(i):
            a, b = adj[i], incoming[i]
            return i in a, len(a & b), len(a) * len(b), len(b), -i

        cut = max(group, key=weight)
        del adj[cut]
        result.append(cut)
        result.extend(reduce_cycles(adj))
    return result


def assign(dep, supplied):
    live = set(dep) - set(supplied)
    chosen = reduce_cycles({i: dep[i] & live for i in live})
    # Restore any choice which is no longer needed to break a cycle.
    blockers = set(chosen)
    for i in reversed(chosen):
        seen = {i}
        todo = [i]
        for j in todo:
            if i in dep[j]:
                break
            for g in dep[j]:
                if g in live and g not in blockers and g not in seen:
                    todo.append(g)
                    seen.add(g)
        else:
            blockers.remove(i)
    active = live - blockers
    r = [0] * N
    remaining = set(active)
    while remaining:
        old = len(remaining)
        for i in sorted(remaining):
            if not dep[i] & remaining:
                r[i] = 1 + max(r[g] for g in dep[i])
                remaining.remove(i)
        assert len(remaining) < old
    d = [1 + max(r[g] for g in dep[i]) if i in dep else 0 for i in range(N)]
    print('ranked', len(active), 'feedback', len(blockers), 'supplied', len(dep)-len(live),
          'live', len(dep), 'limit', max(r), file=sys.stderr)
    return r, d


def table(data, i, hi, pad):
    if hi == i+1:
        return f'({data[i][0]},{data[i][1]})'
    mid = (i + hi)//2
    left = table(data, i, mid, pad+' ')
    right = table(data, mid, hi, pad+' ')
    return f'(cond (ltb i {mid})\n{pad} {left}\n{pad} {right})'


def main():
    if not __debug__:
        raise SystemExit('enable assertions')
    graph = read(Path(sys.argv[1]))
    dep = dependencies(graph)
    rank, depth = assign(dep, PINS + CAPTURE)
    for i, row in enumerate(graph):
        assert rank[i] in (0, depth[i])
        for g, j in row:
            assert rank[g] < depth[i] and depth[j] <= depth[i]
    text = Path(__file__).with_name('CpuOrder.in').read_text()
    data = list(zip(rank, depth))
    print(text.replace('__LIMIT__', str(max(rank))).replace('__TABLE__', table(data, 0, N, '  ')).rstrip())


if __name__ == '__main__':
    main()
