# Cool things

- [Can the Atari check the proof before the car finishes?](#can-the-atari-check-the-proof-before-the-car-finishes)
- [What if I let you switch cars every turn?](#what-if-i-let-you-switch-cars-every-turn)
- [The CPU asked the fire button for its next instruction](#the-cpu-asked-the-fire-button-for-its-next-instruction)
- [How does the Atari write a one by turning a switch off?](#how-does-the-atari-write-a-one-by-turning-a-switch-off)
- [How many clutches to draw a decimal point?](#how-many-clutches-to-draw-a-decimal-point)
- [Can the Atari hear itself?](#can-the-atari-hear-itself)
- [How long does a zero take to become a one and then forget?](#how-long-does-a-zero-take-to-become-a-one-and-then-forget)
- [Can you make Dragster run your own code?](#can-you-make-dragster-run-your-own-code)
- [The decimal point is a ball](#the-decimal-point-is-a-ball)
- [The decimal point can save 35 million electrons](#the-decimal-point-can-save-35-million-electrons)
- [Can one electron overtake another on the way to the screen?](#can-one-electron-overtake-another-on-the-way-to-the-screen)
- [The decimal point calibrates its own photograph](#the-decimal-point-calibrates-its-own-photograph)
- [Can I cheat by turning the camera sideways?](#can-i-cheat-by-turning-the-camera-sideways)
- [Can I see the decimal point from the Moon?](#can-i-see-the-decimal-point-from-the-moon)
- [What if I leave the TV on for a year?](#what-if-i-leave-the-tv-on-for-a-year)
- [How big a telescope would I need?](#how-big-a-telescope-would-i-need)
- [How fast do I have to drive past the Atari?](#how-fast-do-i-have-to-drive-past-the-atari)
- [Where do I park the Atari near a black hole?](#where-do-i-park-the-atari-near-a-black-hole)
- [Can I get a genuine 5.51 after the finish?](#can-i-get-a-genuine-551-after-the-finish)
- [Can I call someone who hasn't seen 1982 yet?](#can-i-call-someone-who-hasnt-seen-1982-yet)
- [How many bits away is 5.51?](#how-many-bits-away-is-551)
- [Can I win by exactly zero?](#can-i-win-by-exactly-zero)
- [Could Todd get a 5.51 by accident?](#could-todd-get-a-551-by-accident)
- [Which of these four 5.51s won?](#which-of-these-four-551s-won)
- [Can I win by playing one nanosecond backwards?](#can-i-win-by-playing-one-nanosecond-backwards)
- [How many Ataris would I need at the Big Bang?](#how-many-ataris-would-i-need-at-the-big-bang)

## Can the Atari check the proof before the car finishes?

**Yes. It has about four seconds to spare.**

I gave a simulated Atari a cartridge with ten numbers on it
and asked it to check my work. It has 128 bytes of RAM. It
used 96 of them to rule out every faster driver, then drove
one car across the line in the rules.

At the nominal clock it takes **1.49 seconds** to reach the
verdict. Then it spends the rest of eternity printing its
receipt. More of the cartridge is devoted to drawing the
answer than to proving it.

Rattle [checked the checker](tools/pocket/README.md#how-do-i-know-the-atari-did-the-work)
from the reset vector, including every write in every future
frame. You can [run the cartridge](tools/pocket/README.md#run-it-on-the-atari)
without owning the game.

## What if I let you switch cars every turn?

Take the fastest first turn from one driver. Steal the best
second turn from somebody else. Keep doing that for 166 turns.
You can swap gears, engine speed and even the phase of the
engine between turns. You keep all the distance.

Then I round some of the speeds up in your favour.

You get at most **24,816**. The line is at **24,832**.

That gap of 16 makes it possible to replace an exhaustive
search over hundreds of thousands of states with a
[proof small enough for the Atari](tools/pocket/README.md).

## The CPU asked the fire button for its next instruction

*Simulation with one electrical rule changed*

When a subroutine in Dragster finished, the CPU should have gone back to the cartridge for its next instruction. In one simulation it tried to fetch that instruction from **`$000C`** on the Atari's video chip (TIA). That's [`INPT4`](https://alienbill.com/2600/101/docs/stella.html#rsummary), the register that [reports the joystick's fire button](https://alienbill.com/2600/101/docs/stella.html#tiaprog12.2).

The CPU got both bytes of the return address right. **It left a gap between them.**

### One transistor

At sample 18,424, wire 549 switched on [transistor t53](https://maxproske.github.io/prove-reality/#t53), joining two electrical nodes inside the CPU. One held a 1 on an internal bus (`SB0`, node 54). The other held a 0 at the input to the arithmetic unit (`ALUA0`, node 1167).

The pair was **floating**. With no path to power or ground, the nodes had only their stored charge to share. The [switch model's priority rule](unified/lemmas/EngineUnified.antt#L68-L76) says both read as 1 here. What if they both read as 0 just this once?

### One skipped slot

Dragster was halfway through a [subroutine call (`JSR`)](cpu/specs/Step.antt#L232-L242). To remember where to resume, the CPU had to save `$F30B` on the stack, high byte first. With the pair low, the first write went to the usual place. At sample 18,435 the second write landed one slot too far down.

| After the call | Normal run | With the pair low |
| --- | --- | --- |
| `$01FF` | High byte `$F3` | High byte `$F3` |
| `$01FE` | Low byte `$0B` | Old value `$00` |
| `$01FD` | Unchanged | Low byte `$0B` |
| Stack pointer | `$FD` | `$FC` |

Both runs entered the same subroutine. On [return (`RTS`)](cpu/specs/Step.antt#L243-L253), the CPU still found `$0B` because the stack pointer had moved down with it. For the high byte it read the old zero in the gap. The saved `$F3` was sitting one slot further up.

### One very different read

The CPU put the two bytes together and got `$000B`. It read that address once, then added one to fetch the next instruction. On the 6507's [13 address pins](hardware/IoSelect.antt#L1-L2), the normal destination `$F30C` appears as `$130C`. The new destination `$000C` selects the TIA.

| Sample | Bus operation | Normal run | With the pair low |
| ---: | --- | --- | --- |
| 20,457 | Final read of the return instruction | `$130B` in the cartridge | `$000B` on the TIA |
| 20,463 | **Next instruction fetch** | **`$130C` in the cartridge** | **`$000C` on the TIA** |

How do we know it wanted an instruction? The CPU's internal `SYNC` signal was low on the first read and high on the second, 2,039 samples after the two nodes connected.

### Could a real Atari do this?

That's [an open electrical question](hardware/NEXT.md#seven-physical-questions). The experiment checked 2,054 CPU transitions and the board signals at 2,053 sample positions. Only the priority checks for those two nodes failed, both at sample 18,424.

The fire button supplies just one bit. For both new peripheral reads, the simulation kept the data pins at their original values and stopped at the fetch. We know which device the CPU selected in this experiment. We don't know what byte a physical Atari would see or what it would execute next.

The [5.57 proof](PROOF.md#from-the-cartridge-to-the-screen) uses the priority rule. To apply it to real chips, we need to know whether the bus holds enough charge for both nodes to read high here.

## How does the Atari write a one by turning a switch off?

I went looking for other times the CPU relied on two wires sharing
charge. In 92 million samples, I found exactly **1,731** times
it used an entire four-wire chain. Every one was on the same bit
during the same kind of instruction.

A right rotate moves the carry flag into the top of a byte. For
a zero, the CPU turns on a switch to ground. For a one, **it leaves
the switch off**. The two buses are already charged. The four
wires connect to each other and float.

[The proof follows the bit into RAM](hardware/ISLANDS.md).
I checked the recording the other way round too. I went looking
for the instruction, found 577 rotates of that kind with the
carry set, and predicted exactly which three samples each one
would use. All 1,731 matched.

## How many clutches to draw a decimal point?

*Two model experiments, same units*

Twelve of those rotates wrote to the car's gear. Dragster shifts the
gear left, sets the carry, then rotates it right again. It gets the
same gear back with the top bit on. That's the clutch.

I put a heat meter on the three switches that share the charge for
that one bit. In [a leaky test circuit](hardware/CLUTCH.md), the
reading is **89.49 to 89.50 femtojoules**. That's about as much
energy as **44 electrons** from the [TV's electron gun](hardware/BEAM.md).

The [decimal point](hardware/ELECTRONS.md) gets millions of them.
Even the dimmest one in the experiment gets at least **518,000
times** that much energy at the glass.

That meter misses most of the Atari. It doesn't even count the
energy it took to charge the wires in the first place.

## Can the Atari hear itself?

I let the sound of the engine interfere with the CPU.

In the [shared supply experiment](hardware/MIXER.md), I can
play both channels at maximum volume, let every input on the
ALU pick the worst possible moment to listen, and still get the
same picture.

Give it a sufficiently terrible power supply and something
interesting happens. With either channel at full volume I read
a one. With both at full volume I read a zero. Same capacitor,
same time, same voltmeter.

The two audio outputs and their shared resistor got through
**at least 80,296 decimal points** worth of energy in one
5.57 run.

## How long does a zero take to become a one and then forget?

*Proved for a test circuit on the fire-button pair*

Freeze the CPU with transistor t53 switched on. The two wires are
connected to each other. Neither has a path to the power supply.
How long can you leave it like that?

Give the bus four times the capacitance of the empty input. Start it
at 4 volts and let both wires leak. Put a perfect voltmeter on the
input and call anything above 2 volts a one.

| Time since connection | What the input reads |
| --- | --- |
| Through 490 picoseconds | Zero |
| From 491 to 119,999,999 picoseconds | One |
| From 120 to 150 microseconds | Zero again |

We can [pin down both changes](hardware/ChargeThreshold.antt) to a
picosecond each, including the second one, when the voltage falls
short of 2 volts by an almost comically small amount. The proof
checks the whole curve between readings. There are no other crossings
in those 150 microseconds.

So there's a reason to worry about running a CPU **too slowly**.
Charge can leak away while you're waiting for the next clock edge.
The [component values](hardware/CHARGE.md#how-long-does-a-bit-last)
here are invented. We still need to measure the real thing before we
can put a speed limit on an Atari.

## Can you make Dragster run your own code?

*Proved in the CPU model*

Suppose you get to fill all 128 bytes of RAM with your own program before the Atari starts. You can also choose every byte the joysticks, timer and video chip give the processor. You have unlimited time. Can you get the CPU to execute even one instruction from RAM?

**No.** From the reset vector onwards, every instruction starts at one of [778 addresses in the cartridge](specs/Bound.antt#L89-L126). That's a limit on where execution can go. Some of those addresses might never be visited.

The tricky part is the stack. Each of Dragster's three return instructions [reads two bytes from the stack](cpu/specs/Step.antt#L243-L253) to work out where to go next. The proof [limits the possible destinations](specs/Bound.antt#L106-L115).

| Return instruction | Permitted destinations |
| --- | --- |
| `$F52C` | `$F016`, `$F058`, `$F167`, `$F21C`, `$F30C` |
| `$F53A` | `$F073` |
| `$F569` | `$F17A`, `$F221` |

Recognise `$F30C`? The fire-button experiment came back through `$F52C`. Getting it to land at `$000C` took a change to how two electrical nodes settled inside the CPU. No sequence of joystick inputs can do that under the proved rules.

## The decimal point is a ball

*Proved in the sampled video model*

The two 5s and the 7 in **5.57** come from the cartridge's font. The dot comes from a different part of the Atari. Dragster puts the video chip's hardware ball between the seconds and tenths digits.

The CPU writes “ball on” four times in a row. So why is the dot only three rows tall?

By the time the CPU [writes the ball's enable register](hardware/DotStore.antt#L45-L55), the beam has already passed the decimal point. The ball [starts off](hardware/BallEnable.antt), and each write controls what you see on the [**next** scanline](hardware/Point.antt#L30-L50).

| Scanline, top to bottom | Eight pixels between the digits | Ball setting written afterwards |
| --- | --- | --- |
| 1–4 | `........` | Off |
| 5 | `........` | On |
| 6 | `...##...` | On |
| 7 | `...##...` | On |
| 8 | `...##...` | On |

The last write arrives too late to draw anything in the score. That leaves [exactly six pixels](hardware/Spectrum.antt#L178-L191). Even a **blank** clock [turns the ball on once](proofs/Monitor.antt#L63-L66), on that same last line.

## The decimal point can save 35 million electrons

*Proved for an example CRT and a specified signal calibration*

Find the six pixels above. Now move two columns to the left, still inside the space between the digits. Which patch gets more electrons?

It depends on the palette. In three of the five possible palettes the Atari draws the dot by **turning the beam down**. In the other two it turns the beam up. In [the model tube](hardware/BEAM.md), either way, the difference between the patches is at least **35 million electron equivalents** in six 100 ns exposures. That's at least 71 nanojoules of beam energy. This holds even if you change the receiver settings at every sample.

[The calculation](hardware/ELECTRONS.md) starts with the ball hardware and ends on the glass. It uses a chosen current curve. We haven't measured the beam of a 1982 television.

## Can one electron overtake another on the way to the screen?

*Proved for the moving scan in the model CRT*

Some electrons have farther to go. During a 100 ns exposure the TV is already steering them towards the next pixel. On the part of the screen where the score is, the path can be getting shorter.

[The flight calculation](hardware/BeamOrder.antt) says a later electron can gain at most **one eight-thousandth** of the time between launches. If the first has a 100 ns head start, the second can close the gap by at most 12.5 picoseconds. This holds even for two launches arbitrarily close together inside that exposure.

The phosphor takes its time by comparison. [One shutter opening of 696.867 µs](hardware/LIGHT.md) catches at least 99.99% of the light from all 320 exposures in the score. The dot alone contributes between 1.55 and 7.01 billion photon equivalents at the nominal settings.

## The decimal point calibrates its own photograph

*Proved for a registered photograph with bounded errors*

Give [the reader](hardware/PHOTO.md) a row of digits as 320 shades of grey. You can leave out which player it is, the brightness setting and even whether the digits are lighter or darker than the background. One of the six dots drawn by the ball tells the reader what counts as ink. A nearby gap tells it what counts as paper.

I tried it on [both lanes of a race](hardware/replay/README.md), using the digital levels as the shades of grey. Every one of the 549 numeric clocks passed. That includes four perfectly good pictures of **5.51**.

I also gave it a 5.57 with **one** wrong pixel. The quick reader said 5.51. Give it the cartridge as well and it objects. [A convincing one costs 21 pixels](hardware/GLYPHS.md). You have to erase nine parts of the seven and put twelve more in exactly the right places.

## Can I cheat by turning the camera sideways?

*Proved for one pass of the beam and a moving shutter*

A camera you could buy in 1982 could expose each point on the film for 1/4000 of a second. It took about **fourteen times that long** for the shutter to get across the frame.

I tried aiming [a model of that shutter](hardware/SHUTTER.md) at the number 5.57. Pick any exposure time, trigger it at any instant, turn the camera through any angle about the lens axis. Can I get all 320 positions of a 5.51?

Six patches of **empty space** in the seven rule it out. They're the same colour. To turn them into the corresponding parts of a one, the shutter would have to make two of the flashes dimmer than their neighbours on both sides. At least one neighbour is already fading or has less time left to shine. Even reversing the film polarity doesn't help.

That still leaves the problem of taking a picture across several scans, especially when the digits are changing.

## Can I see the decimal point from the Moon?

*Proved for a diffuse screen and an ideal light meter*

At the centre of the TV, exactly **one part in 2,250,001** of the light coming off the screen goes through a 4 mm pupil on the couch three metres away. The decimal point is off to one side. I [integrated over the pupil as the beam moved](hardware/PUPIL.md) to see how much of the light from the dot gets through.

Between **686 and 3,114 photons' worth** in one scan at the nominal settings. The fastest rays take just over ten nanoseconds to get there.

Now move the couch to the Moon. As long as I can measure the energy arriving from each position with the same relative precision, I can turn up the gain and feed the **exact same 320 integers** to the photograph reader. That works at any greater distance too.

There's an obvious problem. How do I measure a trillionth of a photon?

## What if I leave the TV on for a year?

*Proved for a 4 mm opening at the average distance to the Moon*

Give the observer a separate counter for each of the 320 positions on the clock. Perfect detection. No clouds, no glare, no horizon. The TV never switches off and you get 60 scans a second for 365 days.

**There's at least a 95% chance you get zero photons from the score all year.** I can even let all the counters conspire with each other. [The proof](hardware/PHOTONS.md) only needs the mean count at each position and the fact that a photon counter can't go off half a time.

I can tell you in advance which two videos I might play. If I pick one by flipping a fair coin, the best program you can write to identify it from those 605 billion measurements will get it wrong at least 47.5% of the time.

Back on Earth, there's a simple trick for telling a seven from a one. Put the nine places the seven has ink and the one doesn't on one counter. Put the twelve places where it's the other way round on a second counter. Compare photons per spot. Three metres away, with known polarity and independent Poisson counts, the chance of error with a perfect detector is at most **one in 10⁸⁰**. That's assuming I can get the light into the right counter.

## How big a telescope would I need?

*Proved for an ideal circular aperture and the Rayleigh criterion*

To separate the top of the decimal point from the empty space above it at the distance of the Moon, the telescope would need to be **331 kilometres across** in yellow light. I could save about 73 km by using the blue light from the very same phosphor.

I went looking for the 1.22 in the diffraction formula. [The proof starts with waves arriving across a disk](hardware/DIFFRACTION.md) and finds the first ring where they cancel. It uses the same bit of mathematics that figured out when the CPU would forget a one.

At **exactly** 1.22, there's still light.

You can do a smaller version of this experiment by sitting five metres from the TV. With a 4 mm opening, the blue component of the dot clears the resolution test and the yellow component fails it.

## How fast do I have to drive past the Atari?

To make 5.57 seconds in my living room take 5.51 seconds on my
watch, I need to drive at about **43,884 km/s**.

This creates a parking problem. If I pass the TV at the right
moment, I can also make it 5.51 between receiving two flashes
that left the TV 5.57 seconds apart. But even if I scrape the
glass as I go by, I'm at least **122,218 km away** when I see each flash.

Alternatively, I can just drive towards it. The second flash
has less distance to cover, so [3,247 km/s will do](hardware/WATCH.md).

## Where do I park the Atari near a black hole?

About **38,903 km from the centre**, assuming I can find one
of the right mass.

I fly past the TV as the race starts. At the first reunion,
the Atari's clock says 5.57. Mine says 5.51. We can check
them against each other right there in the living room.

[The orbit is stable](hardware/BLACKHOLE.md). I'm in free fall.
The living room has to withstand **4.94 million g**.

I can fix that with a bigger black hole. At one g, the race
takes most of a year.

Or I can [take the Atari with me](hardware/BORROW.md).
Send just the watch the other way around a spinning hole. On
the third meeting it reads 5.51, without either clock needing
a support. The TV is unimpressed. It still reads 5.57.

If the watch and the Atari [exchange light instead of meeting](hardware/RELAY.md),
I can get away with a little over **8.36 solar masses**. No spin
required. The two tracks are at least 10,000 km apart. The seven
on the TV survives this experiment too.

## Can I get a genuine 5.51 after the finish?

At 18,000 km, I can receive an entire 5.51 after the car crosses
the line, while the Atari is still getting ready to draw 5.57.

[The score is real](hardware/ECHO.md). It's the one the game
drew while I was still racing. Light reporting the finish is
at least 59 milliseconds behind it.

There is one small problem with the photograph. Under the
[photon budget](hardware/PHOTONS.md), a 4 mm pupil has at most
**12 chances in a billion** of collecting a single score photon
from that scan.

## Can I call someone who hasn't seen 1982 yet?

I found Todd's town on the [other half of the scoreboard](https://atariage.com/magazines/magazine_page.php?CurrentPage=5&MagazineID=23).
Activision printed it next to his 5.51 in the spring of 1983.

Suppose I get one instantaneous phone call in December 2026.

> Hi, is this Gamma Cephei? Could you point a telescope at
> Bridgeview, Illinois? I'm looking for a television. Whatever
> you do, keep recording after the car crosses the line.

At a spot I picked **45 light years away**, the light from
[September 1, 1982](hardware/BRIDGEVIEW.md#what-year-do-i-book)
would arrive on **September 1–2, 2027**. That's the date on
the record. I don't know when Todd actually played, so I picked
a direction that's above the horizon in Bridgeview all day.

My [telescope](hardware/BRIDGEVIEW.md) would span **4,300 times
the distance from Earth to the Sun**. By the time light from
the start of the race reaches the rim, light from the finish
has been at the centre for nearly seven minutes.

I tried it on the Atari we simulated. The telescope saw **5.51**.
One picture later it saw 5.54. After the car crossed the line,
**all 193 complete pictures said 5.57**.

If they need one more day to build it, they can move one light
day farther away. That'll cost another **39 million kilometres
of telescope**. If they send the tape back at the speed of
light, I can watch it here in **2072**.

There's a cheaper part of the experiment I can't check. Did
the TV face a window?

## How many bits away is 5.51?

*Proved for stored clock values, with separate runs checked under RAM faults*

Once a 5.57 race is over, changing the stored digits from 5.57 to 5.51 takes **two bits**. Dragster packs two decimal digits into each byte. The byte holding the tenths and hundredths would have to change from `$57` (`01010111`) to `$51` (`01010001`).

Oddly enough, **25.51 is only one bit away**. Clear the bit worth `$20` in the seconds byte and `$25` becomes `$05`.

Which other finishes work? The game [adds exactly 0.0334 seconds per turn](proofs/Clock.antt#L83-L92) and keeps two extra digits hidden. After a clean finish, [exactly three clock values](specs/Bound.antt#L64-L75) can become 5.51 in the visible digits with a single bit flip.

| Turns | Stored time | Digits before the flip | Byte that changes |
| ---: | ---: | ---: | --- |
| 171 | 5.7114 | 5.71 | `$71` → `$51` |
| 225 | 7.5150 | 7.51 | `$07` → `$05` |
| 764 | 25.5176 | 25.51 | `$25` → `$05` |

**During the race, one bit can do much more.** In one [checked run](BITFLIPS.md#check-the-three-examples), flipping a distance bit moved the car 512 units forward. It crossed in 165 turns and the clock counted normally to 5.5110. In another, a bit stuck low in the hidden clock digits gave the same time over 167 turns. In a third, a flip took a tenth off a run that would have ended at 5.61.

The [fault checks](specs/Faults.antt#L18-L75) establish what can end up in RAM. I wanted to know what you'd see on the TV.

## Can I win by exactly zero?

Shift once and coast. The car normally finishes in 14.66.
Give [one bit of distance](hardware/HUMAN.md) the wrong value.
At 5.4776 the car is still 60 units short. On the next turn
it travels **60**. Dragster stops the clock at **5.5110**.

The [two-chip replay](hardware/replay/SPEED.md) checks the next
120 pictures against an independent emulator. Every picture says
5.51. Every one belongs to the stopped car.

With reliable RAM, there's a cheaper optical trick. Take
[75.51 seconds](hardware/GLARE.md#one-piece-of-glass) and let
the leading seven wash itself out with its own light.

## Could Todd get a 5.51 by accident?

I gave Todd one random bit flip for free. The odds of hitting
[the distance bit](#can-i-win-by-exactly-zero) at one of the
times I checked were about **1 in 1,948**.

Pick one of the Atari's 1,024 RAM bits and one of 624 visits to
the game loop, both uniformly at random. I want bit 6 of `$BA`,
the high byte of the car's distance. [All 328 visits from 175
through 502 work](hardware/WINDOW.md). That's 328 ways out of
638,976 to get this particular finish. The car stops at 5.5110
and the next 120 pictures all say 5.51.

Now Todd has to supply his own cosmic ray.

I borrowed [a neutron measurement from a different memory chip](hardware/RAYS.md#how-much-radiation).
At the model's sea-level rate, the [chance of getting that one
flip and no others](hardware/WINDOW.md#could-this-happen-by-accident)
is about **1 in 21.27 quadrillion** per attempt.
Give Todd a million tries and he's up to **1 in 21.27 billion**.
At 10.4 seconds per recording, back to back, the average wait
is **seven billion years**. The real Atari's error rate is unknown.

What if I turn up the radiation? In this model the [best setting](hardware/CoastOdds.antt)
gives me one flip **on average** per recording. Only 37% of
recordings actually get one. The rest get none or too many.
Even here I win about once in 5,295 tries.

I should have taken the free one.

## Which of these four 5.51s won?

Two Ataris. Two players on each. On picture 505 all four clocks
read **5.51**. Two of the cars haven't moved an inch. One is 408
units short of the finish. The fourth crossed the line 104 units ago.

I played the same inputs on both boards. On one I turned over
a single bit of the distance between instructions. For two
pictures the two boards agree at every one of the 640 samples
in the clocks. [Even a perfect reader](hardware/TWINS.md) has
to guess which first player has finished from that first crop.

I tried widening the photograph to the right. At 64 columns
I'm still guessing. At [column 65](hardware/TWINS.md#how-much-wider-does-the-photograph-need-to-be)
I can tell from one sample. I finally photographed part of
the gear display.

## Can I win by playing one nanosecond backwards?

Put 150 femtocoulombs into the [memory cell](hardware/CELL.md)
that decides between those two races. Start at 300 microamps
and let the current fall to zero over one nanosecond. The cell
peaks at 1.84 volts. The Atari finishes in 5.57.

Now play the pulse backwards. Same charge. The voltage reaches
2.21 volts and the Atari finishes in 5.51. I can pin down the
instant it passes 2 volts to within **one attosecond**.

I made up the component values. Measuring a real Atari to
the nearest attosecond might take slightly longer.

## How many Ataris would I need at the Big Bang?

Assume they all come with a 13.8 billion year warranty, a
27-second tape on repeat and the radiation exposure of New York
City at sea level.

I want a cosmic ray to move the car forward by 512 units on
picture 1400. At that instant [exactly one of the 1,024
bits](BITFLIPS.md#which-bit-when) got me the finish I wanted.
I also want every other bit to behave itself for the rest of
the tape.

With 299 Ataris my chances are just under half. **Number 300
gets me over the line.**

If I accept [any of the 345 times](hardware/RAYS.md#what-if-i-take-any-of-the-345)
when that bit worked on the recording, **one Atari gets 54.96%**.
That saves me 299 Ataris. I still need the warranty.

I borrowed a number from a neutron experiment on a different
memory chip. I can get [a second answer of 18](hardware/RAYS.md)
while agreeing exactly with the measurement I borrowed. That's
how much a single measurement can leave open.
