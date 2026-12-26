# How the Dragster proof works

**5.57 is the fastest legitimate finish in Dragster** (Activision, Atari 2600, 1980). The [Rattle](https://github.com/anthropics/rattle) proof checks the original 2,048-byte NTSC cartridge against a 6507 model. It rules out faster finishes and verifies a run that achieves 5.57. The running clock can show 5.51 before the car crosses the line.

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
3. `src/search.rt` searches the car's rules from all 512 possible starts. The fewest turns to the finish is 167, and 167 x 0.0334 = 5.5778.
4. `src/met.rt` plays the 5.57 run on the 6507.

The checkers are themselves proved, so a "yes" from them is a theorem about the bytes you fed in. No axioms and no holes.

### Can player inputs make the game execute code from RAM?

No. This rules out arbitrary code execution (ACE) by injecting instructions into RAM. After **any number of instructions** from power-on, including during startup and between pictures, the program counter is at one of 778 instruction starts in ROM. At each of the three return instructions, the next address must follow a call to that routine. This is [`Flow`](specs/Bound.antt), part of `Bound`. The same checker proves it and the time limit together.

You can check the address list by starting at the reset vector, following both paths of every branch, taking direct jumps, following both the call and its continuation, and stopping at returns. Each bit of `starts_word` marks one address from `$F000` up, low bit first. The proof checks membership in that fixed list. It doesn't prove that every listed address is reachable or that a return always matches the most recent call.

## Can anything cheat it?

These routes are covered by the game proof. They all feed into `game-half` in [proofs/Bound.antt](proofs/Bound.antt), so this is one theorem and not a checklist.

| Route | Why it doesn't help | Lemma |
| --- | --- | --- |
| Odd state when the clock starts | All 512 starts are searched | `ahead-start` |
| Shifting or moving during the countdown | The car stays put, and shifting early disqualifies it | `waited` |
| Clock starts late or not at zero | The countdown zeroes both clocks | `fair-started` |
| Clock counts slow or rolls over | Always 0.0334 a turn, and a full clock stops the car short of the line | `ticks-next`, `raced` |
| Clock stops early | A stopped car never moves again, so it can't cross later on an old time | `parked` |
| Reset or stick right mid-race | Distance is cleared, new countdown | `held-reset` |
| Select, held or tapped | Both cars off, clocks blank | `held-chosen`, `selected-shape` |
| The other player's inputs | Each car only takes its own turns, and the proof allows any inputs on both | `kept-frame` |
| Game 2 steering, scraping the wall | The search already allows any gas pattern | `steered-shape` |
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

The [optional hardware proofs](hardware/README.md) follow a score strip through the TIA to a sampled monochrome receiver. [Broadcast.television](hardware/Broadcast.antt) uses one CPU history, one beam and one receiver stream for both lanes. For a completed, non-disqualified lane with a nonblank display, the four decoded digits give that lane's stored time truncated to hundredths, at least **5.57**. The whole strip precedes the selected `$F226` endpoint. The decimal point has separate circuit and timing conditions.

**This hardware result is conditional.** The proof derives the reset sequence, initial PC and first opcode fetch from switch equations. It checks the palette bytes through the last score read and derives scanline alignment from the second horizontal reset. It still needs agreement between CPU execution and physical bus signals, TIA timing and storage conditions, and a receiver with the specified response. Full 6507 transistor equivalence, continuous chip coupling and physical NTSC decoding remain open. [The assumptions and build steps](hardware/README.md#what-the-top-level-proof-requires) describe the boundary.

## What you still have to trust

- **The 6507 spec is the real chip.** Tested, not proved: all 1,510,000 [SingleStepTests](https://github.com/SingleStepTests/65x02) vectors for the 151 documented opcodes pass. An undocumented opcode stops the model, and the proof shows the game never reaches one.
- **The wiring.** 13 address pins and no interrupts. A12 high reads the 2048-byte ROM, and writes there do nothing. A12 low, A9 low and A7 high is the 128 bytes of RAM, which gives back the byte last written and which nothing else changes. The processor starts at the reset vector, with anything in RAM, registers and flags.
- **The peripherals.** [Console](proofs/Console.antt) transfers the bound to stateful devices with that wiring, including devices that track elapsed time during CPU stalls. They can return arbitrary bytes. The universal RAM bound needs no frame-rate assumption.
- **The display.** [Monitor](proofs/Monitor.antt) follows both lanes through the last score row before the game resumes at `$F226`. Each strip comes from the same car whose distance, disqualification flag and clock were checked. Reading the digits still assumes [player timing and geometry](RIOT.md#from-writes-to-digits). The optional hardware proof checks horizontal sync and contrast under [additional assumptions](hardware/README.md).
- **Input and output.** The wrappers in `src/main.rt`, `src/check.rt` and `tools/` must pass the right bytes and report the checker result faithfully.
- **Rattle.** It's an unaudited research preview, and I ran it with a third-party build of the compiler, not one I built from source.

## How long is 5.57?

From the first loop boundary after countdown expiry to one with a clean, nonblank finish, the [timed board](proofs/Pace.antt) needs at least **331 complete gaps of 19,912 CPU clocks**. That's over 5.51 seconds at nominal NTSC frequency. This is a lower bound between program points. The distance byte changes before the final loop boundary.

In the [timed replay](RIOT.md) the car crosses **5.540539 seconds after countdown expiry** and **5.507008 seconds after first nonzero speed**. Both splits describe the same 5.57 finish. Even from first speed, over 5.51 seconds pass before the game writes the finishing digits. The original `lowest.sh` uses zero timer and video reads. Neither run has been measured on a physical console here.

## What if RAM fails?

One flipped or stuck RAM bit can leave a car over the line with 5.51 on the clock and no disqualification. After a normal finish, exactly three clock readings are one bit away from 5.51. [The proof and replays](BITFLIPS.md) cover 5.71, 7.51 and 25.51. This is a separate result about a faulty console and says nothing about the disputed record.

## Running it

You need x86-64 Linux with AVX2 (an emulated container on an Apple Silicon Mac works, that's what I used), Bazel 9.3.1, and Rattle at commit `3237c1496bb7566637d2bacf51c67d8c984d4e56` checked out next to this repo as `../rattle`, with its compiler at `../rattle/rattle/build/rattle`.

    bazel build //...

That checks the cartridge and timing proofs. The [switch-level proofs](hardware/README.md) need two more source trees and a generation step. To check the cartridge, run

    tools/lowest.sh ROM "$(bazel info bazel-bin)/dragster"

For the game bound, score code, sprite setup, palette and NTSC timing checks on the same bytes, then a timed run with real polling loops, run

    bin="$(bazel info bazel-bin)/dragster"
    od -An -v -tu1 ROM | "$bin" screen
    tools/timing.sh ROM "$bin"

The ROM isn't included, bring your own copy (NTSC, 2048 bytes, SHA-1 `944c52de85464070a946813b050518977750e939`).

To rerun the processor tests, clone SingleStepTests/65x02 and:

    cpu/tools/vectors.py PATH/TO/65x02/6502/v1 "$(bazel info bazel-bin)/cpu/tools/harness/harness"

If you only read one file, read `specs/Bound.antt`, then `specs/Frame.antt` and `specs/Atari.antt`. Everything in `proofs/` is for the checker.

## Credits

- [ratnes](https://github.com/mikolalysenko/ratnes) by Mikola Lysenko is where the idea came from, and parts of `cpu/` borrow from it (MIT, see [LICENSE](LICENSE)).
- Omnigamer, [esnard/dragster](https://github.com/esnard/dragster), [MrWint/dragster](https://github.com/MrWint/dragster) and [c0ntracode/dragster-breakdown](https://github.com/c0ntracode/dragster-breakdown) all got to 5.57 first.
- [finegeometer/coq-atari-emulator](https://github.com/finegeometer/coq-atari-emulator) stated the claim in Coq back in 2022 and left the proof open.
