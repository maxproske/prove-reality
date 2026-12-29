# How many pixels separate a seven from a one?

**21 out of 64** on the original cartridge. To turn the seven into
a one, erase nine ink positions and add twelve. All the other
positions must stay put. The figures count differences **after**
classifying each position as ink or paper.

## Check your copy

    od -An -v -tu1 "$ROM" | bazel-bin/dragster glyphs

Require `glyphs: proved`. This is a separate result from `screen`.
[The checker](../src/lettering.rt) reads the supplied cartridge.
[The specification](../specs/Lettering.antt) describes the
measurements, including the two tests of six positions in
[the shutter experiment](SHUTTER.md). No font file is needed.

[TypeDistance](TypeDistance.antt) checks the triangle inequality
for arbitrary masks. A position lost from A to C must be lost
from A to B or from B to C. Count losses in both directions.
This gives an error guarantee for a nearest-shape comparison,
even when all the errors conspire.

| What you have to distinguish | Least distance | Errors guaranteed tolerable |
| --- | ---: | ---: |
| Any two of the ten digits and the blank | 6, attained by 0 and 6 | 2 |
| 7 against any of the other ten | 16, attained by 7 and 3 | 7 |
| 7 against 1 | 21 | 10 |

For instance, after ten changes to a seven, *at least eleven*
positions still disagree with a one. At an even distance there
can be ties at exactly half the distance, so the guaranteed
radius stops one short of halfway.

## Why one pixel is also an answer

The [quick reader](../proofs/Scan.antt) looks at just four
positions in a glyph. In the cartridge font their four-bit codes
for seven and one are 4 and 5. Put ink on row 1, column 2 of
the seven, counting from zero. That one change fools it.

[TypeProbe.refused](TypeProbe.antt) checks the whole story. The
change costs exactly one classified position. The quick reading
is one. A full comparison with the supplied cartridge must fail.
The executable [photo reader](PHOTO.md) offers both checks.
Supplying the cartridge asks for an exact match. It doesn't
silently repair a damaged mask by choosing its nearest neighbour.

Changing a calibration reference or blurring many positions
at once is a different experiment. A single scratch on a lens
needn't make just one error in the classified image.
