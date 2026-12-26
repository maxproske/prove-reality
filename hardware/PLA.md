# A switch-level check of 6502 branch selection

## What the proofs say

* `branch-switches` applies to every assignment of Boolean node voltages
  satisfying `Settled`. It uses the 60 undirected channels in `switches`.
  For each of 31 pulled nodes the voltage is high exactly when no path to
  VSS (558) of one or two conducting devices exists. A high gate conducts.
  This includes the series path through 922 at the active-low decision output.
* `opcode` reads the eight inverted storage nodes 310, 119, 1300, 1620,
  927, 1609, 1675 and 541 from least to most significant. For every byte
  where CPU `decode` returns `Some (Branch test)`, nodes 1239 and 660 equal
  the complements of timing inputs 971 and 1567 respectively, and the
  complement of 1544 equals CPU `taken test c`. In all other cases, including
  unsupported bytes, both products are low. The decision output is then
  unconstrained by the conclusion. `branch-cone` checks 256 cases against
  the actual CPU table, leaving timing and flags symbolic.
* `realizable` constructs a satisfying assignment for every combination of
  the storage and timing inputs and every CPU state. This establishes
  existence for the local equations only.
* As a negative control, change just the t1965 switch tuple from
  `(270, 922, 1544)` to `(1115, 922, 1544)` in the generated file.
  The proof at node 1544 and the existence witness should both fail.

## Boundary

Python parses the pinned files, identifies the storage gates driving the
eight IR inverters, follows both channel terminals, checks pull-up markings,
and checks the depth bound and incident-device coverage. Those operations and
the mapping from node names to hardware are trusted. ANTT independently
reduces the numbered edge list to check the equations used by the proof.
The six channels gated by cclk (943) are present with that input fixed low.
The four status nodes 32, 627, 1625 and 69 are equated to carry, zero,
overflow and negative. Timing nodes are free inputs.

This is a static model of a revision D 6502 subcircuit. The connection to
the 6507 assumes the same internal circuitry. It does not prove clock or
latch behavior, analog settling, fetch, flag generation, branch sequencing,
PC update, bus activity, or an end-to-end CPU or game theorem.
