"""Generate a local switch-model build. Both upstream source trees stay untouched."""
import array
import hashlib
from pathlib import Path
import pickle
import sys

cpu, tia = map(Path, sys.argv[1:])

class Netlist(pickle.Unpickler):
    def find_class(self, module, name):
        if (module, name) == ('array', 'array'):
            return array.array
        raise ValueError((module, name))

with (tia / 'chips/net_TIA.pkl').open('rb') as f:
    if hashlib.sha256(f.read()).hexdigest() != '4dbf4f66c07119f3d2b7f1f1d444e4733fa117b34d46a0094b8925236350864f':
        raise ValueError('Expected the Sim2600 af3bc45 netlist')
    f.seek(0)
    s = Netlist(f).load()
# perfect6502 groups the incident channels by gate.
tt = sorted(zip(s['FET_GATE_INDS'], s['FET_SIDE1_WIRE_INDS'], s['FET_SIDE2_WIRE_INDS']))
assert len(tt) == 4535 and len(s['WIRE_NAMES']) == len(s['WIRE_PULLED']) == 2660
with open('tia.h', 'w') as f:
    for i, name in enumerate(s['WIRE_NAMES']):
        if name and not (name.startswith('N') and name[1:].isdigit()):
            print(f'#define PAD_{name.replace("/", "_").replace(".", "_")} {i}', file=f)
    print('static BOOL pu[]={' + ','.join(map(str, s['WIRE_PULLED'])) + '};', file=f)
    print('static netlist_transdefs tr[]={' + ','.join('{%d,%d,%d}' % t for t in tt) + '};', file=f)

# The solver treats VCC as a special channel endpoint. The TIA also uses
# VCC as a gate. Set it before settling and choose one reproducible startup.
source = (cpu / 'netlist_sim.c').read_text()
assert source.count('return state;') == 1
if hashlib.sha256(source.encode()).hexdigest() == '19d1e30504fb13c27d79f8c8f01df5d080b30b621a60a548b1b84c614d7caed2':
    # This region contains every node value consulted by recalcNodeList.
    # Each group member is read alongside both its pulls. The stock
    # build compiles the original functions with no instrumentation.
    start = source.index('static inline group_value\naddNodeToGroup(')
    end = source.index('void\nrecalcNodeList(', start)
    assert source[start:end].count('get_nodes_value(state, ') == 3
    source = source[:start] + '''
#ifdef REPLAY_MEMO
#define OBSERVED_SOLVER 1
static bitmap_t consulted[42];
static inline BOOL observe(state_t *state, nodenum_t n) {
    set_bitmap(consulted, n, 1);
    return get_nodes_value(state, n);
}
#define get_nodes_value observe
#endif
''' + source[start:end] + '''
#ifdef REPLAY_MEMO
#undef get_nodes_value
#endif
''' + source[end:]
Path('solver.c').write_text(source.replace('return state;', '''
    if (nodes == 2660) {
        unsigned x = 2;
        for (int j = 0; j < nodes; ++j) {
            x = x * 1664525u + 1013904223u;
            set_nodes_value(state, j, x >> 31);
        }
        set_nodes_value(state, vss, 0);
    }
    set_nodes_value(state, vcc, 1);
    return state;'''))
