# Dragster, from transistors to TV

How much work is it to formally prove you can't beat **5.57** in a 2 KB Atari game?

I got as far as [proving it for the original NTSC cartridge](PROOF.md) and then figured I should probably prove the Atari works too :)

[Omnigamer and a few others](PROOF.md#credits) had already worked out 5.57. I used [Rattle](https://github.com/anthropics/rattle) to check the actual game code against a model of the 6507. You can start with whatever garbage you like in RAM, do whatever you like with either joystick and you still need at least 167 turns to finish.

167 x 0.0334 = 5.5778. Dragster drops the last two digits.

## How far along am I?

![Proof status from the 6507 transistors through the cartridge, RIOT and TIA to the TV. The game is proved in the CPU model. Full CPU execution, chip coupling and composite video are still open.](hardware/proof-status.svg)

One example of what I mean by [conditional](hardware/README.md). I can tell you which pixels light up for player 1's time if I know when the Atari starts drawing each digit. I still have to get that timing from the transistors for every possible set of inputs.

## What if a solar flare flipped a bit?

You can leave the clock alone and [move the car](BITFLIPS.md).

Flipping bit 1 of `$BA` on frame 1400 of the 5.57 run adds 512 to the distance travelled. The car finishes in 165 turns and the clock is bang on.

[Run it yourself](PROOF.md#running-it) · [How long is 5.57?](RIOT.md) · [Credits](PROOF.md#credits)
