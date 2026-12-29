"""Continuation of the same register bank through the first indexed store."""

# Appended to CpuStages.Initial after the original instruction and
# operand facts. The new operand sample is LDA's accepted read at 51.
extra = {51: {646: 1}, 57: {1536: 1}}
samples = [53, 59, 65]


def requests(accumulator, index, registers):
    keys = set()

    def need(ts, nodes):
        keys.update((t, n) for t in ts for n in nodes)

    need(range(53, 72), (943,))
    need([57, 63, 69], (89,))
    need([53, 54], accumulator)
    need([53, 54, 59, 60], (1331, 1698, 1263, 801))
    need([54, 58, 60, 64, 66, 70], (1186, 325))
    need([58, 59, 60, 64, 65, 66, 70, 71], (534,))
    need([65, 66], (801,))
    for n in accumulator + index:
        inv, back, _, _ = registers[n]
        need([65, 66], (n, inv, back))
    need([53, 54, 59, 60, 65, 66, 71], (654, 874, 1468, 1700))
    for p in samples:
        need(range(p + 2, p + 5), (654, 874, 534, 325, 1186, 1331, 1698, 1263, 801))
    return keys


def reading(n, p, accumulator, index):
    # X is being read out on 1263. The two grounded feedback paths
    # are proved directly to avoid assuming disabled outputs.
    return p == 65 and n in accumulator + index


def inverters(n, inv, back, t, tag, ref):
    return (f"  let {tag} : Inverters (c {t}) {n} {inv} {back} =\n"
            f"    (grind_qf only ({ref(t, n)},{ref(t, inv)}),"
            f"grind_qf only ({ref(t, inv)},{ref(t, back)})) in")


def vectors():
    return """pub indexed : (c : ℕ → Wire) → Circuit c → Initial c →
  Cells (c 53) (c 57) (c 59) × Cells (c 59) (c 63) (c 65) × Cells (c 65) (c 69) (c 71) ×
  (c 59 534 ≡ false) × (c 65 534 ≡ false) × (c 71 534 ≡ false)
indexed c h s =
  (cells53 c h s,cells59 c h s,cells65 c h s,w59x534 c h s,w65x534 c h s,w71x534 c h s)
"""
