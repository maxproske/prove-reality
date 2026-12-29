# Next steps

The [ledger](LEDGER.md) counts open physical arguments in
`Broadcast.cold-television`. The trigger counterexample is now a
checked regression in [TiaTrigger](TiaTrigger.antt).

## 1. Construct the TIA

Recompute the die from its external contacts and free initial charges.
For a pair released while both sides were low, use one bit for the
two complementary levels. Check both directions of the compilation
against the physical contacts. Solve horizontal sync and audio feedback
and prove existence on arbitrary inputs. Prove that every previously
admitted pair of complete chip histories survives, including the start
of reset and simultaneous audio phases. This can remove one argument.

## 2. Construct the CPU

The static dependency order computes 1,498 of 1,694 active terminals,
leaving 155 feedback nodes and 41 interface or capture sites. The
experiment is on `cold-experiments`. Split by the external clock and
check each proposed order against all conducting paths. Account for
charge sharing and gated feedback, the two reset release orders,
the input sampling aperture and arbitrary read stalls. A partial
solver alone leaves a CPU argument.

Start by testing for impossible feedback states. For the carry network
some combinations of operation selectors and operands have no stable
solution. Determine which combinations are actually reachable from the
preceding transistors. A static contradiction in an isolated block
does not establish a counterexample on a console.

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
