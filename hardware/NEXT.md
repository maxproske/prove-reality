# Next steps

Written 2026-12-28, when work stopped. The [ledger](LEDGER.md) has the
evidence behind each claim here.

## Where it stands

`Broadcast.cold-television` still takes **two physical arguments**, down
from 41. They are `CpuChip` (how the 6507 settles and holds charge) and
`TiaChip` (how the TIA does). The clock, reset, wiring, memory and
receiver are constructed in the proof. Whether those five constructions
match a real console is a separate open question that the count of two
does not include.

The original goal of zero premises is not met.

## 1. Fix the TIA rule first

The current TIA rule is too strong. An unmerged proof,
`TiaTrigger.no-history`, gives a sequence of external pad levels for
which **no TIA history satisfies the rule**. The sequence is two VBLANK
writes six samples apart, D6 low then high, with the I4 trigger pad (436)
rising on the falling clock edge of the second write. Both inputs to the
trigger latch (152 and 1677) let go in the same sample, and the rule then
asks for a state that cannot exist.

* In simulation the order of the two signals decides between two stable
  outcomes. The rule rejects both.
* The recorded race never does this. It has 1,017 VBLANK writes and none
  set D6.
* `single` needs just one D6 write when the earlier D6 latch is low, so
  this is not confined to the two-write example.
* Whether the cartridge can ever write D6 high is **not proved**. Until
  it is, a real history could be excluded by the premise.

There are two ways out. Either prove from the program that every VBLANK
write has D6 low, or weaken the rule to allow both outcomes when both
inputs release together. The second is better because it doesn't lean on
the cartridge. The attempt at it is unfinished. The last native run had 8
modules with errors and 36 rejected declarations, mostly in `RegisterNet`,
which leaned on the old retention clause.

## 2. Finish and accept the CPU solver

Ten new modules compute the CPU from its switches instead of assuming the
whole chip law. They evaluate 1,498 of the 1,694 nodes with active
channels in a checked dependency order. That leaves 155 feedback nodes
and 41 board or capture nodes. `CpuResidual.represent` shows that every
previously allowed history is kept, and `CpuMounted` shows the board
contacts are unchanged.

This passed the native checker with no rejected declarations. It has had
**no negative controls, no stock build and no `screen` run**. `CpuChip`
becomes a smaller `Feedback` argument, so the count stays at two.

## 3. Replace the bus priority rule with charge sharing

`ChargeRule` and `ChargeBounds` derive the ALU-input rule from a
two-to-one comparison of contact counts, polygon counts or drawn area. It
passed the native checker, and it made no wrong prediction on the recorded
history. None of those weights is a measured capacitance, so this swaps
one physical assumption for a more checkable one. It needs controls and a
stock run.

## 4. Construct the TIA the same way

A patch solves the TIA in dependency order, and a second one handles the
six pads the TIA can drive. Both passed the native checker on an older
base. Do step 1 first, because they build on the defective rule.

## 5. Still open for both chips

* Static levels plus the keeper rules allow two different discharges for
  the same external inputs. Something physical has to pick, either a
  charge comparison or an order for the pass gate closing and precharge.
* A RDY change between the external strobe and an internal gate closing
  breaks the keeper at node 865 when the CPU is simulated alone. Nobody
  has shown whether a connected TIA can cause it.
* The netlists, the sampling model and the pin identities are trusted.

## Where things are

| What | Where |
| --- | --- |
| Accepted proof | `hardware-checks` and `cold-verified-28` |
| One history satisfying both premises together | `cold-witness-28`, in `witness/` |
| Steps 1 to 4, unaccepted | `cold-experiments`, in `experiments/` |
| Recording used by the witness (1.35 GB, not in Git) | `~/dev/rattle-dragster-checkpoints/2026-12-28-film` |
| Pinned netlists | `~/dev/rattle-dragster-checkpoints/2026-12-27-handoff/netlists` |

The witness shows the two premises can hold together on one run. It says
nothing about whether they hold on every run, which is why step 1 matters.

## Accepting a change

1. Generate from a clean export with `hardware/generate.sh` and compare
   the inputs by hash with the tree that was built.
2. Break it on purpose and check each failure is for the intended reason.
   Restore the original and rerun.
3. Build with stock Rattle. Require `all paths accepted` and
   `screen: proved` on the original cartridge. The commands are in the
   [README](README.md). Allow about 17 minutes to build and 7 to check,
   with the two checks running together.
4. Update the ledger, then commit. Native AnTT runs are for iteration and
   never count as acceptance.

There is one shared build directory in the `dragster-rattle` container,
so run one build at a time.
