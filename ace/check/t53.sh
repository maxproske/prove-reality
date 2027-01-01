#!/usr/bin/env bash
# The transistor fault at the JSR the route uses. Runs the transistor-level 6502 (perfect6502, cloned into
# ref/) through the first JSR after power-on, where the experiment in COOL_THINGS.md was done, and through
# the JSR at $F055 in picture 621 of the arming race, each with and without the changed rule.
set -euo pipefail
cd "$(dirname "$0")/.."
p=ref/perfect6502; want=09fc542877a84318291aa42dab143a3e2c3db974
[[ -d $p ]] || git clone -q https://github.com/mist64/perfect6502 $p
git -C $p checkout -q $want
mkdir -p build/t53
python3 - $p/netlist_sim.c build/t53/t53_sim.c <<'PY'
import sys
s = open(sys.argv[1]).read()
old = "BOOL newv = getGroupValue(node_value);"
assert s.count(old) == 1
new = old + " if (t53_low && node_value == contains_hi && group_contains(state, 54) && group_contains(state, 1167)) { newv = NO; t53_hits++; }"
open(sys.argv[2], "w").write("int t53_low, t53_hits;\n" + s.replace(old, new))
PY
/usr/bin/cc -O2 -w -I$p -o build/t53/t53 check/t53.c build/t53/t53_sim.c $p/perfect6502.c
[[ -f build/arm.rec ]] || build/arm 159 621 2 build/arm.rec 90 > /dev/null
first=$(build/jsrs build/arm.rec 1 | awk '{print $2}')
ours=$(build/jsrs build/arm.rec 6 12528000 | awk '$5 == "F055" && !f {print $2; f = 1}')
echo "the first JSR after power-on (cycle $first), where the experiment was done:"
build/snap build/arm.rec "$first" F2FD | build/t53/t53 rom.a26 F2FD F309
echo "the JSR the route uses (cycle $ours):"
build/snap build/arm.rec "$ours" F04D | build/t53/t53 rom.a26 F04D F055
