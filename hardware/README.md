# Switch-level checks

The generated proofs use pinned local copies of
[Visual6502](https://github.com/trebonian/visual6502/tree/d8ecc129b34e0eaf320e0400fcf33329475bdb1e)
and [Sim2600](https://github.com/gregjames/Sim2600/tree/af3bc453e253172503967ffb826377517b95a62a).
The generators use Bash, uv and sd. From the root of a disposable
checkout on this branch, with both paths absolute, run

    bash hardware/generate.sh /path/to/visual6502 /path/to/Sim2600
    bazel build //...

Generation adds the modules to the proof target. No cartridge is needed.
The build checks the generated networks. The extraction, netlist identity,
interpretation of the wires and correspondence to the chips remain trusted.
Keep the generated files local and respect the source notices, including
the Visual6502 credits to Greg James, Brian Silverman and Barry Silverman.

| Module | Transistor records | Scope |
|---|---:|---|
| [Pla](PLA.md) | 60 | Branch selection and flag logic on 6502 rev D |
| [Ready](READY.md) | 65 | CPU read stalls and write progress |
| [Tia](TIA.md) | 259 | Horizontal divider, PH0 and WSYNC |
| [Graphics](GRAPHICS.md) | 430 | Player latches, delay, reflection and serial output |
| [Luma](Luma.antt) | 118 additional | Player priority, palette selection and three luminance controls |
| [Positioning](Positioning.antt) | 272 additional | Player resets, counters, copy modes and enables |
| [Graphics](GRAPHICS.md) | 12 additional | Eight-pixel enable retention |
| [Motion](Motion.antt) | 173 additional | Motion writes, counter, comparators and extra player pulses |
| [Pads](PADS.md) | 80 | Address and data drivers, player clock outputs |

[Glass.outputs](Glass.antt) starts with the same program and game premises
as Monitor. For an eligible lane it locates the strip and uses the actual
timed board's post-WSYNC phase. Under the pad coupling, retention, player
configuration, timing and position hypotheses, four readouts on internal
nodes 1790 and 2115 give blanks or the recorded clock of at least 5.57.
The caller supplies neither a score log nor glyph choices. The four
digit enables follow from the shared setup and sampled latch circuits.

The same theorem also reads the clock from unblanked luminance controls
663, 1541 and 2464. [Luma](Luma.antt) follows four settled samples per
pixel. The player bits enter the first latches, transfer to 893 and 2164,
select a palette through the priority network, then drive the output
latches. With the score palette and no competing objects, the three
active-low controls encode luminance 0 for ink and 6 for background.
`possible` constructs compatible local samples for either player and
any digit bits. To test the proof, change only gate 992 to 743 on
device 775 in the generated Graphics file. The PassLight reduction fails.

`Visible` assumes a correctly phased sample of the selected player, the
other player absent, the specified colour register bits, quiet missile
and playfield inputs, unblanked video and latch retention. It allows
separate samples per pixel. The proof does not derive those conditions
for a continuous physical chip. It covers the four digit cells. The ball
that supplies the decimal point is outside those cells.

`Positioning.starts` follows both six-bit counters for a finite interval
after RESP. A write on the pads to $10 or $11 clears the corresponding
counter on the next transfer, regardless of its previous state. Writes
to $04 and $05 supply the three retained NUSIZ bits for each decode.
The two-phase switch equations imply the shift and feedback on each
transfer. Forty transfers bring the cleared state back to zero.

`Motion.totals` starts with a zero counter and sampled writes of $60 to
HMP0, $E0 to HMP1 and a strobe on HMOVE. It derives the start request
and four-bit count through all 15 slots. The upper bit compares with
opposite polarity. The matching slot still produces a pulse. The
player clock drivers at 90 and 1219 are high on 14 and 6 samples
respectively. These are counts at the selected phases. Establishing
the entire waveform requires a separate timing proof.

With RESP at access 28, a four-clock start delay, 160 ordinary clocks
and one 152-clock HMOVE line, the copy decodes and latches give
active-low enables just before clocks 83, 91, 107, 115 and 147 in the
kernel coordinates. The last copy is the gear.

All eight rows use the same two counter streams and motion line. For
each digit the launch latch starts the serializer. On the first seven
low phases its three-bit down-counter prevents a reset. On the last
low phase the output holds the pixel even if the launch latch releases.
The initial serializer count of seven remains a premise.

The proof assumes the phase schedule, transfer and retention, no
second motion request, the ordinary player clock low in each extra
slot, the stretch setting and correspondence of pad samples to CPU
writes. The motion counter starts at zero. The origin of this state
and the absence of extra pulses between samples are open.
The proof does not exclude other starts. In generated Graphics, changing
gate 1444 to 1445 on device 654 breaks the Feedback0 reduction. Changing
gate 1657 to 614 on device 850 breaks Compare0.

The local switch properties are separate from the
[continuous replay](replay/README.md). The proof does not generate a
complete CPU trace from transistor switches, derive the phase schedule
from the CPU trace, or establish hue, composite sync or analog
output. The CPU source is a 6502 reconstruction with a 6507 wiring model.
