# Bad Apple on a stock Dragster cartridge, by one fault and port input

Everything here happens in an emulator. It is a simulated fault. It is not evidence about real
hardware, and it says nothing about what happened on any console in 1982.

There are two routes. They share the race, the player and the video, and differ in the fault and the
first 16 loader steps. `just play` runs the transistor route; `ROUTE=flip just play` runs the other.

- **Transistor route** (the default, described next): one `JSR` saves its return address wrongly, which
  is the outcome of the single-transistor fault in `COOL_THINGS.md`. No RAM bit is turned over.
- **Bit-flip route** (the rest of this file, from "What was shown"): one RAM bit is turned over once.

## The transistor route

The fault is the one found in the transistor experiment (`COOL_THINGS.md`, "The CPU asked the fire
button for its next instruction"; `hardware/ISLANDS.md`): during one `JSR`, the return address's high
byte goes to the stack as normal, the low byte lands one slot too low, the slot between keeps its old
byte, and the stack pointer ends one lower. The `RTS` then returns to (old byte, low byte) + 1.

1. **The original landing, `$000C`, is dead in Gopher2600.** At the first `JSR` after power-on (`$F309`,
   cycle 2959) the old byte is `$00` and the return goes to `$000C`, as in the experiment. There `$0C`
   reads `$80` (a two-byte NOP), `$0E` reads `$00` (BRK), and the BRK vector is `$0000`, which reads BRK
   again. Run for 600,000,000 cycles: the PC never leaves `$0000` and no controller line is read.
2. **The same fault at a later `JSR` escapes.** In picture 621 of the race the `JSR` at `$F055` starts
   at **cycle 12,529,639**. The old byte in the skipped slot is `$66`, so its `RTS` returns to `$6658`
   (cycle 12,530,077, the first instruction fetched outside the cartridge). With paddle line INPT0 high
   and the other five INPT lines low, 14 instructions of TIA read values lead to `$6680`, a mirror of
   the joystick port, at cycle 12,530,133.
3. **Sixteen steps, one per mirror of the port.** The port repeats every 8 bytes up to `$66FF`, so there
   is room for exactly 16 joystick opcodes before the PC would run into the TIA again:
   - 7 slow steps, each a joystick opcode, then the console switches as an opcode, then the two timer
     bytes (first `ROL`, then `AND`, then `BIT`). They find the pointer `$0280` the race left at
     `$CC/$CD` and write `$04` to the switch port's direction register, which makes the switches read as
     a branch over the timer bytes.
   - 9 steps of one joystick opcode and a branch to the next mirror. They set the carry, write `$B0` to
     the switch port's latch and `$FC` to its direction register. At the last mirror (`$66F8`) the
     switches then read `BCS -4`: a loop of one joystick opcode, for ever.
4. From there the loader is the one of the bit-flip route, unchanged. It is used twice.
5. **Memory viewer.** The first program loaded (69 bytes, `tools/kernel.py`, entered at cycle
   12,540,172) takes no input. For 180 frames (3 seconds) it draws the console's own memory as
   playfield, two scanlines per byte, 129 rows, scrolling one row a frame, in one fixed colour, with
   its own 262-line frame. Three variants: `GLITCH=rom` (the default: the cartridge's bytes from
   `$F600`), `GLITCH=ram` (the 128 bytes of RAM, which include the viewer itself) and `GLITCH=bands`
   (ROM bytes as background colours). `GLITCH=0` leaves it out. It then jumps back into the loader's
   loop, and the video player (49 bytes) is loaded and entered at RAM `$84` at cycle 16,126,096.

Measured on the final input file (`build/play.rec`, 21,381,156 line changes, 277,868,243 CPU cycles):

| | |
|---|---|
| Frames of 262 scanlines, from the ninth frame after power-on to the end (race, takeover, viewer and video) | 13,945 of 13,945 |
| Fields pixel-identical to the source scaled to 40 x 192 and thresholded | 13,144 of 13,144 (100,945,920 of 100,945,920 pixels) |
| Scanlines whose sound output is exactly what the sample sent implies | 3,443,469 of 3,443,469 (the last 5 were not yet flushed) |
| Stream bytes read by the player, in order | 30,995,775 of 30,995,775 |
| Random payloads loaded byte-exact and run to the predicted result | 24 of 24 |
| Same inputs without the fault: instructions started outside the cartridge's 778 addresses | 0 in 277,868,243 cycles |
| Gopher2600 against the fast emulator, power-on to the player's first instruction | 3,348,367 instructions identical (PC, A, X, Y, S, P, timer, bus, all 128 bytes of RAM) |
| Same, over the whole run | identical 64-bit hash of every instruction record (`d068a2e44070cbb5`) |

Timing: moving every joystick change together keeps the run identical for shifts of -1 to +2 cycles;
the console-switch changes (seven, all within the first 110 cycles at the port) tolerate -2 to +3. The
INPT lines are set at the faulty `JSR` and must hold until the port is reached, 494 cycles later;
their release can come up to 60 cycles late, not early.

## The small payload: everything in 128 bytes

`./tiny.sh film` and `./tiny.sh alone` (`just play-tiny`, `just play-alone`; `EMU=stella` for Stella) use the same fault
and loader, and then a program that does not need the port. `tools/tiny.py` writes it. All 128 bytes of RAM are used:

| bytes | what |
|---|---|
| `$80-$D2` (83) | the program: a 262-line frame, the picture, the tune, and one optional write a frame |
| `$D3-$E6` (20) | the picture: 16 x 10 pixels, 8 scanlines a row |
| `$E7-$FF` (25) | the song: 25 notes, pitch in five bits and length in three, played round and round over a pulsed bass |

How it fits:

- The picture is the PF2 register alone, mirrored, rewritten at cycle 48 of each scanline. The wait for that cycle is
  `JSR $F71D`: the bitmaps of the cartridge's score digits, run as code, take 38 cycles and leave X and Y alone.
- The `JSR` needs two bytes of stack. Its return address is `$0096`, and the bytes `$96 $00` are already in the program
  (`STX $00,Y`), so the stack is put on top of them and rewrites them with themselves.
- Once a frame the program reads the port twice, an address and then a byte, and stores the byte there. An empty port
  reads `$FF` both times, and the byte at `$FF` is `$FF`: the song's last note, a low seventh.
- Loading: the old loader writes 19 bytes, those copy in 11 more, and those copy in the rest. That part still needs
  cycle-timed lines, as does the loader before it (about 3 ms of fast changes, plus the switches).

**alone**: the apple and a four-bar loop of the verse. The lines last change 13 fields after the load (the last 12
writes clear away the second copier and turn the colour on) and then stay at `$FF`, what an empty port reads.
In the whole recording, race included, the input lines change 755 times. The big player's recording has 21,381,156.

**film**: the whole film and the whole song, at one byte a field. The device rewrites picture bytes, and replaces notes in
the song's ring before they come round (intro, two verses, choruses, in time with the sound track).

| | film | alone |
|---|---|---|
| Line changes after the load | 21,361 in 219 s, 97 a second (the big player: about 97,000 a second) | 24, all in the first 13 fields |
| Least time between two changes after the load | 8.3 ms | 8.3 ms |
| Fields drawn exactly as `tools/tiny.py` says, Gopher2600 and Stella | 13,144 of 13,144 in each | 3,600 of 3,600 in each (60 s) |
| RAM at the end of every field as predicted (fast emulator) | 13,144 of 13,144 | 3,600 of 3,600 |
| Frames of 262 scanlines, race and takeover included | all, in both | all, in both |
| Gopher2600 against the fast emulator, whole run | hash `95b83be29edcb870` in both | hash `1d8ec75423be0558` in both |
| Same inputs without the fault: instructions outside the cartridge's code | 0 | 0 |
| Pixels right against the film at 16 x 10 | 97.07% | |
| Lead notes whose strongest pitch in Gopher2600's sound is the one in RAM | | 75 of 75 |

Timing after the load (film, fast emulator): every change moved at random by up to 2 ms leaves the RAM of every field
the same, and up to 3 ms does not. The big player's lines had to be right to -1/+2 CPU cycles, about a microsecond.

The film's pixels are compared with the source scaled to 16 x 10 and thresholded. One byte a field cannot follow
every cut, so which byte to send is planned ahead (`emu/fbplan.c`, a beam search). Sending the best byte for the next
few fields without the search gave 96.16%.

What others have done, for scale: cnlohr's badderapple holds the film at 64 x 48 with sound and code in 64.5 kB
(<https://github.com/cnlohr/espbadapple>), and Ian Ward's LCD version is 32 kB with no processor
(<https://excess.org/video-encoding>). Theirs are larger pictures. This stream is 26,288 bytes, two a field,
with nothing to decode. Entropy coding would need a decoder, and there is no RAM left for one. The idea taken from them is
planning the writes against the frames to come.

Not shown: that it sounds good (the notes were checked, nobody has listened); the last chorus of the song goes up a
semitone and this one does not, because the chip has no good pitches there; two phrases of the chorus are an octave down for
the same reason. The song's arrangement is new, fitted to 25 bytes. It is not one of the 32 kB cover ROMs.

## The smallest film, as an Activision game: 4 kB, and 744 bytes

`./tiny.sh small` and `./tiny.sh mini` (`just play-small`; `tools/small.py`, `emu/cells.c`, `emu/ring.c`) send the whole film and
song again through the same fault, loader and one-write-a-field protocol. Only what must change is sent; otherwise the lines rest.
The film is black figures on a sky at dusk, standing on green ground, over the cartridge's own ACTIVISION lettering.
All 128 bytes are used: 88 of program, 8 of colours, 12 of picture (16 x 6) and 20 of song.

| | film (above) | small | mini |
|---|---|---|---|
| Writes after the load (two bytes each) | 10,235 | 2,022 | 372 |
| Bytes | 20,470 (26,288 with the idle fields) | 4,044 | 744 |
| Line changes a second after the load | 97 | 24 | 5 |
| Pixels right against the film | 97.07% at 16 x 10 | 91.80% at 16 x 12 | 80.82% at 16 x 12 |
| Key, length | C sharp minor, 219.35 s | D sharp minor as the film, 219.07 s | the same |
| Beats against the film's (`tools/sync.py`, twelve stretches) | not measured | within 8 ms | within 10 ms |
| Fields as predicted at 160 x 192, Gopher2600 and Stella | | 13,127 of 13,127 in each | 13,127 of 13,127 in each |
| RAM at the end of every field (fast emulator) | | 13,127 of 13,127 | 13,127 of 13,127 |
| Frames of 262 scanlines from the eleventh after power-on | | all, in both | all, in both |
| Gopher2600 against the fast emulator, whole run | | hash `fdea1554bf408e73` | hash `e70fa6ecb8505c38` |
| Same inputs without the fault: instructions outside the cartridge's code | | 0 | 0 |

The field comparison is of coloured against black pixels, not of hue, and is made on a lossless copy of the picture.

How it fits:

- The lettering costs five bytes of program: `LDY #$39`, `JSR $F53B`, the cartridge's own routine. It changes the sprites in
  mid-line, so it works only where the game has it; the first stage calls the game's `$F4E5` once to place the sprites there.
- A `JSR` pushes its return address into RAM, over the program. The stack points at `STY $00,X`, which is `94 00`, and the
  call to the lettering ends at `$0094`: it writes what is already there. A call to the bare `RTS` at `$F52C` on every line is the
  twelve cycles the picture needs. That one does spoil those two bytes, and the lettering's call puts them right before they run.
- The figures are always dark, so the film's light and dark scenes need no change of colours, and the screen never flashes: no
  field changes the picture's mean brightness by more than 5%.
- One byte's best sequence of values, when a write costs as much as so many wrong pixels, is a shortest path, and it is
  solved exactly (`emu/cells.c`). Two writes to the operands of the `LDA`s mirror the picture.
- The song's ring of 20 notes is shorter than its phrases. `emu/ring.c` chooses which notes to keep, and one write to the note
  pointer starts any of them again. This is the saving in small TIA songs generally: patterns and an order list. Kulor's
  DemenTIA engine (Battle of the Bits entry 22766) keeps them in the cartridge with 13 bytes of state in RAM; here they have to
  be in RAM too.
- AUDF has no good pitches for D sharp minor (42 cents off at worst). A note here is in half steps of AUDF, and the odd
  ones alternate between two values every field, which brings every note to within 22 cents but one (a high F, 36 cents flat, twice a
  chorus at its end).

The film's sound track is a steady 138 beats a minute with the first bar at 1.304 s, but it slips 12 ms later at bar 72 and
19 ms more at bar 104. The song follows it. Random moves of up to 2 ms in every line change leave `small`'s RAM the same; 3 ms do not.

## Three demos set to Kulor's "Sample Me Again!"

The music is Kulor's (Battle of the Bits, entry 22766, a 4 kB Atari 2600 tune); ask Kulor before publishing any of this.
The song is not in this repo: `rave.sh` reads the six sound registers of every field from `build/rave/kulor.json`.
`./rave.sh ribbons|drive|breakout` takes the same fault and the same route as above, then loads one small loop.
That loop takes an (address, byte) pair from the joystick port and stores it, so sound, sync and sprite places need no code.

| | program | loader | pairs a field | port changes a second |
|---|---|---|---|---|
| neon ribbons | 27 bytes | 16 bytes | 6.5 | 1,099 |
| night drive | 26 bytes | 16 bytes | 74.2 | 10,969 |
| Breakout | none: the loader's own loop plays it | 16 bytes | 70.6 | 11,054 |

The smaller the program, the more the port does. The ribbons and the grid of the night drive are worked out on the console;
the sun, the car and everything in Breakout are written from outside, line by line. The port has to be right to within a few
cycles (two different reads are 4 cycles apart), unlike the 2 ms the small film allows. This is shown in emulators only.

Breakout's match is planned beforehand (`rally` in `tools/rave.py`): 128 bricks, two whole walls, 115 of them broken on a
kick or a snare. Checked over all 6,086 fields (101.5 s) of each demo, with `tools/rave_check.py`: every field after the first
three is the same in Gopher2600 and Stella, pixel for pixel; every field is 262 lines; the sound registers are the song's in
every field; Gopher2600 and the fast emulator have the same trace hash; without the fault the run stays in the cartridge's
code; nowhere do more than 13.3% of the patches in a ninth of the screen flash more than three times in a second (limit 25%).

### Three more, after well-loved Atari 2600 demos

`tools/scene.py`, run the same way (`./rave.sh candy|tunnel|twister`). The effects are modelled on demos near the top of
Pouet's Atari VCS list; the code and pictures are ours, and no part of those demos is used.

| | after | program | kick | snare | port changes a second |
|---|---|---|---|---|---|
| candy | Liquid Candy, Noice | none (16-byte loader) | the board zooms | the ball lands | about 12,200 |
| tunnel | Chiphead, Altair | 14 bytes | pushes forward | fires the beams | 7,251 |
| twister | Bang!, XAYAX | none (16-byte loader) | turns it on | reverses the twist | about 14,000 |

The arpeggio picks the colours. It swaps two notes every three fields, which would be a 20 Hz strobe, so its two notes are
two colours shown together and a new phrase brings a new pair: 116 switches, never less than 20 fields apart. In candy and
twister the shades are picked by luminance, so a switch changes the hue and hardly the brightness. All the checks above hold for these three too; the
worst flashing is 20% of the patches in a ninth of the screen (limit 25%), in tunnel and twister, and 0% in candy.

### A visualizer that plays the melody

`./rave.sh visual` (`tools/visual.py`), in the style of Windows Media Player. It is drawn from the song's own notes, not
from an analysis of the sound. The program is 28 bytes, the loader 16, and the port changes about 10,000 times a second.

| part of the picture | follows |
|---|---|
| size of the middle and of the petals | loudness of the lead |
| sway of the petals | pitch of the lead |
| rainbow bars | the notes being played |
| colours, petal count | a new phrase of the arpeggio |
| drift and turn | kick and snare |

Flower, mandala, ripple and bars take turns every 512 fields. 6,079 of 6,079 fields are identical in Gopher2600 and
Stella, the sound registers are Kulor's in every field, and the run without the fault never leaves the cartridge's code.

`./record.sh visual` (`just record`) films the whole run from power-on (`tools/record.py`), 1:53 long; the worst flashing in
the film is 13% (limit 25%). Before the demo the console runs the memory viewer for a second (60 frames of `GLITCH=rom`, in a darker green).

In the corner: the RAM as a bitmap, 1,024 bits, 32 to a row, `$80` at the top left. A byte that changes lights up and cools down; the
loaded program is orange (44 bytes are all the demo uses, loader included; the picture is never stored) and glows with how
often the port changes. Beside it the two joysticks (`tools/sticks.py`). During the race they make the recording's own moves: a press passes the contact
when the recording says so, but the path, the angle and the drift of the hand are invented. After the takeover each stick
snaps, thirty times a second, to another of the states the port really had in that picture. The flash limit leaves the joysticks out.

While the race runs on, sound included, the picture goes down into the chip (`tools/die.py`): the Visual6502 layout in grey
relief. The bright pad is node 54, which holds a 1; t53's gate comes on to join it to node 1167, and the charge is lost, so the
pair reads 0. Which wires are high comes from the transistor model in this `JSR`. The model reads 1 there; the 0 is the assumed
fault. Heights, light and the specks of charge are an illustration, in slow motion, and shown 0.75 s before the real fault.
One torn picture of the takeover (17 lines) is left out.

## The transistor route, continued: the fault at this `JSR`, on the transistor model

`just check-t53` (`check/t53.sh`) runs the real ROM on perfect6502 (commit `09fc542`), the
transistor-level 6502 the experiment used, from a snapshot of the registers and RAM, through two
`JSR`s: the first after power-on (`$F309`) and the one this route uses (`$F055`, cycle 12,529,639).
Each is run normally and with the experiment's rule applied once: the first time nodes 54 and 1167
float together joined by t53, the pair reads low.

| | normal | pair reads low once |
|---|---|---|
| `JSR $F309` (power-on) | `$01FF=$F3 $01FE=$0B` S=`$FD` | `$01FF=$F3 $01FD=$0B` S=`$FC` |
| `JSR $F055` (this route) | `$01FF=$F0 $01FE=$57` S=`$FD` | `$01FF=$F0 $01FD=$57` S=`$FC` |

So the fault has the same outcome at this `JSR` as at the first one, and the first one reproduces
`COOL_THINGS.md`. In the repository's own transistor recording of a race, the pair floats at the same
point of every `JSR` (13 samples after the fetch, 6,379 of 6,379), so every `JSR` offers the opportunity.
If the rule is applied every time the pair floats (`T53_EVERY=1`) it fires twice in the `JSR` and S
ends at `$FB`; that case is not followed here.

### Stella

`EMU=stella ./play.sh` (`just play-stella`) does the whole run on Stella's emulation core (7.0c,
commit `c4016ea`, `stella/build.sh`) in place of Gopher2600. The fault, the `JSR`, the slide to
`$6680` and the loader's loop, the viewer and the player are the same. Two things differ.

- **The RIOT timer after an underflow.** The two emulators agree until the program reads INTIM after
  the timer has passed zero. Gopher2600 then counts once more and restarts the prescaler from that
  read; Stella holds the value and keeps the prescaler's phase. Dragster does this at power-on, so
  its start-up wait ends one cycle apart (cycle 176,131) and the race runs 380 cycles later in
  Stella. The loader runs the timer bytes as opcodes, so it meets the same rule: in Stella they stay
  `ROL` for 39 cycles and `AND` for 64 more, and A cannot be carried through them. Which rule a real
  6532 follows is not settled here. `RIOT=stella` gives the fast emulator Stella's rule.
- **The loader's first steps.** The Stella route takes 10 windows, not 16, and does not use A: it
  finds the same pointer, then changes the switch port's latch and direction register in place
  with `DCP` and `SLO` through it (`$33` and `$FC`: the switches read `BMI -4`), and once in that
  loop writes `$B0` to the latch for `BCS -4`. It does not work under Gopher2600's rule (the timer
  bytes reach `$23` one pass too early), and the Gopher2600 steps do not work under Stella's.
  The 8-cycle filler opcode is `SLO`, not `DCP`: `DCP` writes `$FF` to VSYNC for eight cycles, which
  Gopher2600's television ignores and Stella's takes as the end of a frame.

Measured in Stella (`build/stella.rec`, 21,381,153 line changes, 277,868,623 cycles; the fault is at
cycle 12,530,019 and the player is entered at cycle 16,126,476):

| | |
|---|---|
| Frames of 262 scanlines, from the eleventh frame after power-on to the end | 13,945 of 13,945 |
| Fields pixel-identical to the source | 13,144 of 13,144 (100,945,920 of 100,945,920 pixels) |
| Stella's core against the fast emulator with Stella's timer rule, power-on to the player's first instruction (`just check-stella`) | 3,348,495 instructions identical (PC, A, X, Y, S, P, timer, bus, hash of RAM) |
| Same inputs without the fault: instructions started outside the cartridge's 778 addresses | 0 in 277,868,623 cycles |

Not checked in Stella: the sound (its mp4 is silent), the timing tolerances, random payloads.

What this route does not show, beyond the list under "What is not shown":

- **That the two nodes read low.** The transistor model gives this outcome at this `JSR` when the
  floating pair is made to read low once (above). Nothing here says how likely that is on silicon.
- **A single bit.** The replayer applies the outcome of the fault (two RAM bytes and the stack pointer
  differ from a correct `JSR`), not the transistor event itself. In the recording it is the line
  `J <cycle> 0`, which names the `JSR`; it is honoured when placed from 3 cycles before to 4 cycles
  after the start of that `JSR`.
- **Fewer console-switch changes than before.** Seven cycle-timed switch settings are still needed
  (eight on the Stella route).
- **One input file for both emulators.** The race is 380 cycles apart and the loader steps differ.

# The bit-flip route

## What was shown

In Gopher2600 (commit `b0ed48a`), with the unmodified Dragster NTSC ROM
(SHA-1 `944c52de85464070a946813b050518977750e939`):

1. From power-on, a recording of joystick, fire-button and console-switch lines plays an ordinary
   two-player race for 621 pictures (10.5 seconds).
2. One bit of RAM is turned over once: **bit 4 of RAM `$FF`** (`$F1` becomes `$E1`), at
   **CPU cycle 12,528,703** after power-on. That byte is the high half of a return address on the stack.
   Nothing else is poked, at any time.
3. The `RTS` at `$F52C` returns to `$E167` instead of `$F167`. That is the first instruction fetched
   outside the cartridge (cycle 12,528,709). The CPU runs 58 cycles of TIA read values as code, reaches
   RAM at `$81`, where the frame counter, the random number and the gear bytes left by the race read as
   `JMP ($00CC)` with `$CC/$CD = $80 $02`, and lands on the RIOT at `$0280`.
4. From there each instruction the CPU executes is whatever the port lines say. Eleven pairs of instructions,
   one from the joystick lines and one from the console switches, set the RIOT up so that the joystick lines
   alone supply a loop, which writes a program of our choosing (up to 72 bytes) into RAM at `$84` and
   jumps to it.
5. The program loaded is a 49-byte video player. It reads nine bytes per scanline from the left
   controller port and shows the whole of Bad Apple: 40 x 192 pixels, black and white, 59.92 fields per
   second (29.96 pictures per second, each source frame shown twice), with the song as 4-bit samples
   written to the TIA volume register once per scanline (15.7 kHz).

Measured on that route's final input file before the memory viewer existed (21,380,415 line changes,
274,264,171 CPU cycles; not re-run since):

