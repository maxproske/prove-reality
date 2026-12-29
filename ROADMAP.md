# From the cartridge to the TV

**The sampled proof is complete.** For the original NTSC cartridge, every qualifying number the receiver decodes is the completed, non-disqualified lane's own time, at least 5.57.

## How much of the universe do we have to change?

[Start here](hardware/UNIVERSE.md). The same car has to cross the
line and stay eligible. A running clock fails. A spectator's watch
fails. We keep separate scores for what the game stores and what
the viewer receives after the finish.

- [x] [Take the Atari into free fall](hardware/BORROW.md) and
  [find the lightest black hole for a two-flash experiment](hardware/RELAY.md).
  Both clock experiments leave the seven on the TV.
- [x] [Keep the original 5.57](hardware/FIBRE.md) and redirect its
  light. Count the minimum positions with and without light loss.
- [x] [Drive slower](hardware/GLYPHS.md#can-i-save-work-by-driving-slower)
  to cut 21 changed decisions to nine. Or [take 75.51 seconds](hardware/GLARE.md)
  and spread the light of a single digit across its cell.
- [x] [Stop exactly on the line at 5.5110](hardware/HUMAN.md) after
  one transient distance error. Check [328 possible moments](hardware/WINDOW.md)
  and separately vary the player's timing.
- [x] [Replay all six held-control races](hardware/replay/SPEED.md) from
  reset on simulated chips. Compare 120 complete stopped pictures apiece.
- [ ] Measure light loss and spill around the leading seven on a real
  CRT. Test every position in the next digit as well as the blank.
- [ ] Measure the timing and charge sensitivity of a real 6532 before
  putting odds on an accidental 5.51.

## Checked by Rattle

- [x] Prove [5.57 is possible and nobody can beat it](PROOF.md#whats-proved) in the CPU model.
- [x] Follow [the CPU and video chip](hardware/CpuBoard.antt) from reset through the race, including CPU stalls and memory transfers.
- [x] [Identify the lane and timer reload](hardware/ScreenIdentity.antt) independently of the digits.
- [x] Trace any qualifying number to [the turn that crossed the finish line](hardware/FinishPicture.antt), including a final picture with no next frame.
- [x] Prove that [the direct and filtered pictures agree](hardware/ScreenAgreement.antt) on each qualifying row, including blanks.
- [x] Recover [all 320 score samples](hardware/RASTER.md) through the two-tap filter, even when the controls change at every sample.
- [x] Discharge all [41 original hardware premise families](hardware/LEDGER.md) in the sampled theorem.
- [x] Prove [when a precharged bus can drive the ALU inputs high](hardware/CHARGE.md) from time, current and capacitance bounds.
- [x] Check all five [charge-sharing patterns](hardware/ISLANDS.md) with bit operations and follow one bit from the carry flag to a RAM write.
- [x] Trace [the clutch bit and its heat](hardware/CLUTCH.md) through three switches. Compare with the energy delivered to the decimal point.
- [x] [Let the Atari hear itself](hardware/MIXER.md). Check whether current drawn by the sound output can change a CPU decision, and price the mixer for a 5.57 run.

## What I'd do next

1. **Get an independent audit.** Try to make the finish test miss a real score, accept a disqualified lane or attribute one player's digits to the other. Check that the construction covers every solution of the circuit equations.
2. **Reproduce the result from a clean checkout.** Have someone else regenerate the circuit proofs from the pinned inputs and [run both checkers](hardware/README.md) with their own cartridge dump. Record the input hashes, tool versions and verdicts.
3. **Test the CPU's electrical assumptions.** When two isolated wires connect, which voltage wins? In a model experiment, a different answer [sent the CPU to the fire button for its next instruction](COOL_THINGS.md). Establish what a working 6507 can actually do.
4. **Connect the model to physical consoles and receivers.** Bound the remaining timing and signal differences, then prove they preserve the result or widen the model where necessary.

[Seven physical questions](hardware/NEXT.md) · [What you still have to trust](PROOF.md#what-you-still-have-to-trust) · [Back to the README](README.md)

## Bonus roadmap

How much of the rest of reality would I have to prove?

### Level 1 - Prove the TV

- [x] [Send an electron from rest to every score position](hardware/BEAM.md) in a model CRT. Bound its flight time and the tolerance on the steering field.
- [x] Count [how many electrons draw the decimal point](hardware/ELECTRONS.md) for a given transfer curve.
- [x] Follow [two phosphor components through a shutter interval](hardware/LIGHT.md) and read the time from the light.
- [x] [Read a photograph using the decimal point](hardware/PHOTO.md) and check the shape of every digit against the cartridge.
- [x] Count [how many wrong pixels turn a seven into a one](hardware/GLYPHS.md) for three ways of reading the clock.
- [x] Integrate the light reaching [a 4 mm pupil on the couch](hardware/PUPIL.md) as the beam moves.
- [x] Bound [how far back a photon counter can tell a 7 from a 1](hardware/PHOTONS.md) and what even a perfect algorithm would miss from the Moon.
- [x] Derive the [diffraction limit of a circular pupil](hardware/DIFFRACTION.md) and work out how big a telescope I'd need on the Moon.
- [ ] How far back can a human sit and still tell a 7 from a 1?
- [x] [Rule out a perfect seven-to-one substitution](hardware/SHUTTER.md) for every shutter speed, phase and roll in a single-scan model of a 1982 camera.
- [ ] If I took a picture of a 5.57 on a CRT with a camera I could buy in 1982, is there a shutter speed, angle etc. where I'd get a perfectly good picture of a 5.51?

### Level 2 - Give Todd every possible advantage

- [ ] Let Todd know the state of every transistor ahead of time and change his mind about shifting partway through a CPU cycle.
- [ ] Give him the fastest Atari you could buy within manufacturing tolerances. Put it in the freezer if it helps.
- [ ] Find the smallest defect that'll give you a 5.51 and still let you play all your other games without noticing anything's wrong.
- [x] [How many Ataris](hardware/RAYS.md) would it take to get even odds for one specified RAM upset over the age of the universe? Check the sensitivity to the energy spectrum and correlations.
- [x] [Replay one race on two boards](hardware/TWINS.md) and prove the clock can look identical before and after the finish. Check both films against an independent emulator.
- [x] Give a [memory circuit](hardware/CELL.md) two current pulses with identical charge and prove they select opposite race outcomes. Bound how much current and threshold error the result tolerates.
- [ ] Get an actual number for the odds of a cosmic ray moving the car 512 units on frame 1400. Measure the 6532 response over energy and time within a write. A measurement of another memory at one energy [leaves very different rates possible](hardware/RAYS.md#what-measurement-would-settle-it).

### Level 3 - Have the Atari check my work

- [x] Prove [a small certificate checker](tools/pocket/README.md) establishes the 167-turn minimum for every start and input tape.
- [x] Put the proof on [a 2 KiB cartridge](tools/pocket/README.md#run-it-on-the-atari) and run it with both chips simulated at the switch level.
- [x] [Prove the 6507 checked it properly](hardware/PocketVerdict.antt) and [keeps printing the right answer](hardware/PocketReceipt.antt).
- [ ] Try the same image on a physical console. Check the first stable frame and the time to the verdict.

### Level 4 - How much of the player can I get rid of?

- [ ] Find the smallest circuit I can plug into the joystick port that'll drive a 5.57. [We're down to 1 gas press and 9 pulls left](PROOF.md#how-few-presses-does-557-take).
- [ ] Can I do it with a camera pointed at the TV and no memory of the previous frame?
- [ ] Give 2 people a joystick each, wire them both into player 1's port and have one of them actively try to lose. Who wins?

### Level 5 - Amend the laws of physics

- [x] [How fast do I have to drive past the Atari](hardware/WATCH.md) for 5.57 seconds in the living room to take 5.51 seconds on my watch?
- [x] Can I fly fast enough to see the [score drawn backwards](hardware/WATCH.md#can-you-watch-it-backwards)?
- [x] How far away do I have to sit to [receive a genuine 5.51 after the car crosses the line](hardware/ECHO.md)?
- [x] Work out [where to put the Atari relative to a black hole](hardware/BLACKHOLE.md).
- [x] Can we [keep both clocks stationary](hardware/BLACKHOLE.md#can-i-just-sit-still) and time the result with pulses of light?
- [ ] Figure out what to do about the fact that it still says 5.57 on the TV.
