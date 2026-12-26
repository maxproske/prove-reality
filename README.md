# Dragster, from transistors to TV

**5.57 is the fastest legitimate finish in Dragster** (Activision, Atari 2600, 1980).

You can get 5.51 on the clock. In [this run](hardware/replay/README.md) both players have 5.51 at the same time. Player 1 is 408 units short of the finish line. Player 2 hasn't moved.

[Several people got to 5.57 before me](PROOF.md#credits). I wanted to see how much I could prove, from the transistors in the Atari to the digits on the TV.

The [Rattle proof](PROOF.md) checks the original 2,048-byte NTSC cartridge on a model of the 6507. Start with any junk in RAM and do whatever you like with either joystick. The car needs at least 167 turns to finish. That's 167 x 0.0334 = 5.5778. The game drops the last two digits.

[The hardware proof](hardware/README.md) gets from reset to the first instruction fetch, and from score writes to a simulated black and white receiver. I'm still assuming the chips execute the game and talk to each other as modelled. I haven't proved what a real TV would show.

## What if a solar flare flipped one bit?

Depends which bit :)

Flip bit 1 of `$BA` at picture 1400 and the car jumps ahead 512 units. It finishes in 165 turns. The clock counts normally to 5.5110.

Changing a finished 5.57 to 5.51 takes **two** clock bits. [I checked both cases](BITFLIPS.md). That tells us what a bad bit can do. It says nothing about what happened in 1982.

[Run it yourself](PROOF.md#running-it) · [How long is 5.57?](RIOT.md) · [Credits](PROOF.md#credits)
