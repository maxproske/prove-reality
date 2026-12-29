"""Emit a rank proposal. CpuSheet verifies coverage and every dependency."""
from pathlib import Path
import re
import runpy
import sys

ROOT = Path(__file__).resolve().parent
ORDER = runpy.run_path(str(ROOT / 'cpu-order.py'))


def row_list(module, name):
    data = (ROOT.parent / 'hardware' / f'{module}.antt').read_text()
    line = next(line for line in data.splitlines() if line.startswith(name + ' = ['))
    return list(map(int, re.findall(r'[0-9]+', line)))


def certificate(net, cold):
    graph = ORDER['read'](net)
    high = runpy.run_path(str(ROOT / 'cpu-high.py'), {'net': net})
    gates = set(high['mask'])
    cut = [[(g, j) for g, j in row if g not in gates] for row in graph]
    original = ORDER['dependencies'](cut)
    active = {i for i, row in enumerate(graph) if row}
    alu = row_list('AluDecode', 'members')
    module = 'AluLaunch' if cold else 'AluControl'
    if cold:
        alu += row_list('AluCold', 'common')
    uses = set(row_list(module, 'depends i'))
    special = {i: set(gs) for i, gs in high['deps'].items()}
    assert not set(alu) & special.keys()
    special.update({i: uses for i in alu})
    assert special.keys() <= active
    deps = {i: special.get(i, original.get(i, set())) for i in active}
    rank = [0] * len(graph)
    pending = set(active)
    while pending:
        ready = {i for i in pending if not deps[i] & pending}
        if not ready:
            groups = ORDER['loops']({i: deps[i] & pending for i in pending})
            raise ValueError(f'cycles remaining: {groups}')
        for i in ready:
            rank[i] = 1 + max((rank[j] for j in deps[i]), default=0)
        pending -= ready
    height = [max((1 + rank[g] for g in original.get(i, ())), default=0)
              for i in range(len(graph))]
    for i, row in enumerate(cut):
        for g, j in row:
            assert rank[g] < height[i] and height[j] <= height[i]
        assert i in special or height[i] <= rank[i]
    print(f'{len(active)} live, {len(special)} special, depth {max(rank)}', file=sys.stderr)
    table = ORDER['table'](list(zip(rank, height)), 0, len(graph), '  ')
    bank = 'from Rattle.dragster.crate.proofs.AluCold use common' if cold else ''
    operator = ', ◌||◌' if cold else ''
    extra = ' || inside i common' if cold else ''
    bound = ',outside common 1725 refl i hi' if cold else ''
    return f"""-- Generated from the actual conducting components after clock masking.
from RattleGenerated.Prelude use ℕ, true, false, cond, ltb, refl, ◌≡◌, ◌≤◌{operator}
from Rattle.physical.specs.Lemmas.CpuConduction use inside
from Rattle.unified.specs.Lemmas.EngineUnion use switches
from Rattle.dragster.crate.proofs.Tia use Wire
from Rattle.dragster.crate.proofs.CpuSlice use view
from Rattle.dragster.crate.proofs.CpuSchedule use Ranked, Inputs
from Rattle.dragster.crate.proofs.CpuPair use inputs, union, outside
from Rattle.dragster.crate.proofs.CpuSheet use test, verify, Complete
from Rattle.dragster.crate.proofs.OverflowNet use all
from Rattle.dragster.crate.proofs.CpuHigh use sites, depends, mask
from Rattle.dragster.crate.proofs.AluBuild use members
from Rattle.dragster.crate.proofs.{module} use depends as operands
{bank}
abbrev pub off : Wire
off i = inside i mask

abbrev pub direct : Wire
direct i = inside i sites

abbrev pub alu : Wire
alu i = inside i members{extra}

abbrev pub group : Wire
group = union direct alu

abbrev pub deps : Inputs
deps = inputs direct depends operands

abbrev row : ℕ → ℕ × ℕ
row i = cond (ltb i 1725)
  {table}
  (0,0)

abbrev pub rank : ℕ → ℕ
rank i = (row i).0

abbrev pub height : ℕ → ℕ
height i = (row i).1

abbrev pub limit : ℕ
limit = {max(rank)}

tail : (i : ℕ) → 1725 ≤ i → (rank i ≡ 0) × (height i ≡ 0) × (group i ≡ false)
tail i hi =
  let dim : ltb i 1725 ≡ false = grind_qf only hi in
  let far : row i ≡ (0,0) = grind only dim in
  (grind only far,grind only far,
    grind_qf only (outside sites 1725 refl i hi,outside members 1725 refl i hi{bound}))

checked : all (test off rank height limit group deps) 0 1725 ≡ true
checked = refl

pub valid : Ranked (view switches off) rank height limit group deps × Complete rank
valid = verify off rank height limit group deps checked tail"""


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) != 3 or sys.argv[2] not in ('warm', 'cold'):
        raise SystemExit('usage: cpu-phase.py net.txt warm|cold')
    print(certificate(Path(sys.argv[1]), sys.argv[2] == 'cold'))
