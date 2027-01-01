# Bad Apple on a stock Dragster cartridge, by one bit flip and port input

Everything here happens in an emulator. It is a simulated fault. It is not evidence about real
hardware, and it says nothing about what happened on any console in 1982.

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

Measured on the final input file (`build/play.rec`, 21,380,415 line changes, 274,264,171 CPU cycles):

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

- **Controller ports only.** Remove the cycle-timed console switches from the loader (`emu/boot.c`, the
  eleven "slow windows"). The switch byte is the second opcode of each pass through the RIOT window, so
  it must become one constant, harmless opcode (`$F4`, `NOP $00,X`, is Select and Reset held) and the
  joystick opcode must do all the work. The obstacle is time: the timer bytes that follow in the window
  stay harmless (`$87` down to `$84`) for only about 256 cycles, which the current eleven passes just
  fit. Either find a shorter joystick-only sequence, or work out what `$83` to `$80` do as opcodes.
- **TIA music.** The sound is sampled audio. A tune on the TIA's own oscillators would use the free
  write of each scanline (AUDC/AUDF/AUDV) and frees the ninth stream byte. A Furnace module of the song
  is at `video/bad-apple.fur` (not in Git, not yet parsed).
- **Item 6.** A driver for the checker that flips after an instruction count and a proved statement
  "an instruction is fetched outside the cartridge's code". See the section above.
- **Collisions in the fast emulator**, so it no longer needs Gopher2600's log.
- **Race tolerance.** Re-measure on the final file how far the gas hold and the stick taps can move.
- **A ready signal** on a port pin in place of the cycle-exact schedule, to widen the -1/+2 cycle margin.
- **A second emulator** (Stella) for the slide, whose TIA read values are the fragile part.
- The root `README.md` does not mention this folder; that is for the maintainer.

## Commands

    just build            # build/gref (Gopher2600 replayer) and the search tools
    just play             # items 2, 4, 5: the whole run, out/bad-apple-2600.mp4, picture and sound comparison
    just check-trace      # item 1
    just check-payloads   # item 3
    just check-noflip     # item 3
    just check-tolerance  # item 7
    just check-rattle     # item 6

Run everything from this folder (`ace/`). `just play` needs `rom.a26` (the Dragster NTSC ROM) and
`video/bad-apple.mp4` here; neither is in Git. `just build` clones Gopher2600 into `ref/` if it is missing.
The mp4 starts at power-on and has an input panel to the right of the picture; the comparison uses
the picture only.
