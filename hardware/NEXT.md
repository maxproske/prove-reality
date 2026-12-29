# Next steps

[The ledger](LEDGER.md) counts zero open hardware arguments in the
sampled theorem. For a physical console the direction that matters
is from **every real history** to a covered history. Constructing a
solution to the equations proves existence. [CpuBoard.prior](CpuBoard.antt)
proves coverage of all solutions of those equations. Neither proves
coverage of a particular chip revision or receiver.

## What to check next

Every item has zero further formal arguments to remove from
[Broadcast.cold-television](Broadcast.antt). Prioritize the cheapest
tests that could disprove physical correspondence, then prove a wider
result where a test finds a real gap.

1. **Wiring.** Vary the order of the CPU clock and RDY edges on a
   connected WSYNC release. For node 865, distinguish changes masked
   downstream from changes in the sampled instruction. Check the
   one-sample PHI2 return and data-pin direction during startup too.
2. **CPU.** Test the sixteen ALU inputs at the closing edge. Separate
   DC consistency, retention and drive priority from the relative
   charge of each bus and input. Polygon area or contact count alone
   cannot establish a capacitance inequality. Check the 6507 pin
   bonds against the 6502 extraction.
3. **Memory.** Check the actual read and write windows at the ROM and
   128 bytes of RAM. Show that physical TIA and RIOT read drivers
   give one of the arbitrary peripheral bytes already allowed, including
   bus release, simultaneous enables and stalls. Check that a suggested
   byte on an overridden pin cannot select a different old history
   when the original unmounted sources are reused.
4. **TIA.** Exercise all reciprocal pairs at simultaneous release,
   especially trigger changes at VBLANK. Check whether any analog
   transient persists into a later sampled phase. Keep
   [TiaTrigger](TiaTrigger.antt) as a regression.
5. **Reset.** Establish the minimum reset interval, the first
   effective sample and any behavior outside the two modeled edge
   orders. Test the acquisition window before applying the running
   switch rules. Neither a usual delay nor a single cold boot suffices.
6. **Clock.** Establish that oscillator startup, skew and jitter allow
   a common sampling order for both chips, including the divider,
   the PH0 output and the PHI2 return throughout stalls.
7. **Receiver.** Bound the path from the physical luminance, colour
   and sync pins through modulation, filtering and sampling. Show
   where those samples fall in the decoder's sync and contrast
   margins, or extend the decoder for the missing signals.

[FinishScreen](FinishScreen.antt) now identifies the same lane and
reload in the direct and filtered pictures. Follow the result back
through consecutive visits to the picture loop. Locate the turn
that crossed the line, prove the timer and distance were preserved
until the displayed result and rule out a second such turn.

## Where things are

| What | Where |
| --- | --- |
| Accepted proof | `hardware-checks` and `cold-verified-28` |
| Independent joint history | `cold-witness-28`, in `witness/` |
| Earlier experiments, unaccepted | `cold-experiments`, in `experiments/` |
| Recording used by the witness (1.35 GB, not in Git) | `~/dev/rattle-dragster-checkpoints/2026-12-28-film` |
| Pinned netlists | `~/dev/rattle-dragster-checkpoints/2026-12-27-handoff/netlists` |

The witness checks one full recorded run against the joint equations.
Its result cannot replace a proof for arbitrary controller histories.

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