| | |
|---|---|
| Frames of 262 scanlines, from the ninth frame after power-on to the end (race, takeover and video) | 13,764 of 13,764 |
| Fields pixel-identical to the source scaled to 40 x 192 and thresholded | 13,144 of 13,144 (100,945,920 of 100,945,920 pixels) |
| Scanlines whose sound output is exactly what the sample sent implies | 3,443,469 of 3,443,469 (the last 5 were not yet flushed) |
| Stream bytes read by the player, in order | 30,994,794 of 30,994,794 |
| Random payloads loaded byte-exact and run to the predicted result | 24 of 24 |
| Same inputs without the flip: instructions started outside the cartridge's 778 addresses | 0 in 274,264,171 cycles |
| Gopher2600 against the fast emulator, power-on to the player's first instruction | 3,132,372 instructions identical (PC, A, X, Y, S, P, timer, bus, all 128 bytes of RAM) |
| Same, over the whole run | identical 64-bit hash of every instruction record |

The synchronisation is a cycle-exact schedule: the player never signals that it is ready. The device
keeps the 262-line frame by what it sends (vertical sync and blanking are among the bytes).

## The flip

- Location: RAM `$FF`, bit 4. Cycle 12,528,703 is the start of the `RTS` at `$F52C` in picture 621
  (pictures counted from power-on, the power-on pass being picture 0).
