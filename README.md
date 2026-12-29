In 1982, someone claimed a **5.51** in **Dragster** on the Atari 2600. I wanted to know how much of reality I'd have to prove to settle a disputed video game record.

I started with the 2,048 bytes on the original NTSC cartridge. The fastest legitimate finish takes **167 turns**. The game adds 0.0334 seconds per turn, so the clock reads 5.5778. Dragster drops the last two digits. You see **5.57**.

But what if the Atari puts the wrong time on the screen?

The [proof](PROOF.md#from-the-cartridge-to-the-screen) now follows the CPU and video chip from reset through their transistor switches to the decoded TV picture. For every controller history in that model, a qualifying finish shows the time stored for the same lane's completed, non-disqualified race. No such reading is below 5.57.

The proof used to ask me to supply 41 groups of hardware assumptions. [That count is now zero](hardware/LEDGER.md). The big question left is [how closely real chips and TVs follow the model](PROOF.md#what-you-still-have-to-trust). Even [one flipped bit of RAM](BITFLIPS.md) can turn a 5.57 run into a 5.51.

> Why? Who wants this? To what end?

I'll get back to you on that, my weekly limit just reset.

[Run it yourself](PROOF.md#running-it) · [Check the hardware proof](hardware/README.md) · [Help me ask some genuinely unhinged mathematical questions](ROADMAP.md)
