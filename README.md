[![Dragster taken over through the joystick ports after one transistor fails](docs/visualizer.webp)](https://maxproske.github.io/prove-reality/visualizer.webm)

<sub>Click for the full video with sound. Music: "Sample Me Again!" by Kulor. Chip layout: [Visual6502](https://www.visual6502.org/), [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/).</sub>

In 1982, a liar claimed to have beaten **Dragster** on the Atari 2600 in 5.51 seconds. Experts have independently proved a lower bounds of 5.5778 seconds through **formal verification** of the game's 2048 byte cartidge.

Though mathematically impossible through software, you still have to trust the hardware behaves correctly. So rather than stop at proving the game code, I went on to systematically eliminate those assumptions. I started by proving the behaviour of the CPU, which meant proving the behaviour of the underlying transistors. And in order to trust the TV, we need to follow the composite signal through a period-accurate CRT's electron gun, deflection coils and phosphor excitation, to prove that the correct digits physically illuminate.

> Why? Who wants this? To what end?

I'll get back to you on that, my weekly limit just reset. I have since escalated into an attempt to prove much of reality do you have to mathematically prove to settle a disputed video game record. Account for every manufacturing tolerance, temperature variation, supply voltage and oscillator deviation, and even a stray cosmic ray flipping a bit from 0 to 1.

Help me ask some genuinely unhinged mathematical questions.

Turns out there are a few ways to get a 5.51 if you entertain faulty hardware. A single bad bit of RAM can teleport the car down the track, slow the clock down or shave time off a race you've already finished. My favorite formally verified scenario is where you shift into second, release the accelerator, and coast to the finish with 5.51 following a CPU transistor fault.

Also, one flipped bit is enough to make the console run code typed in through the joystick port, so it now plays Bad Apple. See `ace/`.