- Tolerance: the flip gives the identical result anywhere from cycle **12,528,275 to 12,528,707**
  (433 cycles, 363 microseconds). That is from the `JSR` at `$F164` pushing the byte to the `RTS`
  pulling it. Every tested time outside that window fails.
- The same `RTS` runs again later in the same picture; that second instance was not used.

## Input timing

- The race: inputs change only at picture boundaries. The Reset press must be in picture 159 and the
  flip in picture 621, because the frame counter and the random number have to read `$6C $CC` at the
  flip. Player 1 holds the stick left throughout, player 2 taps left twice after the countdown and
  holds fire for the last 90 pictures (70 to 110 was seen to work while searching; not re-measured
  on the final file).
- After the flip the joystick lines must change between two particular CPU reads, which are as little
  as 4 cycles apart. Moving every joystick change together keeps the run identical for shifts of
  **-1 to +2 cycles** (about 0.84 microseconds each). The console-switch changes tolerate -6 to +7
  cycles.

## What is not shown

- **Real hardware.** The fault is injected by the replayer. No physical mechanism is modelled.
- **That Gopher2600 matches a console where it matters here.** The slide executes TIA reads as
  opcodes. Their values depend on undriven bus bits and on two collision latches (CXP0FB, CXP1FB),
  which differ between consoles and emulators. The previous attempt died on exactly this.
