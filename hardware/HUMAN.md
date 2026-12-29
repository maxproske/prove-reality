# How to win by exactly zero

Todd shifts into second, takes his thumb off the gas and holds
the clutch in. The car coasts the rest of the way. He finishes
in **14.66**.

Play exactly the same way. Give one bit of the distance counter
a bad afternoon. This time the car finishes in **5.51**. It is
exactly on the line. One unit less and it would still be racing.

The [original result](../PROOF.md) stands. With reliable memory,
an eligible car needs at least 167 turns. This car gets there in
165 because one stored distance changes outside the normal writes.
Neither the cartridge nor a single clock byte is patched. The
change is an explicit assumption about the environment of the
memory. It has never been observed here on a physical console.

## What Todd does

The [timed board](../specs/Ntsc.antt) holds the controls steady
between vertical syncs. Each time the cartridge reads a switch it
gets the current level. A pass is numbered from power-up. Here is every
change to the controller, even the ones after the early finish.

| First pass | Left | Fire | Reset | What changes |
| ---: | :---: | :---: | :---: | --- |
| 0 | | | | Hands off |
| 8 | | | yes | Press reset |
| 17 | | | | Release reset |
| 40 | yes | | | Hold the clutch in during the countdown |
| 179 | | yes | | Launch in first |
| 195 | yes | yes | | Pull the stick left |
| 205 | | yes | | Release it into second |
| 253 | yes | yes | | Disengage the engine |
| 255 | yes | | | Release the button |
| 1,063 | | | | Let go of the stick |

The two changes just two passes apart can use different hands.
The shortest separate left pull during the race lasts ten passes,
about a sixth of a second. The button stays down for 76 passes.
There is no controller action at the instant of the upset. Nobody
has to hear a starting signal, see the fault or react to it.

This is a controller recording an ordinary player could attempt.
We have no measurement of how often a person would hit the timing.

## What the machine does

[CoastReport.checked](CoastReport.antt) starts both runs from reset
with the same cartridge and exactly the same 1,172 input bytes.
It proves the CPU and board are identical at the fork, including
the RAM, beam and timer. At the top of the loop following VSYNC
295, bit 6 of $BA is clear. Setting it changes the high byte of
distance from 8 to 72. The low byte stays at 160. The car gains
64 × 256 = **16,384** units.

| Loop visit | Clock in RAM | Distance | Still racing? |
| ---: | ---: | ---: | --- |
| 295, before | 2.0374 | 2,208 | Yes |
| 295, after | 2.0374 | 18,592 | Yes |
| 502 | 5.4776 | 24,772 | Yes |
| 503 | 5.5110 | 24,832 | No |
| 623 | 5.5110 | 24,832 | No |

The last step adds **60**. The cartridge writes the crossing
before setting the stop flag. From that completed loop through
the next 602,398 instructions, every instruction boundary has
the same six digits, position, stop flag, zero countdown and zero
disqualification. On the control run the car stops at 24,888 with
14.6626 and holds through another 602,876 instructions.

The picture that led into visit 503 can still show the old time.
**Start counting pictures at 504.** The timed checker tests the
[56 timed graphics writes](../specs/Video.antt) of the first
post-finish score band, including the finish indicator. The
independent emulator reads all 320 clock positions on every
picture from 504 through 623. A clock seen on the way to a
different result fails this experiment.

## How much can we do with no upset at all?

Here are four more drives. Each uses held levels and leaves
a completed, eligible score. The last column counts differences
in the classified clock mask after the specified optics.

| Turns | Stored | Final distance | Complete redraws | Optical route to 5.51 |
| ---: | ---: | ---: | ---: | --- |
| 195 | 6.5130 | 25,026 | 564–683 | [Redistribute light at nine sites](GLYPHS.md#can-i-do-it-with-the-light-already-there) |
| 764 | 25.5176 | 24,852 | 1,702–1,821 | [One reflection](GLARE.md), 25 sites |
| 1,662 | 55.5108 | 24,836 | 3,498–3,617 | Same reflection, 27 sites |
| 2,261 | 75.5174 | 24,840 | 4,696–4,815 | Same reflection, 20 sites |

Here the clock in memory and the unaltered TV signal keep the
longer time. The optical results concern what arrives at the
receiver after the stated physical transfer. No one has built
or measured those optics on a TV.

## Check the runs

The [two-chip replay](replay/SPEED.md) independently checks all six
finishes from power-up. It compares each stopped picture with an
emulator before any light is moved. To check the timed proof and
the optical experiments, use the commands below.

Use the [pinned Gopher2600 checkout](replay/README.md#reproduce-it),
a local copy of the original cartridge and the [built checker](../PROOF.md#running-it).
Run from the project root.

    uv run --no-project python -B hardware/replay/coast.py \
        --rom "$ROM" --gopher "$GOPHER" -- bazel-bin/dragster

The [driver](../src/drives.rt) supplies instruction counts. For
each segment the [proved replay](../src/ntsc.rt) executes the CPU
and checks the ending state. The `line` command runs the control
and upset together. The other four commands are `six`, `twenty-five`,
`fifty-five` and `seventy-five`. See [Coast](../specs/Coast.antt)
for exactly what the Boolean answers certify. The wrapper that
parses the command and supplies the proposed counts is outside
the proof. The typed checker it calls is inside it.

[CoastLight.checked](CoastLight.antt) applies the optical experiment
to the 6.5130 lane at any stopped instruction in its checked interval.
The timed board supplies the lane. This theorem takes the corresponding
exposure and sheet as inputs. [PrismReport.checked](PrismReport.antt)
is the separate extension of the existing transistor-to-TV result.
The replay compares the actual clock strips independently.

## Does he have to hit six perfect frames?

Each of the six changes at 179, 179, 195, 205, 253 and 255 can
happen one TV frame earlier, independently. That includes doing
the two launch actions in either order. All **64** settings keep
both finishes. Without the upset the same player gets 14.6626.
With it at pass 295 the car stops exactly on the line at 5.5110.

[CoastHands.choices](CoastHands.antt) proves there are no omitted
combinations. The [checker](../src/ntsc.rt) builds the levels and
replays both races from reset for each. Supply the original cartridge
in the same decimal-byte format as the screen check.

    od -An -v -tu1 "$ROM" | bazel-bin/dragster hands

One frame is about 16.7 ms. This tests some timing latitude for an
ordinary joystick. It gives no success rate for a person. The
[328 possible upset times](WINDOW.md) use the original timing of the
controls. We checked the two variations separately.
