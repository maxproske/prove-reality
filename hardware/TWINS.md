# Which 5.51 won?

Two Ataris get the same cartridge and exactly the same 508
controller settings. On picture 505 **all four clocks say 5.51**.
One car out of four has crossed the line. Can a perfect picture
of the clocks tell you which one?

| Picture | Intact player 1 | Changed player 1 | Player 2 on either board |
| ---: | --- | --- | --- |
| 504 | 5.51, racing | 5.51, finished | 5.47, at rest |
| 505 | 5.51, racing | 5.51, finished | 5.51, at rest |
| 506 | 5.54, racing | 5.51, finished | 5.51, at rest |
| 507 | 5.54, racing | 5.51, finished | 5.54, at rest |
| 508 | 5.57, finished | 5.51, finished | 5.54, at rest |

This table comes from two [switch replays](replay/README.md).
Neither the original cartridge nor the controller tape has an
instruction that performs the intervention below. This is an
experiment with a broken memory. The [ordinary minimum](../PROOF.md)
is still 5.57.

## One bit, no time on the bus

Run the [timed board](../specs/Ntsc.antt) for 1,516,381 instructions
from reset. At the top of the loop ($F016), after VSYNC 295 and before
VSYNC 296, the CPU has used 6,049,942 ticks. Our car is at 3,388.
Turn over bit 1 of $BA, the high byte of its distance. Thirteen
becomes fifteen. [TwinRun.jump](TwinRun.antt) proves that the car
advances 512 units without advancing the clock. All the other
bytes, the CPU and the controller settings stay put.

| Event | Intact, CPU ticks | With the upset, CPU ticks |
| --- | ---: | ---: |
| Countdown expires | 3,659,871 | 3,659,871 |
| First speed | 3,699,879 | 3,699,879 |
| First movement | 3,739,590 | 3,739,590 |
| Distance high byte reaches 97 | 10,270,741 | 10,191,093 |
| Clock stopped | 10,270,817 | 10,191,169 |
| Return to the loop used by the checker | 10,290,865 | 10,211,217 |

The two crossings are exactly 79,648 ticks apart, four pictures.
The intact check runs 2,581,055 instructions. The upset check
runs another 1,044,821 after the intervention and reaches the
loop on picture 504. The clock has stopped at 5.5110, distance
24,936, with the disqualification byte clear. The intact race
ends on picture 508 at 5.5778.

This tape has its own timing. Picture 295 here and picture 1400
in the [1,620-picture fault sweep](../BITFLIPS.md) belong to
different experiments.

## What the proof sees

The [command](../src/main.rt) calls both verified checks with the
same bytes. The command-line parsing and printing are outside
the theorem. [TwinRun.same](TwinRun.antt) carries the cartridge
through both runs. Between ticks 10,199,300 inclusive and
10,199,881 exclusive, the board captures every graphics write to
GRP0 or GRP1. A second log filters those writes by race state.
The intact filter requires a running car short of the line. The
other requires an eligible stopped car at or beyond it with the
exact 5.5110 clock. Both versions check all 56 writes against
the time, port and font row expected for that run. A 57th write
would invalidate the check. The upset run also has an empty
running log.

**The full lists of writes differ.** Each line ends with two
writes for a separate indicator. The running car uses glyph 4,
the stopped car glyph 12. [TwinReport.different](TwinReport.antt)
proves the two logs unequal given a difference in the first
rows of those glyphs. The [replay check](replay/compare.py)
tests that condition on the supplied cartridge.

[TwinCrop](TwinCrop.antt) applies the [copy and delay proof](../proofs/Scan.antt)
to each log. Any initial player latches, origins from colour clock
81 through 84 and delays of zero through two colour clocks work
independently on each side. The centre cell uses the same two
by three ball in both masks. The four glyphs come from the
writes. All 320 positions of the first player's clock on
**picture 504** are equal. Every sample falls strictly after one
stop and before the other crossing.

[TwinReport.checked](TwinReport.antt) now lets you pick any
reader of that mask, including one that guesses at random.
Hand it the intact or the changed clock with equal probability.
If it says “finished” with probability $q$ on this mask, it gets
$(1-q+q)/2 = 1/2$ right. More precision inside that crop cannot
help. This statement concerns a digital mask. It makes no
assumption about how likely an actual fault is.

## What the cameras see

Check both paths with a local dump and a [built checker](../PROOF.md#running-it).

    bash tools/timing.sh "$ROM" "$bin"
    bash tools/timing.sh "$ROM" "$bin" upset

Require `timing: proved` and `upset: proved`. The second mode
also requires the first race to pass. Follow the
[paired replay instructions](replay/README.md#change-one-distance-bit)
to compare the two sequences independently of this checker.

The CPU and TIA switch run and Gopher2600 agree at all 213,120
score positions per recording. On pictures 504 and 505 the
intact car is at 24,424, **408 short** of the finish. The other
is **104 past** it. Player two stays at zero. Both 40 by 8
strips agree across recordings, down to the last sample. Each
picture differs at 351 positions elsewhere.

Over all 333 pictures each reference comparison has 12,848
differences outside the scores in the 160 by 192 comparison area.
The two simulations nevertheless agree on the exact set of
positions changed by the intervention across the captured
228 by 262 pictures. There are 69,264 changed samples across
213 pictures, starting at 296. Only 65 are in the clocks, all
in player one's strip. Pictures 506 and 507 contribute 22 each,
then 508 contributes 21.

The [photo reader](PHOTO.md) accepted all 549 numeric strips in
each recording, supplying the cartridge to check every position.
Eleven of those 1,098 strips say 5.51. Six of the eleven have
a running clock, including four on cars that never moved. The
other five show one stopped car on five successive pictures.
Here the measurements are digital colour codes.

The simulations continue the changed history past the theorem's
stopping point to tick 10,290,865. It takes 2,581,283 instructions,
8,225,981 active clocks and 2,064,884 waits. These are observations
on one pair of digital histories. The RAM is a software array.
[A separate model](CELL.md) asks what could change that one cell.

## How much wider does the photograph need to be?

Hold the left edge fixed at visible column 15 and keep the same
eight scanlines. The clock ends at visible column 54. Extend
the crop to the right one column at a time.

| Width | Differences on picture 504 | Differences on picture 505 |
| ---: | ---: | ---: |
| 40 | 0 | 0 |
| 64 | 0 | 0 |
| 65 | 6 | 6 |
| 72 | 39 | 39 |

**One well-chosen sample is enough.** On either picture, take
visible column 79 on line 111, counting both coordinates from
zero. The intact board has a nonzero colour code and the other
has zero. That sample belongs to the indicator outside the
clock. [The comparison](replay/twins.py) checks both simulators
at all 576 positions in this wider strip on both pictures,
including the visibility flags in the reference.

The 65-column boundary is measured on these two recordings.
Other tapes, alignments and faults could put the first difference
somewhere else. The [synthetic tests](replay/test_twins.py)
move differences while preserving their total count.
