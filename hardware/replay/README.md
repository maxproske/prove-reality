# Reading a race from the video signal

Use the same local NTSC cartridge as the main proof. In an empty directory
run the following with absolute paths. The script writes intermediate C
sources, a binary, signal samples and reference frames in that directory.
It uses Bash, Git, shasum, uv, a C compiler and Go.

    bash /project/hardware/replay/run.sh /rom /project /perfect6502 /Sim2600 /Gopher2600

Append `free-running` as a sixth argument to retain the divider phase
on the late startup read. Run each mode in its own empty directory.
Both capture the same interval relative to the race. Compare the
two `dual.bin` files with `cmp`.

Use clean checkouts of [perfect6502](https://github.com/mist64/perfect6502/tree/09fc542877a84318291aa42dab143a3e2c3db974),
[Sim2600](https://github.com/gregjames/Sim2600/tree/af3bc453e253172503967ffb826377517b95a62a)
and [Gopher2600](https://github.com/JetSetIlly/Gopher2600/tree/b0ed48a385d1148fb77b982c275ddb648f63a86e).
Keep the generated files local. The upstream projects retain their own terms.

[link.c](link.c) connects the two switch simulations after CPU reset and
TIA pre-roll. TIA PH0 clocks the CPU, RDY stalls it and the trigger is
read through the TIA. The circuit generates the accesses. Gopher2600
and the optional bus comparison file supply no input to the circuits.
Only the switch tape comes from the project's timing script.

[compare.py](compare.py) scans the raw samples for a two-by-three decimal
point and four complete ROM glyphs, using the two observed colours. It
requires all 320 samples per strip to be unblanked. The search uses
neither RAM nor a predicted time or frame position. Only after decoding
does it check the spacing, RAM clocks and independently generated
Gopher2600 colours. The reference comparison uses its known score
coordinates. Across all 5,328 score rows the first glyph began
81 clocks from the rising edge of the TIA blanking signal, 13 after its
falling edge. The emulator coordinate is 15 after its nominal left edge.
This recognizer is specific to the palette and clock range
on this tape.

The run ended at the fetch of $F016 after 2,581,055 instructions and
10,290,865 CPU clocks, including 2,065,298 held clocks. It found 666
strips in pictures 176–508. Both clocks read 5.51 on picture 505. P1
had travelled 24,424 of 24,832 units. P2 was at zero. P1 finished
with 24,929 and 5.57 on picture 508. All 213,120 score samples agreed.

| Pictures | P1 video | P1 distance | Finish threshold of 24,832 |
|---|---|---:|---|
| 504–505 | 5.51 | 24,424 | 408 short |
| 506–507 | 5.54 | 24,677 | 155 short |
| 508 | 5.57 | 24,929 | 97 past |

The clock advances by 0.0334 per player update. On update 165 the
clock holds 5.5110 and the kernel draws 5.51. The car crosses on
update 167. A photograph of the digits alone cannot distinguish
a running clock from a finish.

In the 160 by 192 crop there were 349,680 colour differences outside
the strips, including the left edge and playfield transitions. This
comparison does not establish full-frame agreement.

The solver uses a chosen TIA startup state (seed 2), explicit VCC gate
drive, 108 pre-roll periods and a separately reset 6502 with 13 external
address bits. RAM starts at zero. The RIOT timer, ports, remaining bus
bits and cartridge are behavioural. The only post-underflow INTIM read
was during startup. The samples encode blanking, colour and luminance
controls before analog output. This is one experiment, separate from the
machine-checked switch lemmas.

Retaining the startup divider phase added 122 instructions and 380 CPU
clocks before the race. All 339 logged events and picture records from
expiry onward agreed after subtracting five lines. The aligned video
files were byte-identical (20,222,598 bytes each). Neither model had a
reload collision across 1,016 TIM64T loads. Both are simulations.
