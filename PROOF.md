# How the Dragster proof works

**5.57 is the fastest legitimate finish on the original NTSC Dragster cartridge in the 6507 model.** [Rattle](https://github.com/anthropics/rattle) checks the game's 2,048 bytes, rules out faster finishes and verifies a run that achieves 5.57. A second [switch-level proof](#from-the-cartridge-to-the-screen) carries the lower bound from reset to the decoded picture.

    pictures: 1614
    instructions: 6738479
    bytes from the rest of the console: 48523
    player: 1
    5.57 is the fastest legitimate finish on this cartridge: proved

The answer isn't new. The old 5.51 record has been argued over for years, and several searches and models already landed on 5.57 (credits below). What I wanted was the version with no "trust my model of the game" step in it.

## What's proved

`Lowest rom = Bound rom × Met rom`, in [specs/Bound.antt](specs/Bound.antt). That is, two things:

- **Nothing beats it.** Start the processor with any junk in RAM and registers, let the joysticks, switches, timer and video chip return any bytes they like, and run for as long as you want. At the top of the game's main loop, a car over the line without a disqualification has either a blank clock or a stored time of at least 5.5778. The score code drops the last two digits.
- **5.57 happens.** There is a run from power-on that gets there. The inputs are in [tools/557.inputs](tools/557.inputs).

How it gets there:

1. `cpu/` is a 6507 whose code is proved to match a readable spec, every bus access included.
2. `src/lift.rt` and `src/play.rt` check that the cartridge's code does what `specs/Frame.antt` says the game does. 40 blocks of code, 22.6 million cases.
3. [A ten-number certificate](tools/pocket/README.md) covers all 512 starts. Even a driver who can swap cars every turn falls 16 units short after 166 turns. One tape wins in 167, and 167 × 0.0334 = 5.5778. Rattle checks this at build time. `dragster search` still runs the independent [exhaustive search](src/search.rt).
4. `src/met.rt` plays the 5.57 run on the 6507.

The rules proof also fits on a [second 2 KiB cartridge](tools/pocket/README.md#run-it-on-the-atari). [PocketVerdict](hardware/PocketVerdict.antt) proves that the 6507 computes the certificate in step 3 and [PocketReceipt](hardware/PocketReceipt.antt) checks the numbers it sends to the TV. Steps 2 and 4 still require the original game and run on the host.

The checkers are themselves proved, so a "yes" from them is a theorem about the bytes you fed in. No axioms and no holes.

### Can player inputs make the game execute code from RAM?

No. This rules out arbitrary code execution (ACE) by injecting instructions into RAM. After **any number of instructions** from power-on, including during startup and between pictures, the program counter is at one of 778 instruction starts in ROM. At each of the three return instructions, the next address must follow a call to that routine. This is [`Flow`](specs/Bound.antt), part of `Bound`. The same checker proves it and the time limit together.

You can check the address list by starting at the reset vector, following both paths of every branch, taking direct jumps, following both the call and its continuation, and stopping at returns. Each bit of `starts_word` marks one address from `$F000` up, low bit first. The proof checks membership in that fixed list. It doesn't prove that every listed address is reachable or that a return always matches the most recent call.

## Can anything cheat it?

These routes are covered by the game proof. They all feed into `game-half` in [proofs/Bound.antt](proofs/Bound.antt), so this is one theorem and not a checklist.

| Route | Why it doesn't help | Lemma |
| --- | --- | --- |
| Odd state when the clock starts | The speed limits cover all 512 starts | [`distance`](proofs/PocketProof.antt) |
| Shifting or moving during the countdown | The car stays put, and shifting early disqualifies it | `waited` |
| Clock starts late or not at zero | The countdown zeroes both clocks | `fair-started` |
| Clock counts slow or rolls over | Always 0.0334 a turn, and a full clock stops the car short of the line | `ticks-next`, `raced` |
| Clock stops early | A stopped car never moves again, so it can't cross later on an old time | `parked` |
| Reset or stick right mid-race | Distance is cleared, new countdown | `held-reset` |
| Select, held or tapped | Both cars off, clocks blank | `held-chosen`, `selected-shape` |
| The other player's inputs | Each car only takes its own turns, and the proof allows any inputs on both | `kept-frame` |
| Game 2 steering, scraping the wall | The bound already allows any gas pattern | `steered-shape` |
| Blowing the engine at the line | Disqualified, and it stays that way | `turn-blown`, `drove-out` |
| The game falling asleep mid-race | No car moves until Reset or Select | `fair-asleep`, `held-played-one` |
| The random byte hitting 0, which would turn Reset into Select | It never does | `shuffled-byte` |
| Leftover memory at power-on | The proof starts from any RAM | `Boots` in [specs/Bound.antt](specs/Bound.antt) |

Is the 5.57 run itself fair? I'd say yes. It's player 1 in game 1, no disqualification, using the gas button, stick left and two presses of Reset before the race that counts. (The file also has player 2 driving and the colour switch flipping a lot. Neither matters, the replay gets to 5.57 without either.) It is timed to the frame though, so good luck.

## How few presses does 5.57 take?

**One gas press and nine pulls left.** Start with both controls up. Count presses during the countdown and exclude Reset. In game 1, player 2 holds left before the light, presses gas three turns early and lets go of the stick on turn 0. Tap left on turns 10, 30, 55, 86, 95, 108 and 117. Pull left on 144, hold it through the line and release gas on 145.

The minimum is **10 presses and 19 contact changes**. Eight pulls with unlimited gas reach at most 24,803, 29 short. Every winner has gas on at least once in turns 0–66 and off at least once in turns 67–166. That requires at least two gas changes, nine clutch pulls and eight releases.

You can also [search for other ways to drive it](tools/batch-check/README.md). The Go search generates candidate tapes and the independent C++ check replays them. Those timings measure search and replay only.

### What else must a perfect race do?

- **One switch.** Wire left and gas to the same switch. When the two reads disagree, the switch had to change between them. With 28 disagreements a car reaches at most 24,828, four short. One winning tape uses exactly 29. Two winning cars therefore need at least **58** between-read changes. This counts sampled differences, excluding changes between turns. The proof doesn't model the physical switch or its timing.
- **Mandatory inputs.** Every winner starts with the clutch in, releases it on turn 0 and keeps it out on turns 17–22 and 34–40. [Speed](specs/Gates.antt) must be 2 entering turn 2, then 32, 34, …, 44 entering turns 18–24 and 64, 66, …, 78 entering turns 35–42.
- **Earliest last input.** Let go of both controls for the last **15 turns**, or hold left without gas for the last **33**. One turn longer fails, even allowing any fixed combination in the second case.

Across **28 checked winning tapes**, every gas sample takes both values, and every clutch sample except the 14 above takes both values. This settles which individual inputs are forced. It doesn’t say the other inputs can be chosen independently.

These results concern 167-turn game 1 runs from all 512 starts in [Rules](specs/Rules.antt). [Routes](proofs/Routes.antt) checks the winning tapes directly. [Cost](specs/Cost.antt) charges distance per pull or disagreement so the search needs no extra table per budget. [Restrict](specs/Restrict.antt) fixes one or both inputs over a turn interval.

After [building](#running-it), run the independent lower bounds and replay the [ten-press run](tools/buttons.awk) from power-on.

    bin="$(bazel info bazel-bin)/dragster"
    for check in splits pulls late held gates hands-off coast gas left both; do
        "$bin" "$check"
    done
    awk -f tools/buttons.awk > buttons.inputs
    tools/lowest.sh ROM "$bin" buttons.inputs

## From the cartridge to the screen

Suppose you find a number on the screen. How do you know it belongs to a car that finished, and which one? The hardware proof answers that question using the CPU pins and the video signal from **the same run**.

1. **Start at reset.** [CpuBoard.mounted](hardware/CpuBoard.antt) constructs both chips and their board connections for arbitrary input histories and reset delay. The [startup proof](hardware/ColdRun.antt) follows the reset vector and RAM clearing loop. The [CPU checker](driver/src/lib.rt) covers 190 instruction paths for all 151 documented opcodes. The proof includes waits when the video chip holds the CPU.
2. **Find the lane before reading the digits.** The [row marker](hardware/StripPins.antt) recognises a particular write to WSYNC and the read that follows it. [ScreenRows](hardware/ScreenRows.antt) uses the write, the wait that follows it and RAM byte 42 to identify the lane. The first subsequent timer reload fixes when to read the car's state. [ScreenIdentity](hardware/ScreenIdentity.antt) proves that a row can't belong to two different lanes or reloads.
3. **Check the finish.** [RaceResult.qualifies](hardware/RaceResult.antt) checks the marker, timer write, distance and disqualification flag. It never compares the clock to 5.57. At any sample and candidate reload, if the test passes and the decoder reads a number, [ScreenTest.actual](hardware/ScreenTest.antt) proves that number equals this car's stored time truncated to hundredths. The result is **at least 557 hundredths (5.57)**. You don't have to supply a frame number or program counter.
4. **Check the other direction.** At every reload, [ScreenLane](hardware/ScreenLane.antt) finds a unique row for each completed, non-disqualified lane, even if the game never draws another picture. A blank row carries no recorded time. [ScreenAgreement](hardware/ScreenAgreement.antt) proves that the direct signal and every setting of the reference receiver agree there, including on blanks.
5. **Find the crossing.** [FinishPicture](hardware/FinishPicture.antt) traces the clock back to the unique pair of consecutive picture-loop visits where this car crossed the line. The clock and distance stay fixed at every loop visit from that crossing to the picture.
6. **Recover the whole patch.** [TubePicture](hardware/TubePicture.antt) keeps [all 320 terminal levels](hardware/RASTER.md), including the decimal point. Every receiver trim allows exact recovery of the original levels at those positions.

[ChargeCircuit](hardware/ChargeCircuit.antt) gives a second way into this proof. It replaces the CPU's decision about two floating wires sharing charge with [bounds on the electrical circuit](hardware/CHARGE.md). These are sufficient conditions to test on hardware.

[RotateMemory](hardware/RotateMemory.antt) follows an incoming carry bit through [a right rotate](hardware/ISLANDS.md) to a RAM write under explicit timing and control conditions. It uses the voltage bounds for a one and a conducting path to ground for a zero.

[ClutchReport](hardware/ClutchReport.antt) adds the carry command and the address of the gear. It checks the effect on the car and bounds [stored energy and switch heat](hardware/CLUTCH.md) separately.

[SoundReport](hardware/SoundReport.antt) follows the TIA's audio outputs through [a shared supply](hardware/MIXER.md) to the same CPU decisions. The voltage bounds preserve the crossing and photograph even when each read gets a different interference signal.

[BeamScan](hardware/BeamScan.antt) connects the same sample positions to the [electron gun and magnetic deflection](hardware/BEAM.md) of an example picture tube. It constructs paths to every position and bounds the landing error for imperfect fields. [BeamReport](hardware/BeamReport.antt) then integrates the current to [count the electrons in the decimal point](hardware/ELECTRONS.md). [GlowRead](hardware/GlowRead.antt) recovers the number from [the light at the glass](hardware/LIGHT.md) for a specified phosphor and shutter.

[PhotoAudit](hardware/PhotoAudit.antt) uses two positions in the decimal-point cell to [calibrate a photograph](hardware/PHOTO.md). The `photo` command takes 320 measured intensities in raster order. Supplying the cartridge as well makes it check all 320 positions. [The font check](hardware/GLYPHS.md) explains how much difference this makes. Neither command inspects the finish flag.

[ShutterReport](hardware/ShutterReport.antt) drops the requirement that the shutter catch the whole scan. [A moving curtain](hardware/SHUTTER.md) can leave parts of the clock unreadable. Under the stated exposure and film assumptions it still cannot make the full shape of a one out of a final seven.

[PupilReport](hardware/PupilReport.antt) follows the light into [a circular opening three metres away](hardware/PUPIL.md). For any greater distance it supplies bounds on the energy arriving from each of the 320 positions and an ideal detector that recovers the same photograph.

[PhotonReport](hardware/PhotonReport.antt) replaces precision measurements with [counts of individual photons](hardware/PHOTONS.md). An independent Poisson model gives a test for two digits on the couch. Bounds on mean counts alone limit any reader of the full score at great distances, even across many scans.

[AiryReport](hardware/AiryReport.antt) tests the [angular resolution of the pupil](hardware/DIFFRACTION.md) on that same score. It derives the first dark ring from the circular aperture integral. The distinction between landing centres and the edges of the glowing spots matters even at three metres.

**Why this covers more than one simulated run.** [FinishScreen.checked](hardware/FinishScreen.antt) constructs a solution for every choice of raw inputs, initial machine state and delay. [CpuBoard.prior](hardware/CpuBoard.antt) proves that feeding any solution of the joint equations back into the construction recovers every node at every sample. [FinishScreen.every](hardware/FinishScreen.antt) therefore applies to all solutions, including different internal choices. The winning replay above establishes attainability in the CPU model. The universal display bound uses no replay.

**What zero means.** The [ledger](hardware/LEDGER.md) tracks 41 groups of hardware premises formerly supplied to [cold-television](hardware/Broadcast.antt). None remain as caller obligations. Its seven cartridge obligations come from [the cartridge check](src/scope.rt) and its CPU certificate comes from [the instruction check](driver/src/lib.rt). The switch, timing and receiver rules still define the model.

## What you still have to trust

To extend this result to **every working NTSC console**, we'd have to show that every physical run has a representation in the sampled model that preserves the relevant bus activity and picture. The [hardware roadmap](hardware/NEXT.md) separates seven questions about that correspondence.

| Boundary | What the model covers | What still needs evidence |
| --- | --- | --- |
| CPU and TIA | Switches, stored levels, feedback and the rules for resolving competing signals | Whether the pinned circuit extractions, 6507 pin connections and electrical settling rules capture each relevant chip revision |
| Reset, clock and wiring | Both modeled reset edge orders, arbitrary extra delay, clock feedback and read stalls | Whether startup, skew, jitter and propagation delays always fit those sampling windows |
| Memory and peripherals | 13 address pins, no interrupts, a 2,048-byte cartridge and 128 bytes of RAM that return the last stored byte. Peripheral reads can return arbitrary bytes. | Actual bus drive and release timing, memory retention and the effects of competing drivers. The model allows more input bytes than any particular joystick or timer might generate. |
| TV | The terminal signal, a sampled decoder and a [family of filtered receivers](hardware/ReceiverTrim.antt) | The analogue NTSC path, a particular CRT, the light reaching a viewer and what a camera might capture |

There is also a **toolchain boundary**. The cartridge dump and the [pinned netlists](hardware/README.md) must be the intended inputs. The command-line wrappers, compiler and machine must run the checkers and report their answers faithfully. Rattle is an unaudited research preview. I used a third-party compiler build. [SingleStepTests](https://github.com/SingleStepTests/65x02) provide a separate regression check for the CPU specification.

## How long is 5.57?

From the first loop boundary after countdown expiry to one with a clean, nonblank finish, the [timed board](proofs/Pace.antt) needs at least **331 complete gaps of 19,912 CPU clocks**. That's over 5.51 seconds at nominal NTSC frequency. This is a lower bound between program points. The distance byte changes before the final loop boundary.

In the [timed replay](RIOT.md) the car crosses **5.540539 seconds after countdown expiry** and **5.507008 seconds after first nonzero speed**. Both splits describe the same 5.57 finish. Even from first speed, over 5.51 seconds pass before the game writes the finishing digits. The original `lowest.sh` uses zero timer and video reads. Neither run has been measured on a physical console here.

[WatchTiming](hardware/WatchTiming.antt) uses those same writes to [time a moving watch](hardware/WATCH.md). [WatchEcho](hardware/WatchEcho.antt) shows how to [receive the earlier, running 5.51 after the crossing](hardware/ECHO.md) on synchronized clocks. No qualifying result changes.

[HoleReport](hardware/HoleReport.antt) uses the same finish bound to [locate a circular orbit](hardware/BLACKHOLE.md) where both clocks can meet again. A separate pair of stationary clocks can time the same race using radial pulses.

## What if RAM fails?

One flipped or stuck RAM bit can leave a car over the line with 5.51 on the clock and no disqualification. After a normal finish, exactly three clock readings are one bit away from 5.51. [The proof and replays](BITFLIPS.md) cover 5.71, 7.51 and 25.51. This is a separate result about a faulty console and says nothing about the disputed record.

[RayReport](hardware/RayReport.antt) calculates [the chance of one specified RAM upset](hardware/RAYS.md) given a model for the radiation field and the memory. On the 1,620-picture tape the [sweep](BITFLIPS.md#which-bit-when) found 345 times when changing one distance bit led to a checked 5.51. The calculation for picture 1400 picks just one of them. [RayLifetime](hardware/RayLifetime.antt) also calculates the chance of hitting any of those 345 slots.

On the [cycle-timed board](hardware/TWINS.md), the same controller history puts the first car on opposite sides of the finish with **identical clock crops**. [TwinReport](hardware/TwinReport.antt) proves what a reader of the 320 samples can tell. [CellReport](hardware/CellReport.antt) joins both executions to a [model of charge collection](hardware/CELL.md). Two one-nanosecond pulses with the same total charge give opposite results under the stated latch rule. The actual response of a 6532 remains open.

## Running it

You need x86-64 Linux with AVX2 (an emulated container on an Apple Silicon Mac works, that's what I used), Bazel 9.3.1, and Rattle at commit `3237c1496bb7566637d2bacf51c67d8c984d4e56` checked out next to this repo as `../rattle`, with its compiler at `../rattle/rattle/build/rattle`.

    bazel build //...

That checks the cartridge and timing proofs. For the **reset-to-picture proof**, follow the [hardware build instructions](hardware/README.md) in a disposable checkout. The generator needs two pinned circuit extractions. Require both verdicts on the same generated build.

    all paths accepted
    screen: proved

The first checks the CPU certificate. The second checks the cartridge. The screen command alone does not run the CPU checker.

To check the winning run and the lower bound in the CPU model, run

    tools/lowest.sh ROM "$(bazel info bazel-bin)/dragster"

For the game bound, score code, sprite setup, palette and NTSC timing checks on the same bytes, then a timed run with real polling loops, run

    bin="$(bazel info bazel-bin)/dragster"
    od -An -v -tu1 ROM | "$bin" screen
    tools/timing.sh ROM "$bin"

For the [paired experiment](hardware/TWINS.md), run the following with the same inputs. Require `upset: proved`.

    tools/timing.sh ROM "$bin" upset

The ROM isn't included, bring your own copy (NTSC, 2048 bytes, SHA-1 `944c52de85464070a946813b050518977750e939`).

To rerun the processor tests, clone SingleStepTests/65x02 and:

    cpu/tools/vectors.py PATH/TO/65x02/6502/v1 "$(bazel info bazel-bin)/cpu/tools/harness/harness"

If you only read one file, read `specs/Bound.antt`, then `specs/Frame.antt` and `specs/Atari.antt`. Everything in `proofs/` is for the checker.

## Credits

- [ratnes](https://github.com/mikolalysenko/ratnes) by Mikola Lysenko is where the idea came from, and parts of `cpu/` borrow from it (MIT, see [LICENSE](LICENSE)).
- Omnigamer, [esnard/dragster](https://github.com/esnard/dragster), [MrWint/dragster](https://github.com/MrWint/dragster) and [c0ntracode/dragster-breakdown](https://github.com/c0ntracode/dragster-breakdown) all got to 5.57 first.
- [finegeometer/coq-atari-emulator](https://github.com/finegeometer/coq-atari-emulator) stated the claim in Coq back in 2022 and left the proof open.
