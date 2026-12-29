# Checking the proof against hardware

The [ledger](LEDGER.md) counts zero open hardware arguments in the
sampled theorem. [CpuBoard.prior](CpuBoard.antt) covers every
solution of its equations. To apply the result to a physical console
we need to show that every real run fits those equations, or that
any differences preserve the relevant bus activity and picture.

## First, audit and reproduce the proof

1. Start at [FinishScreen.every](FinishScreen.antt). Follow a row in
   both directions through [ScreenTest](ScreenTest.antt) and
   [ScreenLane](ScreenLane.antt). Try swapping lanes, selecting a later
   reload or holding the CPU forever after the last picture. Check
   that the test never assumes the time bound and that a blank can't
   certify a number.
2. Check the quantifiers in [CpuBoard.prior](CpuBoard.antt). It should
   recover both histories at every node and sample. Try to find a
   solution that the constructor misses, including a different feedback
   choice at startup or a read stalled for an arbitrary time.
3. Independently regenerate [the hardware build](README.md) in a clean
   checkout. Record the revisions of Rattle and both netlists, the hash
   of the cartridge, the generated inputs and both verdicts. Compare
   with the [accepted run](LEDGER.md#which-lane-owns-the-reading).

## Seven physical questions

Start with the CPU. In [a charge-sharing experiment](../COOL_THINGS.md),
choosing a low level when nodes 54 and 1167 shared charge moved a
stack write from `$01FE` to `$01FD`. After the subroutine returned,
the CPU fetched from the TIA's `INPT4` address. The alternative
violates the model's priority rule. It shows why the rule matters,
without establishing that a real chip can take that path.

1. **CPU.** Test the sixteen ALU inputs at the closing edge. Separate
   DC consistency, retention and drive priority from the relative
   charge of each bus and input. [The continuous proof](CHARGE.md)
   now gives sufficient inequalities. Measure the weakest conducting
   path, actual precharge, load capacitances and read times on the
   same device. Polygon area or contact count alone
   cannot establish a capacitance inequality. Check the 6507 pin
   bonds against the 6502 extraction.
2. **Wiring.** Vary the order of the CPU clock and RDY edges on a
   connected WSYNC release. For node 865, distinguish changes masked
   downstream from changes in the sampled instruction. Check the
   one-sample PHI2 return and data-pin direction during startup too.
3. **Memory.** Check the actual read and write windows at the ROM and
   128 bytes of RAM. Show that physical TIA and RIOT read drivers
   give one of the arbitrary peripheral bytes already allowed, including
   bus release, simultaneous enables and stalls. Check whether changing
   the external input on a pin while the board overrides it can alter
   the reconstructed history.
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

## Audit the crossing

[FinishPicture](FinishPicture.antt) now locates the crossing between
consecutive visits to the picture loop. Try to make two crossings
explain one result, or interrupt the preserved time and distance
with a reset. The proof compares loop visits. A finer question is
which individual bus write in that turn first took the distance over
the line and when its last clock byte reached RAM.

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

Use separate build directories for concurrent checks. Keep cartridge
and recording data outside the repository.
