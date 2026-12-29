# Can you remove noise from a picture without knowing the noise?

For these samples, **yes**. A single lookup recovers the original
scalar level. No other sample is needed. This works even if somebody
changes all ten switches on the [receiver](ReceiverTrim.antt)
between every pair of samples.

There is a catch. You have to know where on the screen to look.

## The 320 samples

The patch is eight rows of forty pixels. Number the characters
$j=0,1,2,3,4$ from left to right, including the decimal point in
position 2. Within a character, $y$ is the row from the top and $i$
is the column from the left, both starting at zero.
For a calibrated reading at sample $q$, take the following
[index](TubeGrid.antt) in the **original** voltage stream.

$$k=q-3649+456y+174+2(8j+i).$$

The offsets include one sample for the receiver's retiming.
The proof establishes distinct indices for all 320 positions. It
retains the previous tap at each position as well. This buys us
something the four-pixel digit recognizer alone cannot give us.
We know what the shape of each entire digit must be.

[TubePicture.every](TubePicture.antt) has the same hypotheses as
[FinishPicture.every](FinishPicture.antt). A qualifying numeric
reading gives both the particular finish-line crossing and the
patch. Conversely, every clean recorded finish at a reload has
such a reading. Both directions work on the direct terminal stream
and for every receiver trim. [TubeEvent](TubeEvent.antt) also
covers a clean finished lane with blank digits. It finds the patch
by CPU writes and the timer reload, independently of the readout.

## Five levels

[TubePins](TubePins.antt) follows the palette, serializer and ball
wires to the luminance pins at the second half of each pixel.
One palette holds for the whole patch. Its possible
(background, foreground) pairs in mixer counts are
**(156, 84), (108, 84), (120, 96), (84, 108) and (96, 120)**.
The decimal point can be a little patch of darkness.

The second column below gives enclosing intervals. The previous
tap can be anywhere from 52 to 168 for this calculation.
[TubeContrast](TubeContrast.antt) uses the joint constraints on
gain and noise before the two-tap filter rounds.

| Terminal level | Filtered level |
| ---: | ---: |
| 84 | 80–89 |
| 96 | 92–101 |
| 108 | 103–113 |
| 120 | 115–125 |
| 156 | 150–161 |

The intervals are disjoint. The function `restore` recovers the
terminal code, even though the receiver can change the level by
several counts. Within a single patch two positions of the same
colour differ by at most 11 counts. Opposite colours differ by
at least 14 counts in the original direction.

## Read it without the palette

Split at 102. In every palette one colour lands below that gap
and the other above it. For the polarity, look at three known
background positions within the ball cell. Use the majority,
then invert the picture if the background was bright. The vote
itself tolerates one wrong reference. A wrong sample can still
spoil its own pixel.

[TubeReader](TubeReader.antt) proves this procedure agrees with
every bit of the four cartridge glyphs and the complete ball cell.
It uses the same event selected by the existing causal receiver.
A new decoder looking at an arbitrary instant would have to find
the strip first.

These are dimensionless levels in the sampled mixer and filter.
A physical receiver still has to deliver the required voltages at
the right times. An instantaneous sample alone gives no lower bound
on the duration of a beam pulse or on the amount of light it makes.