- **Controller ports alone.** For the eleven instruction pairs after the flip (about 250 cycles), the Reset, Select and
  difficulty switch lines change with cycle timing. A device would need wires on the console's switch
  lines, not only two plugs in the controller ports. After that the joystick lines are the only input.
- **Electrically safe port use.** During the loader the RIOT's port-A direction register briefly makes
  some joystick pins outputs while the device drives them. Gopher2600 returns the device's value; a
  real RIOT and a real device would fight over the pin.
- **The fast emulator on its own.** It does not compute TIA collisions. It is given Gopher2600's log
  of the collision latches (two changes, in the ninth frame). It was only a search tool.
- **A TIA melody.** The sound is sampled audio through the volume register, not a tune on the TIA's
  oscillators.
- The mp4 runs 0.13% slow against the source (29.96 pictures per second, not 30).

## The rattle-dragster checker (item 6): cannot express it

`check/rattle.sh` gives the race and the flip to the checker's built binary in its existing format
(`tools/fault.sh ROM BINARY flip BYTE BIT PICTURE INPUTS`). The race itself fits: its inputs are
constant within each picture. The escape does not:

1. **When.** The format turns the bit over only at the top of a picture (PC = `$F016`). There the
   stack is empty and `$FF` is dead: the next `JSR` overwrites it. The escape needs the flip inside
   picture 621, in the 433 cycles between that `JSR` and its `RTS`. Given `flip FF 4 621` the checker
   plays on and reports "701 pictures, and no car shows 05 51 over the line". The proved function
   `flipped` already takes an instruction count; only the driver `src/witness.rt` restricts it.
