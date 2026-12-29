"""Emit the pinned TIA transistors and the index of non-rail contacts."""
import array
from hashlib import sha256
import io
from pathlib import Path
import pickle
import sys

class Data(pickle.Unpickler):
    def find_class(self, mod, typ):
        if (mod, typ) == ("array", "array"):
            return array.array
        raise ValueError((mod, typ))

raw = (Path(sys.argv[1]) / "chips/net_TIA.pkl").read_bytes()
if sha256(raw).hexdigest() != "4dbf4f66c07119f3d2b7f1f1d444e4733fa117b34d46a0094b8925236350864f":
    raise ValueError("expected Sim2600 af3bc453")
s = Data(io.BytesIO(raw)).load()
channels = list(zip(s["FET_GATE_INDS"], s["FET_SIDE1_WIRE_INDS"], s["FET_SIDE2_WIRE_INDS"], strict=True))
bias = s["WIRE_PULLED"]
if len(channels) != 4535 or len(bias) != 2660:
    raise ValueError("chip size")
pins = [[] for _ in bias]
for i, (g,a,b) in enumerate(channels):
    if max(g,a,b) >= len(pins) or a == b:
        raise ValueError((i,g,a,b))
    for n in a,b:
        if n not in (1756,2229):
            pins[n].append(i)

def tree(values,start=0):
    if len(values) == 1:
        return values[0]
    m = len(values) // 2
    return f"cond (leb i {start + m - 1})\n    ({tree(values[:m],start)})\n    ({tree(values[m:],start+m)})"

print("""-- Literal Sim2600 af3bc453 channel order and non-rail index.
-- No route, driver equation, clock phase or previous state is supplied.
from RattleGenerated.Prelude use
  ℕ, Bool, List, [], ◌∷◌, true, false, cond, leb

abbrev pub FET : Type 0
FET = ℕ × ℕ × ℕ

abbrev pub device : ℕ → FET
device i = cond (leb i 4534)
  (""" + tree([str(e) for e in channels]) + """)
  (2229, 1756, 2229)

abbrev pub row : ℕ → Bool × List ℕ
row i = cond (leb i 2659)
  (""" + tree(["("+("true" if p else "false")+", "+("[ "+", ".join(map(str, ids))+" ]" if ids else "[]")+")" for p,ids in zip(bias,pins,strict=True)]) + """)
  (false, [])""")
