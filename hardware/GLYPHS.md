# How many pixels separate a seven from a one?

**21 out of 64** on the original cartridge. To turn the seven into
a one, erase nine ink positions and add twelve. All the other
positions must stay put. The figures count differences **after**
classifying each position as ink or paper.

[A passive optical route](FIBRE.md) does it in exactly 21 positions
if some light can be lost. Keeping all the light takes more room.
Each position samples a patch of the picture. We have no count of
the individual phosphor grains inside it.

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

## Can I save work by driving slower?

I left out one pull of the joystick. At 5.57 the car had travelled
24,824 units. The finish line was **eight units away**. On the next
turn the car crossed it and stopped at 5.6112. Now the last digit
is already a one. I only have to turn a six into a five.

| Settled display | Change | Ink removed | Ink added | Total |
| --- | --- | ---: | ---: | ---: |
| 5.57 | Last digit, 7 to 1 | 9 | 12 | 21 |
| 5.61 | Tenths, 6 to 5 | 6 | 3 | 9 |
| 6.51 | Seconds, 6 to 5 | 6 | 3 | 9 |

Nine is the minimum at fixed registration. [PriceClock.floor](PriceClock.antt)
proves it for every recorded finish. I also compared all 9,443
readings from 5.57 through 99.99 to 5.51, including the blank tens
position and the decimal point. Only 5.61 and 6.51 come that close.
The search includes numbers the game may never produce. One replay
of 5.61 is enough to attain the minimum in this experiment.

Here are all nine differences within the tenths digit, counting from
zero at the top left. A minus removes ink and a plus adds it.

| Row | Columns |
| ---: | --- |
| 0 | +1, +6 |
| 1 | −6 |
| 4 | −1, −2 |
| 5 | −1, −2 |
| 6 | −2 |
| 7 | +1 |

These are classified positions on a 40 by 8 grid. A position can
cover many phosphor grains. In this replay the ink is dark, so
removing ink means making that part of the screen brighter.

### Did the car actually finish?

[settled.py](replay/settled.py) runs [Gopher2600](replay/README.md#reproduce-it)
with the original [controller tape](../tools/timing.sh), then with the
[distance fault](TWINS.md), then with just controller sample 451
changed from left to released and no fault. All controls are released
after the tape. At each visit to $F016 the replay records player one's
clock, stop flag, distance, disqualification and countdown. The picture
leading into the crossing visit can still show the previous time.
Start with the first full redraw *after* that visit.

| Run | Stored time | Final distance | Consecutive matching pictures |
| --- | ---: | ---: | ---: |
| Original | 5.5778 | 24,929 | 508–700 (193) |
| One RAM bit changed | 5.5110 | 24,936 | 504–700 (197) |
| One pull omitted | 5.6112 | 25,071 | 510–700 (191) |

Only the faulty board actually draws a settled 5.51 here. The two
intact runs give targets for the optical experiment. For each run
the replay checks the same stopped, eligible car and all 320 samples
on every listed picture. It sends one copy of each identical strip to
the [full reader](PHOTO.md). For each intact run it also tries the
hypothetical changes on a copy. The reader accepts 5.51 and refuses
every version missing any one change.

Use the pinned Gopher2600 checkout above and the usual built checker.
From the project root run

    uv run --no-project python -B hardware/replay/settled.py \
        --rom "$ROM" --gopher "$GOPHER" -- bazel-bin/dragster

## Can I do it with the light already there?

Yes, in the ideal optical model. The three plus signs above are
bright paper on the six. The six minus signs are dark ink. Send
each bright sample to two dark positions and the two dark samples
back to the bright one. Share the incoming light equally.

Number the positions of the digit from 0 to 63 in reading order.
Use these three groups in the same optical relay.

| Bright position | First dark position | Second dark position |
| ---: | ---: | ---: |
| 1 | 33 | 41 |
| 6 | 14 | 34 |
| 57 | 42 | 50 |

One path in the relay advances the image by one step around each
group. The other path runs backwards. Outside the three groups
both images stay registered. Form the mean of the two. Each
position gets the mean of the other two in its group. All the
light is accounted for and the relay never reads the clock.
It's a fixed arrangement of nine sites. If the source data change,
the same arrangement needn't give a five.

Put it over the tenths cell of 5.61 or the seconds cell of
[6.51](HUMAN.md). At equal halves the other 311 samples are
unchanged. [PrismLight](PrismLight.antt) and [PrismImage](PrismImage.antt)
prove the light balance and check the mapping against the supplied
font. In the lossy version all 64 samples of the selected cell
can dim. The count of nine still applies to binary decisions.

* With the fixed detector each path can transmit as little as
  25.1% of the original. The two fractions can sum to at most one.
* For a photograph of the direct bright-paper signal, use at least
  48% per path. [PrismPhoto](PrismPhoto.antt) allows the camera to
  set its threshold from the unaffected decimal point.

These are conditional results for an optical transfer. A physical
relay would have to keep the images aligned and control losses,
stray light and blur. The proof gives no tolerance for a path
leaking into the wrong site. Compare the [single smooth reflection](GLARE.md),
which can miss its aim by a tenth of a millimetre.