2. **What is judged.** The driver requires the PC to come back to `$F016` every picture, and the
   only conclusion `flipped` proves is `Flipped`, that a car shows 5.51. There is no statement
   "an instruction is fetched outside the cartridge's code".
3. **Beyond the first outside fetch** (not needed for item 6, but needed for anything further): the
   checker's console returns 0 for the timer and for every TIA read except the two fire buttons, and
   its CPU step refuses undocumented opcodes, which the slide executes.

The checker itself was not changed.

## Left to do

- **Controller ports only.** Not done. What is known (`emu/seek.c` is the search):
  - The loop needs the switch byte to read as a branch back by 4. Its direction register is the
    branch's operand, `$FC`, so bits 0 and 1 of the opcode come from the Reset and Select lines, and
    released they read `11`, which is no branch. With this loop the two switches must be down while
    the loader runs. A loop that needs no switch would have to branch from the joystick byte, with the
    joystick port's direction register as the offset (`$F6`, back one mirror), and keep the timer bytes
    harmless by rewriting the timer; the race leaves a pointer to the timer's write register
    (`$8EF7`, T1024T) at RAM `$99/$9A`. Not tried.
  - The press need not be cycle-timed: the game last reads the switches at cycle 12,520,684 and the
    loader first reads them 9,457 cycles later (7.9 ms). One setting made in that window and held is
    invisible to the game.
  - With the switches held at one value (`$34` or `$74`, Reset and Select down, a two-byte NOP) the
    search finds no loader under either timer rule. The switch byte then does no work, reaching the
    pointer takes 8 passes (9 under Stella's rule) of the 16, and the timer bytes reach `$22` (JAM)
    before the rest fits. Under Gopher2600's rule the search ran without hitting its cap (given the
    8 opening passes, 20 candidate data bytes and an approximate duplicate check); under Stella's
    it hit the cap of 3,000,000 states a pass, so that one is "not found", not "none exists".
  - Two settings instead of seven: with `$B6` (Reset down, left difficulty A) from the 7.9 ms window
    through the first six passes and `$34` from the seventh on, the search finds a loader under
    Gopher2600's rule that ends in `BMI -4` at the last mirror, `$66F8` (joystick bytes
    `03 C5 76 F6 F6 B4 01 00 01 83 95 97 E3 D6 E3 31 F7 81`). The second change moves two switches
    (Select and a difficulty switch) inside one pass, about 14 cycles. It is a search result in the
    fast emulator only: not built into `emu/boot.c`, not replayed in Gopher2600. With `$B4` as the
    second setting (Select alone) nothing was found under either rule (capped). The same search
    under Stella's rule with `$34` was stopped by a time limit before it ran.
  - Under Stella's rule the last three switch settings of that route are not needed: after the first
    five, the search finds endings with the switches held at `$34`.
