# I only wanted to check the last digit.

The disputed world record for Dragster on the Atari 2600 was **5.51**. [Omnigamer and a few others](PROOF.md#credits) worked out the fastest you could go was **5.57**.

I figured I'd prove it. How much work could it be? The game's 2 KB.

[![Zoom from a transistor through the Atari to the TV. The game is proved in the CPU model. Full CPU execution, chip timing and composite video remain open.](hardware/proof-status.png)](https://maxproske.github.io/prove-reality/)

I used [Rattle](https://github.com/anthropics/rattle) to [check the original cartridge code](PROOF.md) against a model of the Atari's CPU. You can do whatever you like with either joystick. **5.57 is possible and nothing beats it.**

That gets me a 7 in RAM. How do I know I get a 7 on the TV?

So now I'm [proving how the Atari works, starting with individual transistors](hardware/LEDGER.md). I can tell you which pixels light up if you tell me exactly when the video chip starts drawing the digit. I was hoping the Atari could tell me that too :)

[Flip a transistor](https://maxproske.github.io/prove-reality/#gate) · [Run the proof](PROOF.md#running-it) · [Get a 5.51 with one bad bit of RAM](BITFLIPS.md) · [Roadmap](ROADMAP.md)

<sub>Die layout adapted from [Greg James' Visual6502](https://www.visual6502.org/) under [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/).</sub>
