In 1982, Todd Rogers claimed to have beaten **Dragster** on the Atari 2600 in **5.51 seconds**. [Several people independently worked out](PROOF.md#credits) that the fastest you can go is **5.57**.

I used [formal verification](PROOF.md) to prove it from the 2,048 bytes on the original NTSC cartridge. You need at least 167 turns to finish. That's 167 x 0.0334 = 5.5778 seconds on the game clock. Dragster drops the last two digits.

That still leaves me trusting the Atari.

So now I'm [working my way up from individual transistors](hardware/LEDGER.md) to prove the CPU runs the code the way I think it does and the video chip draws the right digits.

At which point I'm still trusting the TV.

I suppose I'll have to follow the composite signal through a period-accurate CRT and work out what the electron gun and deflection coils are doing to prove the right phosphors light up.

> Why? Who wants this? To what end?

I'll get back to you on that.

**How much of reality do you have to mathematically prove to settle a disputed video game record?**

Do I need to account for manufacturing tolerances, temperature, supply voltage and oscillator drift? What are the odds of a cosmic ray flipping one particular bit of RAM in the MOS 6532 from 0 to 1 on frame 1400?

I don't know the odds. I do know [that bit flip gets you a 5.51](BITFLIPS.md). The clock's bang on. The car jumps ahead 512 units.

## Help me ask some genuinely unhinged mathematical questions

- How many perfectly good Ataris would you have to leave playing Dragster overnight before you'd expect one of them to get a 5.51?
- Could a 1982 camera take a perfectly legible photo of a 5.51 while everyone in the room saw a 5.57?
- What's the fewest photons that have to make it to the couch before I can tell a 7 from a 1 with 99% confidence?
- Can I fit enough of the proof on a cartridge to have the Atari check my work?

[Run the proof](PROOF.md#running-it) · [Explore the Atari](https://maxproske.github.io/prove-reality/) · [Roadmap](ROADMAP.md)
