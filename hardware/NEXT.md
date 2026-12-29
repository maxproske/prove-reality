# Next steps

The [ledger](LEDGER.md) counts open physical arguments in
`Broadcast.cold-television`. [TiaBoard](TiaBoard.antt) constructs the
video chip and recovers every previous joint history. Keep that
inverse when connecting the CPU. [TiaTrigger](TiaTrigger.antt) is
the regression for simultaneous latch release.

## 1. Construct the CPU

Only this route can remove a remaining formal premise. The steps are
ordered by the shortest route to a complete CPU construction.

The static dependency order computes 1,498 of 1,694 active terminals,
leaving 155 feedback nodes and 41 interface or capture sites. The
experiment is on `cold-experiments`. Split by the external clock and
check each proposed order against all conducting paths. Account for
charge sharing and gated feedback, the two reset release orders,
the input sampling aperture and arbitrary read stalls. A partial
solver alone leaves a CPU argument.

1. Compile the order twice using the forced clocks. Prove that cutting
   a channel whose gate is low preserves every possible path. Check
   the exact input dependence of each replacement feedback solver
   and the rank of every surviving gate. Compute each settled row by
   ground, pull-up, retained charge and then free choice.
2. Close the high-phase keepers first, then low-phase register
   feedback, bus priority and the sixteen input sites. On an isolated
   carry network, simultaneous AND and EOR with opposite first
   operands can leave node 1628 without a fixed point. Prove when
   the selector plates can be initialized and recover every valid
   old solution, including unusual startup choices. Check the
   low-phase path through 859 and 1068 for the same problem.
3. Connect the two dies causally. Account for returned PHI2, the
   TIA clock and RDY outputs, the CPU read aperture, reset recognition
   and the start of memory attachment. Prove a run for each input
   and recover every previously admitted pair of histories. A default
   that discards an input, delay, stall or valid power-up is insufficient.

## 2. Refresh the independent witness

Use the old film with `TiaBoard.prior` to recover both streams and
run the stronger result on that same connected history. This is a
consistency check and removes zero arguments.

## 3. Test physical correspondence independently

Check the input gate at node 865 against the actual WSYNC and RDY
timing. Test ALU input charge sharing against both discharge orders.
The contact count, polygon count and drawn area experiments do not
measure capacitance. Keep the physical questions about the two dies,
clock, wiring, reset, memory and receiver explicit even when an argument
has disappeared from the theorem.

## Where things are

| What | Where |
| --- | --- |
| Accepted proof | `hardware-checks` and `cold-verified-28` |
| One joint history at the previous revision | `cold-witness-28`, in `witness/` |
| Earlier experiments, unaccepted | `cold-experiments`, in `experiments/` |
| Recording used by the witness (1.35 GB, not in Git) | `~/dev/rattle-dragster-checkpoints/2026-12-28-film` |
| Pinned netlists | `~/dev/rattle-dragster-checkpoints/2026-12-27-handoff/netlists` |

The witness shows the two premises can hold together on one run. It says
nothing about whether every real run satisfies those equations.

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