- **TIA music in the big player.** Its sound is sampled audio (the small payload plays notes). A tune on the TIA's own oscillators would use the free
  write of each scanline (AUDC/AUDF/AUDV) and frees the ninth stream byte. A Furnace module of the song
  is at `video/bad-apple.fur` (not in Git, not yet parsed).
- **Item 6.** A driver for the checker that flips after an instruction count and a proved statement
  "an instruction is fetched outside the cartridge's code". See the section above.
- **Collisions in the fast emulator**, so it no longer needs Gopher2600's log.
- **Race tolerance.** Re-measure on the final file how far the gas hold and the stick taps can move.
- **A ready signal** on a port pin in place of the cycle-exact schedule, to widen the -1/+2 cycle margin.
- **Which timer rule a real 6532 follows** when INTIM is read after an underflow (see "Stella"), and a
  loader that does not care. Sound, tolerances and payloads in Stella.
- The root `README.md` mentions the bit flip only; the transistor route is for the maintainer to add.

## Commands

    just build            # build/gref (Gopher2600 replayer) and the search tools
    just play             # items 2, 4, 5: the whole run, out/bad-apple-2600.mp4, picture and sound comparison
                          # ROUTE=flip for the bit-flip route; GLITCH=rom|ram|bands|0 picks the memory viewer
    just play-stella      # the same on Stella's core: out/bad-apple-2600-stella.mp4, picture comparison
    just play-tiny        # the small payload with the whole film, one byte a field: out/bad-apple-128-film.mp4
    just play-alone       # the small payload with no input at all: out/bad-apple-128-alone.mp4
    just check-tiny       # their checks
    just check-stella     # Stella's core against the fast emulator, and the run without the fault
    just check-t53        # the fault at the two JSRs on the transistor-level 6502
    just check-trace      # item 1
    just check-payloads   # item 3
    just check-noflip     # item 3
    just check-tolerance  # item 7
    just check-rattle     # item 6

Run everything from this folder (`ace/`). `just play` needs `rom.a26` (the Dragster NTSC ROM) and
`video/bad-apple.mp4` here; neither is in Git. `just build` clones Gopher2600 into `ref/` if it is missing; `just build-stella` and `just check-t53` clone Stella and perfect6502 there.
The mp4 starts at power-on and has an input panel to the right of the picture; the comparison uses
the picture only.
