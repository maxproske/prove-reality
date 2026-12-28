# prove-reality

I wanted to know how much work it would be to formally prove you can't get a 5.51 in Dragster on the Atari 2600.

I got as far as [proving 5.57 is the fastest you can go](PROOF.md) and then figured I should probably prove the Atari works too :)

## How fast can you go?

[Omnigamer and a few others](PROOF.md#credits) had already worked out 5.57. I wanted to see if I could get there starting with the 2,048 bytes on the original NTSC cartridge.

I used [Rattle](https://github.com/anthropics/rattle) to check the game code against a model of the 6507. Start with whatever garbage you like in RAM, do whatever you like with either joystick, you still need at least 167 turns to finish without getting disqualified. There's a [run that does it in 167](tools/557.inputs) as well.

167 x 0.0334 = 5.5778. Dragster drops the last two digits.

[Run it yourself](PROOF.md#running-it) · [How long is 5.57?](RIOT.md) · [How few button presses does it take?](PROOF.md#how-few-presses-does-557-take)

## Ok so what would it take to get a 5.51?

[One bad bit of RAM](BITFLIPS.md).

My favourite part of this is you can leave the clock alone. Flip bit 1 of `$BA` on frame 1400 of the 5.57 run and you've moved the car ahead 512 units. Same driving, you finish 2 turns earlier and the clock is bang on.

165 x 0.0334 = 5.5110

I've now proved you can't get a 5.51 and you can get a 5.51. The difference is whether or not we expect the RAM to remember what we put in it.

I have no idea how likely that particular bit is to flip on a real Atari or what happened in 1982.

## Roadmap

- [x] Prove 5.57 is possible on the original cartridge in the CPU model.
- [x] Prove nobody can beat it in that model.
- [ ] Work out what the CPU does from the [transistors](hardware/README.md), all the way from power-on through the race.
- [ ] Prove the CPU, cartridge, RAM, timer and video chip all agree on who's putting what on the bus and when.
- [ ] Follow the signal out of the Atari and prove what time you see on the TV.

[![Zoom from a transistor through the Atari to the TV. The game is proved in the CPU model. Full CPU execution, chip timing and composite video remain open.](hardware/proof-status.png)](https://maxproske.github.io/prove-reality/)

[Zoom in on one transistor](https://maxproske.github.io/prove-reality/#gate) and flip the input. Or [try to prove something false](https://maxproske.github.io/prove-reality/#tia). Change one of the six bits and see where the proof falls apart.

Yellow means there's an "if". I can tell you which pixels light up for player 1's time if you tell me when the Atari starts drawing each digit. Unfortunately I was hoping the Atari could tell me that.

<sub>The die is the Visual6502 reference layout. The preview and [layout data](docs/die.js) adapt [Greg James' work](https://www.visual6502.org/) under [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/).</sub>

[What's left to prove](hardware/LEDGER.md) · [What you still have to trust](PROOF.md#what-you-still-have-to-trust)

## Bonus roadmap

Assuming I get all of the above working, we're still trusting the TV.

### Level 1 - Prove the TV

- [ ] Follow the signal through the electron gun, work out which phosphors light up and how many photons make it to the couch.
- [ ] How far back can I sit and still tell a 7 from a 1?
- [ ] If I took a picture of a 5.57 on a CRT with a camera I could buy in 1982, is there a shutter speed, angle etc. where I'd get a perfectly good picture of a 5.51?

### Level 2 - Give Todd every possible advantage

- [ ] Let Todd know the state of every transistor ahead of time and change his mind about shifting partway through a CPU cycle.
- [ ] Give him the fastest Atari you could buy within manufacturing tolerances. Put it in the freezer if it helps.
- [ ] Find the smallest defect that'll give you a 5.51 and still let you play all your other games without noticing anything's wrong.
- [ ] Get an actual number for the odds of a cosmic ray moving the car 512 units on frame 1400.

### Level 3 - Have the Atari check my work

- [ ] Prove the proof checker works.
- [ ] Put a proof checker on a cartridge and have the Atari check the proof that it can't beat 5.57.
- [ ] Prove the Atari checked it properly.

### Level 4 - How much of the player can I get rid of?

- [ ] Find the smallest circuit I can plug into the joystick port that'll drive a 5.57. [We're down to 1 gas press and 9 pulls left](PROOF.md#how-few-presses-does-557-take).
- [ ] Can I do it with a camera pointed at the TV and no memory of the previous frame?
- [ ] Give 2 people a joystick each, wire them both into player 1's port and have one of them actively try to lose. Who wins?

### Level 5 - Amend the laws of physics

- [ ] How fast do I have to drive past the Atari for 5.57 seconds in the living room to take 5.51 seconds on my watch?
- [ ] Work out where to put the Atari relative to a black hole.
- [ ] Figure out what to do about the fact that it still says 5.57 on the TV.
